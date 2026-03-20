# LangGraph 学习示例

这个文件夹包含 LangGraph 框架的所有学习示例和文档。

## 📁 目录结构

```
langgraph_examples/
├── README.md                         # 本文件
├── 01_simple_graph.py               # 示例1: 简单线性图
├── 02_conditional_graph.py          # 示例2: 条件分支图
├── 03_agent_with_tools.py           # 示例3: Agent 与工具
├── 04_multi_agent_collaboration.py  # 示例4: 多 Agent 协作
├── 05_real_llm_agent.py             # 示例5: 真实 LLM Agent
├── graph_structure_explained.py     # 图结构深度讲解
├── LANGGRAPH_LEARNING_GUIDE.md     # 完整学习指南 ⭐
├── QUICK_REFERENCE.md              # 快速参考手册
└── PROJECT_SUMMARY.md              # 项目总结
```

## 🚀 快速开始

### 1. 确保虚拟环境已激活

```bash
cd /Users/wangyubj15/py-project/agent-learn
source .venv/bin/activate
```

### 2. 运行示例

```bash
# 进入 LangGraph 示例目录
cd langgraph_examples

# 运行示例（按顺序）
python 01_simple_graph.py
python 02_conditional_graph.py
python 03_agent_with_tools.py
python 04_multi_agent_collaboration.py
python graph_structure_explained.py

# 示例5需要配置 API Key
python 05_real_llm_agent.py
```

## 📚 学习路径

### 第一步：快速入门（30分钟）
```bash
# 1. 阅读快速参考
cat QUICK_REFERENCE.md

# 2. 运行基础示例
python 01_simple_graph.py
python graph_structure_explained.py
```

### 第二步：系统学习（1-2小时）
```bash
# 阅读完整学习指南
cat LANGGRAPH_LEARNING_GUIDE.md

# 按顺序运行所有示例
python 02_conditional_graph.py
python 03_agent_with_tools.py
python 04_multi_agent_collaboration.py
```

### 第三步：实战应用（自定进度）
```bash
# 配置 API Key
cp ../.env.example ../.env
# 编辑 .env 文件

# 运行 LLM Agent
python 05_real_llm_agent.py
```

## 🎯 示例说明

| 示例 | 难度 | 时间 | 核心知识点 |
|------|------|------|-----------|
| 01_simple_graph.py | ⭐ | 10min | 状态、节点、边 |
| 02_conditional_graph.py | ⭐⭐ | 15min | 条件分支、路由 |
| 03_agent_with_tools.py | ⭐⭐⭐ | 20min | 工具调用、Agent |
| 04_multi_agent_collaboration.py | ⭐⭐⭐⭐ | 25min | 多 Agent 协作 |
| 05_real_llm_agent.py | ⭐⭐⭐⭐⭐ | 30min | LLM 集成 |
| graph_structure_explained.py | ⭐⭐⭐ | 30min | 图结构详解 |

## 📖 文档说明

- **LANGGRAPH_LEARNING_GUIDE.md** - 完整的学习指南，包含所有概念和最佳实践
- **QUICK_REFERENCE.md** - API 速查表，快速查找语法
- **PROJECT_SUMMARY.md** - 项目完成总结，了解整体内容

## 💡 提示

- 所有示例都有详细的代码注释
- 建议按顺序学习，难度递增
- 遇到问题查阅学习指南
- 示例5需要 OpenAI API Key 或兼容服务

## 🔗 相关资源

- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [LangChain 文档](https://python.langchain.com/)

---

**返回项目根目录**: `cd ..`
