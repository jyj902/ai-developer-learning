"""멀티 모델 비교 실습 모듈.

여러 LLM API를 동시에 호출하고 결과를 비교한다:
- Anthropic Claude vs OpenAI GPT
- 응답 품질, 속도, 토큰 사용량 비교
- 비동기 병렬 호출로 효율적 비교
"""

import asyncio
import time

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from openai import AsyncOpenAI
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

load_dotenv()

console = Console()


async def call_claude(prompt: str) -> dict[str, str | float | int]:
    """Claude API 호출 및 결과 반환."""
    client = AsyncAnthropic()
    start = time.perf_counter()

    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    elapsed = time.perf_counter() - start
    text = response.content[0].text

    return {
        "model": "Claude Sonnet",
        "response": text,
        "elapsed_seconds": round(elapsed, 2),
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }


async def call_gpt(prompt: str) -> dict[str, str | float | int]:
    """GPT API 호출 및 결과 반환."""
    client = AsyncOpenAI()
    start = time.perf_counter()

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    elapsed = time.perf_counter() - start
    text = response.choices[0].message.content or ""

    return {
        "model": "GPT-4o-mini",
        "response": text,
        "elapsed_seconds": round(elapsed, 2),
        "input_tokens": response.usage.prompt_tokens if response.usage else 0,
        "output_tokens": response.usage.completion_tokens if response.usage else 0,
    }


async def compare_models(prompt: str) -> list[dict[str, str | float | int]]:
    """두 모델을 병렬로 호출하여 비교.

    asyncio.gather로 동시에 호출하여 총 대기 시간을 줄인다.
    """
    results = await asyncio.gather(
        call_claude(prompt),
        call_gpt(prompt),
        return_exceptions=True,
    )

    valid_results = []
    for result in results:
        if isinstance(result, Exception):
            console.print(f"  [red]에러: {result}[/red]")
        else:
            valid_results.append(result)

    return valid_results


def display_comparison(results: list[dict[str, str | float | int]], prompt: str) -> None:
    """비교 결과를 테이블로 출력."""
    console.print(Panel(f"프롬프트: {prompt[:80]}...", style="dim"))

    # 메타데이터 비교 테이블
    meta_table = Table(title="성능 비교")
    meta_table.add_column("모델", style="cyan", width=15)
    meta_table.add_column("응답 시간", style="green", width=12)
    meta_table.add_column("입력 토큰", style="yellow", width=12)
    meta_table.add_column("출력 토큰", style="yellow", width=12)

    for r in results:
        meta_table.add_row(
            str(r["model"]),
            f"{r['elapsed_seconds']}초",
            str(r["input_tokens"]),
            str(r["output_tokens"]),
        )

    console.print(meta_table)

    # 응답 내용 비교
    for r in results:
        response_text = str(r["response"])
        console.print(
            Panel(
                response_text[:500] + ("..." if len(response_text) > 500 else ""),
                title=str(r["model"]),
                border_style="blue",
            )
        )


async def main() -> None:
    """멀티 모델 비교 메인 함수."""
    console.print(Panel("멀티 모델 비교 실습", style="bold blue"))

    test_prompts = [
        "Python에서 async/await의 핵심 개념을 3문장으로 설명해줘.",
        "RAG 시스템의 장단점을 표로 정리해줘.",
        "AI 에이전트를 개발할 때 가장 중요한 설계 고려사항 3가지는?",
    ]

    for i, prompt in enumerate(test_prompts, 1):
        console.print(f"\n[bold cyan]테스트 {i}/{len(test_prompts)}[/bold cyan]")
        results = await compare_models(prompt)
        if results:
            display_comparison(results, prompt)
        console.print("─" * 60)

    console.print("\n[bold green]모든 모델 비교 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
