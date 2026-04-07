"""CrewAI 멀티 에이전트 실습 모듈.

CrewAI를 활용한 멀티 에이전트 시스템을 구축한다:
- 역할별 에이전트 정의 (Researcher, Analyst, Writer)
- 태스크 할당 및 순차 실행
- 에이전트 간 협업
"""

import asyncio
import os

from crewai import Agent, Crew, Process, Task
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

load_dotenv()

console = Console()


def create_crew() -> Crew:
    """멀티 에이전트 크루를 생성.

    3명의 전문가 에이전트가 협업하여 AI 채용 트렌드 보고서를 작성한다:
    1. Researcher: 정보 수집
    2. Analyst: 데이터 분석
    3. Writer: 보고서 작성
    """
    # === 에이전트 정의 ===

    researcher = Agent(
        role="AI 기술 리서처",
        goal="한국 AI 채용 시장의 최신 트렌드와 요구 기술을 조사한다",
        backstory=(
            "당신은 10년 경력의 AI 기술 리서처입니다. "
            "한국의 대기업, 중견기업, 스타트업의 채용 공고를 분석하고 "
            "핵심 기술 트렌드를 파악하는 전문가입니다."
        ),
        verbose=True,
        allow_delegation=False,
    )

    analyst = Agent(
        role="기술 트렌드 분석가",
        goal="수집된 데이터를 분석하여 학습 우선순위를 도출한다",
        backstory=(
            "당신은 AI 교육 기관의 수석 분석가입니다. "
            "채용 시장 데이터를 분석하여 개발자들에게 "
            "효율적인 학습 로드맵을 제안합니다."
        ),
        verbose=True,
        allow_delegation=False,
    )

    writer = Agent(
        role="기술 보고서 작성자",
        goal="분석 결과를 읽기 쉬운 한국어 보고서로 작성한다",
        backstory=(
            "당신은 기술 블로그와 보고서를 작성하는 전문 테크 라이터입니다. "
            "복잡한 기술 내용을 쉽고 명확하게 전달합니다."
        ),
        verbose=True,
        allow_delegation=False,
    )

    # === 태스크 정의 ===

    research_task = Task(
        description=(
            "2026년 한국 AI 개발자 채용 시장을 조사하세요.\n"
            "다음 항목을 포함해야 합니다:\n"
            "1. 대기업(네이버, 카카오, 삼성)의 핵심 요구 기술\n"
            "2. 중견기업의 일반적인 기술 스택\n"
            "3. 스타트업에서 중시하는 역량\n"
            "4. 공통적으로 요구되는 필수 기술"
        ),
        expected_output="기업 유형별 요구 기술 목록과 트렌드 요약",
        agent=researcher,
    )

    analysis_task = Task(
        description=(
            "리서처의 조사 결과를 바탕으로 분석하세요:\n"
            "1. 기술별 수요 빈도를 파악\n"
            "2. 학습 우선순위를 1~5순위로 정리\n"
            "3. 각 기술의 학습 난이도와 예상 소요 시간 평가\n"
            "4. 비용 대비 효과가 좋은 학습 경로 제안"
        ),
        expected_output="우선순위가 매겨진 기술 분석표와 학습 경로 제안",
        agent=analyst,
    )

    writing_task = Task(
        description=(
            "분석 결과를 바탕으로 다음 형식의 한국어 보고서를 작성하세요:\n\n"
            "## 2026년 AI 개발자 필수 기술 보고서\n"
            "### 1. 핵심 요약\n"
            "### 2. 기업 유형별 요구사항\n"
            "### 3. 학습 로드맵 (우선순위 순)\n"
            "### 4. 실전 프로젝트 추천\n\n"
            "마크다운 형식으로 작성하세요."
        ),
        expected_output="구조화된 마크다운 보고서",
        agent=writer,
    )

    # === 크루 구성 ===
    crew = Crew(
        agents=[researcher, analyst, writer],
        tasks=[research_task, analysis_task, writing_task],
        process=Process.sequential,  # 순차 실행
        verbose=True,
    )

    return crew


def main() -> None:
    """CrewAI 멀티 에이전트 실습 메인 함수."""
    console.print(Panel("CrewAI 멀티 에이전트 실습", style="bold blue"))

    # 크루 생성 및 실행
    crew = create_crew()
    console.print("\n[bold cyan]크루 실행 시작 (Researcher → Analyst → Writer)[/bold cyan]\n")

    result = crew.kickoff()

    console.print("\n" + "═" * 60)
    console.print(Panel(str(result), title="최종 보고서", border_style="green"))
    console.print("\n[bold green]CrewAI 멀티 에이전트 실습 완료![/bold green]")


if __name__ == "__main__":
    main()
