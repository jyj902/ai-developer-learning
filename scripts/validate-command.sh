#!/bin/bash
# 위험한 명령어를 차단하는 PreToolUse 훅 스크립트
# Claude Code가 Bash 도구 사용 전에 실행됨
# stdin으로 JSON 입력을 받고, exit 2로 차단

INPUT=$(cat)
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command // empty')

if [ -z "$COMMAND" ]; then
  exit 0
fi

# R01: sudo 차단
if echo "$COMMAND" | grep -qE '\bsudo\b'; then
  echo "Blocked: sudo 명령어는 허용되지 않습니다." >&2
  exit 2
fi

# R06: git push --force 차단
if echo "$COMMAND" | grep -qE 'git\s+push\s+.*--force'; then
  echo "Blocked: force push는 허용되지 않습니다." >&2
  exit 2
fi

# R10: --no-verify 차단
if echo "$COMMAND" | grep -qE '--no-verify'; then
  echo "Blocked: --no-verify 옵션은 허용되지 않습니다." >&2
  exit 2
fi

# R11: git reset --hard main/master 차단
if echo "$COMMAND" | grep -qE 'git\s+reset\s+--hard\s+(origin/)?(main|master)'; then
  echo "Blocked: main/master로의 hard reset은 허용되지 않습니다." >&2
  exit 2
fi

# R05: rm -rf 위험 경로 차단
if echo "$COMMAND" | grep -qE 'rm\s+-rf\s+(/|\.|~)'; then
  echo "Blocked: 위험한 rm -rf 명령어입니다." >&2
  exit 2
fi

# Python 특화: pip install --force-reinstall 경고
if echo "$COMMAND" | grep -qE 'pip\s+install\s+.*--force-reinstall'; then
  echo "Warning: --force-reinstall 사용 시 기존 패키지가 덮어씌워집니다." >&2
fi

# Python 특화: 가상환경 외부 pip install 경고
if echo "$COMMAND" | grep -qE '^\s*pip\s+install' && ! echo "$COMMAND" | grep -qE '(\.venv|venv|uv\s+pip)'; then
  echo "Warning: 가상환경 외부에서 pip install을 실행하려 합니다. uv 사용을 권장합니다." >&2
fi

exit 0
