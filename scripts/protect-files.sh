#!/bin/bash
# 보호 파일 편집을 차단하는 PreToolUse 훅 스크립트
# Claude Code가 Write/Edit 도구 사용 전에 실행됨
# stdin으로 JSON 입력을 받고, exit 2로 차단

INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

if [ -z "$FILE_PATH" ]; then
  exit 0
fi

# R02: .env 파일 보호
if echo "$FILE_PATH" | grep -qE '\.env($|\.)'; then
  echo "Blocked: .env 파일은 수정할 수 없습니다. .env.example을 수정하세요." >&2
  exit 2
fi

# R02: 시크릿/키 파일 보호
if echo "$FILE_PATH" | grep -qiE '(credentials|secrets?|\.keystore|\.jks|\.key|\.pem|\.p12)'; then
  echo "Blocked: 시크릿/키 파일은 수정할 수 없습니다." >&2
  exit 2
fi

# R02: .git 디렉토리 보호
if echo "$FILE_PATH" | grep -qE '\.git/'; then
  echo "Blocked: .git 디렉토리 내 파일은 수정할 수 없습니다." >&2
  exit 2
fi

# Python 특화: 모델 파일 보호
if echo "$FILE_PATH" | grep -qiE '\.(bin|safetensors|gguf|pt|pth|h5)$'; then
  echo "Blocked: 모델 바이너리 파일은 직접 수정할 수 없습니다." >&2
  exit 2
fi

# R13: CI/CD 설정 파일 경고
if echo "$FILE_PATH" | grep -qE '\.(github|gitlab-ci|circleci)'; then
  echo "Warning: CI/CD 설정 파일을 수정합니다. 주의하세요." >&2
fi

# Docker 설정 경고
if echo "$FILE_PATH" | grep -qE '(Dockerfile|docker-compose)'; then
  echo "Warning: Docker 설정 파일을 수정합니다. 빌드 환경에 영향을 줄 수 있습니다." >&2
fi

exit 0
