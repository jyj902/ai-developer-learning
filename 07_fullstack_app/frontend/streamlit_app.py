"""풀스택 AI 앱 - Streamlit 프론트엔드.

FastAPI 백엔드와 연동하는 채팅 UI:
- 일반 채팅
- RAG 질의응답
- AI 에이전트

실행: streamlit run 07_fullstack_app/frontend/streamlit_app.py
"""

import httpx
import streamlit as st

BACKEND_URL = "http://localhost:8000"


def init_session_state() -> None:
    """세션 상태 초기화."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "mode" not in st.session_state:
        st.session_state.mode = "chat"


def display_chat_history() -> None:
    """채팅 히스토리 표시."""
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sources" in msg:
                st.caption(f"출처: {', '.join(msg['sources'])}")
            if "steps" in msg:
                with st.expander("에이전트 수행 단계"):
                    for step in msg["steps"]:
                        st.text(f"  > {step}")


def send_message(user_input: str) -> None:
    """메시지 전송 및 응답 처리."""
    # 사용자 메시지 추가
    st.session_state.messages.append({"role": "user", "content": user_input})

    mode = st.session_state.mode

    try:
        with httpx.Client(timeout=60.0) as client:
            if mode == "chat":
                response = client.post(
                    f"{BACKEND_URL}/chat",
                    json={"message": user_input},
                )
                data = response.json()
                st.session_state.messages.append(
                    {"role": "assistant", "content": data["answer"]}
                )

            elif mode == "rag":
                response = client.post(
                    f"{BACKEND_URL}/rag/query",
                    json={"question": user_input, "top_k": 3},
                )
                data = response.json()
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": data["answer"],
                        "sources": data.get("sources", []),
                    }
                )

            elif mode == "agent":
                response = client.post(
                    f"{BACKEND_URL}/agent/run",
                    json={"task": user_input},
                )
                data = response.json()
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": data["result"],
                        "steps": data.get("steps", []),
                    }
                )

    except httpx.ConnectError:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "백엔드 서버에 연결할 수 없습니다. `uvicorn main:app --port 8000`을 실행하세요.",
            }
        )


def main() -> None:
    """Streamlit 메인 함수."""
    st.set_page_config(
        page_title="AI Learning App",
        page_icon="🤖",
        layout="wide",
    )

    st.title("AI 학습 종합 앱")
    st.caption("RAG + Agent + Chat을 통합한 AI 서비스")

    init_session_state()

    # 사이드바: 모드 선택
    with st.sidebar:
        st.header("설정")
        st.session_state.mode = st.radio(
            "모드 선택",
            options=["chat", "rag", "agent"],
            format_func=lambda x: {"chat": "일반 채팅", "rag": "RAG 질의응답", "agent": "AI 에이전트"}[x],
        )

        st.divider()

        if st.button("대화 초기화"):
            st.session_state.messages = []
            st.rerun()

        st.divider()
        st.markdown(
            "**모드 설명**\n"
            "- **일반 채팅**: Claude와 직접 대화\n"
            "- **RAG**: 문서 기반 질의응답\n"
            "- **에이전트**: 도구 활용 자율 수행"
        )

    # 채팅 히스토리
    display_chat_history()

    # 입력
    if user_input := st.chat_input("메시지를 입력하세요..."):
        send_message(user_input)
        st.rerun()


if __name__ == "__main__":
    main()
