"""LangGraph 상태 기반 워크플로우 실습 모듈.

LangGraph를 활용한 상태 기반 에이전트 워크플로우를 구축한다:
- StateGraph로 워크플로우 정의
- 노드(Node)와 엣지(Edge) 구성
- 조건부 라우팅
- 상태 관리
"""

import asyncio
import operator
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph import END, StateGraph
from rich.console import Console
from rich.panel import Panel

load_dotenv()

console = Console()


# === 상태 정의 ===
# TypedDict로 워크플로우의 상태를 정의한다
class AgentState(TypedDict):
    """에이전트 워크플로우 상태.

    messages: 대화 히스토리 (축적됨)
    current_step: 현재 단계
    research_results: 리서치 결과
    final_answer: 최종 답변
    iteration_count: 반복 횟수 (무한 루프 방지)
    """

    messages: Annotated[list[BaseMessage], operator.add]
    current_step: str
    research_results: list[str]
    final_answer: str
    iteration_count: int


# LLM 초기화
llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)


# === 노드 정의 ===
# 각 노드는 상태를 받아서 상태 업데이트를 반환하는 함수

async def research_node(state: AgentState) -> dict:
    """리서치 노드: 질문을 분석하고 핵심 정보를 수집."""
    messages = state["messages"]
    last_message = messages[-1].content

    response = await llm.ainvoke(
        [
            HumanMessage(
                content=(
                    f"다음 질문에 대해 핵심 포인트 3가지를 정리해주세요. "
                    f"각 포인트를 줄바꿈으로 구분하세요.\n\n질문: {last_message}"
                )
            )
        ]
    )

    research = response.content.strip().split("\n")
    console.print(f"  [yellow]리서치 결과: {len(research)}개 포인트[/yellow]")

    return {
        "research_results": research,
        "current_step": "analyze",
        "messages": [AIMessage(content=f"리서치 완료: {len(research)}개 포인트 수집")],
    }


async def analyze_node(state: AgentState) -> dict:
    """분석 노드: 리서치 결과를 분석하고 답변 품질을 평가."""
    research = state["research_results"]
    original_question = state["messages"][0].content

    research_text = "\n".join(research)
    response = await llm.ainvoke(
        [
            HumanMessage(
                content=(
                    f"다음 리서치 결과가 질문에 충분히 답변할 수 있는지 평가하세요.\n"
                    f"'충분' 또는 '부족'으로만 답변하세요.\n\n"
                    f"질문: {original_question}\n"
                    f"리서치 결과:\n{research_text}"
                )
            )
        ]
    )

    quality = response.content.strip()
    console.print(f"  [yellow]분석 결과: {quality}[/yellow]")

    return {
        "current_step": "sufficient" if "충분" in quality else "insufficient",
        "messages": [AIMessage(content=f"분석 완료: {quality}")],
        "iteration_count": state.get("iteration_count", 0) + 1,
    }


async def generate_node(state: AgentState) -> dict:
    """생성 노드: 리서치 결과를 종합하여 최종 답변 생성."""
    research = state["research_results"]
    original_question = state["messages"][0].content

    research_text = "\n".join(research)
    response = await llm.ainvoke(
        [
            HumanMessage(
                content=(
                    f"다음 리서치 결과를 종합하여 질문에 대한 완성도 높은 답변을 작성하세요.\n\n"
                    f"질문: {original_question}\n"
                    f"리서치 결과:\n{research_text}\n\n답변:"
                )
            )
        ]
    )

    console.print("  [green]최종 답변 생성 완료[/green]")

    return {
        "final_answer": response.content,
        "current_step": "done",
        "messages": [AIMessage(content=response.content)],
    }


# === 조건부 라우팅 ===
def should_continue(state: AgentState) -> str:
    """분석 결과에 따라 다음 단계를 결정.

    - 충분하면 → 생성 노드로
    - 부족하면 → 리서치 노드로 (최대 2회)
    """
    iteration = state.get("iteration_count", 0)

    # 무한 루프 방지: 최대 2회 반복
    if iteration >= 2:
        console.print("  [red]최대 반복 횟수 도달 → 생성으로 진행[/red]")
        return "generate"

    if state["current_step"] == "sufficient":
        return "generate"
    else:
        console.print("  [yellow]리서치 부족 → 추가 리서치[/yellow]")
        return "research"


def build_workflow() -> StateGraph:
    """워크플로우 그래프를 구성.

    리서치 → 분석 → (충분하면) 생성 → 종료
                    → (부족하면) 리서치로 돌아감
    """
    graph = StateGraph(AgentState)

    # 노드 추가
    graph.add_node("research", research_node)
    graph.add_node("analyze", analyze_node)
    graph.add_node("generate", generate_node)

    # 엣지 정의
    graph.set_entry_point("research")
    graph.add_edge("research", "analyze")
    graph.add_conditional_edges(
        "analyze",
        should_continue,
        {
            "generate": "generate",
            "research": "research",
        },
    )
    graph.add_edge("generate", END)

    return graph


async def main() -> None:
    """LangGraph 워크플로우 실습 메인 함수."""
    console.print(Panel("LangGraph 상태 기반 워크플로우 실습", style="bold blue"))

    # 워크플로우 컴파일
    workflow = build_workflow()
    app = workflow.compile()

    # 테스트 질문
    test_queries = [
        "2026년 AI 개발자에게 가장 중요한 기술 3가지는 무엇인가?",
        "RAG 시스템을 프로덕션에 배포할 때 고려해야 할 사항은?",
    ]

    for i, query in enumerate(test_queries, 1):
        console.print(f"\n[bold cyan]워크플로우 {i}: {query}[/bold cyan]")

        initial_state = {
            "messages": [HumanMessage(content=query)],
            "current_step": "start",
            "research_results": [],
            "final_answer": "",
            "iteration_count": 0,
        }

        result = await app.ainvoke(initial_state)
        console.print(Panel(result["final_answer"], title="최종 답변", border_style="green"))
        console.print("─" * 60)

    console.print("\n[bold green]LangGraph 워크플로우 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
