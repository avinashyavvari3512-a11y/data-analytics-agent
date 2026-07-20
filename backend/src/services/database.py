"""Database connection and query execution service."""
from typing import Optional, Dict, Any, List, AsyncGenerator
import asyncio

import pandas as pd
import sqlalchemy as sa
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text, inspect

from src.config.settings import get_settings
from src.models.schemas import DatabaseType
from src.security.auth import SecretEncryptor, SQLInjectionDetector
from src.utils.logging import get_logger

logger = get_logger(__name__)


class DatabaseConnector:
    """Service for connecting to and querying databases."""

    def __init__(self):
        self.settings = get_settings()
        self.encryptor = SecretEncryptor()
        self._engines: Dict[str, Any] = {}

    def _get_connection_string(self, connection: Any) -> str:
        """Build connection string from connection model."""
        password = self.encryptor.decrypt(connection.encrypted_password)

        if connection.db_type == DatabaseType.POSTGRESQL:
            return f"postgresql+asyncpg://{connection.username}:{password}@{connection.host}:{connection.port}/{connection.database}"
        elif connection.db_type == DatabaseType.MYSQL:
            return f"mysql+aiomysql://{connection.username}:{password}@{connection.host}:{connection.port}/{connection.database}"
        elif connection.db_type == DatabaseType.SQLSERVER:
            return f"mssql+aioodbc://{connection.username}:{password}@{connection.host}:{connection.port}/{connection.database}"
        elif connection.db_type == DatabaseType.SNOWFLAKE:
            return f"snowflake://{connection.username}:{password}@{connection.host}/{connection.database}"
        elif connection.db_type == DatabaseType.SQLITE:
            return f"sqlite+aiosqlite:///{connection.database}"
        else:
            raise ValueError(f"Unsupported database type: {connection.db_type}")

    async def get_engine(self, connection: Any):
        """Get or create database engine."""
        conn_id = str(connection.id)
        if conn_id not in self._engines:
            conn_str = self._get_connection_string(connection)
            self._engines[conn_id] = create_async_engine(
                conn_str,
                pool_size=5,
                max_overflow=10,
                pool_pre_ping=True,
            )
        return self._engines[conn_id]

    async def test_connection(self, connection: Any) -> tuple[bool, Optional[str]]:
        """Test database connection."""
        try:
            engine = await self.get_engine(connection)
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True, None
        except Exception as e:
            logger.error("connection_test_failed", error=str(e), connection_id=connection.id)
            return False, str(e)

    async def get_schema(self, connection: Any) -> Dict[str, Any]:
        """Get database schema information."""
        engine = await self.get_engine(connection)
        schema_info = {"tables": []}

        try:
            async with engine.connect() as conn:
                # Get tables
                result = await conn.execute(text("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = current_schema()
                    ORDER BY table_name
                """))
                tables = result.fetchall()

                for table in tables:
                    table_name = table[0]

                    # Get columns
                    columns_result = await conn.execute(text(f"""
                        SELECT column_name, data_type, is_nullable
                        FROM information_schema.columns
                        WHERE table_name = '{table_name}'
                        ORDER BY ordinal_position
                    """))
                    columns = [
                        {"name": col[0], "type": col[1], "nullable": col[2] == "YES"}
                        for col in columns_result.fetchall()
                    ]

                    # Get row count (approximate)
                    count_result = await conn.execute(text(f"SELECT COUNT(*) FROM "{table_name}""))
                    row_count = count_result.scalar()

                    schema_info["tables"].append({
                        "name": table_name,
                        "columns": columns,
                        "row_count": row_count,
                    })
        except Exception as e:
            logger.error("schema_discovery_failed", error=str(e))

        return schema_info

    async def execute_query(
        self,
        connection: Any,
        query: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute SQL query safely."""
        # Safety check
        is_safe, error = SQLInjectionDetector.is_safe(query)
        if not is_safe:
            raise ValueError(f"Unsafe query detected: {error}")

        engine = await self.get_engine(connection)

        try:
            async with engine.connect() as conn:
                start_time = asyncio.get_event_loop().time()
                result = await conn.execute(text(query), params or {})
                execution_time = asyncio.get_event_loop().time() - start_time

                # Fetch results
                rows = result.fetchall()
                columns = result.keys()

                # Convert to list of dicts
                data = [dict(zip(columns, row)) for row in rows]

                return {
                    "columns": list(columns),
                    "data": data,
                    "row_count": len(data),
                    "execution_time_ms": int(execution_time * 1000),
                }
        except Exception as e:
            logger.error("query_execution_failed", error=str(e), query=query[:100])
            raise

    async def execute_query_stream(
        self,
        connection: Any,
        query: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream query results."""
        is_safe, error = SQLInjectionDetector.is_safe(query)
        if not is_safe:
            raise ValueError(f"Unsafe query detected: {error}")

        engine = await self.get_engine(connection)

        async with engine.connect() as conn:
            result = await conn.execute(text(query), params or {})
            columns = result.keys()

            yield {"type": "columns", "data": list(columns)}

            batch_size = 1000
            batch = []

            for row in result:
                row_dict = dict(zip(columns, row))
                batch.append(row_dict)

                if len(batch) >= batch_size:
                    yield {"type": "rows", "data": batch}
                    batch = []

            if batch:
                yield {"type": "rows", "data": batch}

            yield {"type": "complete"}

    async def get_sample_data(self, connection: Any, table: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get sample data from table."""
        safe_table = SQLInjectionDetector.sanitize_identifier(table)
        query = f'SELECT * FROM "{safe_table}" LIMIT {limit}'
        result = await self.execute_query(connection, query)
        return result["data"]

    async def close_all(self):
        """Close all database connections."""
        for engine in self._engines.values():
            await engine.dispose()
        self._engines.clear()


# Singleton
_connector: Optional[DatabaseConnector] = None


def get_database_connector() -> DatabaseConnector:
    """Get database connector singleton."""
    global _connector
    if _connector is None:
        _connector = DatabaseConnector()
    return _connector
