# AI 개발자 학습용 종합 샘플 프로젝트

한국 AI 개발자 채용 시장에서 요구하는 핵심 기술을 실습하는 종합 학습 프로젝트입니다.

## 프로젝트 구조

| 모듈 | 주제 | 핵심 기술 |
|------|------|-----------|
| `01_llm_basics/` | LLM 기초 | 프롬프트 엔지니어링, 구조화 출력, 멀티 모델 비교 |
| `02_rag_system/` | RAG 시스템 | 기본 RAG, HyDE, Re-ranking, Query Decomposition |
| `03_ai_agent/` | AI 에이전트 | LangChain, LangGraph, CrewAI 멀티 에이전트 |
| `04_mcp_server/` | MCP | MCP 서버/클라이언트, LLM 도구 연결 |
| `05_finetuning/` | 파인튜닝 | LoRA/QLoRA, 데이터셋 준비, DPO |
| `06_serving/` | 모델 서빙 | FastAPI, Ollama, Docker |
| `07_fullstack_app/` | 종합 프로젝트 | RAG + Agent + Streamlit UI |
| `08_evaluation/` | LLM 평가 | RAGAS, DeepEval |

## 빠른 시작

```bash
# 1. conda 환경 활성화
conda activate ai-learning

# 2. 환경변수 설정
cp .env.example .env
# .env 파일에 API 키 입력

# 3. 개별 모듈 실행
python 01_llm_basics/prompt_engineering.py
python 02_rag_system/basic_rag.py
python 03_ai_agent/langchain_agent.py

# 4. 테스트
pytest tests/ -v

# 5. 풀스택 앱 실행
cd 07_fullstack_app && docker-compose up
```

## 학습 커리큘럼 TODO

> 순서대로 진행하세요. 각 단계를 완료하면 체크하세요.

### Phase 1: 기초 다지기 (1~2주)

**환경 설정**
- [ ] conda 환경 활성화 (`conda activate ai-learning`)
- [ ] `.env` 파일 생성 및 API 키 설정 (Anthropic, OpenAI)
- [ ] `python 01_llm_basics/prompt_engineering.py` 실행 확인

**01_llm_basics: LLM API 기초**
- [ ] `prompt_engineering.py` — Zero-shot, Few-shot, CoT, 시스템 프롬프트 실습
- [ ] `structured_output.py` — Instructor + Pydantic 구조화 출력 실습
- [ ] `multi_model_compare.py` — Claude vs GPT 비교, 비동기 병렬 호출 이해
- [ ] **체크포인트**: 프롬프트 기법 3가지 이상 직접 변형하여 실험해보기

### Phase 2: RAG 시스템 (2~3주)

**02_rag_system: 검색 증강 생성**
- [ ] `basic_rag.py` — ChromaDB 벡터스토어 생성, 유사도 검색, RAG 파이프라인 이해
- [ ] `advanced_rag.py` — HyDE 가상 문서 검색 실습
- [ ] `advanced_rag.py` — Re-ranking 검색 결과 재정렬 실습
- [ ] `advanced_rag.py` — Query Decomposition 복합 질문 분해 실습
- [ ] **체크포인트**: 나만의 문서 데이터(PDF, 노션 등)로 RAG 파이프라인 구축해보기

### Phase 3: AI 에이전트 (2~3주)

**03_ai_agent: 자율 에이전트 구축**
- [ ] `langchain_agent.py` — @tool 데코레이터, ReAct 에이전트, 도구 호출 흐름 이해
- [ ] `langgraph_workflow.py` — StateGraph, 노드/엣지, 조건부 라우팅 이해
- [ ] `langgraph_workflow.py` — 리서치→분석→생성 워크플로우 실행 및 수정
- [ ] `crewai_multi_agent.py` — 멀티 에이전트 역할 분담, 순차 실행 이해
- [ ] **체크포인트**: LangGraph로 나만의 워크플로우 설계해보기 (예: 뉴스 요약 에이전트)

### Phase 4: MCP (1~2주)

**04_mcp_server: Model Context Protocol**
- [ ] `mcp_server.py` — MCP 서버 구조, Tool/Resource 등록 이해
- [ ] `mcp_client.py` — MCP 클라이언트 연결, 도구 호출 실습
- [ ] `mcp_client.py` — LLM + MCP 도구 연동 (Tool Use → MCP 호출 루프) 이해
- [ ] **체크포인트**: 나만의 MCP 도구 추가해보기 (예: 날씨 API, DB 조회)

### Phase 5: 파인튜닝 (2~3주)

**05_finetuning: 모델 커스터마이징**
- [ ] `lora_finetuning.py` — GPU 확인, 데이터셋 Alpaca 형식 이해
- [ ] `lora_finetuning.py` — LoRA 설정(rank, alpha, target_modules) 파라미터 이해
- [ ] `lora_finetuning.py` — 실제 파인튜닝 실행 (GPU 없으면 Colab 활용)
- [ ] **심화 학습**: Hugging Face에서 한국어 모델 다운로드하여 파인튜닝 시도
- [ ] **심화 학습**: DPO 정렬 개념 학습 (선호 데이터 기반 정렬)

### Phase 6: 서빙 & MLOps (1~2주)

