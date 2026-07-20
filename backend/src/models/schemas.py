"""Pydantic schemas for API requests and responses."""
from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class Role(str, Enum):
    """User roles."""
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class UserBase(BaseModel):
    """Base user schema."""
    model_config = ConfigDict(from_attributes=True)

    email: str
    full_name: Optional[str] = None
    role: Role = Role.VIEWER
    is_active: bool = True


class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    """User response schema."""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


class UserLogin(BaseModel):
    """User login schema."""
    email: str
    password: str


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class DatabaseType(str, Enum):
    """Supported database types."""
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLSERVER = "sqlserver"
    SNOWFLAKE = "snowflake"
    SQLITE = "sqlite"


class DatabaseConnectionBase(BaseModel):
    """Base database connection schema."""
    model_config = ConfigDict(from_attributes=True)

    name: str
    db_type: DatabaseType
    host: str
    port: int
    database: str
    username: str
    is_active: bool = True


class DatabaseConnectionCreate(DatabaseConnectionBase):
    """Database connection creation schema."""
    password: str


class DatabaseConnectionResponse(DatabaseConnectionBase):
    """Database connection response schema."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


class DatasetBase(BaseModel):
    """Base dataset schema."""
    model_config = ConfigDict(from_attributes=True)

    name: str
    description: Optional[str] = None
    file_type: str
    row_count: Optional[int] = None
    column_count: Optional[int] = None
    size_bytes: Optional[int] = None


class DatasetResponse(DatasetBase):
    """Dataset response schema."""
    id: int
    user_id: int
    file_path: str
    schema: Optional[Dict[str, Any]] = None
    created_at: datetime


class AnalysisType(str, Enum):
    """Types of analysis."""
    SQL = "sql"
    PYTHON = "python"
    HYBRID = "hybrid"
    VISUALIZATION = "visualization"
    INSIGHT = "insight"


class ChartType(str, Enum):
    """Supported chart types."""
    BAR = "bar"
    LINE = "line"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"
    HEATMAP = "heatmap"
    PIE = "pie"
    BOX = "box"
    CORRELATION = "correlation"
    TABLE = "table"


class MessageRole(str, Enum):
    """Message roles in conversation."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class ConversationMessage(BaseModel):
    """Individual conversation message."""
    role: MessageRole
    content: str
    metadata: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationBase(BaseModel):
    """Base conversation schema."""
    model_config = ConfigDict(from_attributes=True)

    title: Optional[str] = None
    dataset_id: Optional[int] = None
    db_connection_id: Optional[int] = None


class ConversationResponse(ConversationBase):
    """Conversation response schema."""
    id: str
    user_id: int
    messages: List[ConversationMessage] = []
    created_at: datetime
    updated_at: datetime


class AnalysisRequest(BaseModel):
    """Analysis request schema."""
    query: str = Field(..., min_length=1, description="Natural language query")
    conversation_id: Optional[str] = None
    dataset_id: Optional[int] = None
    db_connection_id: Optional[int] = None
    chart_type: Optional[ChartType] = None
    follow_up: bool = False


class AnalysisStep(BaseModel):
    """Individual analysis step."""
    step_number: int
    agent_name: str
    description: str
    status: str = "pending"  # pending, running, completed, error
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_ms: Optional[int] = None
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class GeneratedCode(BaseModel):
    """Generated code block."""
    language: str  # sql, python
    code: str
    explanation: Optional[str] = None
    execution_time_ms: Optional[int] = None
    row_count: Optional[int] = None


class ChartData(BaseModel):
    """Chart data for visualization."""
    chart_type: ChartType
    title: str
    data: Dict[str, Any]
    layout: Optional[Dict[str, Any]] = None
    config: Optional[Dict[str, Any]] = None
    plotly_json: Optional[str] = None


class InsightItem(BaseModel):
    """Individual insight."""
    type: str  # trend, anomaly, correlation, summary, recommendation
    title: str
    description: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    supporting_data: Optional[Dict[str, Any]] = None


class AnalysisResponse(BaseModel):
    """Complete analysis response."""
    analysis_id: str
    conversation_id: str
    query: str
    status: str  # pending, running, completed, error
    steps: List[AnalysisStep] = []
    generated_sql: Optional[GeneratedCode] = None
    generated_python: Optional[GeneratedCode] = None
    chart: Optional[ChartData] = None
    insights: List[InsightItem] = []
    summary: Optional[str] = None
    follow_up_questions: List[str] = []
    created_at: datetime
    completed_at: Optional[datetime] = None
    total_duration_ms: Optional[int] = None


class StreamingChunk(BaseModel):
    """Streaming response chunk."""
    type: str  # status, step, code, chart, insight, summary, error, complete
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ExportRequest(BaseModel):
    """Export request schema."""
    analysis_id: str
    format: str = Field(..., pattern="^(pdf|png|csv|xlsx|json)$")
    include_code: bool = True
    include_charts: bool = True


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: datetime
    components: Dict[str, str]
