# Milvus 向量数据库学习指南

## 📚 目录

1. [Milvus 简介](#milvus-简介)
2. [核心概念](#核心概念)
3. [环境安装](#环境安装)
4. [学习路线](#学习路线)
5. [示例代码详解](#示例代码详解)
6. [最佳实践](#最佳实践)
7. [常见问题](#常见问题)

---

## Milvus 简介

### 什么是 Milvus？

Milvus 是一个开源的**向量数据库**，专为存储、索引和搜索大规模向量数据而设计。

### 为什么需要向量数据库？

传统数据库：
```sql
SELECT * FROM users WHERE name = '张三'  -- 精确匹配
```

向量数据库：
```python
# 语义搜索：找到"意思相近"的内容
search("如何学习编程")
# 返回：Python 入门、Java 教程、编程指南...
```

### 核心特点

✅ **高性能** - 毫秒级查询亿级向量
✅ **高可扩展** - 支持分布式部署
✅ **多种索引** - IVF、HNSW、ANNOY 等
✅ **混合搜索** - 向量 + 标量过滤
✅ **易于使用** - Python/Java/Go SDK

### 应用场景

| 场景 | 说明 | 示例 |
|------|------|------|
| **语义搜索** | 根据意思搜索，不只是关键词 | 文档检索、商品推荐 |
| **问答系统** | 找到最相关的答案 | 智能客服、知识库 |
| **推荐系统** | 找到相似的内容 | 商品推荐、内容推荐 |
| **图像搜索** | 以图搜图 | 电商图片搜索 |
| **去重** | 找到相似的重复内容 | 内容去重、抄袭检测 |

---

## 核心概念

### 1. 向量（Vector/Embedding）

向量是数据的数学表示，可以理解为**数据的指纹**。

```python
# 文本 -> 向量
"Python 入门" -> [0.12, 0.34, 0.56, ..., 0.78]  # 384 维
"学习 Python" -> [0.15, 0.32, 0.58, ..., 0.76]  # 相似的文本，向量也相近

# 图片 -> 向量
image1.jpg -> [0.23, 0.45, ..., 0.89]
image2.jpg -> [0.25, 0.43, ..., 0.87]  # 相似的图片，向量也相近
```

**如何生成向量？**
- 文本：Sentence Transformers、OpenAI Embeddings
- 图像：ResNet、CLIP
- 音频：Wav2Vec

### 2. 集合（Collection）

集合 = 表（Table），用于存储向量数据。

```python
# 类比关系数据库
MySQL:  CREATE TABLE books (id INT, title VARCHAR(100))
Milvus: Collection(schema=Schema([...]))
```

### 3. 字段（Field）

字段 = 列（Column）

```python
# Milvus Schema
fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True),
    FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=200),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=384)
]
```

**支持的数据类型**：
- INT64、INT32、INT16、INT8
- FLOAT、DOUBLE
- VARCHAR
- BOOL
- FLOAT_VECTOR（向量）

### 4. 索引（Index）

索引用于加速向量搜索。

**常用索引类型**：

| 索引 | 特点 | 适用场景 |
|------|------|----------|
| **FLAT** | 精确搜索，速度慢 | 小数据集（<10万） |
| **IVF_FLAT** | 平衡精度和速度 | 中等数据集（10万-1000万） |
| **IVF_PQ** | 压缩存储，速度快 | 大数据集（>1000万） |
| **HNSW** | 高精度，内存占用大 | 对精度要求高 |

```python
# 创建索引
index_params = {
    "metric_type": "L2",        # 距离度量
    "index_type": "IVF_FLAT",   # 索引类型
    "params": {"nlist": 128}    # 索引参数
}
collection.create_index("embedding", index_params)
```

### 5. 距离度量（Metric）

距离度量定义如何计算向量的"相似度"。

| 度量 | 说明 | 适用场景 |
|------|------|----------|
| **L2** | 欧氏距离，距离越小越相似 | 通用 |
| **IP** | 内积，值越大越相似 | 归一化向量 |
| **COSINE** | 余弦相似度 | 文本搜索 |

```python
# L2: 计算向量间的欧氏距离
distance = sqrt((v1[0]-v2[0])² + (v1[1]-v2[1])² + ...)

# IP: 计算向量的内积
similarity = v1[0]*v2[0] + v1[1]*v2[1] + ...
```

### 6. 分区（Partition）

分区 = 数据分片，用于数据隔离和管理。

```python
# 按类别创建分区
collection.create_partition("electronics")
collection.create_partition("books")
collection.create_partition("clothing")

# 只在特定分区搜索
collection.search(..., partition_names=["electronics"])
```

**用途**：
- 数据隔离（按类别、时间等）
- 提高查询效率
- 便于数据管理

---

## 环境安装

### 方案 1：Docker（推荐）

**最简单的方式**：

```bash
# 1. 拉取 Milvus 镜像并启动
docker run -d --name milvus-standalone \
  -p 19530:19530 \
  -p 9091:9091 \
  milvusdb/milvus:latest \
  standalone

# 2. 验证运行状态
docker ps

# 3. 查看日志
docker logs milvus-standalone
```

### 方案 2：Docker Compose（推荐生产）

```bash
# 1. 下载 docker-compose.yml
wget https://github.com/milvus-io/milvus/releases/download/v2.4.1/milvus-standalone-docker-compose.yml -O docker-compose.yml

# 2. 启动
docker-compose up -d

# 3. 停止
docker-compose down
```

### 方案 3：Kubernetes

适用于生产环境，支持高可用和自动扩展。

参考官方文档：https://milvus.io/docs/install_cluster-helm.md

### Python 客户端安装

```bash
# 进入虚拟环境
source .venv/bin/activate

# 安装依赖
cd milvus_examples
pip install -r requirements.txt
```

### 验证安装

```bash
# 运行基础示例
python 01_basic_operations.py
```

如果看到 "✅ 连接成功"，说明安装成功！

---

## 学习路线

### 阶段 1：基础操作（1-2天）

**目标**：理解 Milvus 的基本概念和操作

1. **运行示例1**：`python 01_basic_operations.py`
   - 连接数据库
   - 创建集合
   - 插入数据
   - 创建索引
   - 向量搜索
   - ID 查询

2. **练习任务**：
   - 修改向量维度，观察变化
   - 尝试不同的索引类型
   - 调整搜索参数（limit、nprobe）

### 阶段 2：实战应用（2-3天）

**目标**：使用真实数据进行语义搜索

1. **运行示例2**：`python 02_text_search.py`
   - 文本向量化
   - 语义搜索
   - 理解相似度计算

2. **练习任务**：
   - 添加自己的文档数据
   - 尝试不同的查询
   - 观察搜索结果的相关性

### 阶段 3：高级特性（3-5天）

**目标**：掌握高级功能

1. **运行示例3**：`python 03_advanced_features.py`
   - 分区管理
   - 标量过滤
   - 混合搜索
   - 复杂查询

2. **练习任务**：
   - 创建电商商品搜索系统
   - 实现带过滤条件的搜索
   - 对比有无分区的性能差异

---

## 示例代码详解

### 示例1：基础操作（01_basic_operations.py）

**核心流程**：

```python
# 1. 连接
connections.connect(host="localhost", port="19530")

# 2. 创建集合
schema = CollectionSchema(fields=[...])
collection = Collection(name="books", schema=schema)

# 3. 插入数据
collection.insert([ids, titles, embeddings])

# 4. 创建索引
collection.create_index("embedding", index_params)

# 5. 加载集合
collection.load()

# 6. 搜索
results = collection.search(
    data=[query_vector],
    anns_field="embedding",
    param=search_params,
    limit=5
)
```

**关键知识点**：
- Milvus 的基本操作流程
- Schema 的定义方式
- 索引的创建和加载
- 向量搜索的语法

---

### 示例2：文本搜索（02_text_search.py）

**核心代码**：

```python
# 1. 加载文本向量化模型
model = SentenceTransformer('all-MiniLM-L6-v2')

# 2. 文本转向量
texts = ["Python 入门", "Java 教程", ...]
embeddings = model.encode(texts)

# 3. 插入 Milvus
collection.insert([texts, embeddings])

# 4. 查询时也要向量化
query = "如何学习编程"
query_embedding = model.encode([query])

# 5. 语义搜索
results = collection.search(data=query_embedding, ...)
```

**应用场景**：
- 文档检索系统
- 智能问答
- 知识库搜索
- 推荐系统

---

### 示例3：高级特性（03_advanced_features.py）

**分区搜索**：
```python
# 只在 electronics 分区搜索
results = collection.search(
    data=search_vector,
    partition_names=["electronics"],
    ...
)
```

**标量过滤**：
```python
# 向量搜索 + 条件过滤
results = collection.search(
    data=search_vector,
    expr="price < 1000 and in_stock == true",  # 过滤条件
    ...
)
```

**复杂查询**：
```python
# 纯标量查询（不涉及向量）
results = collection.query(
    expr='category == "books" and rating > 4.0',
    output_fields=["name", "price"]
)
```

---

## 最佳实践

### 1. 向量维度选择

```python
# ✅ 推荐
dim = 384   # all-MiniLM-L6-v2
dim = 768   # BERT-base
dim = 1536  # OpenAI text-embedding-ada-002

# ❌ 避免
dim = 10000  # 过大，搜索慢，内存占用高
dim = 32     # 过小，信息丢失
```

**原则**：
- 平衡精度和性能
- 一般 128-1536 维合适
- 根据模型输出决定

### 2. 索引选择

```python
# 小数据集（< 10万）
index_type = "FLAT"  # 精确搜索

# 中等数据集（10万-1000万）
index_type = "IVF_FLAT"
params = {"nlist": 1024}

# 大数据集（> 1000万）
index_type = "IVF_PQ"
params = {"nlist": 2048, "m": 16}

# 高精度需求
index_type = "HNSW"
params = {"M": 16, "efConstruction": 200}
```

### 3. 搜索参数调优

```python
# nprobe: 搜索的聚类数量
# 越大越精确，但越慢
search_params = {
    "params": {
        "nprobe": 10   # 推荐：nlist / 100
    }
}

# limit: 返回结果数量
results = collection.search(..., limit=10)
```

### 4. 批量操作

```python
# ✅ 推荐：批量插入
batch_size = 1000
for i in range(0, len(data), batch_size):
    batch = data[i:i+batch_size]
    collection.insert(batch)

# ❌ 避免：单条插入
for item in data:
    collection.insert([item])  # 太慢！
```

### 5. 资源管理

```python
# 用完及时释放
collection.release()  # 从内存卸载

# 删除不需要的集合
utility.drop_collection("old_collection")
```

### 6. 错误处理

```python
from pymilvus import MilvusException

try:
    collection.load()
except MilvusException as e:
    print(f"Error: {e}")
    # 处理错误
```

---

## 常见问题

### Q1: 向量数据库和传统数据库有什么区别？

**A**:

| 特性 | 传统数据库 | 向量数据库 |
|------|-----------|-----------|
| 查询方式 | 精确匹配 | 相似度搜索 |
| 数据类型 | 结构化数据 | 向量 + 元数据 |
| 索引 | B-Tree | ANN 索引 |
| 适用场景 | 事务处理 | 语义搜索、推荐 |

```sql
-- 传统数据库
SELECT * FROM users WHERE name = '张三'  -- 精确匹配

-- 向量数据库
search([0.1, 0.2, ...], limit=5)  -- 找最相似的 5 个
```

### Q2: Milvus 需要多少内存？

**A**: 取决于：
- 数据量
- 向量维度
- 索引类型

**估算公式**：
```
内存 = 数据量 × 向量维度 × 4字节 × 1.1（索引开销）

示例：
- 100万条数据
- 384维向量
- FLOAT类型（4字节）

内存 ≈ 1,000,000 × 384 × 4 × 1.1 = 1.7 GB
```

### Q3: 如何选择距离度量（Metric）？

**A**:

```python
# L2（欧氏距离）- 通用
# 距离越小越相似
metric_type = "L2"

# IP（内积）- 归一化向量
# 值越大越相似
# 要求向量已归一化
metric_type = "IP"

# COSINE（余弦相似度）- 文本
# 值越接近1越相似
metric_type = "COSINE"
```

**选择建议**：
- 通用场景：L2
- 文本搜索：COSINE 或 IP（归一化后）
- 图像搜索：L2

### Q4: 搜索太慢怎么办？

**A**: 优化策略：

1. **优化索引**
```python
# 增加 nlist（聚类数量）
params = {"nlist": 2048}  # 默认 128

# 使用更快的索引
index_type = "IVF_PQ"  # 压缩存储
```

2. **优化搜索参数**
```python
# 减小 nprobe
search_params = {"params": {"nprobe": 10}}  # 默认 nlist/8
```

3. **使用分区**
```python
# 只搜索相关分区
collection.search(..., partition_names=["partition1"])
```

4. **增加硬件资源**
- 更多内存
- SSD 存储
- 更多 CPU 核心

### Q5: 如何实现增量更新？

**A**: Milvus 支持插入和删除：

```python
# 插入新数据
collection.insert(new_data)

# 删除旧数据
expr = "id in [1, 2, 3]"
collection.delete(expr)

# 更新 = 删除 + 插入
collection.delete("id == 100")
collection.insert(updated_data)
```

### Q6: 向量如何生成？

**A**: 使用预训练模型：

**文本向量**：
```python
# Sentence Transformers
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(["文本1", "文本2"])

# OpenAI
import openai
response = openai.Embedding.create(
    model="text-embedding-ada-002",
    input="文本"
)
embedding = response['data'][0]['embedding']
```

**图像向量**：
```python
# CLIP
from transformers import CLIPProcessor, CLIPModel
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

inputs = processor(images=image, return_tensors="pt")
embedding = model.get_image_features(**inputs)
```

### Q7: 如何备份数据？

**A**:

```bash
# 方案1：导出数据
# 查询所有数据并保存到文件

# 方案2：快照备份（企业版）
# Milvus 企业版支持快照功能

# 方案3：Docker 卷备份
docker run --volumes-from milvus-standalone \
  -v $(pwd):/backup busybox \
  tar cvf /backup/milvus-backup.tar /var/lib/milvus
```

### Q8: Milvus 和其他向量数据库比较？

**A**:

| 特性 | Milvus | Pinecone | Weaviate | Qdrant |
|------|--------|----------|----------|--------|
| 开源 | ✅ | ❌ | ✅ | ✅ |
| 性能 | 高 | 高 | 中 | 高 |
| 可扩展性 | 优秀 | 优秀 | 良好 | 良好 |
| 社区 | 活跃 | 商业 | 活跃 | 活跃 |
| 部署 | 自托管/云 | 云 | 自托管/云 | 自托管/云 |

**选择建议**：
- 开源 + 高性能：Milvus
- 托管服务：Pinecone
- GraphQL 查询：Weaviate
- 轻量级：Qdrant

---

## 进阶主题

### 1. 混合搜索

同时使用向量和标量字段搜索：

```python
results = collection.search(
    data=query_vector,
    anns_field="embedding",
    expr="price < 1000 and rating > 4.0",  # 标量过滤
    limit=10
)
```

### 2. 批量搜索

一次搜索多个查询向量：

```python
query_vectors = [[...], [...], [...]]  # 3 个查询
results = collection.search(
    data=query_vectors,
    anns_field="embedding",
    limit=5
)
# results[0] -> 第1个查询的结果
# results[1] -> 第2个查询的结果
# results[2] -> 第3个查询的结果
```

### 3. 时间旅行查询

查询历史版本的数据：

```python
# 查询某个时间点的数据
import time
ts = int(time.time())

# 在时间戳之前的数据
results = collection.search(
    data=query_vector,
    anns_field="embedding",
    travel_timestamp=ts
)
```

### 4. 性能监控

```python
# 查看集合信息
print(collection.description)
print(collection.num_entities)

# 查看索引信息
print(collection.indexes)

# 查看内存使用
import psutil
print(f"内存使用: {psutil.virtual_memory().percent}%")
```

---

## 总结

### Milvus 核心优势

1. **高性能** - 毫秒级搜索亿级向量
2. **灵活** - 支持多种索引和距离度量
3. **易用** - Python SDK 简单易学
4. **可扩展** - 支持分布式部署

### 学习要点

1. **理解向量** - 向量是数据的数学表示
2. **掌握索引** - 不同索引适用不同场景
3. **实践应用** - 结合实际场景练习
4. **性能优化** - 调整参数提升性能

### 下一步行动

1. ✅ 运行所有示例（01-03）
2. ✅ 尝试自己的数据
3. ✅ 实现一个完整应用
4. ✅ 阅读官方文档深入学习

---

## 参考资源

- [Milvus 官方文档](https://milvus.io/docs)
- [GitHub 仓库](https://github.com/milvus-io/milvus)
- [社区论坛](https://discuss.milvus.io/)
- [示例代码](https://github.com/milvus-io/pymilvus/tree/master/examples)

---

**开始你的 Milvus 学习之旅吧！** 🚀
