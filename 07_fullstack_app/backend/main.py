"""풀스택 AI 앱 - FastAPI 백엔드.

RAG + Agent 기능을 통합한 종합 AI 서비스 백엔드:
- /chat: 일반 채팅
- /rag/query: RAG 기반 질의응답
- /agent/run: AI 에이전트 실행
"""

import asyncio
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import AgentRequest, AgentResponse, ChatRequest, ChatResponse, RAGRequest, RAGResponse
from rag_service import RAGService
from agent_service import AgentService

load_dotenv()


# === 서비스 인스턴스 ===
rag_service = RAGService()
agent_service = AgentService()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """앱 시작/종료 시 실행되는 라이프사이클."""
    # 시작 시: RAG 인덱스 초기화
    rag_service.initialize()
    yield
    # 종료 시: 리소스 정리


app = FastAPI(
    title="AI Learning - 종합 AI 서비스",
    description="RAG + Agent를 통합한 풀스택 AI 앱",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 설정 (Streamlit 프론트엔드 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    """헬스체크."""
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """일반 채팅 엔드포인트."""
    from anthropic import AsyncAnthropic

    client = AsyncAnthropic()
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=request.max_tokens,
        messages=[{"role": "user", "content": request.message}],
    )
    return ChatResponse(
        answer=response.content[0].text,
        source="direct_llm",
    )


@app.post("/rag/query", response_model=RAGResponse)
async def rag_query(request: RAGRequest) -> RAGResponse:
    """RAG 기반 질의응답 엔드포인트."""
    try:
        result = await rag_service.query(request.question, request.top_k)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agent/run", response_model=AgentResponse)
async def agent_run(request: AgentRequest) -> AgentResponse:
    """AI 에이전트 실행 엔드포인트."""
    try:
        result = await agent_service.run(request.task)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
