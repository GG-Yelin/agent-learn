"""
示例2: 带条件分支的 LangGraph
演示：条件边（类似 if-else）的使用
"""
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END


# 状态定义
class RouterState(TypedDict):
    input_text: str
    sentiment: str  # positive, negative, neutral
    response: str


# 节点函数
def analyze_sentiment(state: RouterState) -> RouterState:
    """分析情感（简单模拟）"""
    text = state['input_text'].lower()

    if any(word in text for word in ['好', '棒', '喜欢', 'good', 'great', 'love']):
        state['sentiment'] = 'positive'
    elif any(word in text for word in ['差', '烂', '讨厌', 'bad', 'hate', 'terrible']):
        state['sentiment'] = 'negative'
    else:
        state['sentiment'] = 'neutral'

    print(f"[分析] 输入: '{state['input_text']}' -> 情感: {state['sentiment']}")
    return state


def handle_positive(state: RouterState) -> RouterState:
    """处理积极情感"""
    state['response'] = "😊 很高兴听到你的积极反馈！继续保持好心情！"
    print(f"[积极处理] {state['response']}")
    return state


def handle_negative(state: RouterState) -> RouterState:
    """处理消极情感"""
    state['response'] = "😔 很抱歉让你不满意，我们会努力改进！"
    print(f"[消极处理] {state['response']}")
    return state


def handle_neutral(state: RouterState) -> RouterState:
    """处理中性情感"""
    state['response'] = "📝 感谢你的反馈，我们已经记录下来了。"
    print(f"[中性处理] {state['response']}")
    return state


# 条件路由函数（关键！）
def route_by_sentiment(state: RouterState) -> Literal["positive", "negative", "neutral"]:
    """根据情感决定下一步走向哪个节点"""
    return state['sentiment']


# 构建图
def create_conditional_graph():
    """创建带条件分支的图"""

    workflow = StateGraph(RouterState)

    # 添加节点
    workflow.add_node("analyze", analyze_sentiment)
    workflow.add_node("positive", handle_positive)
    workflow.add_node("negative", handle_negative)
    workflow.add_node("neutral", handle_neutral)

    # 设置入口
    workflow.set_entry_point("analyze")

    # 添加条件边（核心！）
    workflow.add_conditional_edges(
        "analyze",  # 从哪个节点出发
        route_by_sentiment,  # 路由函数
        {
            "positive": "positive",  # 情感:目标节点
            "negative": "negative",
            "neutral": "neutral"
        }
    )

    # 所有处理节点都结束
    workflow.add_edge("positive", END)
    workflow.add_edge("negative", END)
    workflow.add_edge("neutral", END)

    return workflow.compile()


# 测试
if __name__ == "__main__":
    app = create_conditional_graph()

    test_cases = [
        "这个产品真的很好用！",
        "This is terrible service",
        "今天天气不错",
        "I love this feature!",
        "太差劲了，完全不能用"
    ]

    print("=" * 60)
    print("测试条件分支图")
    print("=" * 60)

    for text in test_cases:
        print(f"\n{'─' * 60}")
        result = app.invoke({
            "input_text": text,
            "sentiment": "",
            "response": ""
        })
        print(f"最终响应: {result['response']}\n")
