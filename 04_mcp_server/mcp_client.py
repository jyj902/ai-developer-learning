"""MCP 클라이언트 실습 모듈.

MCP 서버에 연결하여 도구를 호출하는 클라이언트를 구축한다:
- MCP 서버 연결
- 도구 목록 조회
- 도구 호출 및 결과 처리
- LLM과 MCP 도구 연동
"""

import asyncio

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

load_dotenv()

console = Console()


async def connect_and_use_tools() -> None:
    """MCP 서버에 연결하여 도구를 사용하는 예시."""
    # MCP 서버 연결 설정
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "04_mcp_server/mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # 서버 초기화
            await session.initialize()

            # 1. 도구 목록 조회
            console.print("\n[bold cyan]1. 사용 가능한 도구 목록[/bold cyan]")
            tools = await session.list_tools()
            table = Table(title="MCP 도구")
            table.add_column("도구명", style="cyan")
            table.add_column("설명", style="green")
            for tool in tools.tools:
                table.add_row(tool.name, tool.description)
            console.print(table)

            # 2. 도구 직접 호출
            console.print("\n[bold cyan]2. 도구 직접 호출[/bold cyan]")

            # 시간 조회
            result = await session.call_tool("get_current_time", {})
            console.print(f"  현재 시간: {result.content[0].text}")

            # 계산
            result = await session.call_tool("calculate", {"expression": "123 * 456"})
            console.print(f"  계산: {result.content[0].text}")

            # 메모 저장
            result = await session.call_tool(
                "save_note",
                {"title": "학습 메모", "content": "MCP 서버/클라이언트 구현 완료"},
            )
            console.print(f"  메모: {result.content[0].text}")

            # 메모 검색
            result = await session.call_tool("search_notes", {"keyword": "MCP"})
            console.print(f"  검색: {result.content[0].text}")

            # 3. LLM + MCP 도구 연동
            console.print("\n[bold cyan]3. LLM + MCP 도구 연동[/bold cyan]")
            await llm_with_mcp_tools(session, tools)


async def llm_with_mcp_tools(session: ClientSession, tools_response) -> None:
    """LLM이 MCP 도구를 활용하여 질문에 답변.

    Claude의 Tool Use 기능과 MCP 도구를 연결한다.
    """
    client = AsyncAnthropic()

    # MCP 도구를 Anthropic Tool 형식으로 변환
    anthropic_tools = [
        {
            "name": tool.name,
            "description": tool.description or "",
            "input_schema": tool.inputSchema,
        }
        for tool in tools_response.tools
    ]

    # LLM에게 질문
    query = "현재 시간을 알려주고, 2024 * 365를 계산해줘. 그리고 결과를 메모로 저장해줘."
    console.print(f"  질문: {query}")

    messages = [{"role": "user", "content": query}]

    # LLM 응답 루프 (도구 호출이 끝날 때까지)
    while True:
        response = await client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            tools=anthropic_tools,
            messages=messages,
        )

        # 텍스트 응답이 있으면 출력
        for block in response.content:
            if hasattr(block, "text"):
                console.print(f"  [green]LLM: {block.text}[/green]")

        # 도구 호출 처리
        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    console.print(f"  [yellow]도구 호출: {block.name}({block.input})[/yellow]")
                    result = await session.call_tool(block.name, block.input)
                    result_text = result.content[0].text
                    console.print(f"  [dim]결과: {result_text}[/dim]")
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result_text,
                        }
                    )

            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})
        else:
            break


async def main() -> None:
    """MCP 클라이언트 실습 메인 함수."""
    console.print(Panel("MCP 클라이언트 실습", style="bold blue"))
    await connect_and_use_tools()
    console.print("\n[bold green]MCP 클라이언트 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
