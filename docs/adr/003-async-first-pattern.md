# ADR-003: Async-First 패턴 채택

## 상태
승인됨

## 날짜
2026-04-07

## 맥락
LLM API 호출은 네트워크 I/O가 핵심이며, 여러 호출을 동시에 처리하거나 스트리밍 응답을 받아야 하는 경우가 많다. FastAPI도 비동기를 기본으로 한다.

## 결정
모든 LLM 호출과 I/O 작업을 `async/await`로 구현한다.
- Anthropic: `AsyncAnthropic` 클라이언트 사용
- OpenAI: `AsyncOpenAI` 클라이언트 사용
- FastAPI: 비동기 엔드포인트 기본
- 동기 래퍼는 필요한 경우만 제공

## 근거
**선택 이유:**
- LLM API 호출 시 동시 처리로 성능 향상
- FastAPI 네이티브 비동기 활용
- 실무 프로덕션 패턴과 동일
- Python 3.12+ asyncio 개선 활용

**고려한 대안:**
- 동기 우선: 학습 곡선이 낮지만 프로덕션 패턴과 괴리
- 스레딩: GIL 한계, I/O 작업에는 asyncio가 적합

## 결과
- 프로덕션 수준의 비동기 패턴 학습
- `asyncio.run()` 래퍼로 동기 실행도 지원
- 초보자에게 비동기 개념 학습 곡선 존재
- 일부 라이브러리 비동기 미지원 시 `asyncio.to_thread()` 활용
