"""MCP (Model Context Protocol) 서버 실습 모듈.

Anthropic의 MCP 표준을 사용하여 LLM이 호출할 수 있는 도구 서버를 구축한다:
- MCP 서버 정의
- 도구(Tool) 등록
- 리소스(Resource) 제공
- stdio 기반 통신
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Resource, TextContent, Tool

# MCP 서버 인스턴스 생성
server = Server("ai-learning-tools")

# === 간단한 인메모리 메모 저장소 ===
notes: dict[str, str] = {}


# === 도구(Tool) 정의 ===

@server.list_tools()
async def list_tools() -> list[Tool]:
    """사용 가능한 도구 목록 반환."""
    return [
        Tool(
            name="get_current_time",
            description="현재 UTC 시간을 반환한다.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="calculate",
            description="수학 계산을 수행한다.",
            inputSchema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "계산할 수학식 (예: '2 + 3 * 4')",
                    },
                },
                "required": ["expression"],
            },
        ),
        Tool(
            name="save_note",
            description="메모를 저장한다.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "메모 제목"},
                    "content": {"type": "string", "description": "메모 내용"},
                },
                "required": ["title", "content"],
            },
        ),
        Tool(
            name="search_notes",
            description="저장된 메모를 검색한다.",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "검색 키워드"},
                },
                "required": ["keyword"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """도구 호출 처리."""
    if name == "get_current_time":
        now = datetime.now(timezone.utc)
        return [TextContent(type="text", text=now.strftime("%Y-%m-%d %H:%M:%S UTC"))]

    elif name == "calculate":
        expression = arguments["expression"]
        allowed_chars = set("0123456789+-*/.() ")
        if not all(c in allowed_chars for c in expression):
            return [TextContent(type="text", text="오류: 허용되지 않는 문자")]
        try:
            result = eval(expression)  # noqa: S307
            return [TextContent(type="text", text=f"{expression} = {result}")]
        except Exception as e:
            return [TextContent(type="text", text=f"계산 오류: {e}")]

    elif name == "save_note":
        title = arguments["title"]
        content = arguments["content"]
        notes[title] = content
        return [TextContent(type="text", text=f"메모 '{title}' 저장 완료 (총 {len(notes)}개)")]

    elif name == "search_notes":
        keyword = arguments["keyword"].lower()
        results = {
            k: v for k, v in notes.items() if keyword in k.lower() or keyword in v.lower()
        }
        if results:
            text = "\n".join(f"[{k}] {v}" for k, v in results.items())
            return [TextContent(type="text", text=f"검색 결과 ({len(results)}건):\n{text}")]
        return [TextContent(type="text", text="검색 결과가 없습니다.")]

    return [TextContent(type="text", text=f"알 수 없는 도구: {name}")]


# === 리소스(Resource) 정의 ===

@server.list_resources()
async def list_resources() -> list[Resource]:
    """사용 가능한 리소스 목록 반환."""
    return [
        Resource(
            uri="notes://all",
            name="전체 메모",
            description="저장된 모든 메모 목록",
            mimeType="application/json",
        ),
    ]


@server.read_resource()
async def read_resource(uri: str) -> str:
    """리소스 읽기."""
    if uri == "notes://all":
        return json.dumps(notes, ensure_ascii=False, indent=2)
    raise ValueError(f"알 수 없는 리소스: {uri}")


async def main() -> None:
    """MCP 서버 실행.

    stdio 기반으로 실행되며, Claude Desktop이나 MCP 클라이언트에서 연결 가능.

    실행 방법:
        uv run python 04_mcp_server/mcp_server.py

    Claude Desktop 설정 (claude_desktop_config.json):
        {
            "mcpServers": {
                "ai-learning-tools": {
                    "command": "uv",
                    "args": ["run", "python", "04_mcp_server/mcp_server.py"]
                }
            }
        }
    """
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
