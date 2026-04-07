"""FastAPI LLM 서빙 엔드포인트 실습 모듈.

FastAPI로 LLM 서비스 API를 구축한다:
- 비동기 엔드포인트
- Pydantic 요청/응답 모델
- 스트리밍 응답 (SSE)
- 헬스체크
"""

import asyncio
from collections.abc import AsyncGenerator

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(
    title="AI Learning API",
    description="AI 개발자 학습용 LLM 서빙 API",
    version="0.1.0",
)

client = AsyncAnthropic()


# === 요청/응답 모델 ===

class ChatRequest(BaseModel):
    """채팅 요청 모델."""

    message: str = Field(min_length=1, max_length=10000, description="사용자 메시지")
    model: str = Field(default="claude-sonnet-4-20250514", description="사용할 모델")
    max_tokens: int = Field(default=1024, ge=1, le=4096, description="최대 토큰 수")
    temperature: float = Field(default=0.7, ge=0.0, le=1.0, description="온도 (창의성)")
    system: str | None = Field(default=None, description="시스템 프롬프트")


class ChatResponse(BaseModel):
    """채팅 응답 모델."""

    answer: str = Field(description="LLM 응답")
    model: str = Field(description="사용된 모델")
    input_tokens: int = Field(description="입력 토큰 수")
    output_tokens: int = Field(description="출력 토큰 수")


class HealthResponse(BaseModel):
    """헬스체크 응답."""

    status: str
    version: str


# === 엔드포인트 ===

@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """서버 상태 확인."""
    return HealthResponse(status="healthy", version="0.1.0")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """채팅 엔드포인트: LLM에게 질문하고 답변 수신.

    일반적인 요청-응답 방식. 전체 답변이 완성된 후 반환한다.
    """
    try:
        kwargs: dict = {
            "model": request.model,
            "max_tokens": request.max_tokens,
            "messages": [{"role": "user", "content": request.message}],
        }
        if request.system:
            kwargs["system"] = request.system

        response = await client.messages.create(**kwargs)

        return ChatResponse(
            answer=response.content[0].text,
            model=request.model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """스트리밍 채팅 엔드포인트: SSE로 실시간 토큰 전송.

    Server-Sent Events(SSE)로 토큰이 생성될 때마다 클라이언트에 전송한다.
    프로덕션에서 가장 많이 사용하는 패턴.
    """

    async def generate() -> AsyncGenerator[str, None]:
        try:
            kwargs: dict = {
                "model": request.model,
                "max_tokens": request.max_tokens,
                "messages": [{"role": "user", "content": request.message}],
            }
            if request.system:
                kwargs["system"] = request.system

            async with client.messages.stream(**kwargs) as stream:
                async for text in stream.text_stream:
                    yield f"data: {text}\n\n"

            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: [ERROR] {e}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


# === 실행 ===

def main() -> None:
    """FastAPI 서버 실행.

    실행 방법:
        uv run uvicorn 06_serving.fastapi_endpoint:app --reload --port 8000

    API 문서:
        http://localhost:8000/docs (Swagger UI)
        http://localhost:8000/redoc (ReDoc)
    """
    import uvicorn

    uvicorn.run(
        "06_serving.fastapi_endpoint:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    main()
