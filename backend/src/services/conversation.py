"""Conversation and memory management service."""
import uuid
from datetime import datetime
from typing import Optional, Dict, Any, List

from src.config.settings import get_settings
from src.models.schemas import (
    ConversationMessage, MessageRole, ConversationResponse,
    AnalysisResponse, InsightItem
)
from src.utils.logging import get_logger

logger = get_logger(__name__)


class ConversationService:
    """Service for managing conversation state and memory."""

    def __init__(self):
        self.settings = get_settings()

    def create_conversation(
        self,
        user_id: int,
        title: Optional[str] = None,
        dataset_id: Optional[int] = None,
        db_connection_id: Optional[int] = None,
    ) -> ConversationResponse:
        """Create a new conversation."""
        conversation_id = str(uuid.uuid4())

        return ConversationResponse(
            id=conversation_id,
            user_id=user_id,
            title=title or "New Conversation",
            dataset_id=dataset_id,
            db_connection_id=db_connection_id,
            messages=[],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

    def add_message(
        self,
        conversation: ConversationResponse,
        role: MessageRole,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ConversationMessage:
        """Add message to conversation."""
        message = ConversationMessage(
            role=role,
            content=content,
            metadata=metadata or {},
        )
        conversation.messages.append(message)
        conversation.updated_at = datetime.utcnow()
        return message

    def get_context_window(
        self,
        conversation: ConversationResponse,
        max_messages: int = 10,
    ) -> List[ConversationMessage]:
        """Get recent messages for context window."""
        return conversation.messages[-max_messages:] if len(conversation.messages) > max_messages else conversation.messages

    def build_system_prompt(
        self,
        schema: Optional[Dict[str, Any]] = None,
        analysis_history: Optional[List[AnalysisResponse]] = None,
    ) -> str:
        """Build system prompt with context."""
        prompt_parts = [
            "You are an expert Data Analyst AI. Your role is to help users analyze data through natural language.",
            "",
            "Guidelines:",
            "1. Always provide clear, actionable insights",
            "2. Explain your reasoning step by step",
            "3. Suggest follow-up analyses when appropriate",
            "4. Be concise but thorough",
            "5. If you need clarification, ask specific questions",
            "",
        ]

        if schema:
            prompt_parts.append("Available Data Schema:")
            for table in schema.get("tables", []):
                prompt_parts.append(f"Table: {table['name']}")
                for col in table.get("columns", []):
                    prompt_parts.append(f"  - {col['name']} ({col['type']})")
                prompt_parts.append("")

        if analysis_history:
            prompt_parts.append("Previous Analysis Context:")
            for analysis in analysis_history[-3:]:
                prompt_parts.append(f"- Query: {analysis.query}")
                prompt_parts.append(f"  Summary: {analysis.summary or 'N/A'}")
            prompt_parts.append("")

        prompt_parts.append("Respond in a helpful, professional manner. When generating code, ensure it is safe and efficient.")

        return "\n".join(prompt_parts)

    def generate_follow_up_questions(
        self,
        query: str,
        results: Dict[str, Any],
        insights: List[InsightItem],
    ) -> List[str]:
        """Generate follow-up questions based on analysis."""
        follow_ups = []

        # Add generic follow-ups based on analysis type
        if results.get("chart"):
            follow_ups.append("Can you break this down by a different dimension?")
            follow_ups.append("What trends do you see over time?")

        if insights:
            for insight in insights[:2]:
                if insight.type == "anomaly":
                    follow_ups.append(f"What caused the {insight.title.lower()}?")
                elif insight.type == "correlation":
                    follow_ups.append("Can you show the correlation matrix?")
                elif insight.type == "trend":
                    follow_ups.append("What factors are driving this trend?")

        if not follow_ups:
            follow_ups = [
                "Can you show this in a different visualization?",
                "What are the top 10 items?",
                "Can you filter this by a specific category?",
            ]

        return follow_ups[:3]


# Singleton
_conversation_service: Optional[ConversationService] = None


def get_conversation_service() -> ConversationService:
    """Get conversation service singleton."""
    global _conversation_service
    if _conversation_service is None:
        _conversation_service = ConversationService()
    return _conversation_service
