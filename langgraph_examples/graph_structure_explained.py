"""
LangGraph 图结构详解
通过可视化和代码示例深入理解图的结构
"""
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END


print("=" * 80)
print("LangGraph 图结构详解")
print("=" * 80)

# ============================================================================
# 第一部分：最基本的图结构
# ============================================================================
print("\n📌 【1. 最基本的图：线性执行】")
print("""
工作流程：
    START ──▶ Node A ──▶ Node B ──▶ Node C ──▶ END

类比 Java：
    void workflow() {
        nodeA();  // 顺序调用
        nodeB();
        nodeC();
    }
""")


class SimpleState(TypedDict):
    data: str


def node_a(state: SimpleState) -> SimpleState:
    state['data'] += " -> A"
    return state


def node_b(state: SimpleState) -> SimpleState:
    state['data'] += " -> B"
    return state


def node_c(state: SimpleState) -> SimpleState:
    state['data'] += " -> C"
    return state


# 构建图
workflow1 = StateGraph(SimpleState)
workflow1.add_node("a", node_a)
workflow1.add_node("b", node_b)
workflow1.add_node("c", node_c)
workflow1.set_entry_point("a")
workflow1.add_edge("a", "b")
workflow1.add_edge("b", "c")
workflow1.add_edge("c", END)
app1 = workflow1.compile()

# 执行
result = app1.invoke({"data": "START"})
print(f"执行结果: {result['data']}")


# ============================================================================
# 第二部分：条件分支图
# ============================================================================
print("\n" + "=" * 80)
print("📌 【2. 条件分支图：根据状态选择路径】")
print("""
工作流程：
                    ┌──▶ Node B1 ──┐
    START ──▶ Router                ├──▶ END
                    └──▶ Node B2 ──┘

类比 Java：
    void workflow(State state) {
        String route = router(state);
        if (route.equals("path1")) {
            nodeB1();
        } else {
            nodeB2();
        }
    }
""")


class BranchState(TypedDict):
    number: int
    path: str
    result: str


def router(state: BranchState) -> BranchState:
    """决定走哪条路"""
    state['path'] = "even" if state['number'] % 2 == 0 else "odd"
    return state


def handle_even(state: BranchState) -> BranchState:
    state['result'] = f"{state['number']} 是偶数"
    return state


def handle_odd(state: BranchState) -> BranchState:
    state['result'] = f"{state['number']} 是奇数"
    return state


# 路由函数（关键！）
def decide_path(state: BranchState) -> Literal["even", "odd"]:
    """这个函数决定图的下一步走向"""
    return state['path']


# 构建图
workflow2 = StateGraph(BranchState)
workflow2.add_node("router", router)
workflow2.add_node("even", handle_even)
workflow2.add_node("odd", handle_odd)
workflow2.set_entry_point("router")

# 条件边（核心！）
workflow2.add_conditional_edges(
    "router",  # 从哪个节点出发
    decide_path,  # 决策函数
    {
        "even": "even",  # 路由值 -> 目标节点
        "odd": "odd"
    }
)

workflow2.add_edge("even", END)
workflow2.add_edge("odd", END)
app2 = workflow2.compile()

# 测试
for num in [4, 7]:
    result = app2.invoke({"number": num, "path": "", "result": ""})
    print(f"输入: {num} -> {result['result']}")


# ============================================================================
# 第三部分：循环图
# ============================================================================
print("\n" + "=" * 80)
print("📌 【3. 循环图：Agent 的典型模式】")
print("""
工作流程：
              ┌──────────────┐
              │              ▼
    START ──▶ Agent ──▶ Should Continue?
              ▲         ├─ Yes ──▶ Execute Tool ─┘
              │         └─ No  ──▶ END
              └─────────────────────┘

类比 Java：
    void agentLoop(State state) {
        while (shouldContinue(state)) {
            agent(state);
            executeTool(state);
        }
    }

这是 ReAct (Reasoning + Acting) 模式的典型实现！
""")


class LoopState(TypedDict):
    count: int
    max_count: int
    logs: list[str]


def agent_think(state: LoopState) -> LoopState:
    """Agent 思考"""
    state['count'] += 1
    state['logs'].append(f"第 {state['count']} 次思考")
    return state


def should_continue(state: LoopState) -> Literal["continue", "end"]:
    """决定是否继续循环"""
    if state['count'] < state['max_count']:
        return "continue"
    return "end"


# 构建循环图
workflow3 = StateGraph(LoopState)
workflow3.add_node("agent", agent_think)
workflow3.set_entry_point("agent")

# 循环的关键：条件边指向自己！
workflow3.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "agent",  # 继续 -> 回到 agent 节点（循环）
        "end": END  # 结束 -> END
    }
)

app3 = workflow3.compile()

