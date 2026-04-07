# ADR-002: LangChain + LangGraph 프레임워크 채택

## 상태
승인됨

## 날짜
2026-04-07

## 맥락
RAG 시스템과 AI 에이전트 구현을 위한 프레임워크를 선택해야 한다. 2026년 기준 한국 AI 채용 시장에서 거의 모든 공고가 LangChain 경험을 요구하고 있다.

## 결정
- **RAG**: LangChain + LlamaIndex (양쪽 모두 실습)
- **에이전트**: LangGraph (상태 기반) + CrewAI (멀티 에이전트)
- **기본 API 호출**: 프레임워크 없이 직접 호출도 포함

## 근거
**선택 이유:**
- LangChain: 생태계 최대, 채용 시장 요구, 풍부한 인테그레이션
- LangGraph: LangChain 팀의 에이전트 프레임워크, 상태 기반 워크플로우
- CrewAI: 멀티 에이전트 패턴 학습에 직관적
- LlamaIndex: RAG 특화로 LangChain과 다른 관점 학습

**고려한 대안:**
- LangChain만: LlamaIndex의 RAG 관점을 놓침
- Haystack: 한국 시장에서 인지도 낮음
- 프레임워크 없이 직접 구현: 학습에는 좋지만 실무 격차 발생

## 결과
- 채용 시장 요구에 직접 대응하는 경험 축적
- 두 가지 RAG 프레임워크 비교 가능
- 의존성이 많아지는 트레이드오프
- 프레임워크 버전 변경에 민감할 수 있음
