"""기본 RAG (Retrieval-Augmented Generation) 실습 모듈.

ChromaDB + OpenAI 임베딩 + Claude LLM으로 기본 RAG 파이프라인을 구축한다:
- 문서 로드 및 청킹
- 벡터 스토어 생성 (ChromaDB)
- 유사도 검색 기반 컨텍스트 주입
- LLM 응답 생성
"""

import asyncio
from pathlib import Path

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

load_dotenv()

console = Console()

# 샘플 문서: AI 기술 관련 한국어 텍스트
SAMPLE_DOCUMENTS = [
    Document(
        page_content=(
            "RAG(Retrieval-Augmented Generation)는 검색과 생성을 결합한 기술이다. "
            "LLM이 외부 지식 베이스에서 관련 문서를 검색하여 답변의 정확도를 높인다. "
            "환각(hallucination) 문제를 줄이고, 최신 정보를 반영할 수 있는 장점이 있다."
        ),
        metadata={"source": "rag_overview", "topic": "RAG"},
    ),
    Document(
        page_content=(
            "벡터 데이터베이스는 텍스트를 고차원 벡터로 변환하여 저장하고, "
            "의미적 유사도로 검색하는 데이터베이스이다. "
            "ChromaDB, Pinecone, Qdrant, Milvus 등이 대표적이며, "
            "2026년 기준 하이브리드 검색(키워드+시맨틱)이 표준화되고 있다."
        ),
        metadata={"source": "vector_db", "topic": "벡터DB"},
    ),
    Document(
        page_content=(
            "임베딩(Embedding)은 텍스트를 수치 벡터로 변환하는 과정이다. "
            "OpenAI의 text-embedding-3-small, Hugging Face의 multilingual-e5 등이 널리 쓰인다. "
            "한국어 임베딩은 다국어 모델이나 한국어 특화 모델을 사용하는 것이 좋다."
        ),
        metadata={"source": "embedding", "topic": "임베딩"},
    ),
    Document(
        page_content=(
            "청킹(Chunking)은 긴 문서를 적절한 크기로 나누는 과정이다. "
            "고정 크기 청킹, 문장 기반 청킹, 의미 기반 청킹 등의 방법이 있다. "
            "일반적으로 500~1000 토큰 크기에 100~200 토큰 오버랩을 사용한다."
        ),
        metadata={"source": "chunking", "topic": "청킹"},
    ),
    Document(
        page_content=(
            "AI 에이전트는 LLM이 자율적으로 도구를 활용하여 복잡한 작업을 수행하는 시스템이다. "
            "2026년 한국 채용 시장에서 AI 에이전트 개발 경험은 거의 모든 AI 포지션에서 요구된다. "
            "LangGraph, CrewAI, Anthropic MCP 등의 프레임워크가 주로 사용된다."
        ),
        metadata={"source": "agent", "topic": "에이전트"},
    ),
]


def create_vectorstore(
    documents: list[Document],
    persist_directory: str = "./chroma_db",
) -> Chroma:
    """문서를 벡터화하여 ChromaDB에 저장.

    Args:
        documents: 벡터화할 문서 목록.
        persist_directory: ChromaDB 저장 경로.

    Returns:
        생성된 ChromaDB 벡터 스토어.
    """
    # OpenAI 임베딩 모델 사용
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # ChromaDB에 문서 저장
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=persist_directory,
        collection_name="ai_learning",
    )

    console.print(f"  [green]{len(documents)}개 문서를 벡터 스토어에 저장 완료[/green]")
    return vectorstore


def retrieve_documents(
    vectorstore: Chroma,
    query: str,
    top_k: int = 3,
) -> list[Document]:
    """벡터 스토어에서 유사 문서 검색.

    Args:
        vectorstore: 검색할 벡터 스토어.
        query: 검색 쿼리.
        top_k: 반환할 문서 수.

    Returns:
        유사도 순으로 정렬된 문서 목록.
    """
    results = vectorstore.similarity_search(query, k=top_k)
    console.print(f"  [yellow]'{query}'에 대해 {len(results)}개 문서 검색[/yellow]")
    return results


async def generate_answer(
    query: str,
    context_docs: list[Document],
) -> str:
    """검색된 문서를 기반으로 LLM 답변 생성.

    Args:
        query: 사용자 질문.
        context_docs: 검색된 컨텍스트 문서.

    Returns:
        LLM이 생성한 답변.
    """
    # 컨텍스트 구성
    context = "\n\n".join(
        f"[출처: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
        for doc in context_docs
    )

    # RAG 프롬프트
    prompt = f"""다음 참고 문서를 기반으로 질문에 답변하세요.
참고 문서에 없는 내용은 "참고 문서에서 해당 정보를 찾을 수 없습니다"라고 답변하세요.

## 참고 문서
{context}

## 질문
{query}

## 답변"""

    client = AsyncAnthropic()
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


async def rag_pipeline(
    vectorstore: Chroma,
    query: str,
    top_k: int = 3,
) -> str:
    """전체 RAG 파이프라인: 검색 → 컨텍스트 주입 → 생성.

    Args:
        vectorstore: 벡터 스토어.
        query: 사용자 질문.
        top_k: 검색할 문서 수.

    Returns:
        RAG 기반 답변.
    """
    # Step 1: 검색 (Retrieval)
    docs = retrieve_documents(vectorstore, query, top_k)

    # Step 2: 생성 (Generation)
    answer = await generate_answer(query, docs)

    return answer


async def main() -> None:
    """기본 RAG 실습 메인 함수."""
    console.print(Panel("기본 RAG 시스템 실습", style="bold blue"))

    # 1. 벡터 스토어 생성
    console.print("\n[bold cyan]1. 벡터 스토어 생성[/bold cyan]")
    vectorstore = create_vectorstore(SAMPLE_DOCUMENTS, persist_directory="./chroma_db_basic")

    # 2. RAG 파이프라인 실행
    test_queries = [
        "RAG란 무엇인가?",
        "벡터 데이터베이스의 종류는?",
        "AI 에이전트 개발에 사용되는 프레임워크는?",
    ]

    for i, query in enumerate(test_queries, 1):
        console.print(f"\n[bold cyan]2-{i}. 질문: {query}[/bold cyan]")
        answer = await rag_pipeline(vectorstore, query)
        console.print(Markdown(answer))
        console.print("─" * 60)

    console.print("\n[bold green]기본 RAG 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