result = app3.invoke({"count": 0, "max_count": 3, "logs": []})
print(f"执行了 {result['count']} 次")
for log in result['logs']:
    print(f"  - {log}")


# ============================================================================
# 第四部分：复杂图 - 多路径汇聚
# ============================================================================
print("\n" + "=" * 80)
print("📌 【4. 复杂图：多路径汇聚】")
print("""
工作流程：
                    ┌──▶ Fetch API ──┐
    START ──▶ Init                    ├──▶ Merge ──▶ END
                    └──▶ Fetch DB  ──┘

这是并行处理后汇总的典型模式（类似 CompletableFuture.allOf）
""")


class ParallelState(TypedDict):
    task: str
    api_data: str
    db_data: str
    merged: str


def init_task(state: ParallelState) -> ParallelState:
    print(f"  [Init] 初始化任务: {state['task']}")
    return state


def fetch_api(state: ParallelState) -> ParallelState:
    print(f"  [API] 调用 API...")
    state['api_data'] = "API数据: {id: 1, name: 'test'}"
    return state


def fetch_db(state: ParallelState) -> ParallelState:
    print(f"  [DB] 查询数据库...")
    state['db_data'] = "DB数据: {user: 'admin', role: 'manager'}"
    return state


def merge_results(state: ParallelState) -> ParallelState:
    print(f"  [Merge] 合并结果...")
    state['merged'] = f"合并完成: {state['api_data']} + {state['db_data']}"
    return state


# 注意：这个图虽然画了两条路径，但 LangGraph 实际是顺序执行的
# 真正的并行需要使用 async 或其他机制
workflow4 = StateGraph(ParallelState)
workflow4.add_node("init", init_task)
workflow4.add_node("api", fetch_api)
workflow4.add_node("db", fetch_db)
workflow4.add_node("merge", merge_results)

workflow4.set_entry_point("init")
workflow4.add_edge("init", "api")
workflow4.add_edge("api", "db")
workflow4.add_edge("db", "merge")
workflow4.add_edge("merge", END)

app4 = workflow4.compile()

result = app4.invoke({
    "task": "获取用户完整信息",
    "api_data": "",
    "db_data": "",
    "merged": ""
})
print(f"最终结果: {result['merged']}")


# ============================================================================
# 第五部分：图的关键属性总结
# ============================================================================
print("\n" + "=" * 80)
print("📌 【5. 图结构的关键属性】")
print("=" * 80)

print("""
1️⃣ 【状态传递】
   - 状态在节点间流动（immutable or mutable）
   - 类似 Java 的 ThreadLocal 或 Request Context

2️⃣ 【节点（Node）】
   - 必须接收 State，返回 State
   - 类型签名: def node(state: State) -> State
   - 可以修改 state（引用传递）

3️⃣ 【边（Edge）】
   普通边：
   - workflow.add_edge("a", "b")  # a -> b

   条件边：
   - workflow.add_conditional_edges(
         "source",
         router_function,  # 返回字符串，指示下一个节点
         {"route1": "node1", "route2": "node2"}
     )

4️⃣ 【入口和出口】
   - workflow.set_entry_point("start_node")
   - workflow.add_edge("end_node", END)

5️⃣ 【编译和执行】
   - app = workflow.compile()  # 编译图
   - result = app.invoke(initial_state)  # 执行
   - result = app.stream(initial_state)  # 流式执行（逐个节点）

6️⃣ 【图的类型】
   - StateGraph: 有状态的图（最常用）
   - MessageGraph: 专门处理消息的图
   - CompiledGraph: 编译后的图（只读）
""")


# ============================================================================
# 第六部分：图的调试技巧
# ============================================================================
print("\n" + "=" * 80)
print("📌 【6. 调试技巧】")
print("=" * 80)

print("""
1️⃣ 【打印图结构】
   可以使用 app.get_graph() 获取图的拓扑结构

2️⃣ 【流式执行】
   使用 .stream() 可以逐个节点查看执行过程：

   for output in app.stream(initial_state):
       print(output)  # 每个节点的输出

3️⃣ 【可视化】
   LangGraph 支持将图导出为 Mermaid 格式：

   from langgraph.graph import StateGraph
   # graph_viz = app.get_graph().draw_mermaid()

4️⃣ 【检查点（Checkpoint）】
   可以在任意节点保存状态，方便调试和恢复：

   from langgraph.checkpoint import MemorySaver
   memory = MemorySaver()
   app = workflow.compile(checkpointer=memory)
""")

print("\n" + "=" * 80)
print("✅ 图结构讲解完成！")
print("=" * 80)
print("""
💡 关键要点：
  1. 图 = 节点 + 边 + 状态
  2. 节点是函数（业务逻辑）
  3. 边控制流程（顺序 or 条件）
  4. 状态在节点间传递和更新
  5. 编译后才能执行

🚀 下一步：
  运行其他示例文件，看看实际应用中的图结构！
""")
