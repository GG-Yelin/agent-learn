"""
示例3: 带工具调用的 Agent
演示：Agent 如何决策并调用工具（类似 ReAct 模式）
"""
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import operator


# 定义工具（类似 Java 的 @Service 方法）
def search_tool(query: str) -> str:
    """模拟搜索工具"""
    # 实际场景会调用真实搜索API
    mock_results = {
        "python": "Python 是一门高级编程语言，创建于1991年...",
        "langgraph": "LangGraph 是用于构建多 agent 应用的库...",
        "java": "Java 是一门面向对象的编程语言，由 Sun Microsystems 开发..."
    }

    for key, value in mock_results.items():
        if key in query.lower():
            return f"搜索结果: {value}"

    return "抱歉，没有找到相关信息。"


def calculator_tool(expression: str) -> str:
    """模拟计算器工具"""
    try:
        result = eval(expression)  # 注意：实际生产环境不要用 eval！
        return f"计算结果: {expression} = {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


def get_weather_tool(city: str) -> str:
    """模拟天气查询工具"""
    weather_data = {
        "北京": "晴天，15-25°C",
        "上海": "多云，18-26°C",
        "深圳": "小雨，22-28°C"
    }
    return weather_data.get(city, f"{city} 的天气信息暂时无法获取")


# 定义 Agent 状态
class AgentState(TypedDict):
    messages: Annotated[list[str], operator.add]  # 消息会累加
    current_task: str
    tool_calls: list[dict]
    final_answer: str


# Agent 决策节点
def agent_decide(state: AgentState) -> AgentState:
    """
    Agent 的大脑：分析任务并决定调用什么工具
    在真实场景中，这里会调用 LLM 来做决策
    """
    task = state['current_task'].lower()

    print(f"\n[Agent 思考] 任务: {state['current_task']}")

    # 简单的规则匹配（实际会用 LLM）
    if any(word in task for word in ['搜索', 'search', '查询', '什么是']):
        state['tool_calls'].append({
            'tool': 'search',
            'args': state['current_task']
        })
        state['messages'].append(f"决定使用搜索工具")

    elif any(word in task for word in ['计算', 'calculate', '等于', '+']):
        # 提取数学表达式
        import re
        expr = re.search(r'[\d\+\-\*/\(\)]+', task)
        if expr:
            state['tool_calls'].append({
                'tool': 'calculator',
                'args': expr.group()
            })
            state['messages'].append(f"决定使用计算器")

    elif any(word in task for word in ['天气', 'weather']):
        state['tool_calls'].append({
            'tool': 'weather',
            'args': task
        })
        state['messages'].append(f"决定使用天气查询")

    else:
        state['messages'].append("无需使用工具，直接回答")

    return state


# 工具执行节点
def execute_tools(state: AgentState) -> AgentState:
    """执行工具调用"""

    if not state['tool_calls']:
        state['final_answer'] = "我无法处理这个问题"
        return state

    # 执行最后一个工具调用
    tool_call = state['tool_calls'][-1]
    tool_name = tool_call['tool']
    args = tool_call['args']

    print(f"[工具执行] 调用 {tool_name} 工具，参数: {args}")

    # 调用对应工具
    if tool_name == 'search':
        result = search_tool(args)
    elif tool_name == 'calculator':
        result = calculator_tool(args)
    elif tool_name == 'weather':
        result = get_weather_tool(args)
    else:
        result = "未知工具"

    state['messages'].append(f"工具返回: {result}")
    state['final_answer'] = result

    return state


# 路由函数
def should_use_tool(state: AgentState) -> str:
    """决定是否需要使用工具"""
    if state['tool_calls']:
        return "use_tool"
    return "end"


# 构建图
def create_agent_graph():
    """创建 Agent 图"""

    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("agent", agent_decide)
    workflow.add_node("tools", execute_tools)

    # 设置流程
    workflow.set_entry_point("agent")

    # 条件边：agent 决策后，要么用工具，要么直接结束
    workflow.add_conditional_edges(
        "agent",
        should_use_tool,
        {
            "use_tool": "tools",
            "end": END
        }
    )

    # 工具执行后结束
    workflow.add_edge("tools", END)

    return workflow.compile()


# 测试
if __name__ == "__main__":
    app = create_agent_graph()

    test_tasks = [
        "搜索一下 LangGraph 是什么",
        "计算 123 + 456",
        "查询北京的天气",
        "今天吃什么好"
    ]

    print("=" * 70)
    print("Agent 工具调用演示")
    print("=" * 70)

    for task in test_tasks:
        print(f"\n{'═' * 70}")
        print(f"📝 用户任务: {task}")
        print('═' * 70)

        result = app.invoke({
            "messages": [],
            "current_task": task,
            "tool_calls": [],
            "final_answer": ""
        })

        print(f"\n✅ 最终答案: {result['final_answer']}")
        print(f"\n执行过程:")
        for msg in result['messages']:
            print(f"  • {msg}")
