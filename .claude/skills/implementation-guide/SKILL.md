---
name: implementation-guide
description: Python AI 프로젝트 구현 워크플로우 가이드
userInvocable: true
---

# 구현 가이드

## 구현 전 체크리스트

- [ ] ADR 확인: `docs/adr/` 에서 관련 아키텍처 결정 확인
- [ ] 기존 패턴 확인: 유사한 구현이 이미 있는지 검색
- [ ] 범위 확인: 변경 범위와 영향도 파악
- [ ] 의도 확인: 학습 목적인지, 프로덕션 수준인지 구분

## 워크플로우: 새 모듈 구현

1. **디렉토리 및 파일 생성**
   ```
   XX_module_name/
   ├── module_main.py    # 메인 실행 파일
   └── utils.py          # 헬퍼 (필요시)
   ```

2. **환경변수 확인**
   - 새 API 키가 필요하면 `.env.example`에 추가
   - `python-dotenv`로 로드

3. **구현**
   - code-convention 스킬의 패턴 준수
   - architecture-guide의 모듈 패턴 따르기
   - 각 파일에 `if __name__ == "__main__":` 포함

4. **테스트 작성**
   - `tests/test_XX.py` 생성
   - API 호출은 mock 처리

5. **검증**
   ```bash
   uv run ruff check XX_module_name/
   uv run ruff format XX_module_name/
   uv run pytest tests/test_XX.py -v
   ```

## 워크플로우: 기존 모듈 수정

1. **영향도 분석**: 해당 모듈을 참조하는 곳 확인 (특히 07_fullstack_app)
2. **최소 변경**: 요청된 부분만 수정
3. **호환성 유지**: 기존 인터페이스 변경 시 사용처 모두 업데이트
4. **테스트 실행**: 관련 테스트 전체 실행

## DO (해야 할 것)

- 기존 패턴과 유틸리티 재사용
- 타입 힌팅 작성
- 비동기(async/await) 기본 사용
- Pydantic 모델로 데이터 검증
- `.env`에서 설정값 로드
- 학습 코드에 풍부한 주석 (한글 OK)
- `rich` 라이브러리로 출력 포맷팅

## DON'T (하지 말 것)

- 요청하지 않은 리팩터링
- API 키 하드코딩
- `print()` 대신 `logging` 또는 `rich` 사용
- 다른 모듈(01~06)에 대한 직접 의존 (07 제외)
- bare `except:` 사용
- 글로벌 mutable 상태

## 커밋 형식

```
[모듈번호] 한글 설명

예시:
[01] 프롬프트 엔지니어링 기본 실습 추가
[02] ChromaDB 기반 RAG 파이프라인 구현
[07] 풀스택 앱 Streamlit UI 연동
[공통] pyproject.toml 의존성 업데이트
```
