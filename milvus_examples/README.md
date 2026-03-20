# Milvus 向量数据库学习示例

这个文件夹包含 Milvus 向量数据库的学习示例和文档。

## 📁 目录结构

```
milvus_examples/
├── README.md                      # 本文件
├── requirements.txt               # Python 依赖
├── 01_basic_operations.py         # 示例1: 基础操作
├── 02_text_search.py             # 示例2: 文本语义搜索
├── 03_advanced_features.py       # 示例3: 高级特性
├── 04_knowledge_base_rag.py      # 示例4: 知识库开发（RAG）
├── MILVUS_LEARNING_GUIDE.md      # 完整学习指南 ⭐
└── QUICK_REFERENCE.md            # 快速参考手册
```

## 🚀 快速开始

### 1. 安装 Milvus 服务

**使用 Docker（推荐）**：

```bash
# 拉取并启动 Milvus
docker run -d --name milvus-standalone \
  -p 19530:19530 \
  -p 9091:9091 \
  milvusdb/milvus:latest \
  standalone

# 验证运行状态
docker ps
```

### 2. 安装 Python 依赖

```bash
# 确保在项目虚拟环境中
cd /Users/wangyubj15/py-project/agent-learn
source .venv/bin/activate

# 安装依赖
cd milvus_examples
pip install -r requirements.txt
```

### 3. 运行示例

```bash
# 示例1: 基础操作
python 01_basic_operations.py

# 示例2: 文本搜索（需要下载模型，首次运行较慢）
python 02_text_search.py

# 示例3: 高级特性
python 03_advanced_features.py

# 示例4: 知识库开发（RAG）
python 04_knowledge_base_rag.py
```

## 🎯 示例说明

### 示例1: 基础操作（01_basic_operations.py）

**难度**: ⭐
**时间**: 10分钟
**学习目标**:
- 连接 Milvus 数据库
- 创建集合（Collection）
- 插入向量数据
- 创建索引
- 向量相似度搜索
- 根据 ID 查询

**运行前提**:
- Milvus 服务已启动

---

### 示例2: 文本语义搜索（02_text_search.py）

**难度**: ⭐⭐
**时间**: 20分钟
**学习目标**:
- 使用 SentenceTransformer 生成文本向量
- 实现语义搜索（不只是关键词匹配）
- 理解向量的实际应用

**运行前提**:
- 首次运行会下载模型（约200MB）
- 需要稳定的网络连接

**示例效果**:
```
查询: "如何学习编程"
结果:
  1. Python 入门教程
  2. Java 并发编程
  3. ...
```

---

### 示例3: 高级特性（03_advanced_features.py）

**难度**: ⭐⭐⭐
**时间**: 25分钟
**学习目标**:
- 分区（Partition）管理
- 标量字段过滤
- 混合搜索（向量 + 条件）
- 复杂查询

**应用场景**:
- 电商商品搜索（按类别、价格过滤）
- 文档检索（按时间、标签过滤）

---

### 示例4: 知识库开发（04_knowledge_base_rag.py）

**难度**: ⭐⭐⭐⭐
**时间**: 30分钟
**学习目标**:
- RAG（检索增强生成）完整流程
- 文档分块策略
- 知识库构建
- 语义检索和问答

**应用场景**:
- 企业知识库问答
- 技术文档助手
- 智能客服机器人
- 法律/医疗咨询系统

**核心流程**:
```
文档 → 分块 → 向量化 → 存储 → 检索 → 生成答案
```

**示例效果**:
```
问题: Python 有哪些基本数据类型？
检索: 找到最相关的文档片段
答案: 基于检索到的上下文生成答案（实际应用中集成 LLM）
```

---

## 📚 学习路径

### 第一步: 快速入门（30分钟）

1. **启动 Milvus 服务**
```bash
docker run -d --name milvus-standalone -p 19530:19530 milvusdb/milvus:latest standalone
```

2. **运行基础示例**
```bash
python 01_basic_operations.py
```

3. **阅读快速参考**
```bash
cat QUICK_REFERENCE.md
```

### 第二步: 深入学习（1-2小时）

1. **阅读完整学习指南**
```bash
cat MILVUS_LEARNING_GUIDE.md
```

2. **运行所有示例**
```bash
python 02_text_search.py
python 03_advanced_features.py
python 04_knowledge_base_rag.py
```

