---
name: code-review-criteria
description: Python AI 프로젝트 코드 리뷰 기준
autoLoaded: true
---

# 코드 리뷰 기준

## 1. 아키텍처 검토

- [ ] 모듈 독립성 유지 (01~06 상호 의존 없음)
- [ ] 07_fullstack_app만 다른 모듈 참조 가능
- [ ] 레이어 분리 준수 (API → Service → Data)
- [ ] 각 파일에 단일 책임
- [ ] 새 의존성이 pyproject.toml에 반영됨

## 2. 코딩 컨벤션 검토

- [ ] snake_case (함수/변수), PascalCase (클래스)
- [ ] 모든 함수에 타입 힌팅
- [ ] Google 스타일 Docstring (공개 함수)
- [ ] Import 순서: stdlib → 서드파티 → 로컬
- [ ] 라인 길이 100자 이내
- [ ] ruff check 통과
- [ ] ruff format 통과

## 3. 설계 의도 검토

- [ ] ADR에 기록된 결정사항 준수
- [ ] 불필요한 복잡도 없음
- [ ] 기존 패턴과 일관성 유지
- [ ] 학습 목적에 맞는 적절한 주석

## 4. 보안 검토

- [ ] API 키 하드코딩 없음
- [ ] .env에서 설정값 로드
- [ ] 민감한 정보 로그 출력 없음
- [ ] 사용자 입력 검증 (FastAPI Pydantic)
- [ ] SQL injection 방지 (해당 시)

## 5. 성능 검토

- [ ] async/await 적절히 사용
- [ ] 불필요한 LLM 호출 없음
- [ ] 벡터 DB 쿼리 최적화
- [ ] 대용량 데이터 스트리밍 처리
- [ ] 리소스 정리 (클라이언트 close 등)

## 출력 형식

```markdown
## Critical (반드시 수정)
- [파일:라인] 설명

## Warning (수정 권장)
- [파일:라인] 설명

## Suggestion (개선 제안)
- [파일:라인] 설명

## Good (잘한 점)
- [파일:라인] 설명
```
