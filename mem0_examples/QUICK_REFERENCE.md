# Mem0 快速参考

## 🎯 基本操作速查

### 初始化

```python
from mem0 import Memory

# 默认配置（OpenAI + Milvus）
memory = Memory()

# 自定义配置
config = {
    "vector_store": {
        "provider": "milvus",
        "config": {
            "collection_name": "my_memories",
            "host": "localhost",
            "port": 19530
        }
    },
    "llm": {
        "provider": "openai",
        "config": {
            "model": "gpt-4o-mini",
            "temperature": 0.2
        }
    }
}
memory = Memory.from_config(config)
```

---

### 添加记忆

```python
# 基础添加
messages = [
    {"role": "user", "content": "我喜欢喝咖啡"},
    {"role": "assistant", "content": "记住了！"}
]
result = memory.add(messages, user_id="alice")

# 添加元数据
memory.add(
    messages,
    user_id="alice",
    metadata={
        "category": "preference",
        "priority": 8,
        "date": "2024-03-20"
    }
)

# 多层级
memory.add(
    messages,
    user_id="alice",
    agent_id="assistant",
    run_id="session_001"
)
```

---

### 搜索记忆

```python
# 基础搜索
results = memory.search(
    query="Alice 喜欢什么？",
    user_id="alice",
    limit=3
)

# 带过滤
results = memory.search(
    query="任务",
    user_id="alice",
    filters={"category": "work"}
)

# 多层级搜索
results = memory.search(
    query="配置",
    agent_id="search_agent"
)

# 遍历结果
for result in results["results"]:
    print(result["memory"])      # 记忆内容
    print(result["id"])           # 记忆ID
    print(result["score"])        # 相似度分数
    print(result["metadata"])     # 元数据
```

---

### 获取所有记忆

```python
# 获取用户所有记忆
all_memories = memory.get_all(user_id="alice")

# 获取 Agent 所有记忆
all_memories = memory.get_all(agent_id="assistant")

# 遍历
for mem in all_memories["results"]:
    print(mem["memory"])
    print(mem["id"])
```

---

### 更新记忆

```python
memory.update(
    memory_id="mem_01JF8ZS4Y0R0SPM13R5R6H32CJ",
    data="Alice 喜欢喝拿铁咖啡（更新后的内容）"
)
```

---

### 删除记忆

```python
# 删除单条
memory.delete(memory_id="mem_xxx")

# 删除用户所有记忆
memory.delete_all(user_id="alice")

# 删除 Agent 所有记忆
memory.delete_all(agent_id="assistant")
```

---

## 🔍 过滤语法

### 基础过滤

```python
# 等于
filters = {"category": "work"}

# 大于
filters = {"priority": {"gt": 5}}

# 大于等于
filters = {"priority": {"gte": 8}}

# 小于
filters = {"date": {"lt": "2024-01-01"}}

# 小于等于
filters = {"score": {"lte": 0.9}}
```

---

### 复合过滤

```python
# AND - 所有条件都满足
filters = {
    "AND": [
        {"category": "work"},
        {"priority": {"gte": 8}}
    ]
}

# OR - 任一条件满足
filters = {
    "OR": [
        {"category": "work"},
        {"category": "learning"}
    ]
}

# NOT - 排除条件
filters = {
    "NOT": {"category": "archived"}
}

# 嵌套复杂条件
filters = {
    "AND": [
        {"category": "work"},
        {
            "OR": [
                {"priority": {"gte": 8}},
                {"status": "urgent"}
            ]
        }
    ]
}
```

---

## 📊 配置选项

### 支持的 LLM 提供商

```python
# OpenAI
"llm": {
    "provider": "openai",
    "config": {"model": "gpt-4o-mini"}
}

# Anthropic Claude
"llm": {
    "provider": "anthropic",
    "config": {"model": "claude-3-5-sonnet-20241022"}
}

# Google Gemini
"llm": {
    "provider": "google_ai",
    "config": {"model": "gemini-2.0-flash-exp"}
}

# Ollama（本地）
"llm": {
    "provider": "ollama",
    "config": {
        "model": "llama2",
        "ollama_base_url": "http://localhost:11434"
    }
}

# AWS Bedrock
"llm": {
    "provider": "aws_bedrock",
    "config": {"model": "anthropic.claude-v2"}
}
```

---

### 支持的向量数据库