3. **尝试修改代码**
   - 改变向量维度
   - 尝试不同的索引类型
   - 调整搜索参数

### 第三步: 实战应用（自定进度）

**基于示例4构建真实应用**:
- 集成真实 LLM（OpenAI/Claude/本地模型）
- 实现多轮对话
- 添加文档上传功能
- 构建 Web API 接口

**其他实战项目**:
- 实现一个文档检索系统
- 构建商品推荐引擎
- 开发智能客服机器人

---

## 💡 核心概念

### 向量（Vector/Embedding）

向量是数据的数学表示，可以捕获语义信息：

```python
"Python 入门" -> [0.12, 0.34, ..., 0.78]  # 384维向量
"学习 Python" -> [0.15, 0.32, ..., 0.76]  # 相似的文本，向量也接近
```

### 相似度搜索

传统搜索：
```sql
SELECT * FROM docs WHERE title = 'Python入门'  -- 精确匹配
```

向量搜索：
```python
search("如何学习编程")
# 返回: Python入门、Java教程、编程指南... （语义相似）
```

### 索引

索引用于加速向量搜索，就像数据库的 B-Tree 索引：

- **FLAT**: 精确搜索，适合小数据集
- **IVF_FLAT**: 平衡精度和速度
- **HNSW**: 高精度，内存占用大

---

## 🔧 常见问题

### Q: Milvus 服务无法连接？

**A**: 检查：
```bash
# 1. 确认 Milvus 已启动
docker ps | grep milvus

# 2. 检查端口是否开放
netstat -an | grep 19530

# 3. 查看 Milvus 日志
docker logs milvus-standalone
```

### Q: 示例运行报错？

**A**: 常见原因：
1. Milvus 未启动
2. 依赖未安装完整
3. 向量维度不匹配
4. 集合未加载

解决方法：
```bash
# 重新安装依赖
pip install -r requirements.txt

# 重启 Milvus
docker restart milvus-standalone
```

### Q: 搜索结果不准确？

**A**: 调优建议：
1. 使用更好的向量化模型
2. 调整搜索参数（nprobe）
3. 选择合适的距离度量（L2/IP/COSINE）
4. 增加数据量

---

## 📊 性能对比

| 数据量 | 索引类型 | 搜索时间 | 内存占用 |
|--------|---------|---------|---------|
| 10万 | FLAT | 100ms | 50MB |
| 100万 | IVF_FLAT | 50ms | 500MB |
| 1000万 | IVF_PQ | 30ms | 1.5GB |

---

## 🎓 应用场景

### 1. 语义搜索
- **场景**: 文档检索、知识库搜索
- **示例**: 输入"如何提升代码质量"，返回相关的编程指南

### 2. 推荐系统
- **场景**: 商品推荐、内容推荐
- **示例**: 根据用户浏览历史，推荐相似商品

### 3. 图像搜索
- **场景**: 以图搜图、相似图片查找
- **示例**: 上传一张图片，找到相似的商品

### 4. 问答系统（RAG）
- **场景**: 智能客服、知识库问答、FAQ 匹配
- **示例**: 用户提问，从知识库检索相关文档并生成答案
- **参考**: 示例4 - `04_knowledge_base_rag.py`

### 5. 去重
- **场景**: 内容去重、抄袭检测
- **示例**: 检测重复或高度相似的文章

---

## 🔗 相关资源

### 官方资源
- [Milvus 官方文档](https://milvus.io/docs)
- [GitHub 仓库](https://github.com/milvus-io/milvus)
- [PyMilvus 文档](https://pymilvus.readthedocs.io/)

### 社区
- [Discord](https://discord.com/invite/8uyFbECzPX)
- [论坛](https://discuss.milvus.io/)

### 教程
- [Bootcamp](https://github.com/milvus-io/bootcamp)
- [示例代码](https://github.com/milvus-io/pymilvus/tree/master/examples)

---

## 📝 提示

- 首次运行示例2会下载语言模型（~200MB）
- 示例3展示了实际项目中常用的模式
- 建议按顺序学习（01 → 02 → 03）
- 遇到问题先查看 FAQ

---

**返回项目根目录**: `cd ..`

**下一步**: 运行 `python 01_basic_operations.py` 开始学习！
