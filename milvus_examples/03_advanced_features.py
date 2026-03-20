"""
示例3: Milvus 高级特性
演示：分区、标量过滤、混合搜索

高级特性：
- Partition（分区）：类似数据库的分区表
- Scalar Filtering：标量字段过滤
- Hybrid Search：向量搜索 + 条件过滤
- Time Travel：时间旅行查询
"""
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
import numpy as np
from datetime import datetime


class AdvancedFeaturesDemo:
    """高级特性演示"""

    def __init__(self):
        self.collection_name = "products"
        self.collection = None

    def connect(self):
        """连接 Milvus"""
        print("=" * 60)
        print("连接 Milvus")
        print("=" * 60)
        connections.connect(alias="default", host="localhost", port="19530")
        print("✅ 连接成功\n")

    def create_collection_with_metadata(self):
        """
        创建带元数据的集合

        元数据字段：
        - category: 商品类别
        - price: 价格
        - rating: 评分
        - in_stock: 是否有货
        """
        print("=" * 60)
        print("创建集合（带元数据）")
        print("=" * 60)

        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            print(f"🗑️  删除旧集合\n")

        # 定义 Schema（包含多种数据类型）
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=False),
            FieldSchema(name="name", dtype=DataType.VARCHAR, max_length=200),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="price", dtype=DataType.FLOAT),
            FieldSchema(name="rating", dtype=DataType.FLOAT),
            FieldSchema(name="in_stock", dtype=DataType.BOOL),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
        ]

        schema = CollectionSchema(
            fields=fields,
            description="商品集合（带元数据）"
        )

        self.collection = Collection(
            name=self.collection_name,
            schema=schema
        )

        print(f"✅ 创建集合: {self.collection_name}")
        print(f"   字段: {[f.name for f in fields]}\n")

    def create_partitions(self):
        """
        创建分区

        分区用途：
        - 数据隔离（按类别、时间等）
        - 提高查询效率（只查询特定分区）
        - 便于数据管理

        类比：MySQL 的分区表
        """
        print("=" * 60)
        print("创建分区")
        print("=" * 60)

        partitions = ["electronics", "books", "clothing"]

        for partition in partitions:
            self.collection.create_partition(partition)
            print(f"✅ 创建分区: {partition}")

        print()

    def insert_data_to_partitions(self):
        """向不同分区插入数据"""
        print("=" * 60)
        print("插入数据到分区")
        print("=" * 60)

        # 电子产品数据
        electronics_data = [
            list(range(0, 30)),  # id
            [f"电子产品_{i}" for i in range(30)],  # name
            ["electronics"] * 30,  # category
            [np.random.uniform(100, 5000) for _ in range(30)],  # price
            [np.random.uniform(3.0, 5.0) for _ in range(30)],  # rating
            [bool(np.random.randint(0, 2)) for _ in range(30)],  # in_stock
            [[np.random.random() for _ in range(128)] for _ in range(30)]  # embedding
        ]

        # 书籍数据
        books_data = [
            list(range(30, 60)),
            [f"书籍_{i}" for i in range(30)],
            ["books"] * 30,
            [np.random.uniform(20, 200) for _ in range(30)],
            [np.random.uniform(3.5, 5.0) for _ in range(30)],
            [bool(np.random.randint(0, 2)) for _ in range(30)],
            [[np.random.random() for _ in range(128)] for _ in range(30)]
        ]

        # 服装数据
        clothing_data = [
            list(range(60, 90)),
            [f"服装_{i}" for i in range(30)],
            ["clothing"] * 30,
            [np.random.uniform(50, 500) for _ in range(30)],
            [np.random.uniform(3.0, 4.8) for _ in range(30)],
            [bool(np.random.randint(0, 2)) for _ in range(30)],
            [[np.random.random() for _ in range(128)] for _ in range(30)]
        ]

        # 插入到不同分区
        self.collection.insert(electronics_data, partition_name="electronics")
        print("✅ 插入 30 条电子产品")

        self.collection.insert(books_data, partition_name="books")
        print("✅ 插入 30 条书籍")

        self.collection.insert(clothing_data, partition_name="clothing")
        print("✅ 插入 30 条服装")

        self.collection.flush()
        print("\n✅ 数据持久化完成\n")

    def create_index_and_load(self):
        """创建索引并加载"""
        print("=" * 60)
        print("创建索引并加载")
        print("=" * 60)

        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }

        self.collection.create_index(
            field_name="embedding",
            index_params=index_params
        )
        print("✅ 索引创建完成")

        self.collection.load()
        print("✅ 集合已加载\n")

    def partition_search(self):
        """
        分区搜索

        只在特定分区中搜索，提高效率
        """
        print("=" * 60)
        print("分区搜索")
        print("=" * 60)

        search_vector = [[np.random.random() for _ in range(128)]]

        search_params = {
            "metric_type": "L2",
            "params": {"nprobe": 10}
        }

        # 只在 electronics 分区搜索
        results = self.collection.search(
            data=search_vector,
            anns_field="embedding",
            param=search_params,
            limit=5,
            partition_names=["electronics"],  # 指定分区
            output_fields=["name", "category", "price"]
        )

        print("🔍 在 'electronics' 分区搜索结果：\n")
        for i, hit in enumerate(results[0], 1):
            print(f"   {i}. {hit.entity.get('name')}")
            print(f"      类别: {hit.entity.get('category')}, 价格: {hit.entity.get('price'):.2f}")
        print()

    def scalar_filtering_search(self):
        """
        标量过滤搜索

        向量搜索 + 条件过滤
        类似 SQL: SELECT * FROM products WHERE price < 1000 ORDER BY similarity LIMIT 5
        """
        print("=" * 60)
        print("标量过滤搜索")
        print("=" * 60)

        search_vector = [[np.random.random() for _ in range(128)]]

        search_params = {
            "metric_type": "L2",
            "params": {"nprobe": 10}
        }

        # 搜索价格 < 1000 且有货的商品
        results = self.collection.search(
            data=search_vector,
            anns_field="embedding",
            param=search_params,
            limit=5,
            expr="price < 1000 and in_stock == true",  # 过滤表达式
            output_fields=["name", "category", "price", "rating", "in_stock"]
        )

        print("🔍 搜索条件: price < 1000 且 in_stock == true\n")
        for i, hit in enumerate(results[0], 1):
            print(f"   {i}. {hit.entity.get('name')}")
            print(f"      类别: {hit.entity.get('category')}")
            print(f"      价格: {hit.entity.get('price'):.2f}")
            print(f"      评分: {hit.entity.get('rating'):.1f}")
            print(f"      库存: {'有货' if hit.entity.get('in_stock') else '无货'}")
        print()

    def complex_query(self):
        """
        复杂查询

        演示多种过滤条件组合
        """
        print("=" * 60)
        print("复杂查询")
        print("=" * 60)

        # 查询：书籍类别，评分 > 4.0，价格 < 100
        expr = 'category == "books" and rating > 4.0 and price < 100'

        results = self.collection.query(
            expr=expr,
            output_fields=["name", "price", "rating"],
            limit=10
        )

        print(f"🔍 查询条件: {expr}\n")
        print(f"✅ 找到 {len(results)} 条记录：\n")
        for result in results:
            print(f"   {result['name']}")
            print(f"   价格: {result['price']:.2f}, 评分: {result['rating']:.1f}")
        print()

    def get_partition_stats(self):
        """获取分区统计"""
        print("=" * 60)
        print("分区统计")
        print("=" * 60)

        partitions = self.collection.partitions

        print(f"✅ 集合: {self.collection_name}")
        print(f"   总记录数: {self.collection.num_entities}\n")

        for partition in partitions:
            print(f"   分区: {partition.name}")
            print(f"   记录数: {partition.num_entities}")
        print()

    def run_demo(self):
        """运行完整演示"""
        print("╔" + "═" * 58 + "╗")
        print("║" + " " * 18 + "Milvus 高级特性演示" + " " * 19 + "║")
        print("╚" + "═" * 58 + "╝\n")

        try:
            self.connect()
            self.create_collection_with_metadata()
            self.create_partitions()
            self.insert_data_to_partitions()
            self.create_index_and_load()
            self.partition_search()
            self.scalar_filtering_search()
            self.complex_query()
            self.get_partition_stats()

            print("=" * 60)
            print("✅ 演示完成！")
            print("=" * 60)

            print("\n💡 高级特性总结:")
            print("   1. 分区（Partition）- 数据隔离和管理")
            print("   2. 标量过滤 - 向量搜索 + 条件过滤")
            print("   3. 复杂查询 - 多条件组合查询")
            print("   4. 元数据支持 - 支持多种数据类型")

        except Exception as e:
            print(f"\n❌ 错误: {str(e)}")
            import traceback
            traceback.print_exc()


def main():
    demo = AdvancedFeaturesDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()
