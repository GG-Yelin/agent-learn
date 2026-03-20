# AI Agent 学习项目

一个用于学习各种 AI Agent 框架的项目。

## 📁 项目结构

```
agent-learn/
├── .venv/                    # 虚拟环境
├── langgraph_examples/       # LangGraph 框架学习示例
│   ├── 01_simple_graph.py
│   ├── 02_conditional_graph.py
│   ├── ...
│   └── LANGGRAPH_LEARNING_GUIDE.md
├── milvus_examples/          # Milvus 向量数据库学习示例
│   ├── 01_basic_operations.py
│   ├── 02_text_search.py
│   ├── 03_advanced_features.py
│   ├── 04_knowledge_base_rag.py
│   └── MILVUS_LEARNING_GUIDE.md
├── mem0_examples/            # Mem0 记忆系统学习示例
│   ├── 01_basic_memory.py
│   ├── 02_chat_with_memory.py
│   ├── 03_advanced_features.py
│   ├── 04_agent_integration.py
│   └── MEM0_LEARNING_GUIDE.md
├── requirements.txt          # Python 依赖
├── .env.example             # 环境变量模板
└── README.md                # 本文件
```

## 🎯 支持的框架

### ✅ 已完成

- **LangGraph** - 用于构建有状态的多步骤 Agent 应用
  - 📂 示例目录：`langgraph_examples/`
  - 📚 学习指南：`langgraph_examples/LANGGRAPH_LEARNING_GUIDE.md`
  - 🎓 难度：入门到进阶

- **Milvus** - 高性能向量数据库
  - 📂 示例目录：`milvus_examples/`
  - 📚 学习指南：`milvus_examples/MILVUS_LEARNING_GUIDE.md`
  - 🎓 难度：入门到进阶
  - 💡 应用：语义搜索、推荐系统、问答系统（RAG）

- **Mem0** - 智能记忆层
  - 📂 示例目录：`mem0_examples/`
  - 📚 学习指南：`mem0_examples/MEM0_LEARNING_GUIDE.md`
  - 🎓 难度：入门到进阶
  - 💡 应用：持久化上下文、个性化对话、多 Agent 记忆

### 🚧 计划中

你可以继续添加其他 AI 框架的学习示例：

- **AutoGen** - 微软的多 Agent 对话框架
- **CrewAI** - Agent 团队协作框架
- **LlamaIndex** - 数据索引和检索增强生成
- **Semantic Kernel** - 微软的 AI 编排框架
- **Haystack** - 端到端 NLP 框架
- ... 更多框架

## 🚀 快速开始

### 1. 激活虚拟环境

```bash
source .venv/bin/activate
```

### 2. 学习 LangGraph

```bash
cd langgraph_examples
python 01_simple_graph.py
```

### 3. 学习 Milvus

```bash
# 启动 Milvus 服务
docker run -d --name milvus-standalone -p 19530:19530 milvusdb/milvus:latest standalone

# 运行示例
cd milvus_examples
pip install -r requirements.txt
python 01_basic_operations.py
```

### 4. 学习 Mem0

```bash
# 使用已启动的 Milvus 服务（与 milvus_examples 共用）
# 如果还未启动 Milvus：
docker run -d --name milvus-standalone -p 19530:19530 milvusdb/milvus:latest standalone

# 配置环境变量
echo "OPENAI_API_KEY=sk-..." > .env

# 运行示例
cd mem0_examples
pip install -r requirements.txt
python 01_basic_memory.py
```

### 5. 添加新框架（示例）

```bash
# 创建新框架的学习目录
mkdir autogen_examples
cd autogen_examples

# 安装依赖
pip install pyautogen

# 创建示例
# ... 开始学习新框架
```

## 📚 学习建议

### 推荐学习顺序

1. **LangGraph** (已完成) ⭐ 推荐首选
   - 理解 Agent 的基本概念
   - 掌握状态管理和图结构
   - 学习多 Agent 协作

2. **Milvus** (已完成) ⭐ 推荐第二
   - 理解向量数据库原理
   - 掌握语义搜索技术
   - 学习 RAG（检索增强生成）

3. **Mem0** (已完成) ⭐ 推荐第三
   - 为 Agent 添加记忆能力
   - 理解持久化上下文管理
   - 学习多层级记忆系统

4. **AutoGen** (建议下一步)
   - 多 Agent 对话模式
   - 代码执行能力
   - 工具调用

5. **CrewAI** (进阶)
   - Agent 角色定义
   - 任务分配和协作
   - 实际应用场景

