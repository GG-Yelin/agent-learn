"""
示例1: Milvus 基础操作
演示：连接、创建集合、插入、查询

类比关系数据库：
- Collection = 表（Table）
- Field = 列（Column）
- Entity = 行（Row）
- Vector = 特殊的列数据
"""
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
import numpy as np


def connect_to_milvus():
    """
    连接到 Milvus 服务器

    类比：
    Java JDBC: DriverManager.getConnection(url, user, password)
    MySQL: mysql -h localhost -u root -p
    """
    print("=" * 60)
    print("步骤1: 连接 Milvus")
    print("=" * 60)

    # 连接到本地 Milvus（默认端口 19530）
    connections.connect(
        alias="default",
        host="localhost",
        port="19530"
    )
    print("✅ 连接成功！")


def create_collection():
    """
    创建集合（Collection）

    类比 SQL:
    CREATE TABLE books (
        id BIGINT PRIMARY KEY,
        title VARCHAR(100),
        embedding VECTOR(128)
    )
    """
    print("\n" + "=" * 60)
    print("步骤2: 创建集合")
    print("=" * 60)

    # 定义字段
    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
        FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=200),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
    ]

    # 创建 Schema
    schema = CollectionSchema(
        fields=fields,
        description="书籍集合示例",
        enable_dynamic_field=True  # 允许动态字段
    )

    # 创建集合
    collection_name = "books"

    # 如果存在则删除
    if utility.has_collection(collection_name):
        utility.drop_collection(collection_name)
        print(f"🗑️  删除已存在的集合: {collection_name}")

    collection = Collection(
        name=collection_name,
        schema=schema
    )

    print(f"✅ 创建集合成功: {collection_name}")
    print(f"   字段: {[field.name for field in fields]}")

    return collection


def insert_data(collection):
    """
    插入数据

    类比 SQL:
    INSERT INTO books (id, title, embedding)
    VALUES (1, 'Python入门', [0.1, 0.2, ...])
    """
    print("\n" + "=" * 60)
    print("步骤3: 插入数据")
    print("=" * 60)

    # 准备数据
    num_entities = 100

    data = [
        list(range(num_entities)),  # id
        [f"书籍_{i}" for i in range(num_entities)],  # title
        [[np.random.random() for _ in range(128)] for _ in range(num_entities)]  # embedding
    ]

    # 插入数据
    insert_result = collection.insert(data)
    collection.flush()  # 确保数据持久化

    print(f"✅ 插入 {num_entities} 条数据")
    print(f"   插入的 ID 数量: {insert_result.insert_count}")


def create_index(collection):
    """
    创建索引

    向量数据库必须创建索引才能进行高效搜索

    类比 SQL:
    CREATE INDEX idx_embedding ON books(embedding)
    """
    print("\n" + "=" * 60)
    print("步骤4: 创建索引")
    print("=" * 60)

    # 索引参数
    index_params = {
        "metric_type": "L2",      # 距离度量：L2（欧氏距离）、IP（内积）
        "index_type": "IVF_FLAT", # 索引类型
        "params": {"nlist": 128}  # 索引参数
    }

    collection.create_index(
        field_name="embedding",
        index_params=index_params
    )

    print("✅ 创建索引成功")
    print(f"   索引类型: {index_params['index_type']}")
    print(f"   距离度量: {index_params['metric_type']}")


def load_collection(collection):
    """
    加载集合到内存

    Milvus 的特点：查询前必须先加载集合
    """
    print("\n" + "=" * 60)
    print("步骤5: 加载集合")
    print("=" * 60)

    collection.load()
    print("✅ 集合已加载到内存")


def search_similar_vectors(collection):
    """
    向量相似度搜索

    这是向量数据库的核心功能！

    类比：传统数据库的 WHERE 条件查询
    但向量数据库查询的是"最相似"的记录
    """
    print("\n" + "=" * 60)
    print("步骤6: 向量相似度搜索")
    print("=" * 60)

    # 构造查询向量（实际应用中，这是用户输入的向量）
    search_vector = [[np.random.random() for _ in range(128)]]

    # 搜索参数
    search_params = {
        "metric_type": "L2",
        "params": {"nprobe": 10}
    }

    # 执行搜索
    results = collection.search(
        data=search_vector,
        anns_field="embedding",
        param=search_params,
        limit=5,  # 返回前 5 个最相似的结果
        output_fields=["title"]  # 返回的字段
    )

    print("✅ 搜索完成，找到最相似的 5 条记录：")
    for i, hit in enumerate(results[0], 1):
        print(f"   {i}. ID: {hit.id}, 标题: {hit.entity.get('title')}, 距离: {hit.distance:.4f}")


def query_by_id(collection):
    """
    根据 ID 查询

    类比 SQL:
    SELECT * FROM books WHERE id IN (1, 2, 3)
    """
    print("\n" + "=" * 60)
    print("步骤7: 根据 ID 查询")
    print("=" * 60)

    # 查询 ID 为 1, 2, 3 的记录
    expr = "id in [1, 2, 3]"
    results = collection.query(
        expr=expr,
        output_fields=["id", "title"]
    )

    print(f"✅ 查询结果（共 {len(results)} 条）：")
    for result in results:
        print(f"   ID: {result['id']}, 标题: {result['title']}")


def get_collection_stats(collection):
    """
    获取集合统计信息

    类比 SQL:
    SELECT COUNT(*) FROM books
    """
    print("\n" + "=" * 60)
    print("步骤8: 集合统计")
    print("=" * 60)

    print(f"✅ 集合统计信息：")
    print(f"   集合名称: {collection.name}")
    print(f"   记录数量: {collection.num_entities}")
    print(f"   Schema: {collection.schema}")


def cleanup(collection):
    """清理资源"""
    print("\n" + "=" * 60)
    print("步骤9: 清理资源")
    print("=" * 60)

    collection.release()  # 释放内存
    # utility.drop_collection(collection.name)  # 删除集合（可选）
    print("✅ 资源清理完成")


def main():
    """主流程"""
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 15 + "Milvus 基础操作示例" + " " * 22 + "║")
    print("╚" + "═" * 58 + "╝")

    try:
        # 1. 连接
        connect_to_milvus()

        # 2. 创建集合
        collection = create_collection()

        # 3. 插入数据
        insert_data(collection)

        # 4. 创建索引
        create_index(collection)

        # 5. 加载集合
        load_collection(collection)

        # 6. 向量搜索
        search_similar_vectors(collection)

        # 7. ID 查询
        query_by_id(collection)

        # 8. 统计信息
        get_collection_stats(collection)

        # 9. 清理
        cleanup(collection)

        print("\n" + "=" * 60)
        print("✅ 所有操作完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        print("\n💡 提示:")
        print("   1. 确保 Milvus 服务已启动")
        print("   2. 检查连接配置是否正确")
        print("   3. 查看完整错误堆栈")


if __name__ == "__main__":
    main()
