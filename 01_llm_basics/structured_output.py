"""구조화된 출력 실습 모듈.

LLM 출력을 Pydantic 모델로 구조화하는 방법을 학습한다:
- Instructor 라이브러리를 활용한 구조화 출력
- Anthropic 네이티브 Tool Use를 활용한 구조화 출력
- 복잡한 중첩 모델 구조화
"""

import asyncio

import instructor
from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

load_dotenv()

console = Console()


# === Pydantic 모델 정의 ===
# 구조화된 출력의 스키마를 정의

class SentimentResult(BaseModel):
    """감정 분석 결과 모델."""

    text: str = Field(description="분석 대상 텍스트")
    sentiment: str = Field(description="감정: positive, negative, neutral")
    confidence: float = Field(ge=0.0, le=1.0, description="확신도 (0~1)")
    keywords: list[str] = Field(description="핵심 키워드")


class CodeReview(BaseModel):
    """코드 리뷰 결과 모델."""

    summary: str = Field(description="코드 요약")
    quality_score: int = Field(ge=1, le=10, description="품질 점수 (1~10)")
    issues: list[str] = Field(description="발견된 이슈 목록")
    suggestions: list[str] = Field(description="개선 제안 목록")
    is_production_ready: bool = Field(description="프로덕션 배포 가능 여부")


class TechStackAnalysis(BaseModel):
    """기술 스택 분석 결과 모델."""

    class Technology(BaseModel):
        name: str = Field(description="기술명")
        category: str = Field(description="카테고리: language, framework, database, etc.")
        proficiency_required: str = Field(description="요구 수준: beginner, intermediate, advanced")
        learning_priority: int = Field(ge=1, le=5, description="학습 우선순위 (1=가장 높음)")

    job_title: str = Field(description="채용 포지션명")
    company_type: str = Field(description="기업 유형: 대기업, 중견기업, 스타트업")
    technologies: list[Technology] = Field(description="요구 기술 스택")
    total_experience_years: int = Field(description="요구 경력 연수")


# === 1. Instructor를 활용한 구조화 출력 ===
async def instructor_example() -> SentimentResult:
    """Instructor 라이브러리로 구조화된 감정 분석."""
    # Instructor로 Anthropic 클라이언트 래핑
    anthropic_client = AsyncAnthropic()
    client = instructor.from_anthropic(anthropic_client)

    result = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": "이 제품 정말 최고예요! 배송도 빠르고 품질도 기대 이상입니다.",
            }
        ],
        response_model=SentimentResult,
    )
    return result


# === 2. Anthropic Tool Use로 구조화 출력 ===
async def tool_use_example() -> CodeReview:
    """Anthropic 네이티브 Tool Use를 활용한 구조화 출력."""
    client = AsyncAnthropic()

    # Tool Use 스키마로 Pydantic 모델 변환
    tools = [
        {
            "name": "code_review",
            "description": "코드 리뷰 결과를 구조화된 형식으로 반환",
            "input_schema": CodeReview.model_json_schema(),
        }
    ]

    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        tools=tools,
        tool_choice={"type": "tool", "name": "code_review"},
        messages=[
            {
                "role": "user",
                "content": """다음 Python 코드를 리뷰해주세요:

```python
def get_user(id):
    data = open("users.json").read()
    import json
    users = json.loads(data)
    for u in users:
        if u["id"] == id:
            return u
    return None
```""",
            }
        ],
    )

    # Tool Use 응답에서 결과 추출
    for block in response.content:
        if block.type == "tool_use":
            return CodeReview.model_validate(block.input)

    raise ValueError("Tool use 응답을 찾을 수 없습니다")


# === 3. 복잡한 중첩 모델 구조화 ===
async def nested_model_example() -> TechStackAnalysis:
    """복잡한 중첩 Pydantic 모델의 구조화 출력."""
    anthropic_client = AsyncAnthropic()
    client = instructor.from_anthropic(anthropic_client)

    result = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": (
                    "한국 중견기업의 'AI 엔지니어' 채용 공고를 분석해주세요. "
                    "RAG 시스템 구축과 LLM 서비스 개발 경험 2년 이상을 요구하는 포지션입니다."
                ),
            }
        ],
        response_model=TechStackAnalysis,
    )
    return result


async def main() -> None:
    """구조화된 출력 실습 메인 함수."""
    console.print(Panel("구조화된 출력 (Structured Output) 실습", style="bold blue"))

    # 1. Instructor 활용
    console.print("\n[bold cyan]1. Instructor를 활용한 감정 분석[/bold cyan]")
    sentiment = await instructor_example()
    console.print(f"  텍스트: {sentiment.text}")
    console.print(f"  감정: {sentiment.sentiment}")
    console.print(f"  확신도: {sentiment.confidence:.2f}")
    console.print(f"  키워드: {', '.join(sentiment.keywords)}")

    # 2. Tool Use 활용
    console.print("\n[bold cyan]2. Tool Use를 활용한 코드 리뷰[/bold cyan]")
    review = await tool_use_example()
    console.print(f"  요약: {review.summary}")
    console.print(f"  품질 점수: {review.quality_score}/10")
    console.print(f"  프로덕션 준비: {'예' if review.is_production_ready else '아니오'}")
    for issue in review.issues:
        console.print(f"  [red]이슈:[/red] {issue}")
    for suggestion in review.suggestions:
        console.print(f"  [green]제안:[/green] {suggestion}")

    # 3. 중첩 모델
    console.print("\n[bold cyan]3. 중첩 모델 - 기술 스택 분석[/bold cyan]")
    analysis = await nested_model_example()
    console.print(f"  포지션: {analysis.job_title}")
    console.print(f"  기업 유형: {analysis.company_type}")
    console.print(f"  요구 경력: {analysis.total_experience_years}년")

    table = Table(title="요구 기술 스택")
    table.add_column("기술명", style="cyan")
    table.add_column("카테고리", style="green")
    table.add_column("요구 수준", style="yellow")
    table.add_column("우선순위", style="red")

    for tech in analysis.technologies:
        table.add_row(
            tech.name,
            tech.category,
            tech.proficiency_required,
            str(tech.learning_priority),
        )
    console.print(table)

    console.print("\n[bold green]모든 구조화된 출력 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