### 学习方法

- ✅ 每个框架创建独立目录
- ✅ 从简单示例开始
- ✅ 记录学习笔记
- ✅ 对比不同框架的特点

## 🛠️ 环境配置

### Python 版本
- Python 3.10+ (当前: 3.12.7)

### 虚拟环境
- 位置: `.venv/`
- 激活: `source .venv/bin/activate`

### 依赖管理
- 全局依赖: `requirements.txt`
- 框架特定依赖: 各框架目录下的 `requirements.txt`

## 📖 文档结构

每个框架的学习目录建议包含：

```
framework_examples/
├── README.md              # 框架介绍和快速开始
├── 01_basic.py           # 基础示例
├── 02_intermediate.py    # 进阶示例
├── 03_advanced.py        # 高级示例
├── LEARNING_GUIDE.md     # 详细学习指南
├── QUICK_REFERENCE.md    # 快速参考
└── requirements.txt      # 框架特定依赖
```

## 💡 使用技巧

### 1. 管理多个框架的依赖

```bash
# 为每个框架创建独立的 requirements.txt
langgraph_examples/requirements.txt
autogen_examples/requirements.txt
...

# 或者使用统一的 requirements.txt 分段管理
# requirements.txt
# LangGraph
langgraph==0.2.54
...

# AutoGen
pyautogen==0.2.0
...
```

### 2. 版本隔离（可选）

如果不同框架有依赖冲突，可以考虑：

```bash
# 为每个框架创建独立虚拟环境
python -m venv .venv_langgraph
python -m venv .venv_autogen
```

### 3. 统一配置

```bash
# .env 文件统一管理 API Keys
OPENAI_API_KEY=xxx
ANTHROPIC_API_KEY=xxx
...
```

## 🎓 学习资源

### LangGraph
- 📂 本地示例: `langgraph_examples/`
- 📖 官方文档: https://langchain-ai.github.io/langgraph/
- 💬 社区: Discord

### Milvus
- 📂 本地示例: `milvus_examples/`
- 📖 官方文档: https://milvus.io/docs
- 💬 社区: Discord

### Mem0
- 📂 本地示例: `mem0_examples/`
- 📖 官方文档: https://docs.mem0.ai/
- 💬 社区: Discord

### 其他框架（待添加）
- AutoGen: https://microsoft.github.io/autogen/
- CrewAI: https://www.crewai.com/
- LlamaIndex: https://www.llamaindex.ai/

## 🤝 贡献

这是个人学习项目，你可以：
- 添加新框架的学习示例
- 改进现有示例
- 分享学习笔记
- 对比不同框架

## 📝 笔记

### 框架对比（逐步完善）

| 框架 | 类型 | 优势 | 适用场景 | 学习曲线 |
|------|------|------|----------|----------|
| LangGraph | Agent框架 | 状态管理好，灵活性高 | 复杂工作流、多步骤任务 | ⭐⭐⭐ |
| Milvus | 向量数据库 | 高性能、可扩展 | 语义搜索、RAG、推荐系统 | ⭐⭐⭐ |
| Mem0 | 记忆系统 | 持久化上下文、智能检索 | 个性化对话、多Agent记忆 | ⭐⭐ |
| AutoGen | Agent框架 | 对话式交互强 | 多 Agent 对话 | ⭐⭐ |
| CrewAI | Agent框架 | 角色定义清晰 | 团队协作 | ⭐⭐ |

### 技术栈组合建议

**完整的 AI Agent 系统**：
```
LangGraph（工作流） + Milvus（知识库） + Mem0（记忆） = 生产级 AI Agent
```

- **LangGraph**: 负责 Agent 的逻辑和工作流
- **Milvus**: 存储领域知识，实现 RAG
- **Mem0**: 管理用户偏好和对话上下文

---

## 🎯 快速导航

**开始学习**:
- LangGraph: `cd langgraph_examples`
- Milvus: `cd milvus_examples`
- Mem0: `cd mem0_examples`

**添加新框架**: `mkdir <framework>_examples`

## 🌟 推荐学习路径

### 路径1: AI Agent 开发者
```
LangGraph → Mem0 → (集成实战项目)
```
适合：想构建智能 Agent 系统的开发者

### 路径2: AI 应用全栈
```
LangGraph → Milvus → Mem0 → (完整 AI 应用)
```
适合：想全面掌握 AI 技术栈的学习者

### 路径3: 向量搜索专家
```
Milvus → Mem0 → LangGraph
```
适合：专注搜索和检索的开发者
