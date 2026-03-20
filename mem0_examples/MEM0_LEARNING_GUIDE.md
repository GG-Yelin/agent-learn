# Mem0 记忆系统学习指南

## 📚 目录

1. [Mem0 简介](#mem0-简介)
2. [核心概念](#核心概念)
3. [环境安装](#环境安装)
4. [学习路线](#学习路线)
5. [示例代码详解](#示例代码详解)
6. [最佳实践](#最佳实践)
7. [常见问题](#常见问题)

---

## Mem0 简介

### 什么是 Mem0？

Mem0 是一个**智能记忆层**，为 AI 应用提供持久化、上下文感知的记忆能力。

### 解决的核心问题

**问题 1：上下文丢失**
```python
# 传统 AI 对话
用户: "我喜欢意大利菜"
AI: "好的！"

# 下次对话（新会话）
用户: "推荐餐厅"
AI: "你喜欢什么菜系？"  # 忘记了之前说的
```

**问题 2：Token 浪费**
```python
# 传统做法：每次都传完整历史
messages = [
    ... 100 轮对话历史 ...  # 浪费大量 tokens
    {"role": "user", "content": "新问题"}
]
```

**问题 3：无法扩展**
- 对话历史无限增长
- 无法管理多用户记忆
- 无法跨会话保留上下文

### Mem0 的解决方案

✅ **持久化记忆** - 跨会话保留上下文
✅ **语义检索** - 智能匹配相关记忆
✅ **90% Token 节省** - 只检索相关记忆
✅ **26% 准确度提升** - 比 OpenAI Memory 更准确
✅ **多用户隔离** - 轻松管理多用户记忆

### 应用场景

| 场景 | 说明 | 价值 |
|------|------|------|
| **个人助手** | 记住用户偏好和习惯 | 个性化服务 |
| **客服系统** | 记住客户历史和问题 | 提高满意度 |
| **教育辅导** | 跟踪学习进度和难点 | 个性化教学 |
| **健康管理** | 记录健康状态和建议 | 连续性护理 |
| **多 Agent 系统** | Agent 间共享上下文 | 协作效率 |

---

## 核心概念

### 1. 记忆层级（Memory Levels）

Mem0 支持三种记忆层级：

#### User Memory（用户记忆）
**用途**: 长期用户偏好和特征

```python
memory.add(messages, user_id="alice")
# 存储：Alice 喜欢意大利菜、住在北京、是工程师
```

**应用**:
- 用户偏好
- 个人信息
- 长期习惯

#### Agent Memory（Agent 记忆）
**用途**: Agent 特定的配置和状态

```python
memory.add(messages, agent_id="search_agent")
# 存储：搜索 Agent 的配置、使用的工具、历史任务
```

**应用**:
- Agent 配置
- 工具使用记录
- Agent 学习和优化

#### Session Memory（会话记忆）
**用途**: 单次会话的临时上下文

```python
memory.add(messages, run_id="session_001")
# 存储：本次会话中讨论的特定话题
```

**应用**:
- 临时讨论话题
- 单次任务上下文
- 短期目标

### 2. 记忆的生命周期

```
添加对话 → 自动提取 → 向量化 → 存储 → 检索 → 使用 → 更新/删除
```

**1. 添加（Add）**
```python
messages = [
    {"role": "user", "content": "我喜欢喝咖啡"},
    {"role": "assistant", "content": "记住了！"}
]
result = memory.add(messages, user_id="user123")
# 自动提取：用户喜欢咖啡
```

**2. 检索（Search）**
```python
# 语义搜索相关记忆
results = memory.search(
    query="用户喜欢什么饮品？",
    user_id="user123",
    limit=3
)
# 返回：用户喜欢咖啡
```

**3. 更新（Update）**
```python
# 更新已有记忆
memory.update(
    memory_id="mem_xxx",
    data="用户喜欢喝拿铁咖啡"
)
```

**4. 删除（Delete）**
```python
# 删除单条
memory.delete(memory_id="mem_xxx")

# 删除用户所有记忆
memory.delete_all(user_id="user123")
```

### 3. 元数据（Metadata）

元数据用于记忆的分类、过滤和管理。

```python
memory.add(
    messages,
    user_id="alice",
    metadata={
        "category": "work",          # 类别
        "project": "ecommerce",      # 项目
        "priority": 8,               # 优先级
        "date": "2024-03-20",        # 日期
        "tags": ["backend", "api"]   # 标签
    }
)
```

**过滤示例**：
```python
# 单条件
results = memory.search(
    query="",
    user_id="alice",
    filters={"category": "work"}
)

# 范围查询
results = memory.search(
    query="",
    filters={"priority": {"gte": 8}}  # >= 8
)

# 复合条件（AND）
results = memory.search(
    query="",
    filters={
        "AND": [
            {"category": "work"},
            {"priority": {"gte": 8}}
        ]
    }
)

# 复合条件（OR）
results = memory.search(
    query="",
    filters={
        "OR": [
            {"category": "work"},
            {"category": "learning"}
        ]
    }
)
```

### 4. 图记忆（Graph Memory）

**概念**: 除了向量，还维护实体和关系图谱。

```python
输入: "Alice 是 Bob 的经理，Bob 在技术部门工作"

提取:
  节点: [Alice, Bob, 技术部门]
  关系:
    - Alice -[经理]-> Bob
    - Bob -[工作于]-> 技术部门
```

**配置**:
```python
config = {
    "graph_store": {
        "provider": "neo4j",
        "config": {
            "url": "neo4j://localhost:7687",
            "username": "neo4j",
            "password": "password"
        }
    },
    "version": "v1.1"  # 必须
}

# 使用时启用
memory.add(messages, metadata={"enable_graph": True})
```

**应用场景**:
- 组织架构管理
- 知识图谱构建
- 复杂实体关系跟踪
- 多跳推理查询

### 5. 记忆提取原理

Mem0 使用 LLM 自动从对话中提取关键信息：

```python
对话:
  用户: "我是软件工程师，擅长 Python 和 Go"
  助手: "了解了！"

提取的记忆:
  - 用户职业是软件工程师
  - 用户擅长 Python 编程
  - 用户擅长 Go 编程
```

**提取配置**:
```python
config = {
    "llm": {
        "provider": "openai",
        "config": {
            "model": "gpt-4o-mini",
            "temperature": 0.2  # 低温度，保证确定性
        }
    }
}
```

---

## 环境安装

### 前置要求

- Python 3.10+
- OpenAI API Key（或其他 LLM 提供商）
- Milvus 向量数据库（本项目使用）

### 安装步骤

#### 1. 启动 Milvus（Docker）

```bash
# 拉取并启动 Milvus（与 milvus_examples 共用同一实例）
docker run -d --name milvus-standalone \
  -p 19530:19530 \
  -p 9091:9091 \
  milvusdb/milvus:latest \
  standalone

# 验证运行
docker ps | grep milvus

# 查看日志
docker logs milvus-standalone
```

**注意**: 如果你已经为学习 Milvus 启动了服务，无需重复启动，mem0 和 milvus_examples 可以共用同一个 Milvus 实例。

#### 2. 安装 Python 依赖

```bash
# 激活虚拟环境
cd /Users/wangyubj15/py-project/agent-learn
source .venv/bin/activate

# 安装 mem0
cd mem0_examples
pip install -r requirements.txt
```

#### 3. 配置环境变量

创建 `.env` 文件：

```bash
# 复制模板
cp ../.env.example .env

# 编辑 .env
OPENAI_API_KEY=your_openai_api_key_here
```

或者使用其他 LLM 提供商：

```bash
# Anthropic Claude
ANTHROPIC_API_KEY=your_key

# Google Gemini
GOOGLE_API_KEY=your_key

# Ollama（本地）
# 无需 API Key
```

#### 4. 验证安装

```bash
# 运行基础示例
python 01_basic_memory.py
```

如果看到 "✅ Memory 初始化成功"，说明安装成功！

### 可选安装

#### 图记忆功能（需要 Neo4j）

```bash
# 安装图记忆支持
pip install 'mem0ai[graph]'

# 启动 Neo4j
docker run -d --name neo4j \
  -p 7474:7474 \
  -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest
```

---

## 学习路线

### 阶段 1：基础操作（1天）

**目标**: 理解 mem0 的基本概念和 API

**学习内容**:
1. 运行 `01_basic_memory.py`
   - 初始化 Memory
   - 添加记忆
   - 搜索记忆
   - 更新/删除记忆

**练习任务**:
- 创建不同用户的记忆
- 尝试不同的搜索查询
- 修改记忆内容

**检查点**:
- ✅ 能独立创建和配置 Memory 对象
- ✅ 理解 user_id 的作用
- ✅ 能添加和检索记忆

### 阶段 2：实战应用（2-3天）

**目标**: 构建带记忆的聊天机器人

**学习内容**:
1. 运行 `02_chat_with_memory.py`
   - 多轮对话管理
   - 记忆检索和注入
   - 个性化回复生成

**练习任务**:
- 修改聊天机器人的角色
- 添加更多对话轮次
- 观察记忆如何影响回复

**检查点**:
- ✅ 能构建基础的记忆增强聊天机器人
- ✅ 理解记忆检索流程
- ✅ 能处理多轮对话

### 阶段 3：高级特性（3-5天）

**目标**: 掌握高级功能和优化

**学习内容**:
1. 运行 `03_advanced_features.py`
   - 元数据和过滤
   - 多层级记忆
   - 自定义类别
   - 复杂查询

**练习任务**:
- 设计自己的元数据结构
- 实现多 Agent 记忆隔离
- 使用复杂过滤条件

**检查点**:
- ✅ 能使用元数据组织记忆
- ✅ 理解多层级记忆的应用场景
- ✅ 能构建复杂的过滤查询

### 阶段 4：框架集成（5-7天）

**目标**: 集成到实际 Agent 系统

**学习内容**:
1. 运行 `04_agent_integration.py`
   - 记忆增强 Agent
   - 多 Agent 协作
   - LangChain 集成模式

**练习任务**:
- 为现有 Agent 添加记忆功能
- 实现多 Agent 记忆共享
- 与 LangGraph 集成

**检查点**:
- ✅ 能为 Agent 添加记忆层
- ✅ 能实现多 Agent 记忆管理
- ✅ 能与主流框架集成

---

## 示例代码详解

### 示例1：基础操作（01_basic_memory.py）

**核心流程**:

```python
# 1. 初始化
memory = Memory.from_config(config)

# 2. 添加记忆（从对话中自动提取）
messages = [
    {"role": "user", "content": "我喜欢吃意大利菜"},
    {"role": "assistant", "content": "记住了！"}
]
result = memory.add(messages, user_id="alice")
# 提取：Alice 喜欢意大利菜

# 3. 搜索记忆
results = memory.search(
    query="Alice 喜欢什么？",
    user_id="alice",
    limit=3
)
# 返回：Alice 喜欢意大利菜（语义匹配）

# 4. 获取所有记忆
all_memories = memory.get_all(user_id="alice")

# 5. 更新记忆
memory.update(
    memory_id="mem_xxx",
    data="Alice 喜欢吃意大利菜，尤其是披萨"
)

# 6. 删除记忆
memory.delete(memory_id="mem_xxx")
```

**关键知识点**:
- Memory 对象是核心接口
- 记忆自动从对话中提取
- user_id 用于隔离不同用户
- 搜索使用语义相似度

---

### 示例2：聊天机器人（02_chat_with_memory.py）

**核心流程**:

```python
class ChatbotWithMemory:
    def chat(self, user_message: str) -> str:
        # 1. 检索相关记忆
        memories = self.memory.search(
            query=user_message,
            user_id=self.user_id,
            limit=5
        )

        # 2. 构建上下文
        context = "\n".join(m["memory"] for m in memories["results"])

        # 3. 生成回复（注入记忆）
        system_prompt = f"用户历史信息:\n{context}"
        response = llm.generate(system_prompt + user_message)

        # 4. 保存新记忆
        self.memory.add([
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": response}
        ], user_id=self.user_id)

        return response
```

**工作原理**:

```
用户输入 → 检索记忆 → 注入上下文 → LLM 生成 → 保存记忆 → 返回结果
   ↑                                                        ↓
   └──────────────────── 下次对话 ─────────────────────────┘
```

**价值**:
- 持久化对话上下文
- 个性化回复
- Token 使用优化

---

### 示例3：高级特性（03_advanced_features.py）

**元数据过滤**:

```python
# 添加元数据
memory.add(
    messages,
    user_id="alice",
    metadata={
        "category": "work",
        "priority": 8,
        "project": "ecommerce"
    }
)

# 过滤搜索
results = memory.search(
    query="项目",
    user_id="alice",
    filters={
        "AND": [
            {"category": "work"},
            {"priority": {"gte": 8}}
        ]
    }
)
```

**多层级隔离**:

```python
# 同时指定多个层级
memory.add(
    messages,
    user_id="alice",        # 用户层
    agent_id="planner",     # Agent 层
    run_id="session_001"    # 会话层
)

# 精确检索
results = memory.search(
    query="任务",
    user_id="alice",
    agent_id="planner"
)
```

**应用场景**:
- 企业级多租户系统
- 复杂的 Agent 协作
- 细粒度的记忆管理

---

### 示例4：Agent 集成（04_agent_integration.py）

**记忆增强 Agent**:

```python
class MemoryEnhancedAgent:
    def execute(self, task: str, user_id: str) -> str:
        # 1. 检索 Agent 和用户的记忆
        agent_memories = self.memory.search(
            query=task,
            agent_id=self.agent_id
        )
        user_memories = self.memory.search(
            query=task,
            user_id=user_id
        )

        # 2. 组合上下文
        context = combine(agent_memories, user_memories)

        # 3. 执行任务
        result = self.llm.generate(context + task)

        # 4. 保存执行记忆
        self.memory.add(
            execution_record,
            agent_id=self.agent_id,
            user_id=user_id
        )

        return result
```

**多 Agent 协作**:

```python
# 共享 Memory 实例
system = MultiAgentSystem()
system.register_agent("researcher", "研究专家")
system.register_agent("planner", "规划专家")
system.register_agent("executor", "执行专家")

# 协作执行任务
results = system.coordinate_task(
    task="设计推荐系统",
    user_id="product_manager",
    workflow=["researcher", "planner", "executor"]
)

# 每个 Agent 都能访问：
# - 自己的历史记忆（agent_id）
# - 用户的背景信息（user_id）
# - 其他 Agent 的公共记忆
```

---

## 最佳实践

### 1. 配置优化

#### LLM 配置

```python
# ✅ 推荐：低温度保证提取稳定性
config = {
    "llm": {
        "provider": "openai",
        "config": {
            "model": "gpt-4o-mini",
            "temperature": 0.2  # 记忆提取用低温度
        }
    }
}

# ❌ 避免：高温度导致提取不稳定
temperature = 0.8  # 不推荐
```

#### 向量数据库配置

```python
# ✅ 推荐：使用明确的集合名
config = {
    "vector_store": {
        "provider": "milvus",
        "config": {
            "collection_name": "my_app_memories",  # 明确命名
            "host": "localhost",
            "port": 19530
        }
    }
}

# ❌ 避免：使用默认配置（可能冲突）
config = {}  # 不推荐
```

### 2. 记忆管理策略

#### 选择性存储

```python
# ✅ 只存储有价值的信息
valuable_messages = [
    {"role": "user", "content": "我的生日是 5月20日"},
    {"role": "assistant", "content": "已记录"}
]
memory.add(valuable_messages, user_id="alice")

# ❌ 避免存储无意义的闲聊
trivial_messages = [
    {"role": "user", "content": "嗯"},
    {"role": "assistant", "content": "好的"}
]
# 不要存储
```

#### 记忆更新而非重复

```python
# ✅ 更新已有记忆
memory.update(
    memory_id="existing_mem",
    data="Alice 现在住在上海"  # 更新地址
)

# ❌ 避免：重复添加导致冗余
memory.add([...], user_id="alice")  # 又添加一条地址
```

#### 定期清理

```python
# 删除过期记忆
old_memories = memory.search(
    query="",
    user_id="alice",
    filters={"date": {"lt": "2023-01-01"}}
)

for mem in old_memories['results']:
    memory.delete(memory_id=mem['id'])
```

### 3. 搜索优化

#### 合理的 limit 值

```python
# ✅ 推荐：3-5 条通常足够
results = memory.search(query="...", limit=3)

# ❌ 避免：过多结果增加延迟和成本
results = memory.search(query="...", limit=50)  # 太多
```

#### 使用过滤缩小范围

```python
# ✅ 先用过滤器缩小范围
results = memory.search(
    query="任务",
    user_id="alice",
    filters={"category": "work"},  # 只搜索工作相关
    limit=3
)

# ❌ 搜索所有再手动过滤
all_results = memory.search(query="任务", limit=50)
# 手动过滤... 效率低
```

### 4. 元数据设计

#### 标准化元数据结构

```python
# ✅ 推荐：统一的元数据结构
standard_metadata = {
    "category": str,      # 类别
    "priority": int,      # 优先级 1-10
    "date": str,          # ISO 格式日期
    "tags": List[str],    # 标签数组
    "status": str         # 状态
}

# ❌ 避免：随意的元数据字段
random_metadata = {
    "abc": 123,
    "xyz": "???",
    # 没有统一标准
}
```

#### 使用枚举值

```python
# ✅ 预定义的值
CATEGORIES = ["work", "personal", "learning"]
STATUSES = ["pending", "in_progress", "completed"]

metadata = {
    "category": "work",       # 来自 CATEGORIES
    "status": "completed"     # 来自 STATUSES
}

# ❌ 自由文本导致过滤困难
metadata = {
    "category": "工作相关的事情",  # 难以过滤
    "status": "已经做完了"        # 难以过滤
}
```

### 5. 性能优化

#### 批量操作

```python
# ✅ 批量添加（如果支持）
for conversation in conversations:
    memory.add(conversation, user_id="alice")

# 如果操作很多，考虑异步
from mem0 import AsyncMemory
async_memory = AsyncMemory()
await async_memory.add(messages, user_id="alice")
```

#### 缓存策略

```python
# 缓存频繁访问的记忆
class CachedMemory:
    def __init__(self):
        self.memory = Memory()
        self.cache = {}

    def search_cached(self, query: str, user_id: str):
        cache_key = f"{user_id}:{query}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        results = self.memory.search(query, user_id=user_id)
        self.cache[cache_key] = results
        return results
```

### 6. 错误处理

```python
# ✅ 推荐：完整的错误处理
try:
    result = memory.add(messages, user_id="alice")
except ConnectionError:
    print("数据库连接失败")
    # 重试或降级处理
except Exception as e:
    print(f"未知错误: {e}")
    # 记录日志
```

### 7. 成本控制

#### Token 优化

```python
# ✅ 只检索必要的记忆
results = memory.search(query="...", limit=3)  # 节省 90% tokens

# ❌ 传递完整对话历史
messages = history[-50:]  # 浪费 tokens
```

#### 使用本地模型

```python
# 使用 Ollama（本地，免费）
config = {
    "llm": {
        "provider": "ollama",
        "config": {
            "model": "llama2",
            "ollama_base_url": "http://localhost:11434"
        }
    },
    "embedder": {
        "provider": "ollama",
        "config": {
            "model": "nomic-embed-text"
        }
    }
}
```

---

## 常见问题

### Q1: Mem0 和 LangChain Memory 有什么区别？

**A**:

| 特性 | Mem0 | LangChain Memory |
|------|------|------------------|
| 持久化 | ✅ 向量数据库 | ⚠️ 需要额外配置 |
| 语义检索 | ✅ 内置 | ❌ 有限支持 |
| 多用户 | ✅ 原生支持 | ⚠️ 需要手动管理 |
| 自动提取 | ✅ LLM 自动提取 | ❌ 需要手动保存 |
| Token 优化 | ✅ 90% 节省 | ❌ 传完整历史 |

**选择建议**:
- 生产级应用：Mem0
- 简单原型：LangChain Memory
- 需要语义检索：Mem0
- 多用户系统：Mem0

### Q2: 如何选择向量数据库？

**A**: Mem0 支持 19+ 向量数据库

**推荐配置**:

```python
# 本项目使用 - Milvus（高性能、可扩展，与 milvus_examples 共用）
"vector_store": {
    "provider": "milvus",
    "config": {
        "host": "localhost",
        "port": 19530,
        "collection_name": "memories"
    }
}

# 其他选择 - Qdrant（轻量、易用）
"vector_store": {"provider": "qdrant"}

# 生产环境 - Pinecone（托管、高可用）
"vector_store": {"provider": "pinecone"}

# 已有基础设施 - Chroma
"vector_store": {"provider": "chroma"}
```

**选择因素**:
- 数据规模
- 部署方式（自托管 vs 托管）
- 性能要求
- 成本预算

### Q3: 记忆会自动提取什么信息？

**A**: Mem0 使用 LLM 提取关键信息

**会提取**:
```python
输入: "我叫 Alice，30岁，是软件工程师，喜欢 Python 和 Go"

提取:
- 用户名字是 Alice
- 用户年龄 30 岁
- 用户职业是软件工程师
- 用户擅长 Python
- 用户擅长 Go
```

**不会提取**:
```python
输入: "嗯"、"好的"、"谢谢"
提取: （空，无实质信息）
```

**控制提取**:
```python
# 关闭自动推理，直接存储
memory.add(messages, user_id="alice", infer=False)
```

### Q4: 如何处理敏感信息？

**A**: 安全建议

**1. 自托管部署**
```python
# 使用自己的基础设施
config = {
    "vector_store": {
        "provider": "milvus",
        "config": {
            "host": "your-private-server",  # 私有部署
            "port": 19530
        }
    },
    "llm": {
        "provider": "ollama",  # 本地模型
        "config": {"model": "llama2"}
    }
}
```

**2. 过滤敏感数据**
```python
def sanitize_message(message: str) -> str:
    # 移除敏感信息
    import re
    # 移除身份证号
    message = re.sub(r'\d{17}[\dX]', '[身份证号]', message)
    # 移除手机号
    message = re.sub(r'1[3-9]\d{9}', '[手机号]', message)
    return message

sanitized = sanitize_message(user_input)
memory.add([{"role": "user", "content": sanitized}], user_id="alice")
```

**3. 记忆加密（自实现）**
```python
from cryptography.fernet import Fernet

class EncryptedMemory:
    def __init__(self):
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)
        self.memory = Memory()

    def add_encrypted(self, messages, user_id):
        # 加密内容
        encrypted_messages = [
            {
                "role": m["role"],
                "content": self.cipher.encrypt(m["content"].encode()).decode()
            }
            for m in messages
        ]
        return self.memory.add(encrypted_messages, user_id=user_id)
```

### Q5: 记忆会无限增长吗？

**A**: 需要主动管理

**策略 1: 定期清理**
```python
# 删除旧记忆
import datetime

cutoff_date = (datetime.datetime.now() - datetime.timedelta(days=90)).isoformat()

old_memories = memory.search(
    query="",
    user_id="alice",
    filters={"date": {"lt": cutoff_date}},
    limit=1000
)

for mem in old_memories['results']:
    memory.delete(memory_id=mem['id'])
```

**策略 2: 优先级管理**
```python
# 只保留高优先级记忆
low_priority = memory.search(
    query="",
    user_id="alice",
    filters={"priority": {"lt": 5}},
    limit=1000
)

for mem in low_priority['results']:
    memory.delete(memory_id=mem['id'])
```

**策略 3: 记忆归档**
```python
# 导出旧记忆到归档存储
archived_memories = memory.get_all(user_id="alice")
save_to_archive(archived_memories)  # 保存到便宜的存储
memory.delete_all(user_id="alice")  # 清空活跃记忆
```

### Q6: 如何提高搜索准确性？

**A**: 多种优化方法

**1. 使用更好的 Embedding 模型**
```python
config = {
    "embedder": {
        "provider": "openai",
        "config": {
            "model": "text-embedding-3-large"  # 更强的模型
        }
    }
}
```

**2. 增加检索数量**
```python
# 检索更多候选，让 LLM 筛选
results = memory.search(query="...", limit=10)  # 增加到 10
```

**3. 使用 Reranker（重排序）**
```python
config = {
    "reranker": {
        "provider": "cohere",
        "config": {
            "model": "rerank-english-v3.0",
            "api_key": "your-key"
        }
    }
}

# 搜索时启用
results = memory.search(query="...", rerank=True)
```

**4. 结合元数据过滤**
```python
# 先用元数据缩小范围，再语义搜索
results = memory.search(
    query="任务",
    user_id="alice",
    filters={"category": "work"},  # 先过滤类别
    limit=5
)
```

### Q7: 多租户系统如何隔离记忆？

**A**: 使用组织级 ID

```python
# 方案 1: 使用 org_id + user_id
memory.add(
    messages,
    org_id="company_a",    # 组织级隔离
    user_id="alice"        # 用户级隔离
)

# 方案 2: 使用不同的 collection
def get_memory_for_org(org_id: str) -> Memory:
    config = {
        "vector_store": {
            "config": {
                "collection_name": f"memories_{org_id}"  # 每个组织独立集合
            }
        }
    }
    return Memory.from_config(config)

# 方案 3: 在元数据中管理
memory.add(
    messages,
    user_id="alice",
    metadata={"org_id": "company_a", "tenant_id": "tenant_1"}
)
```

### Q8: 如何调试记忆提取？

**A**: 查看提取结果

```python
# 添加记忆时查看提取了什么
messages = [
    {"role": "user", "content": "我喜欢在周末爬山和摄影"},
    {"role": "assistant", "content": "很棒的爱好！"}
]

result = memory.add(messages, user_id="alice")

# 查看提取的记忆
print("提取的记忆：")
for mem in result['results']:
    print(f"- {mem['memory']}")
    # 输出：
    # - 用户喜欢在周末爬山
    # - 用户喜欢摄影

# 如果提取不符合预期，调整 LLM temperature 或使用 infer=False
```

---

## 性能基准

### Token 节省

| 方法 | Tokens | 成本（相对） |
|------|--------|--------------|
| 完整历史（50轮） | ~10,000 | 100% |
| Mem0（检索5条） | ~1,000 | 10% |
| **节省** | **90%** | **节省 90%** |

### 响应速度

| 方法 | 延迟 |
|------|------|
| 传输完整历史 | 2000ms |
| Mem0 检索注入 | 180ms |
| **提升** | **91% 更快** |

### 准确性

- 比 OpenAI Memory: **+26% 准确度**
- 比无记忆基线: **+45% 任务成功率**

---

## 总结

### Mem0 核心价值

1. **持久化上下文** - 跨会话保留记忆
2. **智能检索** - 语义搜索相关记忆
3. **大幅优化** - 90% token 节省，91% 更快
4. **易于集成** - 支持主流 AI 框架
5. **生产就绪** - 高性能、可扩展

### 学习要点

1. **理解记忆层级** - User、Agent、Session
2. **掌握配置** - LLM、向量数据库、Embedder
3. **实践应用** - 构建真实的记忆增强系统
4. **性能优化** - 元数据、过滤、批量操作

### 下一步行动

1. ✅ 运行所有示例（01-04）
2. ✅ 集成到你的 Agent 项目
3. ✅ 尝试不同的 LLM 和向量数据库
4. ✅ 阅读官方文档深入学习

---

## 参考资源

- [Mem0 官方文档](https://docs.mem0.ai/)
- [GitHub 仓库](https://github.com/mem0ai/mem0)
- [API 参考](https://docs.mem0.ai/api-reference)
- [Discord 社区](https://mem0.ai/discord)
- [示例代码](https://github.com/mem0ai/mem0/tree/main/examples)

---

**开始你的 Mem0 学习之旅吧！** 🚀
