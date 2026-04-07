"""프롬프트 엔지니어링 실습 모듈.

다양한 프롬프트 기법을 실습한다:
- Zero-shot / Few-shot 프롬프트
- Chain-of-Thought (CoT) 프롬프트
- 시스템 프롬프트 설계
- 프롬프트 템플릿 활용
"""

import asyncio
import os

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

load_dotenv()

console = Console()
client = AsyncAnthropic()


# === 1. Zero-shot 프롬프트 ===
# 예시 없이 직접 지시하는 가장 기본적인 방식
async def zero_shot(prompt: str) -> str:
    """Zero-shot 프롬프트: 예시 없이 직접 지시."""
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


# === 2. Few-shot 프롬프트 ===
# 몇 가지 예시를 제공하여 패턴을 학습시키는 방식
async def few_shot(examples: list[dict[str, str]], query: str) -> str:
    """Few-shot 프롬프트: 예시를 제공하여 패턴 학습.

    Args:
        examples: [{"input": "...", "output": "..."}] 형식의 예시 목록.
        query: 실제 질문.
    """
    # 예시를 프롬프트에 포함
    examples_text = "\n".join(
        f"입력: {ex['input']}\n출력: {ex['output']}" for ex in examples
    )

    prompt = f"""다음 예시를 참고하여 동일한 패턴으로 답변하세요.

{examples_text}

입력: {query}
출력:"""

    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


# === 3. Chain-of-Thought (CoT) 프롬프트 ===
# "단계별로 생각해보세요"를 추가하여 추론 과정을 유도
async def chain_of_thought(problem: str) -> str:
    """Chain-of-Thought 프롬프트: 단계별 추론 유도."""
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": f"{problem}\n\n단계별로 생각하여 풀어주세요.",
            }
        ],
    )
    return response.content[0].text


# === 4. 시스템 프롬프트 설계 ===
# 모델의 역할과 행동 규칙을 정의하는 시스템 프롬프트
async def system_prompt_example(
    system: str,
    user_message: str,
) -> str:
    """시스템 프롬프트를 활용한 역할 부여.

    Args:
        system: 모델의 역할과 규칙을 정의하는 시스템 프롬프트.
        user_message: 사용자 메시지.
    """
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text


# === 5. 프롬프트 템플릿 ===
# 재사용 가능한 프롬프트 템플릿 패턴
ANALYSIS_TEMPLATE = """당신은 {domain} 분야의 전문 분석가입니다.

다음 내용을 분석하고, 아래 형식으로 답변하세요:

## 요약
(2~3문장으로 핵심 요약)

## 주요 포인트
(중요한 점 3가지를 번호로 나열)

## 개선 제안
(실행 가능한 제안 2가지)

---
분석 대상:
{content}
"""


async def template_prompt(domain: str, content: str) -> str:
    """프롬프트 템플릿을 활용한 구조화된 분석."""
    prompt = ANALYSIS_TEMPLATE.format(domain=domain, content=content)
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


async def main() -> None:
    """프롬프트 엔지니어링 실습 메인 함수."""
    console.print(Panel("프롬프트 엔지니어링 실습", style="bold blue"))

    # 1. Zero-shot
    console.print("\n[bold cyan]1. Zero-shot 프롬프트[/bold cyan]")
    result = await zero_shot("Python의 async/await를 3줄로 설명해줘.")
    console.print(Markdown(result))

    # 2. Few-shot
    console.print("\n[bold cyan]2. Few-shot 프롬프트[/bold cyan]")
    examples = [
        {"input": "happy", "output": "긍정"},
        {"input": "terrible", "output": "부정"},
        {"input": "okay", "output": "중립"},
    ]
    result = await few_shot(examples, "amazing")
    console.print(f"  결과: {result}")

    # 3. Chain-of-Thought
    console.print("\n[bold cyan]3. Chain-of-Thought 프롬프트[/bold cyan]")
    problem = "식당에 처음에 23명이 있었고, 11명이 떠난 후 6명이 왔습니다. 현재 몇 명이 있나요?"
    result = await chain_of_thought(problem)
    console.print(Markdown(result))

    # 4. 시스템 프롬프트
    console.print("\n[bold cyan]4. 시스템 프롬프트[/bold cyan]")
    system = (
        "당신은 한국어 Python 코드 리뷰어입니다. "
        "코드를 분석하고 개선점을 한국어로 제안하세요. "
        "항상 긍정적인 점도 먼저 언급하세요."
    )
    code = "def add(a, b): return a + b"
    result = await system_prompt_example(system, f"다음 코드를 리뷰해주세요:\n```python\n{code}\n```")
    console.print(Markdown(result))

    # 5. 프롬프트 템플릿
    console.print("\n[bold cyan]5. 프롬프트 템플릿[/bold cyan]")
    result = await template_prompt(
        domain="AI 기술",
        content="2026년 한국에서 AI 에이전트와 RAG 시스템이 채용 시장의 핵심 요구사항이 되었다.",
    )
    console.print(Markdown(result))

    console.print("\n[bold green]모든 프롬프트 엔지니어링 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
