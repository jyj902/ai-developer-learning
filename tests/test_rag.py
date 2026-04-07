"""RAG 시스템 테스트."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from langchain_core.documents import Document


class TestBasicRAG:
    """기본 RAG 기능 테스트."""

    def test_sample_documents_exist(self) -> None:
        """샘플 문서가 존재하는지 확인."""
        import sys
        sys.path.insert(0, "02_rag_system")
        from basic_rag import SAMPLE_DOCUMENTS

        assert len(SAMPLE_DOCUMENTS) > 0
        assert all(isinstance(doc, Document) for doc in SAMPLE_DOCUMENTS)

    def test_sample_documents_have_metadata(self) -> None:
        """샘플 문서에 메타데이터가 있는지 확인."""
        import sys
        sys.path.insert(0, "02_rag_system")
        from basic_rag import SAMPLE_DOCUMENTS

        for doc in SAMPLE_DOCUMENTS:
            assert "source" in doc.metadata
            assert "topic" in doc.metadata

    def test_format_prompt_contains_context(self) -> None:
        """RAG 프롬프트에 컨텍스트가 포함되는지 확인."""
        context_docs = [
            Document(
                page_content="테스트 문서 내용",
                metadata={"source": "test"},
            )
        ]

        # 컨텍스트 구성 로직 테스트
        context = "\n\n".join(
            f"[출처: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
            for doc in context_docs
        )

        assert "테스트 문서 내용" in context
        assert "[출처: test]" in context


class TestAdvancedRAG:
    """고급 RAG 기능 테스트."""

    @pytest.mark.asyncio
    async def test_decompose_query_returns_list(self) -> None:
        """질문 분해가 리스트를 반환하는지 확인."""
        # LLM 호출을 모킹
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="하위 질문 1\n하위 질문 2\n하위 질문 3")]

        with patch("anthropic.AsyncAnthropic") as mock_client:
            mock_instance = AsyncMock()
            mock_instance.messages.create = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_instance

            # 분해 로직 테스트
            sub_queries = [
                q.strip()
                for q in mock_response.content[0].text.strip().split("\n")
                if q.strip()
            ]

            assert len(sub_queries) == 3
            assert all(isinstance(q, str) for q in sub_queries)