**06_serving: 모델 배포**
- [ ] `fastapi_endpoint.py` — 비동기 API 엔드포인트, 스트리밍(SSE) 실습
- [ ] `ollama_local.py` — Ollama 설치, 로컬 LLM 실행, 임베딩 생성
- [ ] `Dockerfile` + `docker-compose.yml` — 컨테이너화 이해 및 빌드
- [ ] **체크포인트**: FastAPI + Swagger UI에서 API 직접 테스트

### Phase 7: 종합 프로젝트 (2~3주)

**07_fullstack_app: RAG + Agent + UI 통합**
- [ ] `backend/main.py` — FastAPI 라우팅, 서비스 레이어 구조 이해
- [ ] `backend/rag_service.py` — RAG 서비스 모듈화 패턴 이해
- [ ] `backend/agent_service.py` — Agent 서비스 모듈화 패턴 이해
- [ ] `frontend/streamlit_app.py` — Streamlit 채팅 UI, 모드 전환 이해
- [ ] `docker-compose.yml` — 멀티 컨테이너 실행 (backend + frontend)
- [ ] **체크포인트**: 나만의 기능 추가 (예: 파일 업로드 RAG, 대화 히스토리 저장)

### Phase 8: 평가 & 품질 (1주)

**08_evaluation: LLM 평가**
- [ ] `ragas_evaluation.py` — RAGAS 4대 메트릭 (Faithfulness, Relevancy, Precision, Recall) 이해
- [ ] 02_rag_system에서 만든 RAG 결과를 RAGAS로 실제 평가해보기
- [ ] **체크포인트**: 평가 점수 기반으로 RAG 파이프라인 개선 시도

### Phase 9: 채용 대비 심화 (지속)

> Phase 1~8 완료 후, 목표 기업에 맞춰 아래 항목을 선택적으로 학습

**대기업 목표**
- [ ] 분산 학습 개념 (DeepSpeed, FSDP) 학습
- [ ] On-device AI 경량화 (Quantization, ONNX 변환) 실습
- [ ] 멀티모달 AI (Vision-Language Model) 실습

**중견기업 / AI 전문기업 목표**
- [ ] Document AI / OCR + LLM 파이프라인 구축
- [ ] 금융/증권 도메인 AI Agent 구축
- [ ] RAG 하이브리드 검색 (키워드 + 시맨틱) 고도화

**스타트업 목표**
- [ ] 사용자 대상 AI 에이전트 서비스 설계 및 프로토타이핑
- [ ] Gradio로 빠른 데모 앱 제작
- [ ] 오픈소스 기여 (LangChain, Hugging Face PR)

---

## 한국 기업 채용 요구사항 학습 TODO

### 대기업
- [ ] [네이버] CLOVA Studio API 활용
- [ ] [카카오] 멀티모달 AI (Vision-Language Model)
- [ ] [삼성] On-device AI 경량화 (Quantization, ONNX)
- [ ] [LG AI Research] 도메인 특화 AI 파인튜닝
- [ ] [공통] 분산 학습 (DeepSpeed, FSDP)

### 중견기업 / AI 전문기업
- [ ] [업스테이지] Document AI / OCR + LLM
- [ ] [다날/핀테크] 금융 AI Agent
- [ ] [씽크풀] 증권 AI Agent (RAG + 실시간 데이터)
- [ ] [공통] LLM 기반 백엔드 API (FastAPI)
- [ ] [공통] RAG 파이프라인 (벡터 DB + 하이브리드 검색)

### 스타트업
- [ ] [뤼튼] AI 에이전트 서비스 설계
- [ ] [공통] MCP 서버 개발
- [ ] [공통] LLM 평가 체계 구축
- [ ] [공통] Streamlit/Gradio 빠른 프로토타이핑

### 공통 필수 역량
- [ ] Python 심화 (async/await, 타입 힌팅)
- [ ] 프롬프트 엔지니어링
- [ ] RAG 기본 → 고급
- [ ] AI 에이전트 (Tool Use, 멀티 에이전트)
- [ ] LLM 파인튜닝 (LoRA/QLoRA, DPO)
- [ ] MLOps (Docker, MLflow)
- [ ] 벡터 DB (ChromaDB, pgvector)
- [ ] LLM 평가 (RAGAS, DeepEval)
- [ ] 구조화 출력 (Pydantic, Instructor)

## 기술 스택

- **언어**: Python 3.12+
- **LLM API**: Anthropic Claude, OpenAI GPT
- **프레임워크**: LangChain, LangGraph, LlamaIndex, CrewAI
- **벡터 DB**: ChromaDB
- **서빙**: FastAPI, Ollama
- **UI**: Streamlit
- **평가**: RAGAS, DeepEval
- **MCP**: Anthropic Model Context Protocol

## 하네스 엔지니어링

이 프로젝트는 [harness-engineering-template](https://github.com/harness-engineering-template)을 적용하여 Claude Code와의 협업을 최적화했습니다.

- `.claude/skills/` - 코딩 컨벤션, 아키텍처 가이드 등 6개 스킬
- `.claude/agents/` - code-reviewer, implementer, researcher 3개 에이전트
- `docs/adr/` - 아키텍처 결정 문서 (Architecture Decision Records)
- `scripts/` - 보안 훅 스크립트
