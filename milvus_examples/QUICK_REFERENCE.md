# Milvus 快速参考

## 🎯 基本操作速查

### 连接数据库

```python
from pymilvus import connections

connections.connect(
    alias="default",
    host="localhost",
    port="19530"
)
```

---

### 创建集合

```python
from pymilvus import Collection, FieldSchema, CollectionSchema, DataType

# 定义字段
fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
    FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=200),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
]

# 创建 Schema
schema = CollectionSchema(fields=fields, description="描述")

# 创建集合
collection = Collection(name="my_collection", schema=schema)
```

---

### 插入数据

```python
# 准备数据
data = [
    [1, 2, 3],  # id
    ["a", "b", "c"],  # title
    [[0.1]*128, [0.2]*128, [0.3]*128]  # embedding
]

# 插入
collection.insert(data)
collection.flush()  # 持久化
```

---

### 创建索引

```python
index_params = {
    "metric_type": "L2",
    "index_type": "IVF_FLAT",
    "params": {"nlist": 128}
}

collection.create_index(
    field_name="embedding",
    index_params=index_params
)
```

---

### 加载集合

```python
collection.load()
```

---

### 向量搜索

```python
search_vector = [[0.1]*128]  # 查询向量

search_params = {
    "metric_type": "L2",
    "params": {"nprobe": 10}
}

results = collection.search(
    data=search_vector,
    anns_field="embedding",
    param=search_params,
    limit=5,
    output_fields=["title"]
)

# 遍历结果
for hit in results[0]:
    print(f"ID: {hit.id}, Distance: {hit.distance}")
    print(f"Title: {hit.entity.get('title')}")
```

---

### 标量查询

```python
# WHERE 查询
expr = "id in [1, 2, 3]"
results = collection.query(
    expr=expr,
    output_fields=["id", "title"]
)

for result in results:
    print(result)
```

---

### 混合搜索（向量 + 过滤）

```python
results = collection.search(
    data=search_vector,
    anns_field="embedding",
    param=search_params,
    limit=5,
    expr="price < 1000 and in_stock == true",  # 过滤条件
    output_fields=["title", "price"]
)
```

---

## 📊 数据类型

| 类型 | 说明 | 示例 |
|------|------|------|
| INT64 | 64位整数 | `1, 2, 3` |
| INT32 | 32位整数 | `1, 2, 3` |
| FLOAT | 单精度浮点 | `1.0, 2.5` |
| DOUBLE | 双精度浮点 | `1.0, 2.5` |
| VARCHAR | 字符串 | `"hello"` |
| BOOL | 布尔值 | `True, False` |
| FLOAT_VECTOR | 浮点向量 | `[0.1, 0.2, ...]` |

---

## 🔧 索引类型

| 索引 | 特点 | 适用 |
|------|------|------|
| FLAT | 精确搜索 | <10万 |
| IVF_FLAT | 平衡速度精度 | 10万-1000万 |
| IVF_PQ | 压缩存储 | >1000万 |
| HNSW | 高精度 | 精度要求高 |

---

## 📏 距离度量

| 度量 | 说明 | 值范围 |
|------|------|--------|
| L2 | 欧氏距离 | [0, ∞)，越小越相似 |
| IP | 内积 | (-∞, ∞)，越大越相似 |
| COSINE | 余弦相似度 | [-1, 1]，越接近1越相似 |

---

## 🗂️ 分区操作

```python
# 创建分区
collection.create_partition("partition1")

# 插入到分区
collection.insert(data, partition_name="partition1")

# 搜索特定分区
collection.search(
    data=search_vector,
    anns_field="embedding",
    param=search_params,
    partition_names=["partition1"]
)

# 删除分区
collection.drop_partition("partition1")
```

---

## 🔍 表达式语法

```python
# 等于
expr = 'field == "value"'
expr = "field == 100"

# 不等于
expr = 'field != "value"'

# IN
expr = "field in [1, 2, 3]"

# 比较
expr = "field > 100"
expr = "field <= 100"

# 逻辑运算
expr = "field1 > 10 and field2 < 100"
expr = "field1 == 1 or field2 == 2"

# 字符串匹配
expr = 'field like "prefix%"'
```

---

## 🛠️ 工具命令

```python
from pymilvus import utility

# 列出所有集合
utility.list_collections()

# 检查集合是否存在
utility.has_collection("collection_name")

# 删除集合
utility.drop_collection("collection_name")

# 获取集合信息
collection.num_entities  # 记录数
collection.description   # 描述
collection.schema        # Schema
```

---

## ⚙️ 配置参数推荐

### 小数据集（< 10万）
```python
index_type = "FLAT"
```

### 中等数据集（10万-1000万）
```python
index_params = {
    "index_type": "IVF_FLAT",
    "params": {"nlist": 1024}
}
search_params = {
    "params": {"nprobe": 10}
}
```

### 大数据集（> 1000万）
```python
index_params = {
    "index_type": "IVF_PQ",
    "params": {
        "nlist": 2048,
        "m": 16  # 压缩因子
    }
}
search_params = {
    "params": {"nprobe": 16}
}
```

---

## ❗ 常见错误

### 1. 连接失败
```python
# ❌ 错误
connections.connect()

# ✅ 正确
connections.connect(host="localhost", port="19530")
```

### 2. 未加载集合
```python
# ❌ 错误：直接搜索
collection.search(...)  # Error!

# ✅ 正确：先加载
collection.load()
collection.search(...)
```

### 3. 向量维度不匹配
```python
# Schema 定义 dim=128
FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)

# ❌ 插入 dim=256 的向量
embedding = [0.1] * 256  # 维度不匹配！

# ✅ 插入 dim=128 的向量
embedding = [0.1] * 128
```

### 4. 忘记创建索引
```python
# ❌ 错误：未创建索引
collection.load()  # 会很慢或失败

# ✅ 正确：先创建索引
collection.create_index("embedding", index_params)
collection.load()
```

---

## 💡 最佳实践

1. ✅ 批量插入数据（性能更好）
2. ✅ 选择合适的索引类型
3. ✅ 使用分区管理大数据集
4. ✅ 及时释放不用的集合
5. ✅ 添加错误处理

---

## 📚 更多信息

- 详细教程：`MILVUS_LEARNING_GUIDE.md`
- 示例代码：`01_basic_operations.py`
- 官方文档：https://milvus.io/docs
