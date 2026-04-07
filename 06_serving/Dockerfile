FROM python:3.12-slim

WORKDIR /app

# 시스템 패키지 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 의존성 설치
COPY ../../pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir \
    anthropic openai langchain langchain-openai langchain-anthropic \
    langchain-community chromadb fastapi uvicorn python-dotenv httpx pydantic

# 소스 코드 복사
COPY . /app

EXPOSE 8000

CMD ["uvicorn", "fastapi_endpoint:app", "--host", "0.0.0.0", "--port", "8000"]
