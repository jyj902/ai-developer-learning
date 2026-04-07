---
name: code-convention
description: Python AI 프로젝트 코딩 컨벤션 가이드
autoLoaded: true
---

# Python AI 프로젝트 코딩 컨벤션

## 네이밍 규칙

| 대상 | 규칙 | 예시 |
|------|------|------|
| 함수/메서드 | snake_case | `create_rag_chain()` |
| 변수 | snake_case | `embedding_model` |
| 클래스 | PascalCase | `RAGService`, `AgentWorkflow` |
| 상수 | UPPER_SNAKE_CASE | `DEFAULT_MODEL`, `MAX_TOKENS` |
| 프라이빗 | _prefix | `_build_prompt()`, `_client` |
| 모듈/파일 | snake_case | `rag_service.py`, `agent_tools.py` |
| 타입 별칭 | PascalCase | `ChatMessage = dict[str, str]` |

## 타입 힌팅 (필수)

```python
# 모든 함수에 타입 힌팅 필수
def create_chain(
    model_name: str,
    temperature: float = 0.7,
    max_tokens: int | None = None,
) -> RunnableSequence:
    ...

# Python 3.12+ 문법 사용
type ChatMessage = dict[str, str]
type DocumentList = list[Document]

# Pydantic 모델 적극 활용
class QueryRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=20)
    model: str = "claude-sonnet-4-20250514"
```

## 비동기 패턴

```python
# 기본적으로 async 사용
async def query_llm(prompt: str) -> str:
    response = await client.messages.create(...)
    return response.content[0].text

# 동기 래퍼가 필요한 경우
def query_llm_sync(prompt: str) -> str:
    return asyncio.run(query_llm(prompt))
```

## Import 순서

```python
# 1. 표준 라이브러리
import asyncio
import os
from pathlib import Path

# 2. 서드파티
from anthropic import AsyncAnthropic
from langchain_core.documents import Document
from pydantic import BaseModel, Field

# 3. 로컬 모듈
from tools.search import web_search
from utils.config import Settings
```

## 환경 변수 관리

```python
# python-dotenv + pydantic-settings 패턴
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    anthropic_api_key: str
    openai_api_key: str
    chroma_persist_dir: str = "./chroma_db"

    model_config = {"env_file": ".env"}

settings = Settings()
```

## 에러 처리

```python
# LLM API 호출 시 재시도 패턴
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
async def call_llm(prompt: str) -> str:
    ...

# 커스텀 예외는 모듈별 정의
class RAGError(Exception):
    """RAG 파이프라인 에러"""

class EmbeddingError(RAGError):
    """임베딩 생성 실패"""
```

## Docstring (Google 스타일)

```python
def build_rag_chain(
    vectorstore: VectorStore,
    model_name: str = "claude-sonnet-4-20250514",
) -> RunnableSequence:
    """RAG 체인을 생성한다.

    Args:
        vectorstore: 검색에 사용할 벡터 스토어.
        model_name: 사용할 LLM 모델명.

    Returns:
        구성된 RAG 체인.

    Raises:
        RAGError: 체인 생성 실패 시.
    """
```

## 금지 패턴

| 패턴 | 이유 | 대안 |
|------|------|------|
| API 키 하드코딩 | 보안 위험 | .env + pydantic-settings |
| `print()` 디버깅 | 프로덕션 부적합 | `logging` 또는 `rich.print` |
| `import *` | 네임스페이스 오염 | 명시적 import |
| bare `except:` | 모든 예외 삼킴 | 구체적 예외 타입 |
| mutable 기본값 | 공유 상태 버그 | `None` + 내부 생성 |
| 동기 LLM 호출 | 블로킹 | async/await |
| `os.getenv()` 직접 | 검증 없음 | pydantic-settings |

## 포맷팅

- **라인 길이**: 100자
- **들여쓰기**: 4칸 스페이스
- **후행 콤마**: 멀티라인 인자에 필수
- **따옴표**: 큰따옴표 (`"`)
- **도구**: ruff format + ruff check
