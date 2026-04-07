"""Ollama 로컬 LLM 실행 실습 모듈.

Ollama를 활용한 로컬 LLM 실행 및 활용법을 학습한다:
- Ollama API 연동
- 로컬 모델 목록 조회
- 채팅 및 생성
- 임베딩 생성

사전 요구사항:
    brew install ollama
    ollama pull llama3.2:1b  (또는 원하는 모델)
    ollama serve  (서버 시작)
"""

import asyncio

import httpx
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

console = Console()

OLLAMA_BASE_URL = "http://localhost:11434"


async def check_ollama() -> bool:
    """Ollama 서버 실행 여부 확인."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return response.status_code == 200
    except httpx.ConnectError:
        return False


async def list_models() -> list[dict]:
    """Ollama에 설치된 모델 목록 조회."""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
        data = response.json()
        return data.get("models", [])


async def chat(
    model: str,
    message: str,
    system: str | None = None,
) -> str:
    """Ollama 모델과 채팅.

    Args:
        model: 사용할 모델명 (예: "llama3.2:1b").
        message: 사용자 메시지.
        system: 시스템 프롬프트.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": message})

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={"model": model, "messages": messages, "stream": False},
        )
        data = response.json()
        return data.get("message", {}).get("content", "응답 없음")


async def generate_embedding(
    model: str,
    text: str,
) -> list[float]:
    """Ollama로 텍스트 임베딩 생성.

    Args:
        model: 임베딩 모델명.
        text: 임베딩할 텍스트.
    """
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/embeddings",
            json={"model": model, "prompt": text},
        )
        data = response.json()
        return data.get("embedding", [])


async def main() -> None:
    """Ollama 로컬 LLM 실습 메인 함수."""
    console.print(Panel("Ollama 로컬 LLM 실습", style="bold blue"))

    # 1. Ollama 서버 확인
    console.print("\n[bold cyan]1. Ollama 서버 확인[/bold cyan]")
    is_running = await check_ollama()
    if not is_running:
        console.print("  [red]Ollama 서버가 실행되고 있지 않습니다.[/red]")
        console.print("  [yellow]실행 방법:[/yellow]")
        console.print("    brew install ollama")
        console.print("    ollama pull llama3.2:1b")
        console.print("    ollama serve")
        return

    console.print("  [green]Ollama 서버 정상 실행 중[/green]")

    # 2. 설치된 모델 목록
    console.print("\n[bold cyan]2. 설치된 모델 목록[/bold cyan]")
    models = await list_models()
    if not models:
        console.print("  [yellow]설치된 모델이 없습니다. 'ollama pull llama3.2:1b'를 실행하세요.[/yellow]")
        return

    table = Table(title="Ollama 모델")
    table.add_column("모델", style="cyan")
    table.add_column("크기", style="green")
    for model in models:
        size_gb = model.get("size", 0) / 1024**3
        table.add_row(model["name"], f"{size_gb:.1f}GB")
    console.print(table)

    # 첫 번째 모델로 실습
    model_name = models[0]["name"]
    console.print(f"\n  사용 모델: {model_name}")

    # 3. 채팅
    console.print("\n[bold cyan]3. 로컬 LLM 채팅[/bold cyan]")
    response = await chat(model_name, "Python의 async/await를 한 문장으로 설명해줘.")
    console.print(Markdown(response))

    # 4. 시스템 프롬프트
    console.print("\n[bold cyan]4. 시스템 프롬프트 활용[/bold cyan]")
    response = await chat(
        model_name,
        "What is RAG?",
        system="당신은 한국어로만 답변하는 AI 전문가입니다. 간결하게 답변하세요.",
    )
    console.print(Markdown(response))

    # 5. 임베딩
    console.print("\n[bold cyan]5. 로컬 임베딩 생성[/bold cyan]")
    embedding = await generate_embedding(model_name, "벡터 데이터베이스란 무엇인가?")
    if embedding:
        console.print(f"  임베딩 차원: {len(embedding)}")
        console.print(f"  처음 5개 값: {embedding[:5]}")
    else:
        console.print("  [yellow]임베딩 생성 미지원 모델[/yellow]")

    console.print("\n[bold green]Ollama 로컬 LLM 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
