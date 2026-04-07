"""RAG 서비스 모듈.

벡터 스토어 기반 질의응답 서비스를 제공한다.
"""

from anthropic import AsyncAnthropic
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from models import RAGResponse

# 샘플 문서
SAMPLE_DOCS = [
    Document(
        page_content="RAG는 검색과 생성을 결합한 기술로, LLM의 환각을 줄이고 최신 정보를 활용한다.",
        metadata={"source": "rag_guide"},
    ),
    Document(
        page_content="LangChain은 LLM 애플리케이션 개발을 위한 프레임워크로, 체인, 에이전트, 메모리를 제공한다.",
        metadata={"source": "langchain_docs"},
    ),
    Document(
        page_content="MCP는 Anthropic이 제안한 LLM 도구 연결 표준으로, 서버-클라이언트 구조로 동작한다.",
        metadata={"source": "mcp_spec"},
    ),
    Document(
        page_content="벡터 데이터베이스는 ChromaDB, Pinecone, Qdrant 등이 있으며 의미 기반 검색을 지원한다.",
        metadata={"source": "vectordb_guide"},
    ),
    Document(
        page_content="AI 에이전트는 LLM이 자율적으로 도구를 호출하며 복잡한 작업을 수행하는 시스템이다.",
        metadata={"source": "agent_overview"},
    ),
]


class RAGService:
    """RAG 기반 질의응답 서비스."""

    def __init__(self) -> None:
        self._vectorstore: Chroma | None = None
        self._llm_client = AsyncAnthropic()

    def initialize(self) -> None:
        """벡터 스토어 초기화."""
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self._vectorstore = Chroma.from_documents(
            documents=SAMPLE_DOCS,
            embedding=embeddings,
            collection_name="fullstack_app",
        )

    async def query(self, question: str, top_k: int = 3) -> RAGResponse:
        """RAG 질의 수행."""
        if self._vectorstore is None:
            self.initialize()

        # 검색
        docs = self._vectorstore.similarity_search(question, k=top_k)
        context = "\n\n".join(doc.page_content for doc in docs)
        sources = [doc.metadata.get("source", "unknown") for doc in docs]

        # 생성
        response = await self._llm_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"다음 참고 문서를 기반으로 질문에 답변하세요.\n\n"
                        f"참고 문서:\n{context}\n\n질문: {question}"
                    ),
                }
            ],
        )

        return RAGResponse(
            answer=response.content[0].text,
            sources=sources,
        )
