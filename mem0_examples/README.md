# Mem0 记忆系统学习示例

这个文件夹包含 mem0 智能记忆层的学习示例和文档。

## 📁 目录结构

```
mem0_examples/
├── README.md                      # 本文件
├── requirements.txt               # Python 依赖
├── 01_basic_memory.py            # 示例1: 基础记忆操作
├── 02_chat_with_memory.py        # 示例2: 带记忆的聊天机器人
├── 03_advanced_features.py       # 示例3: 高级特性
├── 04_agent_integration.py       # 示例4: Agent 框架集成
├── MEM0_LEARNING_GUIDE.md        # 完整学习指南 ⭐
└── QUICK_REFERENCE.md            # 快速参考手册
```

## 🚀 快速开始

### 1. 启动 Milvus 服务

**使用 Docker（推荐）**：

```bash
# 拉取并启动 Milvus（与 milvus_examples 共用）
docker run -d --name milvus-standalone \
  -p 19530:19530 \
  -p 9091:9091 \
  milvusdb/milvus:latest \
  standalone

# 验证运行状态
docker ps | grep milvus
```

**注意**: 如果你已经为 `milvus_examples` 启动了 Milvus，无需重复启动，直接使用即可。

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp ../.env.example .env

# 编辑 .env 文件，添加你的 OpenAI API Key
echo "OPENAI_API_KEY=sk-your-key-here" >> .env
```

### 3. 安装 Python 依赖

```bash
# 确保在项目虚拟环境中
cd /Users/wangyubj15/py-project/agent-learn
source .venv/bin/activate

# 安装依赖
cd mem0_examples
pip install -r requirements.txt
```

### 4. 运行示例

```bash
# 示例1: 基础操作
python 01_basic_memory.py

# 示例2: 聊天机器人
python 02_chat_with_memory.py

# 示例3: 高级特性
python 03_advanced_features.py

# 示例4: Agent 集成
python 04_agent_integration.py
```

## 🎯 示例说明

### 示例1: 基础记忆操作（01_basic_memory.py）

**难度**: ⭐
**时间**: 15分钟
**学习目标**:
- 初始化 Memory 对象
- 添加记忆（自动提取）
- 搜索相关记忆
- 更新和删除记忆
- 理解用户隔离

**运行前提**:
- Milvus 服务已启动
- OPENAI_API_KEY 已设置

**核心代码**:
```python
memory = Memory()
memory.add(messages, user_id="alice")
results = memory.search(query="Alice喜欢什么？", user_id="alice")
```

---

### 示例2: 带记忆的聊天机器人（02_chat_with_memory.py）

**难度**: ⭐⭐
**时间**: 20分钟
**学习目标**:
- 多轮对话管理
- 记忆检索和注入
- 上下文感知的回复生成
- 记忆的持久性验证

**应用场景**:
- 个人AI助手
- 客服机器人
- 教育辅导系统

**核心流程**:
```
用户输入 → 检索记忆 → 注入上下文 → LLM生成 → 保存记忆 → 返回结果
```

**示例效果**:
```
第1轮: "我是 Alice，一名产品经理"
第2轮: "我正在学习 Python"
第3轮: "推荐一些数据分析的库"
回复: （会基于前面的记忆，知道你是产品经理，在学 Python）
```

---

### 示例3: 高级特性（03_advanced_features.py）

**难度**: ⭐⭐⭐
**时间**: 25分钟
**学习目标**:
- 元数据（Metadata）和过滤
- 多层级记忆（User、Agent、Session）
- 图记忆（Graph Memory）概念
- 自定义类别（Custom Categories）
- 复杂查询和过滤

**功能演示**:

**1. 元数据过滤**:
```python
# 添加元数据
memory.add(messages, metadata={"category": "work", "priority": 8})

# 按元数据搜索
results = memory.search(
    query="任务",
    filters={"category": "work", "priority": {"gte": 8}}
)
```

**2. 多层级记忆**:
```python
# User 记忆
memory.add(messages, user_id="alice")

# Agent 记忆
memory.add(messages, agent_id="search_agent")

