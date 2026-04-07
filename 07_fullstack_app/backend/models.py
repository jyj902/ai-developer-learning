"""Pydantic 데이터 모델 정의.

API 요청/응답 모델을 정의한다.
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """채팅 요청."""

    message: str = Field(min_length=1, description="사용자 메시지")
    max_tokens: int = Field(default=1024, ge=1, le=4096)


class ChatResponse(BaseModel):
    """채팅 응답."""

    answer: str
    source: str = "direct_llm"


class RAGRequest(BaseModel):
    """RAG 질의 요청."""

    question: str = Field(min_length=1, description="질문")
    top_k: int = Field(default=3, ge=1, le=10, description="검색할 문서 수")


class RAGResponse(BaseModel):
    """RAG 질의 응답."""

    answer: str
    sources: list[str] = Field(default_factory=list, description="참고 문서 출처")
    source: str = "rag"


class AgentRequest(BaseModel):
    """에이전트 실행 요청."""

    task: str = Field(min_length=1, description="수행할 작업")


class AgentResponse(BaseModel):
    """에이전트 실행 응답."""

    result: str
    steps: list[str] = Field(default_factory=list, description="수행 단계")
    source: str = "agent"