```python
# Milvus（推荐，本项目使用）
"vector_store": {
    "provider": "milvus",
    "config": {
        "host": "localhost",
        "port": 19530,
        "collection_name": "memories"
    }
}

# Qdrant（轻量级）
"vector_store": {
    "provider": "qdrant",
    "config": {
        "host": "localhost",
        "port": 6333,
        "collection_name": "memories"
    }
}

# Pinecone（托管）
"vector_store": {
    "provider": "pinecone",
    "config": {
        "api_key": "your-key",
        "index_name": "memories"
    }
}

# Chroma（轻量）
"vector_store": {
    "provider": "chroma",
    "config": {
        "path": "./chroma_db"
    }
}
```

---

### 支持的 Embedder

```python
# OpenAI
"embedder": {
    "provider": "openai",
    "config": {"model": "text-embedding-3-small"}
}

# Ollama（本地）
"embedder": {
    "provider": "ollama",
    "config": {"model": "nomic-embed-text"}
}

# Hugging Face
"embedder": {
    "provider": "huggingface",
    "config": {"model": "sentence-transformers/all-MiniLM-L6-v2"}
}

# Vertex AI
"embedder": {
    "provider": "vertexai",
    "config": {"model": "text-embedding-004"}
}
```

---

## 🎨 使用模式

### 模式 1: 聊天机器人

```python
def chat(user_message: str, user_id: str) -> str:
    # 1. 检索记忆
    memories = memory.search(query=user_message, user_id=user_id, limit=5)
    context = "\n".join(m["memory"] for m in memories["results"])

    # 2. 生成回复
    prompt = f"上下文:\n{context}\n\n用户: {user_message}"
    response = llm.generate(prompt)

    # 3. 保存记忆
    memory.add([
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": response}
    ], user_id=user_id)

    return response
```

---

### 模式 2: Agent 增强

```python
class MemoryEnhancedAgent:
    def execute(self, task: str, user_id: str):
        # 检索 Agent 配置和用户上下文
        agent_mem = memory.search(query=task, agent_id=self.id, limit=3)
        user_mem = memory.search(query=task, user_id=user_id, limit=3)

        # 执行任务
        result = self.run(task, context=agent_mem + user_mem)

        # 保存执行记录
        memory.add(
            execution_record,
            agent_id=self.id,
            user_id=user_id
        )
        return result
```

---

### 模式 3: 多 Agent 协作

```python
# 共享 Memory 实例
shared_memory = Memory()

agent1 = Agent("researcher", memory=shared_memory)
agent2 = Agent("planner", memory=shared_memory)
agent3 = Agent("executor", memory=shared_memory)

# Agent1 的发现可被 Agent2 使用
agent1.execute("研究市场", user_id="pm")
agent2.execute("制定计划", user_id="pm")  # 能看到 agent1 的研究结果
```

---

### 模式 4: 会话管理

```python
# 开始新会话
session_id = "session_001"

memory.add(
    messages,
    user_id="alice",
    run_id=session_id
)

# 在会话内检索
session_memories = memory.search(
    query="讨论了什么？",
    user_id="alice",
    run_id=session_id
)

# 结束会话时，可选择性清理
memory.delete_all(run_id=session_id)
```

---

## ⚙️ 高级配置

### 自定义类别

```python
config = {
    "custom_categories": [
        {
            "name": "customer_preferences",
            "instruction": "提取客户偏好、购买习惯"
        },
        {
            "name": "technical_decisions",
            "instruction": "提取技术选型、架构决策"
        }
    ]
}

memory = Memory.from_config(config)

# 记忆会自动分类到对应类别
memory.add(messages, user_id="alice")
```

---

### 图记忆配置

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
memory.add(
    messages,
    user_id="alice",
    metadata={"enable_graph": True}
)
```

---

### Reranker 配置

```python
config = {
    "reranker": {
        "provider": "cohere",
        "config": {
            "model": "rerank-english-v3.0",
            "api_key": "your-key",
            "top_k": 10  # 重排序前取多少候选
        }
    }
}

# 搜索时启用
results = memory.search(query="...", rerank=True)
```

---

## ❗ 常见错误

### 1. 连接失败

```python
# ❌ 错误
memory = Memory()  # Milvus 未启动

# ✅ 正确
# 1. 先启动 Milvus
docker run -d -p 19530:19530 milvusdb/milvus:latest standalone

# 2. 再初始化
memory = Memory()
```

---

### 2. API Key 未设置

```python
# ❌ 错误
memory = Memory()  # OPENAI_API_KEY 未设置

# ✅ 正确
import os
os.environ["OPENAI_API_KEY"] = "sk-..."
memory = Memory()