# Session 记忆
memory.add(messages, run_id="session_001")

# 组合使用
memory.add(messages, user_id="alice", agent_id="assistant", run_id="session_001")
```

**3. 复杂过滤**:
```python
# AND 逻辑
filters = {
    "AND": [
        {"category": "work"},
        {"priority": {"gte": 8}}
    ]
}

# OR 逻辑
filters = {
    "OR": [
        {"type": "task"},
        {"type": "decision"}
    ]
}
```

---

### 示例4: Agent 框架集成（04_agent_integration.py）

**难度**: ⭐⭐⭐⭐
**时间**: 30分钟
**学习目标**:
- 构建记忆增强 Agent
- 多 Agent 协作与记忆共享
- LangChain 集成模式
- 实际应用架构

**集成模式**:

**1. 单 Agent 增强**:
```python
class MemoryEnhancedAgent:
    def execute(self, task, user_id):
        # 检索相关记忆
        memories = self.memory.search(query=task, user_id=user_id)

        # 注入上下文执行
        result = self.llm.generate(context=memories, task=task)

        # 保存执行记录
        self.memory.add(result, user_id=user_id, agent_id=self.id)
```

**2. 多 Agent 协作**:
```python
# Agent 们共享 Memory 实例
researcher = Agent("researcher", memory=shared_memory)
planner = Agent("planner", memory=shared_memory)
executor = Agent("executor", memory=shared_memory)

# 协作执行
researcher.execute("研究市场")  # Agent 1
planner.execute("制定计划")      # Agent 2（能看到 Agent 1 的结果）
executor.execute("执行方案")     # Agent 3（能看到前面的所有记忆）
```

**应用价值**:
- Agent 能学习和积累知识
- 多 Agent 能共享上下文
- 跨会话保持任务连续性
- 个性化的 Agent 服务

---

## 📚 学习路径

### 第一步: 快速入门（30分钟）

1. **启动 Milvus 服务**
```bash
docker run -d -p 19530:19530 milvusdb/milvus:latest standalone
```

2. **配置 API Key**
```bash
echo "OPENAI_API_KEY=sk-..." > .env
```

3. **运行基础示例**
```bash
python 01_basic_memory.py
```

4. **阅读快速参考**
```bash
cat QUICK_REFERENCE.md
```

### 第二步: 深入学习（1-2小时）

1. **阅读完整学习指南**
```bash
cat MEM0_LEARNING_GUIDE.md
```

2. **运行所有示例**
```bash
python 02_chat_with_memory.py
python 03_advanced_features.py
python 04_agent_integration.py
```

3. **尝试修改代码**
   - 改变元数据结构
   - 尝试不同的过滤条件
   - 调整搜索参数

### 第三步: 实战应用（自定进度）

**基于示例构建真实应用**:
- 个人知识管理助手
- 客服机器人系统
- 多 Agent 协作平台
- 与 LangGraph 集成（结合 langgraph_examples）

**进阶项目**:
- 实现记忆可视化界面
- 添加记忆分析和统计
- 构建记忆推荐系统
- 实现自动记忆整理

---

## 💡 核心概念

### 记忆层（Memory Layer）

Mem0 是 AI 应用的"大脑"，负责存储和检索长期记忆。

```python
# 传统 AI（无记忆）
用户: "我喜欢 Python"
AI: "好的"
# 下次对话
用户: "推荐编程书"
AI: "你喜欢什么语言？"  # ❌ 忘记了

# Mem0（有记忆）
用户: "我喜欢 Python"
AI: "好的"  # 记忆已保存
# 下次对话
用户: "推荐编程书"
AI: "推荐《Python编程从入门到实践》"  # ✅ 记得用户喜欢Python
```

### 语义检索 vs 关键词搜索

```python
# 关键词搜索（传统）
query = "喜欢什么食物"
# 只能找到包含"喜欢"和"食物"的记忆

