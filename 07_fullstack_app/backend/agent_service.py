"""AI 에이전트 서비스 모듈.

LLM + Tool Use 기반 에이전트 서비스를 제공한다.
"""

from datetime import datetime, timezone

from anthropic import AsyncAnthropic

from models import AgentResponse


TOOLS = [
    {
        "name": "get_time",
        "description": "현재 시간 반환",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "calculate",
        "description": "수학 계산 수행",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
    {
        "name": "search_tech",
        "description": "AI/ML 기술 정보 검색",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
]

TECH_DB = {
    "rag": "RAG는 검색 증강 생성 기술이다.",
    "langchain": "LangChain은 LLM 앱 프레임워크이다.",
    "mcp": "MCP는 LLM 도구 연결 표준이다.",
    "agent": "AI 에이전트는 자율적 도구 활용 시스템이다.",
}


class AgentService:
    """AI 에이전트 서비스."""

    def __init__(self) -> None:
        self._client = AsyncAnthropic()

    def _execute_tool(self, name: str, args: dict) -> str:
        """도구 실행."""
        if name == "get_time":
            return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        elif name == "calculate":
            expr = args.get("expression", "")
            allowed = set("0123456789+-*/.() ")
            if all(c in allowed for c in expr):
                return str(eval(expr))  # noqa: S307
            return "허용되지 않는 수식"
        elif name == "search_tech":
            query = args.get("query", "").lower()
            for key, val in TECH_DB.items():
                if key in query:
                    return val
            return "정보를 찾을 수 없습니다."
        return "알 수 없는 도구"

    async def run(self, task: str) -> AgentResponse:
        """에이전트 실행."""
        messages = [{"role": "user", "content": task}]
        steps: list[str] = []

        for _ in range(5):  # 최대 5회 반복
            response = await self._client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                tools=TOOLS,
                messages=messages,
            )

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = self._execute_tool(block.name, block.input)
                        steps.append(f"{block.name}({block.input}) → {result}")
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result,
                            }
                        )
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})
            else:
                final_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_text += block.text
                return AgentResponse(result=final_text, steps=steps)

        return AgentResponse(result="최대 반복 횟수 초과", steps=steps)
