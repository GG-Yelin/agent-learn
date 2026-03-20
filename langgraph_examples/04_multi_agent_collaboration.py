"""
示例4: 多 Agent 协作
演示：多个专业 Agent 协同工作（类似微服务架构）
场景：一个研究任务，需要搜索、分析、总结三个 Agent 配合完成
"""
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
import time


# 状态定义
class ResearchState(TypedDict):
    topic: str  # 研究主题
    search_results: list[str]  # 搜索结果
    analysis: str  # 分析结果
    summary: str  # 最终总结
    workflow_log: list[str]  # 工作流日志


# Agent 1: 搜索 Agent
def search_agent(state: ResearchState) -> ResearchState:
    """搜索 Agent - 负责收集信息"""
    print(f"\n🔍 [搜索 Agent] 开始搜索主题: {state['topic']}")
    time.sleep(0.5)  # 模拟网络请求

    # 模拟搜索结果
    mock_results = [
        f"关于 {state['topic']} 的学术论文 10 篇",
        f"{state['topic']} 的最新行业报告",
        f"{state['topic']} 相关技术博客 15 篇",
        f"{state['topic']} 的开源项目 5 个"
    ]

    state['search_results'] = mock_results
    state['workflow_log'].append("✅ 搜索 Agent 完成信息收集")

    print(f"   找到 {len(mock_results)} 条结果")
    return state


# Agent 2: 分析 Agent
def analysis_agent(state: ResearchState) -> ResearchState:
    """分析 Agent - 负责深度分析"""
    print(f"\n📊 [分析 Agent] 开始分析搜索结果...")
    time.sleep(0.5)  # 模拟计算过程

    # 基于搜索结果进行分析
    num_results = len(state['search_results'])

    analysis = f"""
    【深度分析报告】
    1. 数据来源：共分析 {num_results} 个数据源
    2. 主题相关性：高（95%）
    3. 信息时效性：最新（2024-2026）
    4. 技术成熟度：{_calculate_maturity(state['topic'])}
    5. 应用前景：{_calculate_prospect(state['topic'])}

    关键发现：
    - {state['topic']} 在近期有显著发展
    - 社区活跃度较高
    - 企业级应用案例丰富
    """

    state['analysis'] = analysis
    state['workflow_log'].append("✅ 分析 Agent 完成深度分析")

    print(f"   分析完成，发现 3 个关键点")
    return state


# Agent 3: 总结 Agent
def summary_agent(state: ResearchState) -> ResearchState:
    """总结 Agent - 负责生成最终报告"""
    print(f"\n📝 [总结 Agent] 开始撰写总结报告...")
    time.sleep(0.5)

    summary = f"""
    ═══════════════════════════════════════════
    【{state['topic']} 研究报告】
    ═══════════════════════════════════════════

    📌 研究主题：{state['topic']}

    📚 信息来源：
    {chr(10).join(f"   • {r}" for r in state['search_results'])}

    🔬 分析摘要：
    {state['analysis']}

    💡 结论：
    基于以上分析，{state['topic']} 是一个值得深入研究的领域。
    建议从理论学习和实践项目两方面同时推进。

    ═══════════════════════════════════════════
    """

    state['summary'] = summary
    state['workflow_log'].append("✅ 总结 Agent 完成报告撰写")

    print(f"   总结报告已生成")
    return state


# 辅助函数
def _calculate_maturity(topic: str) -> str:
    """评估技术成熟度"""
    maturity_map = {
        "python": "成熟",
        "langgraph": "发展中",
        "java": "成熟",
        "ai": "快速发展"
    }
    for key, value in maturity_map.items():
        if key in topic.lower():
            return value
    return "新兴"


def _calculate_prospect(topic: str) -> str:
    """评估应用前景"""
    return "广阔" if "ai" in topic.lower() or "agent" in topic.lower() else "良好"


# 协调器节点
def coordinator(state: ResearchState) -> ResearchState:
    """协调器 - 启动研究流程"""
    print(f"\n🎯 [协调器] 收到研究任务: {state['topic']}")
    print(f"   开始协调多个 Agent 进行协作...")
    state['workflow_log'].append(f"🚀 开始研究: {state['topic']}")
    return state


# 构建多 Agent 协作图
def create_multi_agent_graph():
    """创建多 Agent 协作图"""

    workflow = StateGraph(ResearchState)

    # 添加所有 Agent 节点
    workflow.add_node("coordinator", coordinator)
    workflow.add_node("searcher", search_agent)
    workflow.add_node("analyzer", analysis_agent)
    workflow.add_node("summarizer", summary_agent)

    # 设置流程：协调器 -> 搜索 -> 分析 -> 总结 -> 结束
    workflow.set_entry_point("coordinator")
    workflow.add_edge("coordinator", "searcher")
    workflow.add_edge("searcher", "analyzer")
    workflow.add_edge("analyzer", "summarizer")
    workflow.add_edge("summarizer", END)

    return workflow.compile()


# 测试
if __name__ == "__main__":
    app = create_multi_agent_graph()

    research_topics = [
        "LangGraph 多 Agent 系统",
        "Python 异步编程",
        "AI Agent 应用实践"
    ]

    print("=" * 70)
    print("多 Agent 协作系统演示")
    print("=" * 70)

    for topic in research_topics[:1]:  # 只演示第一个，避免输出太长
        print(f"\n{'═' * 70}")

        result = app.invoke({
            "topic": topic,
            "search_results": [],
            "analysis": "",
            "summary": "",
            "workflow_log": []
        })

        # 打印工作流日志
        print(f"\n📋 工作流执行日志:")
        for log in result['workflow_log']:
            print(f"   {log}")

        # 打印最终报告
        print(result['summary'])
