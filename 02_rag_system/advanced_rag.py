"""고급 RAG 실습 모듈.

기본 RAG를 넘어서는 고급 검색 기법을 학습한다:
- HyDE (Hypothetical Document Embeddings): 가상 문서 기반 검색
- Re-ranking: 검색 결과 재정렬
- Query Decomposition: 복합 질문 분해
"""

import asyncio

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
llm_client = AsyncAnthropic()


# === 1. HyDE (Hypothetical Document Embeddings) ===
# 질문 대신 가상의 답변 문서를 생성하여 검색 정확도를 높이는 기법
async def hyde_search(
    vectorstore: Chroma,
    query: str,
    top_k: int = 3,
) -> list[Document]:
    """HyDE: 가상 문서를 생성하여 검색.

    일반 검색은 '질문'과 '문서'의 유사도를 비교하지만,
    HyDE는 '가상 답변'과 '문서'의 유사도를 비교하여 더 정확한 결과를 얻는다.

    Args:
        vectorstore: 검색할 벡터 스토어.
        query: 원래 질문.
        top_k: 반환할 문서 수.
    """
    # Step 1: LLM으로 가상 답변 문서 생성
    response = await llm_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": (
                    f"다음 질문에 대한 답변을 작성해주세요. "
                    f"정확하지 않아도 괜찮으니, 관련 내용을 포함한 문단을 작성해주세요.\n\n"
                    f"질문: {query}"
                ),
            }
        ],
    )
    hypothetical_doc = response.content[0].text
    console.print(f"  [dim]HyDE 가상 문서: {hypothetical_doc[:100]}...[/dim]")

    # Step 2: 가상 문서로 유사도 검색
    results = vectorstore.similarity_search(hypothetical_doc, k=top_k)
    return results


# === 2. Re-ranking ===
# 검색된 문서를 LLM으로 재정렬하여 가장 관련성 높은 문서를 선별
async def rerank_documents(
    query: str,
    documents: list[Document],
    top_k: int = 3,
) -> list[Document]:
    """LLM 기반 Re-ranking: 검색 결과를 재정렬.

    초기 검색(top-N)에서 더 많은 후보를 가져온 후,
    LLM이 관련성을 평가하여 최종 top-K를 선별한다.

    Args:
        query: 원래 질문.
        documents: 재정렬할 문서 목록.
        top_k: 최종 반환할 문서 수.
    """
    # 각 문서의 관련성을 LLM으로 평가
    doc_texts = "\n".join(
        f"[문서 {i}] {doc.page_content}" for i, doc in enumerate(documents)
    )

    response = await llm_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": (
                    f"질문: {query}\n\n"
                    f"다음 문서들을 질문과의 관련성 순으로 정렬하세요. "
                    f"문서 번호만 콤마로 구분하여 나열하세요 (가장 관련성 높은 것부터).\n\n"
                    f"{doc_texts}"
                ),
            }
        ],
    )

    # 응답에서 문서 순서 파싱
    ranking_text = response.content[0].text
    try:
        indices = [int(x.strip()) for x in ranking_text.replace("[문서", "").replace("]", "").split(",") if x.strip().isdigit()]
        reranked = [documents[i] for i in indices[:top_k] if i < len(documents)]
    except (ValueError, IndexError):
        reranked = documents[:top_k]

    return reranked


# === 3. Query Decomposition ===
# 복합 질문을 여러 하위 질문으로 분해하여 각각 검색
async def decompose_query(query: str) -> list[str]:
    """복합 질문을 하위 질문으로 분해.

    "RAG와 에이전트의 차이점은?" 같은 질문을
    ["RAG란 무엇인가?", "AI 에이전트란 무엇인가?"] 로 분해한다.
    """
    response = await llm_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": (
                    f"다음 질문을 답변하기 위해 필요한 하위 질문 2~3개로 분해하세요.\n"
                    f"각 하위 질문을 줄바꿈으로 구분하여 출력하세요. 번호를 붙이지 마세요.\n\n"
                    f"질문: {query}"
                ),
            }
        ],
    )

    sub_queries = [q.strip() for q in response.content[0].text.strip().split("\n") if q.strip()]
    return sub_queries


async def decomposed_rag(
    vectorstore: Chroma,
    query: str,
) -> str:
    """Query Decomposition + RAG 파이프라인.

    복합 질문을 분해 → 각각 검색 → 통합 답변 생성.
    """
    # Step 1: 질문 분해
    sub_queries = await decompose_query(query)
    console.print(f"  [yellow]분해된 하위 질문: {sub_queries}[/yellow]")

    # Step 2: 각 하위 질문으로 검색 (병렬)
    all_docs: list[Document] = []
    for sq in sub_queries:
        docs = vectorstore.similarity_search(sq, k=2)
        all_docs.extend(docs)

    # 중복 제거
    seen = set()
    unique_docs = []
    for doc in all_docs:
        if doc.page_content not in seen:
            seen.add(doc.page_content)
            unique_docs.append(doc)

    # Step 3: 통합 답변 생성
    context = "\n\n".join(doc.page_content for doc in unique_docs)
    response = await llm_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": (
                    f"다음 참고 문서를 기반으로 질문에 답변하세요.\n\n"
                    f"## 참고 문서\n{context}\n\n"
                    f"## 질문\n{query}\n\n## 답변"
                ),
            }
        ],
    )
    return response.content[0].text


async def main() -> None:
    """고급 RAG 실습 메인 함수."""
    console.print(Panel("고급 RAG 기법 실습", style="bold blue"))

    # 기본 RAG의 샘플 문서 재사용
    from basic_rag import SAMPLE_DOCUMENTS, create_vectorstore

    vectorstore = create_vectorstore(SAMPLE_DOCUMENTS, persist_directory="./chroma_db_advanced")

    # 1. HyDE
    console.print("\n[bold cyan]1. HyDE (Hypothetical Document Embeddings)[/bold cyan]")
    query = "텍스트를 숫자로 변환하는 방법은?"
    docs = await hyde_search(vectorstore, query)
    for doc in docs:
        console.print(f"  검색 결과: {doc.page_content[:80]}...")

    # 2. Re-ranking
    console.print("\n[bold cyan]2. Re-ranking[/bold cyan]")
    query = "RAG 시스템에서 가장 중요한 요소는?"
    initial_docs = vectorstore.similarity_search(query, k=5)
    reranked = await rerank_documents(query, initial_docs, top_k=2)
    for i, doc in enumerate(reranked):
        console.print(f"  [Re-ranked {i + 1}] {doc.page_content[:80]}...")

    # 3. Query Decomposition
    console.print("\n[bold cyan]3. Query Decomposition[/bold cyan]")
    complex_query = "RAG와 AI 에이전트의 차이점은 무엇이고, 각각 어떤 데이터베이스를 사용하나?"
    answer = await decomposed_rag(vectorstore, complex_query)
    console.print(Markdown(answer))

    console.print("\n[bold green]고급 RAG 실습 완료![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