# 语义搜索（Mem0）
query = "饮食偏好"
# 能找到："用户喜欢意大利菜"、"用户不吃辣"等相关记忆
```

### 记忆层级

```python
User Memory    → 长期偏好（用户喜欢什么）
Agent Memory   → Agent 配置（Agent 如何工作）
Session Memory → 临时上下文（本次会话讨论什么）
```

---

## 🔧 常见问题

### Q: Milvus 连接失败？

**A**: 检查：
```bash
# 1. 确认 Milvus 已启动
docker ps | grep milvus

# 2. 检查端口
netstat -an | grep 19530

# 3. 查看日志
docker logs milvus-standalone
```

### Q: 记忆没有被提取？

**A**: 常见原因：
1. 对话内容太简单（"好的"、"嗯"）
2. LLM temperature 太高
3. 消息格式不正确

解决：
```python
# 确保对话有实质内容
messages = [
    {"role": "user", "content": "我喜欢在周末去爬山和摄影"},  # ✅ 有信息
    {"role": "assistant", "content": "很棒的爱好！"}
]

# 而不是
messages = [
    {"role": "user", "content": "好的"},  # ❌ 无实质信息
    {"role": "assistant", "content": "嗯"}
]
```

### Q: 搜索结果不准确？

**A**: 优化建议：
1. 增加 limit 值（检索更多候选）
2. 使用更好的 embedding 模型
3. 添加元数据过滤缩小范围
4. 考虑启用 reranker

---

## 📊 性能对比

| 指标 | 传统方法 | Mem0 | 提升 |
|------|---------|------|------|
| Token 使用 | 10,000 | 1,000 | **90% 减少** |
| 响应延迟 | 2000ms | 180ms | **91% 更快** |
| 准确度 | 基线 | +26% | **更准确** |

---

## 🎓 应用场景

### 1. 个人助手
- **场景**: 记住用户偏好、日程、习惯
- **价值**: 个性化服务，提高效率
- **参考**: 示例2 - 聊天机器人

### 2. 客服系统
- **场景**: 记住客户历史、问题、解决方案
- **价值**: 提高满意度，减少重复说明
- **关键**: 使用 user_id 隔离客户记忆

### 3. 教育辅导
- **场景**: 跟踪学习进度、难点、偏好
- **价值**: 个性化教学，针对性辅导
- **关键**: 使用元数据标注知识点

### 4. 健康管理
- **场景**: 记录健康状态、用药、建议
- **价值**: 连续性护理，长期跟踪
- **注意**: 敏感数据需加密处理

### 5. 多 Agent 系统
- **场景**: Agent 间共享上下文和知识
- **价值**: 协作效率，避免信息孤岛
- **参考**: 示例4 - 多 Agent 协作

### 6. 知识工作
- **场景**: 长期项目的上下文维护
- **价值**: 跨会话连续性，知识积累
- **关键**: 使用 project_id 或 run_id

---

## 🆚 Mem0 vs 其他方案

### Mem0 vs LangChain Memory

| 特性 | Mem0 | LangChain Memory |
|------|------|------------------|
| 持久化 | ✅ 向量数据库 | ⚠️ 需额外配置 |
| 语义检索 | ✅ 内置 | ❌ 有限 |
| 多用户 | ✅ 原生支持 | ⚠️ 手动管理 |
| 自动提取 | ✅ LLM提取 | ❌ 手动保存 |
| Token优化 | ✅ 90%节省 | ❌ 传完整历史 |

### Mem0 vs OpenAI Memory

| 特性 | Mem0 | OpenAI Memory |
|------|------|---------------|
| 开源 | ✅ | ❌ |
| 自托管 | ✅ | ❌ |
| 准确度 | **+26%** | 基线 |
| 灵活性 | ✅ 高度可配置 | ⚠️ 有限 |
| 成本 | 💰 可控 | 💰💰 按调用计费 |

---

## 💡 为什么需要 Mem0？

### 问题 1: 上下文丢失

```python
# 没有 Mem0
对话1: "我喜欢Python"
对话2（新会话）: "推荐编程书"
回复: "你喜欢什么语言？"  # ❌ 忘记了

