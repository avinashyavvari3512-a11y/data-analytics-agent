"""Sandboxed code execution service."""
import os
import sys
import json
import tempfile
import subprocess
import resource
import signal
from typing import Dict, Any, Optional, List
from contextlib import contextmanager
import asyncio

import pandas as pd
import numpy as np
import plotly
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder

from src.config.settings import get_settings
from src.utils.logging import get_logger

logger = get_logger(__name__)


class ResourceLimitExceeded(Exception):
    """Raised when resource limits are exceeded."""
    pass


class CodeExecutionService:
    """Service for safely executing Python code."""

    # Whitelisted modules
    ALLOWED_MODULES = {
        "pandas", "numpy", "scipy", "sklearn", "plotly",
        "json", "math", "statistics", "random", "datetime",
        "collections", "itertools", "functools", "re", "string",
        "typing", "decimal", "fractions", "hashlib", "base64",
        "csv", "io", "pathlib", "warnings", "inspect",
    }

    # Dangerous patterns to block
    DANGEROUS_PATTERNS = [
        "__import__", "eval(", "exec(", "compile(",
        "os.system", "os.popen", "subprocess.", "pty.",
        "socket.", "urllib.", "requests.", "http.",
        "ftp.", "smtplib", "email.", "pickle.",
        "marshal.", "ctypes.", "multiprocessing.",
        "threading.", "asyncio.", "concurrent.",
        "open(", "file(", "write(", "read(",
        "import os", "import sys", "import subprocess",
        "from os import", "from sys import", "from subprocess import",
        "__builtins__", "__class__", "__base__", "__subclasses__",
        "getattr", "setattr", "delattr", "globals", "locals",
        "vars", "dir", "help", "input", "raw_input",
    ]

    def __init__(self):
        self.settings = get_settings()

    def _check_safety(self, code: str) -> tuple[bool, Optional[str]]:
        """Check if code is safe to execute."""
        code_lower = code.lower()

        for pattern in self.DANGEROUS_PATTERNS:
            if pattern.lower() in code_lower:
                return False, f"Dangerous pattern detected: {pattern}"

        return True, None

    def _create_restricted_globals(self, df_context: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
        """Create restricted globals for code execution."""
        safe_builtins = {
            "abs": abs, "all": all, "any": any, "ascii": ascii,
            "bin": bin, "bool": bool, "bytearray": bytearray,
            "bytes": bytes, "callable": callable, "chr": chr,
            "complex": complex, "dict": dict, "divmod": divmod,
            "enumerate": enumerate, "filter": filter, "float": float,
            "format": format, "frozenset": frozenset, "hasattr": hasattr,
            "hash": hash, "hex": hex, "int": int, "isinstance": isinstance,
            "issubclass": issubclass, "iter": iter, "len": len,
            "list": list, "map": map, "max": max, "min": min,
            "next": next, "oct": oct, "ord": ord, "pow": pow,
            "print": print, "range": range, "repr": repr,
            "reversed": reversed, "round": round, "set": set,
            "slice": slice, "sorted": sorted, "str": str,
            "sum": sum, "tuple": tuple, "type": type, "zip": zip,
        }

        restricted_globals = {
            "__builtins__": safe_builtins,
            "pd": pd,
            "np": np,
            "go": go,
            "px": px,
            "json": json,
            "plotly": plotly,
        }

        if df_context is not None:
            restricted_globals["df"] = df_context

        return restricted_globals

    def execute_sync(
        self,
        code: str,
        df: Optional[pd.DataFrame] = None,
        timeout: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Execute Python code synchronously in restricted environment."""
        is_safe, error = self._check_safety(code)
        if not is_safe:
            raise ValueError(f"Unsafe code: {error}")

        timeout = timeout or self.settings.python_timeout_seconds

        # Create temporary file for code
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            temp_file = f.name

        try:
            # Build the execution script
            execution_script = f"""
import sys
import json
import os
os.chdir('/tmp')

# Restrict imports
import importlib
_original_import = __builtins__['__import__']

def safe_import(name, *args, **kwargs):
    allowed = {repr(m) for m in {','.join(f'"{m}"' for m in self.ALLOWED_MODULES)}}
    if name.split('.')[0] not in allowed:
        raise ImportError(f"Import of {{name}} is not allowed")
    return _original_import(name, *args, **kwargs)

__builtins__['__import__'] = safe_import

# Execute user code
{code}

# Capture output
result = {{}}
if 'df' in locals():
    result['df'] = df.head(100).to_dict('records') if hasattr(df, 'to_dict') else str(df)
if 'fig' in locals():
    result['chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
if 'result' in locals() and result is not None:
    result['result'] = str(result)
if 'summary' in locals():
    result['summary'] = str(summary)

print("\n===OUTPUT===\n" + json.dumps(result))
"""

            # Execute with resource limits
            process = subprocess.run(
                [sys.executable, "-c", execution_script],
                capture_output=True,
                text=True,
                timeout=timeout,
                # Resource limits
                preexec_fn=self._set_resource_limits,
            )

            if process.returncode != 0:
                error_output = process.stderr[-2000:] if len(process.stderr) > 2000 else process.stderr
                raise RuntimeError(f"Code execution failed: {error_output}")

            # Parse output
            output = process.stdout
            if "===OUTPUT===" in output:
                json_str = output.split("===OUTPUT===
")[-1]
                result = json.loads(json_str)
            else:
                result = {"output": output}

            return {
                "success": True,
                "result": result,
                "stdout": output[:5000] if len(output) > 5000 else output,
            }

        except subprocess.TimeoutExpired:
            raise ResourceLimitExceeded(f"Code execution timed out after {timeout} seconds")
        except Exception as e:
            logger.error("code_execution_failed", error=str(e))
            raise
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def _set_resource_limits(self):
        """Set resource limits for subprocess."""
        max_memory = self.settings.max_memory_mb * 1024 * 1024  # Convert to bytes
        resource.setrlimit(resource.RLIMIT_AS, (max_memory, max_memory))
        resource.setrlimit(resource.RLIMIT_CPU, (self.settings.python_timeout_seconds, self.settings.python_timeout_seconds))

    async def execute(
        self,
        code: str,
        df: Optional[pd.DataFrame] = None,
        timeout: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Execute Python code asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self.execute_sync, code, df, timeout
        )

    def generate_analysis_code(
        self,
        query: str,
        df_info: Dict[str, Any],
        analysis_type: str = "general",
    ) -> str:
        """Generate analysis code based on query and data info."""
        columns = df_info.get("columns", [])
        column_types = df_info.get("column_types", {})

        code_template = f"""# Analysis for: {query}
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Data info
# Columns: {', '.join([c['name'] for c in columns])}
# Shape: {df_info.get('shape', 'Unknown')}

# Perform analysis
{self._get_analysis_snippet(query, columns, column_types, analysis_type)}

# Create visualization if applicable
if 'fig' not in locals():
    fig = px.bar(df.head(20), x=df.columns[0], y=df.columns[1] if len(df.columns) > 1 else df.columns[0])
    fig.update_layout(title="Analysis Results")
"""
        return code_template

    def _get_analysis_snippet(
        self,
        query: str,
        columns: List[Dict[str, Any]],
        column_types: Dict[str, str],
        analysis_type: str,
    ) -> str:
        """Generate analysis code snippet based on query intent."""
        query_lower = query.lower()

        if "correlation" in query_lower or "correlate" in query_lower:
            return """
# Correlation analysis
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
if len(numeric_cols) > 1:
    corr_matrix = df[numeric_cols].corr()
    fig = px.imshow(corr_matrix, text_auto=True, aspect="auto")
    fig.update_layout(title="Correlation Matrix")
    summary = f"Correlation analysis complete. Found {len(numeric_cols)} numeric columns."
else:
    summary = "Not enough numeric columns for correlation analysis."
"""

        elif "group" in query_lower or "aggregate" in query_lower or "sum" in query_lower or "average" in query_lower:
            return """
# Groupby analysis
# Try to find categorical and numeric columns
categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

if categorical_cols and numeric_cols:
    group_col = categorical_cols[0]
    agg_col = numeric_cols[0]
    result = df.groupby(group_col)[agg_col].agg(['sum', 'mean', 'count']).reset_index()
    result = result.sort_values('sum', ascending=False).head(20)
    fig = px.bar(result, x=group_col, y='sum', title=f"Sum of {agg_col} by {group_col}")
    summary = f"Grouped by {group_col}, aggregated {agg_col}"
else:
    summary = "Could not identify appropriate grouping columns"
"""

        elif "trend" in query_lower or "time" in query_lower or "monthly" in query_lower or "daily" in query_lower:
            return """
# Time series analysis
date_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
if not date_cols:
    # Try to parse date columns
    for col in df.columns:
        try:
            df[col] = pd.to_datetime(df[col])
            date_cols.append(col)
            break
        except:
            pass

if date_cols:
    df['date'] = pd.to_datetime(df[date_cols[0]])
    df['month'] = df['date'].dt.to_period('M')
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        monthly = df.groupby('month')[numeric_cols[0]].sum().reset_index()
        monthly['month'] = monthly['month'].astype(str)
        fig = px.line(monthly, x='month', y=numeric_cols[0], title="Monthly Trend")
        summary = f"Time series analysis of {numeric_cols[0]}"
    else:
        summary = "No numeric columns found for trend analysis"
else:
    summary = "No date columns found for time series analysis"
"""

        else:
            return """
# General descriptive analysis
summary_stats = df.describe()
print(summary_stats)

# Try to create a meaningful visualization
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

if categorical_cols and numeric_cols:
    fig = px.bar(df.head(20), x=categorical_cols[0], y=numeric_cols[0])
    fig.update_layout(title=f"{numeric_cols[0]} by {categorical_cols[0]}")
elif len(numeric_cols) >= 2:
    fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1])
    fig.update_layout(title=f"{numeric_cols[0]} vs {numeric_cols[1]}")
elif numeric_cols:
    fig = px.histogram(df, x=numeric_cols[0])
    fig.update_layout(title=f"Distribution of {numeric_cols[0]}")

summary = f"Dataset has {len(df)} rows and {len(df.columns)} columns."
"""


# Singleton
_executor: Optional[CodeExecutionService] = None


def get_code_executor() -> CodeExecutionService:
    """Get code executor singleton."""
    global _executor
    if _executor is None:
        _executor = CodeExecutionService()
    return _executor
