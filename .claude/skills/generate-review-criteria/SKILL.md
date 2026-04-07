---
name: generate-review-criteria
description: 작업별 맞춤 리뷰 기준을 생성하는 스킬 (Explore 에이전트 컨텍스트)
userInvocable: true
---

# 작업별 리뷰 기준 생성

## 목적
구현 전에 작업의 특성을 분석하여, implementer와 code-reviewer가 공유할 평가 기준을 생성한다.

## 절차

### 1. 작업 분석
- 어떤 모듈에 해당하는가? (01~08)
- 새 기능인가, 기존 수정인가?
- 어떤 기술/프레임워크를 사용하는가?

### 2. ADR 검색
```bash
# 관련 아키텍처 결정 확인
ls docs/adr/
cat docs/adr/001-*.md
```

### 3. 컨벤션 추출
- code-convention 스킬에서 해당 기술의 패턴 확인
- architecture-guide에서 모듈 패턴 확인

### 4. 기존 패턴 검색
```bash
# 유사한 구현 찾기
grep -r "class.*Service" --include="*.py"
grep -r "async def" XX_module/ --include="*.py"
```

### 5. 출력 형식

```markdown
## 작업 요약
- 대상 모듈: XX_module_name
- 작업 유형: 신규 구현 / 수정 / 리팩터링
- 핵심 기술: LangChain, ChromaDB, etc.

## 관련 ADR
- ADR-001: 모듈 독립성 원칙
- ADR-002: LangChain + LangGraph 채택

## 적용 컨벤션
- 비동기 패턴 (async/await)
- Pydantic 데이터 모델
- 환경변수 관리 (.env)

## 아키텍처 체크포인트
- [ ] 모듈 독립성 유지
- [ ] 레이어 분리
- [ ] 의존성 방향 준수

## 작업 특화 기준
- [ ] (작업에 맞는 구체적 기준)
- [ ] (작업에 맞는 구체적 기준)

## 참고 패턴
- 파일: 경로, 참고할 기존 구현
```
