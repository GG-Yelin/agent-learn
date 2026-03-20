# LangGraph 快速参考

## 🎯 核心 API 速查

### 创建图

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict

# 1. 定义状态
class State(TypedDict):
    field1: str
    field2: int

# 2. 创建图
workflow = StateGraph(State)

# 3. 添加节点
workflow.add_node("name", function)

# 4. 设置入口
workflow.set_entry_point("name")

# 5. 添加边
workflow.add_edge("from", "to")
workflow.add_edge("last", END)

# 6. 编译
app = workflow.compile()

# 7. 执行
result = app.invoke({"field1": "value", "field2": 0})
```

---

## 🔀 条件边

```python
from typing import Literal

def router(state: State) -> Literal["path1", "path2"]:
    """路由函数返回下一个节点的名称"""
    return "path1" if state['condition'] else "path2"

workflow.add_conditional_edges(
    "source_node",
    router,
    {
        "path1": "target_node1",
        "path2": "target_node2"
    }
)
```

---

## 🔁 循环图（Agent 模式）

```python
def should_continue(state: State) -> Literal["continue", "end"]:
    """决定是否继续循环"""
    return "continue" if state['count'] < 5 else "end"

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "agent",  # 循环回到自己
        "end": END
    }
)
```

---

## 📝 状态更新控制

```python
from typing import Annotated
import operator

class State(TypedDict):
    # 累加（不是替换）
    messages: Annotated[list, operator.add]

    # 默认替换
    counter: int
```

---

## 🤖 集成 LLM

```python
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

def llm_node(state: State) -> State:
    llm = ChatOpenAI(model="gpt-4o-mini")

    messages = [
        SystemMessage(content="You are a helpful assistant"),
        HumanMessage(content=state['user_input'])
    ]

    response = llm.invoke(messages)
    state['ai_response'] = response.content

    return state
```

---

## 🔧 常用工具

### 流式执行

```python
for output in app.stream(initial_state):
    print(output)
```

### 可视化图

```python
app = workflow.compile()
graph = app.get_graph()
print(graph.draw_mermaid())
```

### 检查点（保存状态）

```python
from langgraph.checkpoint import MemorySaver

memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "1"}}
result = app.invoke(initial_state, config=config)
```

### 异步执行

```python
async def async_node(state: State) -> State:
    result = await async_operation()
    state['result'] = result
    return state

# 使用
result = await app.ainvoke(initial_state)
```

---

## 📊 图模式速查

### 线性图
```
A → B → C → END
```

### 分支图
```
     ┌→ B1 →┐
A →→→        →→→ END
     └→ B2 →┘
```

### 循环图
```
  ┌────────┐
  ▼        │
  A → [?] ─┘
      │
      └→ END
```

### 复杂图
```
     ┌→ B →┐
A →→→      →→→ D → END
     └→ C →┘
```

---

## ⚠️ 常见错误

### 错误1：忘记返回状态
```python
❌ def node(state):
    state['x'] = 1
    # 忘记 return

✅ def node(state):
    state['x'] = 1
    return state
```

### 错误2：类型不匹配
```python
❌ def router(state) -> str:  # 应该用 Literal
    return "path1"

✅ def router(state) -> Literal["path1", "path2"]:
    return "path1"
```

### 错误3：路由映射错误
```python
❌ workflow.add_conditional_edges(
    "source",
    router,
    {"path1": "target"}  # 路由函数可能返回 "path2"，但这里没有映射
)

✅ workflow.add_conditional_edges(
    "source",
    router,
    {
        "path1": "target1",
        "path2": "target2"  # 完整映射
    }
)
```

---

## 🎓 学习顺序

1. **01_simple_graph.py** → 基础概念
2. **graph_structure_explained.py** → 深入理解
3. **02_conditional_graph.py** → 条件逻辑
4. **03_agent_with_tools.py** → 工具调用
5. **04_multi_agent_collaboration.py** → 多 Agent
6. **05_real_llm_agent.py** → 实战应用

---

## 💡 最佳实践

1. ✅ 使用清晰的节点名称（如 "analyze_sentiment" 而不是 "node1"）
2. ✅ 为状态字段添加类型注解
3. ✅ 在节点中添加错误处理
4. ✅ 使用日志输出调试执行流程
5. ✅ 路由函数使用 `Literal` 明确返回类型
6. ✅ 复杂逻辑拆分成多个小节点
7. ✅ 添加循环次数限制防止无限循环

---

## 📚 更多信息

详细学习指南：`LANGGRAPH_LEARNING_GUIDE.md`
官方文档：https://langchain-ai.github.io/langgraph/
