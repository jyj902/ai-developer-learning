"""AI 에이전트 테스트."""

import pytest


class TestLangChainAgent:
    """LangChain 에이전트 도구 테스트."""

    def test_get_current_time_returns_string(self) -> None:
        """현재 시간 도구가 문자열을 반환하는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langchain_agent import get_current_time

        result = get_current_time.invoke({})
        assert isinstance(result, str)
        assert "UTC" in result

    def test_calculate_basic_math(self) -> None:
        """계산 도구가 올바른 결과를 반환하는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langchain_agent import calculate

        result = calculate.invoke({"expression": "2 + 3"})
        assert "5" in result

    def test_calculate_rejects_unsafe_input(self) -> None:
        """계산 도구가 위험한 입력을 거부하는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langchain_agent import calculate

        result = calculate.invoke({"expression": "__import__('os')"})
        assert "허용되지 않는" in result or "오류" in result.lower()

    def test_search_tech_info_known_topic(self) -> None:
        """기술 정보 검색이 알려진 주제를 반환하는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langchain_agent import search_tech_info

        result = search_tech_info.invoke({"query": "langchain"})
        assert "LangChain" in result

    def test_search_tech_info_unknown_topic(self) -> None:
        """기술 정보 검색이 알 수 없는 주제를 처리하는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langchain_agent import search_tech_info

        result = search_tech_info.invoke({"query": "unknown_xyz"})
        assert "찾을 수 없습니다" in result


class TestLangGraphWorkflow:
    """LangGraph 워크플로우 테스트."""

    def test_should_continue_max_iterations(self) -> None:
        """최대 반복 횟수 도달 시 생성으로 진행되는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langgraph_workflow import should_continue

        state = {
            "messages": [],
            "current_step": "insufficient",
            "research_results": [],
            "final_answer": "",
            "iteration_count": 3,
        }

        result = should_continue(state)
        assert result == "generate"

    def test_should_continue_sufficient(self) -> None:
        """충분한 리서치 시 생성으로 진행되는지 확인."""
        import sys
        sys.path.insert(0, "03_ai_agent")
        from langgraph_workflow import should_continue

        state = {
            "messages": [],
            "current_step": "sufficient",
            "research_results": [],
            "final_answer": "",
            "iteration_count": 1,
        }

        result = should_continue(state)
        assert result == "generate"