# 或使用 .env 文件
from dotenv import load_dotenv
load_dotenv()
```

---

### 3. 记忆未提取

```python
# ❌ 问题：对话内容太简单
messages = [
    {"role": "user", "content": "好的"},
    {"role": "assistant", "content": "嗯"}
]
result = memory.add(messages, user_id="alice")
# result["results"] 可能为空

# ✅ 确保对话有实质内容
messages = [
    {"role": "user", "content": "我喜欢在周末去爬山"},
    {"role": "assistant", "content": "很棒的户外爱好！"}
]
result = memory.add(messages, user_id="alice")
# 能提取：用户喜欢周末爬山
```

---

### 4. 搜索无结果

```python
# ❌ 问题：user_id 不匹配
memory.add(messages, user_id="alice")
results = memory.search(query="...", user_id="bob")  # 搜不到

# ✅ 确保 user_id 一致
memory.add(messages, user_id="alice")
results = memory.search(query="...", user_id="alice")
```

---

## 💡 最佳实践清单

### 配置
- ✅ 使用明确的 collection_name
- ✅ LLM temperature 设置 0.2（记忆提取）
- ✅ 合理的 embedding 模型维度
- ✅ 配置文件统一管理

### 记忆管理
- ✅ 始终指定 user_id 或 agent_id
- ✅ 使用元数据分类和标注
- ✅ 定期清理过期记忆
- ✅ 更新而非重复添加

### 搜索优化
- ✅ limit 设置 3-5 通常足够
- ✅ 使用过滤器缩小搜索范围
- ✅ 考虑使用 reranker 提高准确性
- ✅ 缓存频繁访问的记忆

### 成本控制
- ✅ 只检索必要的记忆（不是全部）
- ✅ 考虑使用本地模型（Ollama）
- ✅ 批量操作而非逐条
- ✅ 合理设置记忆保留期

### 错误处理
- ✅ 捕获连接异常
- ✅ 验证 API Key
- ✅ 处理空结果
- ✅ 记录错误日志

---

## 🔧 实用代码片段

### 带记忆的对话函数

```python
def chat_with_memory(user_message: str, user_id: str) -> str:
    # 检索
    memories = memory.search(query=user_message, user_id=user_id, limit=3)
    context = "\n".join(m["memory"] for m in memories["results"])

    # 生成
    response = llm.generate(f"上下文:\n{context}\n\n问题: {user_message}")

    # 保存
    memory.add([
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": response}
    ], user_id=user_id)

    return response
```

---

### 记忆管理工具函数

```python
def cleanup_old_memories(user_id: str, days: int = 90):
    """清理超过指定天数的记忆"""
    import datetime
    cutoff = (datetime.datetime.now() - datetime.timedelta(days=days)).isoformat()

    old_memories = memory.search(
        query="",
        user_id=user_id,
        filters={"date": {"lt": cutoff}},
        limit=1000
    )

    for mem in old_memories["results"]:
        memory.delete(memory_id=mem["id"])

    return len(old_memories["results"])
```

---

### 记忆统计

```python
def get_memory_stats(user_id: str) -> dict:
    """获取记忆统计信息"""
    all_memories = memory.get_all(user_id=user_id)

    stats = {
        "total": len(all_memories["results"]),
        "by_category": {}
    }

    for mem in all_memories["results"]:
        category = mem.get("metadata", {}).get("category", "uncategorized")
        stats["by_category"][category] = stats["by_category"].get(category, 0) + 1

    return stats
```

---

### 记忆导出

```python
def export_memories(user_id: str, output_file: str):
    """导出用户记忆到 JSON 文件"""
    import json

    all_memories = memory.get_all(user_id=user_id)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_memories, f, ensure_ascii=False, indent=2)

    return len(all_memories["results"])
```

---

## 📚 更多信息

- 完整教程：`MEM0_LEARNING_GUIDE.md`
- 示例代码：`01_basic_memory.py`
- 官方文档：https://docs.mem0.ai/
- GitHub：https://github.com/mem0ai/mem0

---

## 🚀 快速开始

```bash
# 1. 启动 Milvus（如果还未启动）
docker run -d -p 19530:19530 milvusdb/milvus:latest standalone

# 2. 设置 API Key
export OPENAI_API_KEY="sk-..."

# 3. 运行示例
python 01_basic_memory.py
```

---

## 💡 提示

- 首次运行会下载 embedding 模型
- 记忆提取依赖 LLM 质量
- 建议按顺序学习示例（01 → 02 → 03 → 04）
- 遇到问题查看 Learning Guide 的 FAQ
