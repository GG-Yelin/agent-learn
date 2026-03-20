# LangGraph 学习指南

## 📚 目录

1. [LangGraph 简介](#langgraph-简介)
2. [核心概念](#核心概念)
3. [环境配置](#环境配置)
4. [学习路线](#学习路线)
5. [示例代码详解](#示例代码详解)
6. [最佳实践](#最佳实践)
7. [常见问题](#常见问题)
8. [进阶主题](#进阶主题)

---

## LangGraph 简介

### 什么是 LangGraph？

LangGraph 是一个用于构建**有状态的多步骤应用程序**的框架，特别适合构建 Agent 和多 Agent 系统。它基于图（Graph）的概念，将复杂的工作流程建模为**节点**（Node）和**边**（Edge）。

### 为什么选择 LangGraph？

✅ **状态管理**：自动管理应用状态，无需手动传递
✅ **可视化**：工作流程清晰可见，便于理解和调试
✅ **循环支持**：天然支持 Agent 的"思考-行动-观察"循环
✅ **灵活性**：支持条件分支、并行执行等复杂逻辑
✅ **检查点**：可以保存和恢复执行状态

### 与传统编程的对比

```java
// 传统 Java 方式
public class Workflow {
    public void execute(State state) {
        nodeA(state);
        nodeB(state);
        nodeC(state);
    }
}
```

```python
# LangGraph 方式
workflow = StateGraph(State)
workflow.add_node("a", node_a)
workflow.add_node("b", node_b)
workflow.add_node("c", node_c)
workflow.add_edge("a", "b")
workflow.add_edge("b", "c")
workflow.add_edge("c", END)
app = workflow.compile()
```

**LangGraph 的优势**：
- 声明式编程，更易理解
- 可视化工作流
- 支持复杂的条件逻辑和循环
- 状态管理更简洁

---

## 核心概念

### 1. 状态（State）

状态是在节点之间传递的数据结构。

```python
from typing import TypedDict

class MyState(TypedDict):
    messages: list[str]
    counter: int
    result: str
```

**状态的特点**：
- 使用 `TypedDict` 定义（类似 Java 的 DTO）
- 在所有节点间共享
- 可以被任意节点读取和修改

**高级用法**：使用 `Annotated` 控制状态更新方式

```python
from typing import Annotated
import operator

class State(TypedDict):
    # 使用 operator.add 表示累加，而不是替换
    messages: Annotated[list[str], operator.add]
```

### 2. 节点（Node）

节点是执行业务逻辑的函数。

```python
def my_node(state: MyState) -> MyState:
    """节点函数必须接收 state 并返回 state"""
    state['counter'] += 1
    state['messages'].append("处理完成")
    return state
```

**节点的规则**：
- 必须接收 `State` 参数
- 必须返回 `State`
- 可以修改状态（引用传递）
- 可以是同步或异步函数

### 3. 边（Edge）

边定义节点之间的连接和执行流程。

#### 普通边（Sequential Edge）

```python
workflow.add_edge("node_a", "node_b")  # A 执行完后执行 B
```

#### 条件边（Conditional Edge）

```python
def router(state: State) -> str:
    """返回下一个节点的名称"""
    return "positive" if state['score'] > 0 else "negative"

workflow.add_conditional_edges(
    "analyzer",           # 源节点
    router,               # 路由函数
    {
        "positive": "handle_positive",
        "negative": "handle_negative"
    }
)
```

### 4. 图（Graph）

图是节点和边的集合。

```python
from langgraph.graph import StateGraph, END

# 创建图
workflow = StateGraph(MyState)

# 添加节点
workflow.add_node("node1", node1_function)
workflow.add_node("node2", node2_function)

# 设置入口
workflow.set_entry_point("node1")

# 添加边
workflow.add_edge("node1", "node2")
workflow.add_edge("node2", END)  # END 表示结束

# 编译图
app = workflow.compile()

# 执行图
result = app.invoke(initial_state)
```

### 5. 特殊标记

- `END`：表示工作流结束
- `START`：自动的起始节点（通过 `set_entry_point` 指定）

---

## 环境配置

### Python 版本要求

```bash
Python 3.10+ （推荐 3.11 或 3.12）
```

### 安装依赖

项目已经配置好 `requirements.txt`：

```bash
# 激活虚拟环境
source .venv/bin/activate  # macOS/Linux
# 或
.venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 依赖说明

```txt
langgraph==0.2.54              # LangGraph 核心框架
langchain-core==0.3.24         # LangChain 基础组件
langchain-openai==0.2.10       # OpenAI LLM 支持
langgraph-checkpoint==2.0.4    # 状态检查点功能
python-dotenv==1.0.0           # 环境变量管理
```

### 配置 LLM API（可选，示例5需要）

创建 `.env` 文件：

```bash
# OpenAI API
OPENAI_API_KEY=your-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1

# 或使用兼容 OpenAI API 的国内服务
# OPENAI_BASE_URL=https://api.deepseek.com/v1
# OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
```

---

## 学习路线

### 阶段 1：基础概念（1-2 天）

**目标**：理解 LangGraph 的核心概念

1. **运行示例1**：`python 01_simple_graph.py`
   - 理解状态、节点、边的概念
   - 掌握最基本的线性工作流

2. **运行 graph_structure_explained.py**
   - 深入理解图的结构
   - 学习不同类型的图模式

3. **练习任务**：
   - 修改示例1，添加第4个节点
   - 创建一个简单的数据处理流程（输入 → 验证 → 转换 → 输出）

### 阶段 2：条件逻辑（2-3 天）

**目标**：掌握条件分支和路由

1. **运行示例2**：`python 02_conditional_graph.py`
   - 理解条件边的使用
   - 学习路由函数的写法

2. **练习任务**：
   - 创建一个订单处理系统：
     - 根据订单金额走不同审批流程（<1000元自动通过，>=1000元人工审批）
   - 创建一个文本分类器：
     - 根据文本类型（新闻/博客/论文）走不同处理流程

### 阶段 3：工具调用与 Agent（3-5 天）

**目标**：构建可以使用工具的 Agent

1. **运行示例3**：`python 03_agent_with_tools.py`
   - 理解 Agent 的决策过程
   - 学习工具的定义和调用

2. **练习任务**：
   - 添加新工具（如日期查询、单位转换）
   - 改进 Agent 的决策逻辑
   - 实现工具调用的错误处理

### 阶段 4：多 Agent 协作（3-5 天）

**目标**：构建多 Agent 系统

1. **运行示例4**：`python 04_multi_agent_collaboration.py`
   - 理解多 Agent 协作模式
   - 学习如何分工和协调

2. **练习任务**：
   - 实现一个客服系统：
     - 接待 Agent：分类用户问题
     - 技术 Agent：处理技术问题
     - 销售 Agent：处理销售咨询
     - 总结 Agent：生成服务报告

### 阶段 5：集成真实 LLM（5-7 天）

**目标**：构建实用的 AI Agent

1. **运行示例5**：`python 05_real_llm_agent.py`
   - 配置 LLM API
   - 理解如何集成真实的大语言模型

2. **练习任务**：
   - 给 Agent 添加记忆功能（对话历史）
   - 实现 Agent + Tools（让 LLM 决定何时调用工具）
   - 构建一个专业领域的 Agent（如代码审查助手）

---

## 示例代码详解

### 示例1：简单图（01_simple_graph.py）

**核心知识点**：
- 状态定义和传递
- 节点的基本写法
- 线性工作流的构建

**图结构**：
```
START → Node A → Node B → Node C → END
```

**适用场景**：
- 数据处理流水线
- 顺序执行的业务流程
- ETL（Extract-Transform-Load）任务

**运行输出**：
```bash
开始执行图...
[Node A] 当前计数: 0
[Node B] 当前计数: 1
[Node C] 当前计数: 2

执行结果:
最终计数: 3
消息列表:
  1. 来自节点A的消息
  2. 来自节点B的消息
  3. 来自节点C的消息 - 完成!
```

---

### 示例2：条件分支（02_conditional_graph.py）

**核心知识点**：
- 条件边的使用
- 路由函数的实现
- 类型提示 `Literal`

**图结构**：
```
                  ┌→ handle_positive → END
START → analyze ─┼→ handle_negative → END
                  └→ handle_neutral → END
```

**适用场景**：
- 情感分析
- 分类处理
- 工单路由
- 订单审批

**关键代码**：
```python
def route_by_sentiment(state: State) -> Literal["positive", "negative", "neutral"]:
    """路由函数决定下一步走向"""
    return state['sentiment']

workflow.add_conditional_edges(
    "analyze",
    route_by_sentiment,
    {
        "positive": "positive",
        "negative": "negative",
        "neutral": "neutral"
    }
)
```

---

### 示例3：Agent 与工具（03_agent_with_tools.py）

**核心知识点**：
- Agent 决策模式
- 工具的定义和调用
- 条件路由（是否使用工具）

**图结构**：
```
START → agent → [需要工具?]
                 ├→ Yes → tools → END
                 └→ No → END
```

**适用场景**：
- 问答系统
- 任务自动化
- API 调用代理
- 数据查询助手

**工具定义示例**：
```python
def search_tool(query: str) -> str:
    """搜索工具"""
    # 实际场景中调用搜索 API
    return f"搜索结果: {query}"

# 在节点中调用
def execute_tools(state: State) -> State:
    tool_name = state['tool_calls'][-1]['tool']
    if tool_name == 'search':
        result = search_tool(args)
    state['final_answer'] = result
    return state
```

---

### 示例4：多 Agent 协作（04_multi_agent_collaboration.py）

**核心知识点**：
- 多 Agent 分工协作
- 状态在 Agent 间的传递
- 工作流日志记录

**图结构**：
```
START → coordinator → searcher → analyzer → summarizer → END
```

**适用场景**：
- 复杂研究任务
- 内容生产流水线
- 多阶段数据处理
- 团队协作模拟

**Agent 角色划分**：
```python
# Agent 1: 搜索专家
def search_agent(state):
    state['search_results'] = fetch_data()
    return state

# Agent 2: 分析专家
def analysis_agent(state):
    state['analysis'] = analyze(state['search_results'])
    return state

# Agent 3: 总结专家
def summary_agent(state):
    state['summary'] = summarize(state['analysis'])
    return state
```

---

### 示例5：真实 LLM Agent（05_real_llm_agent.py）

**核心知识点**：
- LLM 集成
- 消息历史管理
- 对话系统构建

**图结构**：
```
START → llm_agent → END
（但支持多轮对话，通过状态保持历史）
```

**适用场景**：
- 智能对话系统
- AI 助手
- 代码生成工具
- 问答机器人

**LLM 调用示例**：
```python
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

def llm_agent(state: ChatState) -> ChatState:
    messages = [
        SystemMessage(content="你是一个友好的助手"),
        *state['messages'],
        HumanMessage(content=state['user_input'])
    ]

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    response = llm.invoke(messages)

    state['ai_response'] = response.content
    state['messages'].append(HumanMessage(content=state['user_input']))
    state['messages'].append(AIMessage(content=response.content))

    return state
```

**运行方式**：
```bash
# 交互模式
python 05_real_llm_agent.py

# 批量测试模式
python 05_real_llm_agent.py test
```

---

### graph_structure_explained.py

**这是一个综合性的教学示例，涵盖：**

1. **线性图**：最基础的顺序执行
2. **条件分支图**：根据状态选择路径
3. **循环图**：Agent 的典型 ReAct 模式
4. **并行汇聚图**：多路径合并（概念演示）
5. **调试技巧**：图的可视化和流式执行

**强烈建议先运行这个示例**，它会帮助你快速建立对图结构的完整认识。

---

## 最佳实践

### 1. 状态设计

✅ **推荐做法**：
```python
class State(TypedDict):
    # 清晰的字段名
    user_query: str
    search_results: list[dict]
    final_answer: str

    # 使用 Annotated 控制更新行为
    messages: Annotated[list, operator.add]  # 累加
    metadata: dict  # 替换
```

❌ **避免**：
```python
class State(TypedDict):
    data: any  # 太泛化
    x: str     # 不清晰的命名
```

### 2. 节点函数

✅ **推荐做法**：
```python
def process_data(state: State) -> State:
    """清晰的函数名和文档字符串"""
    try:
        # 处理逻辑
        state['result'] = do_something(state['input'])
    except Exception as e:
        state['error'] = str(e)
    return state
```

❌ **避免**：
```python
def node(s):  # 类型提示缺失
    s['x'] = s['y']  # 没有错误处理
    # 忘记 return
```

### 3. 路由函数

✅ **推荐做法**：
```python
def router(state: State) -> Literal["path1", "path2", "path3"]:
    """明确返回类型"""
    if state['score'] > 0.8:
        return "path1"
    elif state['score'] > 0.5:
        return "path2"
    else:
        return "path3"
```

### 4. 错误处理

```python
def safe_node(state: State) -> State:
    """带错误处理的节点"""
    try:
        result = risky_operation(state['data'])
        state['result'] = result
        state['status'] = 'success'
    except ValueError as e:
        state['error'] = f"值错误: {str(e)}"
        state['status'] = 'error'
    except Exception as e:
        state['error'] = f"未知错误: {str(e)}"
        state['status'] = 'error'

    return state
```

### 5. 日志和调试

```python
def node_with_logging(state: State) -> State:
    """添加日志便于调试"""
    print(f"[{node_with_logging.__name__}] 开始执行")
    print(f"  输入: {state.get('input', 'N/A')}")

    # 处理逻辑
    result = process(state['input'])

    print(f"  输出: {result}")
    state['result'] = result

    return state
```

### 6. 图的组织

对于复杂应用，建议分层组织：

```python
# nodes.py - 定义所有节点函数
def node_a(state): ...
def node_b(state): ...

# routers.py - 定义所有路由函数
def route_by_type(state): ...

# graph.py - 构建图
from nodes import node_a, node_b
from routers import route_by_type

def create_graph():
    workflow = StateGraph(State)
    # 添加节点和边
    return workflow.compile()
```

---

## 常见问题

### Q1: 状态什么时候会被修改？

**A**: 每个节点返回的状态会**立即**更新到主状态中。如果使用 `Annotated[list, operator.add]`，则是累加而不是替换。

### Q2: 条件边的路由函数可以返回多个值吗？

**A**: 不可以。路由函数必须返回单个字符串，指示下一个节点。如果需要并行，考虑使用多个顺序节点。

### Q3: 如何实现循环？

**A**: 在条件边中让某个路径指向前面的节点：

```python
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "agent",  # 循环回到 agent
        "end": END
    }
)
```

### Q4: 图编译后还能修改吗？

**A**: 不能。`workflow.compile()` 后图变成只读。如果需要修改，重新创建图。

### Q5: 如何保存和恢复执行状态？

**A**: 使用 Checkpoint：

```python
from langgraph.checkpoint import MemorySaver

memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

# 带 config 执行，自动保存检查点
config = {"configurable": {"thread_id": "1"}}
result = app.invoke(initial_state, config=config)
```

### Q6: LangGraph 支持异步吗？

**A**: 支持。节点函数可以是 `async def`，使用 `await app.ainvoke()` 执行。

```python
async def async_node(state: State) -> State:
    result = await async_api_call()
    state['result'] = result
    return state
```

### Q7: 如何可视化图结构？

**A**: 使用 `get_graph()` 方法：

```python
app = workflow.compile()

# 获取图对象
graph = app.get_graph()

# 打印 Mermaid 格式（可复制到 Mermaid 编辑器）
print(graph.draw_mermaid())
```

### Q8: 示例3的 ToolNode 报错怎么办？

**A**: 示例3使用了简化的模拟实现，不依赖 `ToolNode`。如果你在其他地方遇到 `ToolNode` 导入错误，确保安装了正确的版本（0.2.54），因为新版本（0.6.x+）的 API 有变化。

---

## 进阶主题

### 1. 流式执行

逐个节点获取输出：

```python
for output in app.stream(initial_state):
    print(f"节点输出: {output}")
```

### 2. 子图（Subgraph）

将复杂逻辑封装成子图：

```python
def create_subgraph():
    sub_workflow = StateGraph(SubState)
    # 构建子图
    return sub_workflow.compile()

# 在主图中使用
main_workflow.add_node("subgraph", create_subgraph())
```

### 3. 中断和人工干预

使用 `interrupt` 暂停执行，等待人工输入：

```python
from langgraph.prebuilt import interrupt

def need_approval(state: State) -> State:
    if state['amount'] > 10000:
        # 中断并等待批准
        response = interrupt("需要审批")
        state['approved'] = response
    return state
```

### 4. 时间旅行（Time Travel）

使用检查点回溯到历史状态：

```python
# 获取历史状态
history = app.get_state_history(config)

# 从某个历史点继续执行
app.update_state(config, {"counter": 5})
```

### 5. 性能优化

- 使用异步节点处理 I/O 密集任务
- 缓存 LLM 响应（langchain 内置）
- 限制循环次数防止无限循环
- 使用流式执行减少内存占用

### 6. 与 LangChain 集成

LangGraph 可以无缝使用 LangChain 的组件：

```python
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

@tool
def search(query: str) -> str:
    """搜索工具"""
    return "搜索结果..."

# 快速创建 ReAct Agent
agent = create_react_agent(
    ChatOpenAI(model="gpt-4"),
    tools=[search]
)
```

---

## 学习资源

### 官方文档
- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [LangChain 官方文档](https://python.langchain.com/docs/get_started/introduction)

### 社区资源
- [LangGraph GitHub](https://github.com/langchain-ai/langgraph)
- [LangChain Discord 社区](https://discord.gg/langchain)

### 推荐阅读
- **ReAct 论文**：理解 Agent 的思考-行动模式
- **LangGraph 博客**：官方博客有很多实战案例

---

## 练习项目

### 初级：待办事项管理器

创建一个 Agent 系统来管理待办事项：
- 添加任务
- 标记完成
- 查询任务
- 按优先级排序

### 中级：智能客服系统

构建多 Agent 客服系统：
- 接待 Agent：分类问题
- FAQ Agent：回答常见问题
- 转人工 Agent：复杂问题转人工
- 总结 Agent：生成对话摘要

### 高级：研究助手

开发一个自动化研究助手：
- 搜索 Agent：从多个来源收集信息
- 分析 Agent：提取关键信息
- 验证 Agent：交叉验证信息准确性
- 撰写 Agent：生成研究报告

---

## 总结

### 学习要点

1. **理解核心概念**：状态、节点、边、图
2. **从简单开始**：先掌握线性工作流
3. **循序渐进**：逐步学习条件分支、循环、多 Agent
4. **动手实践**：运行所有示例，修改代码
5. **思考应用**：结合自己的业务场景思考如何应用

### 下一步行动

1. ✅ 确保环境配置正确（已完成）
2. ✅ 按顺序运行所有示例（01 → 05）
3. ✅ 完成每个阶段的练习任务
4. ✅ 选择一个实际项目开始实践
5. ✅ 阅读官方文档深入学习

### 结语

LangGraph 是构建 Agent 系统的强大工具。通过系统学习这些示例，你将掌握：

- ✅ 如何设计和实现复杂的工作流
- ✅ 如何让 Agent 做出智能决策
- ✅ 如何构建多 Agent 协作系统
- ✅ 如何集成 LLM 构建实用应用

**记住**：最好的学习方式是动手实践！开始你的 LangGraph 之旅吧！🚀

---

**祝学习愉快！**
