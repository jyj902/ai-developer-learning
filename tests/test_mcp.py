"""MCP 서버 테스트."""

import pytest


class TestMCPServer:
    """MCP 서버 도구 테스트."""

    @pytest.mark.asyncio
    async def test_list_tools_returns_tools(self) -> None:
        """도구 목록이 반환되는지 확인."""
        import sys
        sys.path.insert(0, "04_mcp_server")
        from mcp_server import list_tools

        tools = await list_tools()
        assert len(tools) > 0
        tool_names = [t.name for t in tools]
        assert "get_current_time" in tool_names
        assert "calculate" in tool_names
        assert "save_note" in tool_names
        assert "search_notes" in tool_names

    @pytest.mark.asyncio
    async def test_call_tool_time(self) -> None:
        """시간 도구 호출 테스트."""
        import sys
        sys.path.insert(0, "04_mcp_server")
        from mcp_server import call_tool

        result = await call_tool("get_current_time", {})
        assert len(result) == 1
        assert "UTC" in result[0].text

    @pytest.mark.asyncio
    async def test_call_tool_calculate(self) -> None:
        """계산 도구 호출 테스트."""
        import sys
        sys.path.insert(0, "04_mcp_server")
        from mcp_server import call_tool

        result = await call_tool("calculate", {"expression": "10 + 20"})
        assert "30" in result[0].text

    @pytest.mark.asyncio
    async def test_call_tool_notes(self) -> None:
        """메모 저장/검색 도구 테스트."""
        import sys
        sys.path.insert(0, "04_mcp_server")
        from mcp_server import call_tool

        # 저장
        result = await call_tool("save_note", {"title": "test", "content": "hello"})
        assert "저장 완료" in result[0].text

        # 검색
        result = await call_tool("search_notes", {"keyword": "test"})
        assert "hello" in result[0].text
