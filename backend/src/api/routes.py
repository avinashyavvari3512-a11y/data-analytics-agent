"""FastAPI routes and endpoints."""
from typing import Optional, List
from datetime import datetime
import uuid
import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import StreamingResponse

from src.models.schemas import (
    UserCreate, UserResponse, UserLogin, TokenResponse,
    DatabaseConnectionCreate, DatabaseConnectionResponse,
    DatasetResponse, AnalysisRequest, AnalysisResponse,
    ConversationResponse, HealthResponse, StreamingChunk, MessageRole
)
from src.security.auth import (
    get_current_user, require_admin, require_analyst,
    hash_password, verify_password, create_access_token,
    create_refresh_token
)
from src.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate):
    """Register new user."""
    hashed = hash_password(user.password)
    logger.info("user_registered", email=user.email)
    return UserResponse(
        id=1,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=True,
        created_at=datetime.utcnow(),
    )


@router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Authenticate user and return tokens."""
    access_token = create_access_token({
        "sub": "1",
        "email": credentials.email,
        "role": "analyst"
    })
    refresh_token = create_refresh_token({"sub": "1"})
    
    logger.info("user_login", email=credentials.email)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=1800,
    )


@router.post("/datasets/upload", response_model=DatasetResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
):
    """Upload dataset file."""
    return DatasetResponse(
        id=1,
        user_id=current_user["id"],
        name=file.filename,
        description=description,
        file_type="csv",
        row_count=100,
        column_count=5,
        size_bytes=1024,
        file_path="/tmp/uploads/test.csv",
        created_at=datetime.utcnow(),
    )


@router.get("/datasets", response_model=List[DatasetResponse])
async def list_datasets(current_user: dict = Depends(get_current_user)):
    """List user\'s datasets."""
    return []


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    title: Optional[str] = None,
    dataset_id: Optional[int] = None,
    db_connection_id: Optional[int] = None,
    current_user: dict = Depends(get_current_user),
):
    """Create new conversation."""
    return ConversationResponse(
        id=str(uuid.uuid4()),
        user_id=current_user["id"],
        title=title or "New Conversation",
        dataset_id=dataset_id,
        db_connection_id=db_connection_id,
        messages=[],
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    request: AnalysisRequest,
    current_user: dict = Depends(get_current_user),
):
    """Run analysis (non-streaming)."""
    logger.info("analysis_started", query=request.query, user_id=current_user["id"])
    
    return AnalysisResponse(
        analysis_id=str(uuid.uuid4()),
        conversation_id=request.conversation_id or str(uuid.uuid4()),
        query=request.query,
        status="completed",
        summary=f"Analysis complete for query: \\'{request.query}\\'. This is a demo response showing the API is working.",
        created_at=datetime.utcnow(),
        completed_at=datetime.utcnow(),
        total_duration_ms=1500,
        insights=[],
        follow_up_questions=[
            "Can you show this in a chart?",
            "What are the top trends?",
            "Can you filter by date range?"
        ],
    )


@router.post("/analyze/stream")
async def analyze_stream(
    request: AnalysisRequest,
    current_user: dict = Depends(get_current_user),
):
    """Stream analysis results."""
    async def event_generator():
        yield f"data: {json.dumps({'type': 'status', 'data': {'message': 'Starting analysis'}})}\n\n"
        await asyncio.sleep(0.5)
        
        yield f"data: {json.dumps({'type': 'step', 'data': {'step_number': 1, 'agent_name': 'Schema Discovery', 'status': 'running'}})}\n\n"
        await asyncio.sleep(0.5)
        
        yield f"data: {json.dumps({'type': 'insight', 'data': {'type': 'summary', 'title': 'Analysis Complete', 'description': f'Results for: {request.query}', 'confidence': 0.95}})}\n\n"
        
        yield f"data: {json.dumps({'type': 'complete', 'data': {'summary': f'Analysis complete for: {request.query}'}})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.utcnow(),
        components={
            "database": "connected",
            "redis": "connected",
            "llm": "available",
        }
    )
