"""
示例5: 真实的 LLM Agent（需要配置 API Key）
演示：集成真实的 LLM（如 OpenAI）来构建智能 Agent

使用前需要：
1. 设置环境变量: export OPENAI_API_KEY="your-api-key"
   或者使用其他兼容 OpenAI API 的服务（如国内的通义千问、文心一言等）

2. 或者创建 .env 文件：
   OPENAI_API_KEY=your-api-key
   OPENAI_BASE_URL=https://api.openai.com/v1  # 可选，使用其他服务时修改
"""
import os
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import operator


# 状态定义
class ChatState(TypedDict):
    messages: Annotated[list, operator.add]  # 消息历史
    user_input: str
    ai_response: str


# 检查 API Key
def check_api_key():
    """检查是否配置了 API Key"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  警告: 未检测到 OPENAI_API_KEY 环境变量")
        print("\n请设置 API Key:")
        print("  方式1: export OPENAI_API_KEY='your-key'")
        print("  方式2: 创建 .env 文件并添加 OPENAI_API_KEY=your-key")
        print("\n或使用兼容 OpenAI API 的服务（如智谱、通义千问等）")
        return False
    return True


# 初始化 LLM
def get_llm():
    """
    获取 LLM 实例
    可以根据需要切换不同的模型或服务
    """
    # 如果使用其他兼容 OpenAI API 的服务，可以设置 base_url
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    return ChatOpenAI(
        model="gpt-4o-mini",  # 或 gpt-3.5-turbo, gpt-4
        temperature=0.7,
        base_url=base_url,
        timeout=60  # 增加超时时间，避免网络问题
    )


# LLM Agent 节点
def llm_agent(state: ChatState) -> ChatState:
    """使用 LLM 处理用户输入"""

    print(f"\n🤖 [LLM Agent] 思考中...")

    # 构建消息历史
    messages = [
        SystemMessage(content="""你是一个友好的 AI 助手。
你擅长：
1. 回答技术问题
2. 提供编程建议
3. 进行代码审查
4. 帮助调试问题

请用简洁、专业的方式回答用户问题。"""),
    ]

    # 添加历史消息
    messages.extend(state['messages'])

    # 添加当前用户输入
    messages.append(HumanMessage(content=state['user_input']))

    # 调用 LLM
    try:
        llm = get_llm()
        response = llm.invoke(messages)

        state['ai_response'] = response.content
        state['messages'].append(HumanMessage(content=state['user_input']))
        state['messages'].append(AIMessage(content=response.content))

        print(f"✅ [LLM Agent] 回答完成")

    except Exception as e:
        error_msg = f"抱歉，调用 LLM 时出错: {str(e)}"
        state['ai_response'] = error_msg
        print(f"❌ {error_msg}")

    return state


# 构建 LLM Agent 图
def create_llm_agent_graph():
    """创建 LLM Agent 图"""

    workflow = StateGraph(ChatState)

    # 只需要一个 LLM 节点
    workflow.add_node("llm", llm_agent)

    # 简单的流程
    workflow.set_entry_point("llm")
    workflow.add_edge("llm", END)

    return workflow.compile()


# 交互式对话
def interactive_chat():
    """交互式对话模式"""

    if not check_api_key():
        print("\n💡 提示：你可以先运行其他示例（01-04）学习 LangGraph 基础")
        return

    app = create_llm_agent_graph()

    print("=" * 70)
    print("🤖 LLM Agent 对话系统")
    print("=" * 70)
    print("输入 'quit' 或 'exit' 退出")
    print("输入 'clear' 清空对话历史")
    print("=" * 70)

    # 初始化状态
    state = {
        "messages": [],
        "user_input": "",
        "ai_response": ""
    }

    while True:
        # 获取用户输入
        user_input = input("\n👤 你: ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 再见！")
            break

        if user_input.lower() == 'clear':
            state['messages'] = []
            print("\n🗑️  对话历史已清空")
            continue

        if not user_input:
            continue

        # 更新状态并调用 Agent
        state['user_input'] = user_input
        state = app.invoke(state)

        # 打印 AI 回复
        print(f"\n🤖 Agent: {state['ai_response']}")


# 批量测试
def batch_test():
    """批量测试模式"""

    if not check_api_key():
        return

    app = create_llm_agent_graph()

    test_questions = [
        "用一句话解释什么是 LangGraph？",
        "Python 和 Java 的主要区别是什么？",
        "给我一个简单的装饰器示例",
    ]

    print("=" * 70)
    print("🧪 批量测试模式")
    print("=" * 70)

    for i, question in enumerate(test_questions, 1):
        print(f"\n{'─' * 70}")
        print(f"问题 {i}: {question}")
        print('─' * 70)

        result = app.invoke({
            "messages": [],
            "user_input": question,
            "ai_response": ""
        })

        print(f"\n回答: {result['ai_response']}")


if __name__ == "__main__":
    import sys

    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        batch_test()
    else:
        interactive_chat()

    print("\n" + "=" * 70)
    print("💡 提示:")
    print("  - 运行 'python 05_real_llm_agent.py' 进入交互模式")
    print("  - 运行 'python 05_real_llm_agent.py test' 进行批量测试")
    print("=" * 70)
