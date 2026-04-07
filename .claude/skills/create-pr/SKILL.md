---
name: create-pr
description: PR 생성 자동화 스킬
userInvocable: true
---

# PR 생성 가이드

## 절차

1. **변경 사항 분석**
   ```bash
   git status
   git diff --stat
   git log --oneline develop..HEAD
   ```

2. **PR 제목 작성**
   - 70자 이내
   - `[모듈번호] 한글 설명` 형식
   - 예: `[02] RAG 시스템 HyDE 검색 전략 추가`

3. **PR 본문 작성**

   ```markdown
   ## Summary
   - 변경 내용 요약 (1~3줄)

   ## Changes
   - 구체적인 변경 목록

   ## 학습 포인트
   - 이 구현에서 배운 핵심 기술/개념

   ## Test
   - [ ] `uv run pytest tests/test_XX.py` 통과
   - [ ] `uv run ruff check .` 통과
   - [ ] 모듈 독립 실행 확인

   ## Notes
   - 추가 참고사항
   ```

4. **PR 생성**
   ```bash
   gh pr create --title "[02] RAG HyDE 검색 전략 추가" --body "..."
   ```

## 주의사항
- .env 파일이 포함되지 않았는지 확인
- 모델 바이너리(.bin, .safetensors)가 포함되지 않았는지 확인
- base 브랜치는 기본적으로 `main`
