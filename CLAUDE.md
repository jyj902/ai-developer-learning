# AI Developer Learning Project

## 프로젝트 개요
한국 AI 개발자 채용 시장에서 요구하는 핵심 기술을 실습하는 종합 학습 프로젝트.
LLM 기초부터 RAG, AI 에이전트, MCP, 파인튜닝, 서빙, 풀스택 앱까지 8단계 모듈로 구성.

## 기술 스택
- **언어**: Python 3.12+
- **패키지 관리**: uv (pyproject.toml)
- **LLM API**: Anthropic Claude, OpenAI GPT
- **프레임워크**: LangChain, LangGraph, LlamaIndex, CrewAI
- **벡터 DB**: ChromaDB, pgvector
- **서빙**: FastAPI, vLLM, Ollama
- **평가**: RAGAS, DeepEval
- **UI**: Streamlit
- **MLOps**: MLflow, Docker, W&B

## 빌드 및 실행

```bash
# 의존성 설치
uv sync

# 개별 모듈 실행
uv run python 01_llm_basics/prompt_engineering.py

# 파인튜닝 의존성 포함 설치
uv sync --extra finetuning

# 테스트
uv run pytest

# 린트
uv run ruff check .

# 포맷
uv run ruff format .

# 풀스택 앱 실행
cd 07_fullstack_app && docker-compose up
```

## 프로젝트 구조

```
AI/
├── 01_llm_basics/       # LLM API, 프롬프트 엔지니어링, 구조화 출력
├── 02_rag_system/       # 기본 RAG → 고급 RAG → Graph RAG
├── 03_ai_agent/         # LangChain, LangGraph, CrewAI 에이전트
├── 04_mcp_server/       # MCP 서버/클라이언트
├── 05_finetuning/       # LoRA/QLoRA, DPO 정렬
├── 06_serving/          # vLLM, Ollama, FastAPI 서빙
├── 07_fullstack_app/    # 종합 프로젝트 (RAG + Agent + UI)
├── 08_evaluation/       # RAGAS, DeepEval 평가
└── tests/               # pytest 테스트
```

## 아키텍처 원칙
- 각 모듈은 독립 실행 가능해야 함
- 공통 설정은 .env로 관리
- 비즈니스 로직과 프레임워크 코드 분리
- 타입 힌팅 필수 (Python 3.12+ 문법)
- async/await 기본 사용

## 코딩 컨벤션
- **포맷터**: ruff format (line-length=100)
- **린터**: ruff check
- **네이밍**: snake_case (함수/변수), PascalCase (클래스), UPPER_SNAKE (상수)
- **타입 힌팅**: 모든 함수 시그니처에 필수
- **Docstring**: Google 스타일
- **Import 순서**: stdlib → 서드파티 → 로컬

## 커밋 규칙
- 형식: `[모듈번호] 한글 설명` (예: `[01] 프롬프트 엔지니어링 기본 실습 추가`)
- .env 파일 커밋 금지
- API 키 하드코딩 금지

## 주의사항
- API 키는 반드시 .env 파일에서 로드
- 모델 파일(.bin, .safetensors)은 Git에 포함하지 않음
- 대용량 데이터는 .gitignore에 추가
- force push 금지
