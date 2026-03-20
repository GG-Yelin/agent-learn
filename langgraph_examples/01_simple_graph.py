"""
示例1: 最简单的 LangGraph 流程
演示：状态管理 + 节点 + 边
"""
from typing import TypedDict
from langgraph.graph import StateGraph, END


# 1. 定义状态（类似 Java 的 DTO）
class AgentState(TypedDict):
    messages: list[str]
    counter: int


# 2. 定义节点函数（图中的处理逻辑）
def node_a(state: AgentState) -> AgentState:
    """第一个节点：添加消息"""
    print(f"[Node A] 当前计数: {state['counter']}")
    state['messages'].append("来自节点A的消息")
    state['counter'] += 1
    return state


def node_b(state: AgentState) -> AgentState:
    """第二个节点：再添加消息"""
    print(f"[Node B] 当前计数: {state['counter']}")
    state['messages'].append("来自节点B的消息")
    state['counter'] += 1
    return state


def node_c(state: AgentState) -> AgentState:
    """第三个节点：完成处理"""
    print(f"[Node C] 当前计数: {state['counter']}")
    state['messages'].append("来自节点C的消息 - 完成!")
    state['counter'] += 1
    return state


# 3. 构建图
def create_simple_graph():
    """创建并返回一个简单的顺序执行图"""

    # 创建状态图
    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("node_a", node_a)
    workflow.add_node("node_b", node_b)
    workflow.add_node("node_c", node_c)

    # 设置入口点
    workflow.set_entry_point("node_a")

    # 添加边（定义执行流程）
    workflow.add_edge("node_a", "node_b")
    workflow.add_edge("node_b", "node_c")
    workflow.add_edge("node_c", END)  # END 是特殊标记，表示结束

    # 编译图
    return workflow.compile()


# 4. 运行图
if __name__ == "__main__":
    # 创建图
    app = create_simple_graph()

    # 初始状态
    initial_state = {
        "messages": [],
        "counter": 0
    }

    # 执行图
    print("=" * 50)
    print("开始执行图...")
    print("=" * 50)

    result = app.invoke(initial_state)

    # 打印结果
    print("\n" + "=" * 50)
    print("执行结果:")
    print("=" * 50)
    print(f"最终计数: {result['counter']}")
    print(f"消息列表:")
    for i, msg in enumerate(result['messages'], 1):
        print(f"  {i}. {msg}")
