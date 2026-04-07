"""RAGAS를 활용한 RAG 평가 실습 모듈.

RAG 시스템의 품질을 체계적으로 평가한다:
- Faithfulness: 답변이 검색된 문서에 기반하는지
- Answer Relevancy: 답변이 질문에 적절한지
- Context Precision: 검색된 문서의 정확도
- Context Recall: 필요한 정보가 검색되었는지
"""

import asyncio

from dotenv import load_dotenv
from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)
from datasets import Dataset
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

load_dotenv()

console = Console()


def create_evaluation_dataset() -> Dataset:
    """평가용 데이터셋 생성.

    실제 RAG 시스템의 결과를 평가하기 위한 데이터셋.
    각 샘플에는 질문, 답변, 참고 문서, 정답이 포함된다.
    """
    data = {
        "question": [
            "RAG란 무엇인가?",
            "벡터 데이터베이스의 종류는?",
            "AI 에이전트 개발에 사용되는 프레임워크는?",
        ],
        "answer": [
            "RAG는 Retrieval-Augmented Generation의 약자로, 검색과 생성을 결합한 기술입니다. LLM이 외부 지식 베이스에서 관련 문서를 검색하여 답변의 정확도를 높이며, 환각 문제를 줄이는 데 도움이 됩니다.",
            "대표적인 벡터 데이터베이스로는 ChromaDB, Pinecone, Qdrant, Milvus 등이 있습니다. 2026년 기준 하이브리드 검색이 표준화되고 있습니다.",
            "AI 에이전트 개발에는 LangGraph, CrewAI, Anthropic MCP 등의 프레임워크가 주로 사용됩니다.",
        ],
        "contexts": [
            [
                "RAG(Retrieval-Augmented Generation)는 검색과 생성을 결합한 기술이다. LLM이 외부 지식 베이스에서 관련 문서를 검색하여 답변의 정확도를 높인다. 환각(hallucination) 문제를 줄이고, 최신 정보를 반영할 수 있는 장점이 있다.",
            ],
            [
                "벡터 데이터베이스는 텍스트를 고차원 벡터로 변환하여 저장하고, 의미적 유사도로 검색하는 데이터베이스이다. ChromaDB, Pinecone, Qdrant, Milvus 등이 대표적이며, 2026년 기준 하이브리드 검색이 표준화되고 있다.",
            ],
            [
                "AI 에이전트는 LLM이 자율적으로 도구를 활용하여 복잡한 작업을 수행하는 시스템이다. LangGraph, CrewAI, Anthropic MCP 등의 프레임워크가 주로 사용된다.",
            ],
        ],
        "ground_truth": [
            "RAG는 검색 증강 생성 기술로, LLM이 외부 문서를 검색하여 정확한 답변을 생성한다.",
            "ChromaDB, Pinecone, Qdrant, Milvus, Weaviate 등이 있다.",
            "LangGraph, CrewAI, Anthropic MCP가 대표적이다.",
        ],
    }

    return Dataset.from_dict(data)


def run_evaluation() -> None:
    """RAGAS 평가 실행."""
    console.print("\n[bold cyan]평가 데이터셋 준비[/bold cyan]")
    dataset = create_evaluation_dataset()
    console.print(f"  {len(dataset)}개의 평가 샘플 준비 완료")

    console.print("\n[bold cyan]RAGAS 평가 실행 중...[/bold cyan]")

    # 평가 메트릭 정의
    metrics = [
        faithfulness,       # 답변이 컨텍스트에 기반하는지
        answer_relevancy,   # 답변이 질문에 적절한지
        context_precision,  # 검색 정확도
        context_recall,     # 검색 재현율
    ]

    # 평가 실행
    result = evaluate(dataset=dataset, metrics=metrics)

    # 결과 출력
    console.print("\n[bold cyan]평가 결과[/bold cyan]")
    table = Table(title="RAGAS 평가 점수")
    table.add_column("메트릭", style="cyan")
    table.add_column("점수", style="green")
    table.add_column("설명", style="dim")

    metric_descriptions = {
        "faithfulness": "답변이 검색 문서에 기반하는 정도",
        "answer_relevancy": "답변이 질문에 적절한 정도",
        "context_precision": "검색된 문서의 정확도",
        "context_recall": "필요한 정보의 검색 재현율",
    }

    for metric_name, score in result.items():
        if isinstance(score, (int, float)):
            desc = metric_descriptions.get(metric_name, "")
            table.add_row(metric_name, f"{score:.4f}", desc)

    console.print(table)
    return result


def main() -> None:
    """RAGAS 평가 실습 메인 함수."""
    console.print(Panel("RAGAS RAG 평가 실습", style="bold blue"))
    run_evaluation()
    console.print("\n[bold green]RAGAS 평가 실습 완료![/bold green]")


if __name__ == "__main__":
    main()
