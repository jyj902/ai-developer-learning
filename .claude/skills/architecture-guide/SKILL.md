---
name: architecture-guide
description: Python AI 학습 프로젝트 아키텍처 가이드
autoLoaded: true
---

# 아키텍처 가이드

## 모듈 구조

```
AI/
├── 01_llm_basics/          # LLM 기초 (독립 실행)
├── 02_rag_system/          # RAG 시스템 (독립 실행)
├── 03_ai_agent/            # AI 에이전트 (독립 실행)
├── 04_mcp_server/          # MCP 서버/클라이언트 (독립 실행)
├── 05_finetuning/          # 파인튜닝 (독립 실행, GPU 필요)
├── 06_serving/             # 모델 서빙 (독립 실행)
├── 07_fullstack_app/       # 종합 프로젝트 (01~06 통합)
│   ├── backend/            # FastAPI 서버
│   └── frontend/           # Streamlit UI
├── 08_evaluation/          # 평가 (독립 실행)
└── tests/                  # 공통 테스트
```

## 핵심 원칙

### 1. 모듈 독립성
각 모듈(01~08)은 독립적으로 실행 가능해야 한다.
```python
# 각 모듈에 자체 실행 가능한 엔트리포인트
if __name__ == "__main__":
    asyncio.run(main())
```

### 2. 설정 일원화
```python
# 모든 모듈이 공통 .env 사용
from dotenv import load_dotenv
load_dotenv()  # 프로젝트 루트의 .env 로드
```

### 3. 의존성 방향

```
07_fullstack_app → 02_rag_system (RAG 로직 재사용 가능)
07_fullstack_app → 03_ai_agent  (에이전트 로직 재사용 가능)
08_evaluation   → 02_rag_system (RAG 평가)

01~06: 서로 독립 (의존 금지)
tests: 모든 모듈 테스트 가능
```

### 4. 레이어 분리 (07_fullstack_app)

```
frontend/          → 사용자 인터페이스 (Streamlit)
  ↓ HTTP
backend/
  ├── main.py      → API 라우팅 (Presentation)
  ├── *_service.py → 비즈니스 로직 (Domain)
  └── models.py    → 데이터 모델 (Data)
```

## 모듈별 패턴

### LLM 호출 패턴
```python
# Anthropic 클라이언트
from anthropic import AsyncAnthropic

client = AsyncAnthropic()  # ANTHROPIC_API_KEY 자동 로드

async def chat(message: str) -> str:
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": message}],
    )
    return response.content[0].text
```

### RAG 패턴
```python
# 벡터스토어 → 리트리버 → 체인
vectorstore = Chroma.from_documents(docs, embedding)
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

### 에이전트 패턴
```python
# LangGraph 상태 기반 에이전트
from langgraph.graph import StateGraph

graph = StateGraph(AgentState)
graph.add_node("reason", reason_node)
graph.add_node("act", act_node)
graph.add_edge("reason", "act")
graph.add_conditional_edges("act", should_continue)
app = graph.compile()
```

### MCP 서버 패턴
```python
# MCP 도구 등록
from mcp.server import Server

server = Server("my-tools")

@server.tool()
async def search_web(query: str) -> str:
    """웹 검색을 수행한다."""
    ...
```

### FastAPI 패턴
```python
# 비동기 엔드포인트 + Pydantic 모델
from fastapi import FastAPI

app = FastAPI(title="AI Learning API")

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    result = await rag_service.query(request.message)
    return ChatResponse(answer=result)
```

## 새 모듈 추가 체크리스트

1. `XX_module_name/` 디렉토리 생성
2. `__init__.py` 생성 (필요시)
3. 메인 실행 파일에 `if __name__ == "__main__":` 포함
4. `.env` 환경변수 필요시 `.env.example`에 추가
5. `tests/test_module_name.py` 테스트 파일 생성
6. 새 의존성은 `pyproject.toml`에 추가