# 使用 Mem0
对话1: "我喜欢Python"  # 记忆已保存
对话2（新会话）: "推荐编程书"
回复: "推荐《Python编程》"  # ✅ 记得
```

### 问题 2: Token 浪费

```python
# 没有 Mem0 - 传完整历史
messages = [
    ... 100轮对话 ...  # 10,000 tokens
    {"role": "user", "content": "新问题"}
]
cost = 10,000 * $0.01/1K = $0.10

# 使用 Mem0 - 只检索相关记忆
memories = memory.search(query="新问题", limit=3)  # 1,000 tokens
cost = 1,000 * $0.01/1K = $0.01
# 节省 90%
```

### 问题 3: 无法扩展

```python
# 没有 Mem0
# 100个用户 × 50轮对话 = 无法管理

# 使用 Mem0
for user_id in users:
    memories = memory.get_all(user_id=user_id)
    # 轻松管理多用户
```

---

## 🔧 环境要求

### 必需
- Python 3.10+
- OpenAI API Key（或其他 LLM）
- Milvus（或其他向量数据库）

### 可选
- Neo4j（图记忆功能）
- Reranker API Key（提高搜索准确性）

---

## 📖 学习建议

### 推荐学习顺序

1. **第1天**: 示例1（基础操作）
   - 理解记忆的添加和检索
   - 熟悉 API
   - 完成基础练习

2. **第2-3天**: 示例2（聊天机器人）
   - 构建实际应用
   - 理解记忆流程
   - 体验个性化效果

3. **第4-5天**: 示例3（高级特性）
   - 元数据和过滤
   - 多层级记忆
   - 复杂查询

4. **第6-7天**: 示例4（Agent 集成）
   - 集成到现有系统
   - 多 Agent 协作
   - 框架集成模式

### 学习方法

- ✅ 按顺序运行示例（01 → 04）
- ✅ 修改代码观察变化
- ✅ 记录学习笔记
- ✅ 尝试集成到自己的项目

---

## 🎁 与其他框架结合

### 与 LangGraph 结合

```python
# LangGraph 管理工作流
# Mem0 管理长期记忆

from langgraph.graph import StateGraph
from mem0 import Memory

memory = Memory()

def node_with_memory(state):
    # 检索记忆
    memories = memory.search(
        query=state["task"],
        user_id=state["user_id"]
    )

    # 执行节点逻辑
    result = process(state, context=memories)

    # 保存记忆
    memory.add(result, user_id=state["user_id"])

    return result

graph = StateGraph(...)
graph.add_node("node1", node_with_memory)
```

### 与 Milvus 结合

```python
# Milvus 存储领域知识（RAG）
# Mem0 存储用户交互记忆

# RAG: 检索领域知识
knowledge = milvus.search(query)

# Mem0: 检索用户偏好
preferences = memory.search(query, user_id="alice")

# 结合两者生成回复
response = llm.generate(
    context=knowledge + preferences,
    query=query
)
```

---

## 🔗 相关资源

### 官方资源
- [Mem0 官方文档](https://docs.mem0.ai/)
- [GitHub 仓库](https://github.com/mem0ai/mem0)
- [API 参考](https://docs.mem0.ai/api-reference)

### 社区
- [Discord](https://mem0.ai/discord)
- [Twitter](https://twitter.com/mem0ai)

### 教程
- [官方示例](https://github.com/mem0ai/mem0/tree/main/examples)
- [博客文章](https://mem0.ai/blog)

---

## 📝 提示

- 首次运行会下载 embedding 模型
- 记忆提取质量取决于 LLM
- 建议先用小数据集测试
- 生产环境注意成本控制
- 遇到问题先查看 FAQ

---

## 🎯 核心价值

### 对开发者
- ✅ 90% Token 节省
- ✅ 91% 响应加速
- ✅ 简单易用的 API
- ✅ 灵活的配置

### 对用户
- ✅ 个性化体验
- ✅ 无需重复说明
- ✅ 连续的对话体验
- ✅ 更智能的服务

### 对系统
- ✅ 可扩展到多用户
- ✅ 支持多 Agent 协作
- ✅ 生产级性能
- ✅ 易于维护

---

**返回项目根目录**: `cd ..`

**下一步**: 运行 `python 01_basic_memory.py` 开始学习！
