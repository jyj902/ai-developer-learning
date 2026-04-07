"""LangChain 기본 에이전트 실습 모듈.

LangChain을 활용한 Tool-Using 에이전트를 구축한다:
- 커스텀 도구 정의
- 에이전트 생성 (create_tool_calling_agent)
- ReAct 패턴 (Reason + Act)
"""

import asyncio
from datetime import datetime, timezone

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

load_dotenv()

console = Console()


# === 커스텀 도구 정의 ===
# @tool 데코레이터로 LLM이 호출할 수 있는 도구를 정의한다

@tool
def get_current_time() -> str:
    """현재 시간을 반환한다. 시간이 궁금할 때 사용한다."""
    now = datetime.now(timezone.utc)
    return now.strftime("%Y-%m-%d %H:%M:%S UTC")


@tool
def calculate(expression: str) -> str:
    """수학 계산을 수행한다. 사칙연산, 거듭제곱 등을 처리한다.

    Args:
        expression: 계산할 수학식 (예: "2 + 3 * 4")
    """
    # 안전한 수학 표현식만 허용
    allowed_chars = set("0123456789+-*/.() ")
    if not all(c in allowed_chars for c in expression):
        return "오류: 허용되지 않는 문자가 포함되어 있습니다."

    try:
        result = eval(expression)  # noqa: S307 - 학습용 코드, 실무에서는 ast.literal_eval 사용
        return f"{expression} = {result}"
    except Exception as e:
        return f"계산 오류: {e}"


@tool
def search_tech_info(query: str) -> str:
    """AI/ML 기술 정보를 검색한다. 기술 관련 질문에 사용한다.

    Args:
        query: 검색할 기술 키워드
    """
    # 실습용 정적 데이터 (실제로는 벡터 DB나 검색 API 연동)
    tech_db = {
        "langchain": "LangChain은 LLM 애플리케이션 개발 프레임워크다. 체인, 에이전트, 메모리 등을 제공한다.",
        "langgraph": "LangGraph는 상태 기반 에이전트 워크플로우 프레임워크다. 그래프 구조로 복잡한 에이전트를 구현한다.",
        "rag": "RAG는 검색 증강 생성 기술이다. 외부 문서를 검색하여 LLM 응답의 정확도를 높인다.",
        "mcp": "MCP(Model Context Protocol)는 Anthropic이 제안한 도구 연결 표준이다. LLM과 외부 도구를 연결한다.",
        "crewai": "CrewAI는 멀티 에이전트 프레임워크다. 여러 AI 에이전트가 역할을 나누어 협업한다.",
    }

    query_lower = query.lower()
    for key, value in tech_db.items():
        if key in query_lower:
            return value

    return f"'{query}'에 대한 정보를 찾을 수 없습니다."


async def run_agent(query: str) -> str:
    """LangChain ReAct 에이전트를 실행.

    Args:
        query: 에이전트에게 전달할 질문/요청.

    Returns:
        에이전트의 최종 응답.
    """
    # LLM 설정
    llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)

    # 도구 목록
    tools = [get_current_time, calculate, search_tech_info]

    # ReAct 에이전트 생성 (LangGraph 기반)
    agent = create_react_agent(llm, tools)

    # 에이전트 실행
    result = await agent.ainvoke({"messages": [HumanMessage(content=query)]})

    # 마지막 메시지 추출
    last_message = result["messages"][-1]
    return last_message.content


async def main() -> None:
    """LangChain 에이전트 실습 메인 함수."""
    console.print(Panel("LangChain ReAct 에이전트 실습", style="bold blue"))

    test_queries = [
        "현재 시간이 몇 시야?",
        "345 * 678 + 123은 얼마야?",
        "LangGraph와 CrewAI에 대해 알려줘.",
        "현재 시간을 알려주고, 2024년부터 지금까지 몇 일이 지났는지 계산해줘.",
    ]

    for i, query in enumerate(test_queries, 1):
        console.print(f"\n[bold cyan]질문 {i}: {query}[/bold cyan]")
        result = await run_agent(query)
        console.print(Markdown(str(result)))
        console.print("─" * 60)

    console.print("\n[bold green]LangChain 에이전트 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
