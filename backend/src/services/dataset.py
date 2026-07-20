"""Dataset upload and processing service."""
import os
import json
import uuid
from typing import Optional, Dict, Any, List
from pathlib import Path

import pandas as pd
import polars as pl

from src.config.settings import get_settings
from src.utils.logging import get_logger

logger = get_logger(__name__)


class DatasetService:
    """Service for handling dataset uploads and processing."""

    ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".parquet", ".json"}

    def __init__(self):
        self.settings = get_settings()
        self.upload_dir = Path(self.settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def validate_file(self, filename: str, content_type: str) -> tuple[bool, Optional[str]]:
        """Validate uploaded file."""
        ext = Path(filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            return False, f"Unsupported file type: {ext}. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"

        return True, None

    def save_file(self, file_content: bytes, original_filename: str, user_id: int) -> Dict[str, Any]:
        """Save uploaded file and return metadata."""
        file_id = str(uuid.uuid4())
        ext = Path(original_filename).suffix.lower()
        safe_filename = f"{file_id}{ext}"
        file_path = self.upload_dir / safe_filename

        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)

        file_size = len(file_content)

        # Process file
        df, file_type = self._read_file(str(file_path), ext)

        # Extract schema and stats
        schema = self._extract_schema(df)
        column_stats = self._compute_column_stats(df)
        sample_data = df.head(5).to_dict("records")

        return {
            "file_id": file_id,
            "file_path": str(file_path),
            "file_type": file_type,
            "original_name": original_filename,
            "size_bytes": file_size,
            "row_count": len(df),
            "column_count": len(df.columns),
            "schema": schema,
            "column_stats": column_stats,
            "sample_data": sample_data,
        }

    def _read_file(self, file_path: str, ext: str) -> tuple[pd.DataFrame, str]:
        """Read file into DataFrame."""
        if ext == ".csv":
            # Try different encodings
            for encoding in ["utf-8", "latin-1", "iso-8859-1", "cp1252"]:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    return df, "csv"
                except UnicodeDecodeError:
                    continue
            raise ValueError("Could not decode CSV file with any supported encoding")

        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
            return df, "excel"

        elif ext == ".parquet":
            df = pd.read_parquet(file_path)
            return df, "parquet"

        elif ext == ".json":
            df = pd.read_json(file_path)
            return df, "json"

        else:
            raise ValueError(f"Unsupported file extension: {ext}")

    def _extract_schema(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Extract schema information from DataFrame."""
        schema = []
        for col in df.columns:
            dtype = str(df[col].dtype)
            inferred_type = self._infer_type(df[col])

            schema.append({
                "name": col,
                "dtype": dtype,
                "inferred_type": inferred_type,
                "nullable": df[col].isnull().any(),
                "unique_count": int(df[col].nunique()),
            })
        return schema

    def _infer_type(self, series: pd.Series) -> str:
        """Infer semantic type of column."""
        if pd.api.types.is_datetime64_any_dtype(series):
            return "datetime"
        elif pd.api.types.is_numeric_dtype(series):
            if series.nunique() < 20 and series.nunique() / len(series) < 0.05:
                return "categorical_numeric"
            return "numeric"
        elif series.nunique() < 20 or series.nunique() / len(series) < 0.05:
            return "categorical"
        else:
            return "text"

    def _compute_column_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute column statistics."""
        stats = {}
        for col in df.columns:
            col_stats = {
                "null_count": int(df[col].isnull().sum()),
                "null_pct": round(df[col].isnull().sum() / len(df) * 100, 2),
            }

            if pd.api.types.is_numeric_dtype(df[col]):
                col_stats.update({
                    "min": float(df[col].min()) if not pd.isna(df[col].min()) else None,
                    "max": float(df[col].max()) if not pd.isna(df[col].max()) else None,
                    "mean": float(df[col].mean()) if not pd.isna(df[col].mean()) else None,
                    "median": float(df[col].median()) if not pd.isna(df[col].median()) else None,
                    "std": float(df[col].std()) if not pd.isna(df[col].std()) else None,
                })
            else:
                col_stats["top_values"] = df[col].value_counts().head(5).to_dict()

            stats[col] = col_stats

        return stats

    def get_dataframe(self, file_path: str) -> pd.DataFrame:
        """Load DataFrame from saved file."""
        ext = Path(file_path).suffix.lower()
        df, _ = self._read_file(file_path, ext)
        return df

    def export_dataframe(self, df: pd.DataFrame, format: str) -> bytes:
        """Export DataFrame to specified format."""
        import io

        if format == "csv":
            buffer = io.StringIO()
            df.to_csv(buffer, index=False)
            return buffer.getvalue().encode()

        elif format == "xlsx":
            buffer = io.BytesIO()
            df.to_excel(buffer, index=False, engine="openpyxl")
            return buffer.getvalue()

        elif format == "json":
            return df.to_json(orient="records").encode()

        elif format == "parquet":
            buffer = io.BytesIO()
            df.to_parquet(buffer, index=False)
            return buffer.getvalue()

        else:
            raise ValueError(f"Unsupported export format: {format}")

    def delete_dataset(self, file_path: str) -> bool:
        """Delete dataset file."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except Exception as e:
            logger.error("dataset_delete_failed", error=str(e), file_path=file_path)
            return False


# Singleton
_dataset_service: Optional[DatasetService] = None


def get_dataset_service() -> DatasetService:
    """Get dataset service singleton."""
    global _dataset_service
    if _dataset_service is None:
        _dataset_service = DatasetService()
    return _dataset_service
