"""
LangGraph + Bedrock 기반 기업용 에이전트

기본 구조:
- 간단한 채팅 노드
- 나중에 RAG 노드, MCP 도구 노드 추가 예정
"""
import os
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langchain_aws import ChatBedrock
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from config import get_settings

settings = get_settings()

# AWS 리전 환경변수 명시적 설정
os.environ["AWS_DEFAULT_REGION"] = settings.aws_region
os.environ["AWS_REGION"] = settings.aws_region


# 상태 정의
class AgentState(TypedDict):
    """에이전트 상태"""
    messages: Annotated[Sequence[BaseMessage], "대화 메시지 목록"]
    next_action: str  # 다음 액션 결정용


# Bedrock LLM 초기화
def get_bedrock_llm(model_id: str = None):
    """Bedrock Claude 모델 초기화"""
    model = model_id or settings.bedrock_model_id
    return ChatBedrock(
        model_id=model,
        region_name=settings.aws_region,
        model_kwargs={
            "temperature": 0.7,
            "max_tokens": 4096,
        }
    )


# 노드 함수들
def chat_node(state: AgentState) -> AgentState:
    """
    기본 채팅 노드
    사용자 메시지를 받아서 Bedrock으로 응답 생성
    """
    messages = state["messages"]
    llm = get_bedrock_llm()

    # LLM 호출
    response = llm.invoke(messages)

    # 상태 업데이트
    return {
        "messages": messages + [response],
        "next_action": "end"
    }


def should_continue(state: AgentState) -> str:
    """
    다음 노드 결정
    나중에 RAG, MCP 등의 노드를 조건부로 실행하도록 확장
    """
    next_action = state.get("next_action", "end")

    if next_action == "end":
        return "end"
    # 나중에 추가:
    # elif next_action == "rag":
    #     return "rag"
    # elif next_action == "helpdesk":
    #     return "helpdesk"
    else:
        return "end"


# 그래프 생성
def create_agent_graph():
    """LangGraph 워크플로우 생성"""

    # 그래프 정의
    workflow = StateGraph(AgentState)

    # 노드 추가
    workflow.add_node("chat", chat_node)
    # 나중에 추가할 노드들:
    # workflow.add_node("rag", rag_node)
    # workflow.add_node("helpdesk", helpdesk_tool_node)

    # 시작점 설정
    workflow.set_entry_point("chat")

    # 엣지 추가
    workflow.add_conditional_edges(
        "chat",
        should_continue,
        {
            "end": END,
            # "rag": "rag",
            # "helpdesk": "helpdesk",
        }
    )

    # 그래프 컴파일
    return workflow.compile()


# 메인 실행
def main():
    """에이전트 테스트 (여러 모델 비교 가능)"""
    from config import list_available_models

    print("🤖 Enterprise Agent 시작 중...")
    print(f"🌍 리전: {settings.aws_region}")
    print("-" * 70)

    # 테스트할 모델 목록
    test_models = []

    # 비교 모델이 설정되어 있으면 사용
    if settings.compare_models:
        print(f"📊 모델 비교 모드")
        compare_model_ids = settings.get_compare_model_ids()
        test_models = [settings.bedrock_model_id] + compare_model_ids
    else:
        # 기본 모델만 테스트
        test_models = [settings.bedrock_model_id]

    print(f"📡 테스트할 모델 수: {len(test_models)}")
    print("-" * 70)

    # 사용 가능한 모델 목록 표시
    print("\n💡 사용 가능한 모델:")
    for name, model_id in list_available_models().items():
        print(f"  - {name}: {model_id}")
    print("-" * 70)

    # 에이전트 생성
    agent = create_agent_graph()

    # 테스트 메시지
    test_messages = [
        "안녕하세요! 간단히 자기소개 해주세요.",
        "리스트의 합계를 구하는 Python 함수를 작성해주세요."
    ]

    # 각 모델별로 테스트
    for model_id in test_models:
        model_name = [name for name, mid in list_available_models().items() if mid == model_id]
        model_display = model_name[0] if model_name else model_id

        print(f"\n{'='*70}")
        print(f"📡 모델: {model_display}")
        print(f"   ID: {model_id}")
        print(f"{'='*70}")

        for i, user_message in enumerate(test_messages, 1):
            print(f"\n--- 테스트 {i} ---")
            print(f"👤 사용자: {user_message}")

            # 초기 상태
            initial_state = {
                "messages": [HumanMessage(content=user_message)],
                "next_action": "chat"
            }

            # 에이전트 실행 (해당 모델로)
            try:
                # 임시로 모델 변경
                original_model = settings.bedrock_model_id
                settings.bedrock_model_id = model_id

                result = agent.invoke(initial_state)

                # 모델 원복
                settings.bedrock_model_id = original_model

                # 응답 출력
                ai_message = result["messages"][-1]
                response_preview = ai_message.content[:200] + "..." if len(ai_message.content) > 200 else ai_message.content
                print(f"🤖 에이전트: {response_preview}")

            except Exception as e:
                print(f"❌ 오류 발생: {e}")
                settings.bedrock_model_id = original_model

    print(f"\n{'='*70}")
    print("✅ 모든 테스트 완료!")


if __name__ == "__main__":
    main()
