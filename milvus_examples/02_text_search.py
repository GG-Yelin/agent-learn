"""
示例2: 文本语义搜索
演示：使用真实的文本向量化模型进行语义搜索

应用场景：
- 文档检索
- 问答系统
- 推荐系统
- 语义去重
"""
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from sentence_transformers import SentenceTransformer
import numpy as np


# 示例数据：技术文章标题和摘要
DOCUMENTS = [
    {
        "title": "Python 入门教程",
        "content": "Python 是一门简单易学的编程语言，适合初学者学习。本教程涵盖基础语法、数据结构和面向对象编程。"
    },
    {
        "title": "Java 并发编程",
        "content": "Java 并发编程是企业级应用开发的重要技能。本文介绍线程、线程池、锁机制和并发集合。"
    },
    {
        "title": "深度学习基础",
        "content": "深度学习是人工智能的核心技术。本文介绍神经网络、反向传播、CNN 和 RNN 等基础概念。"
    },
    {
        "title": "Docker 容器化部署",
        "content": "Docker 是现代应用部署的标准工具。学习如何创建镜像、运行容器和编排多容器应用。"
    },
    {
        "title": "MySQL 性能优化",
        "content": "MySQL 数据库性能优化技巧。包括索引优化、查询优化、配置调优和分库分表策略。"
    },
    {
        "title": "React 前端开发",
        "content": "React 是流行的前端框架。学习组件化开发、状态管理、路由和 Hooks 等核心概念。"
    },
    {
        "title": "机器学习算法",
        "content": "常用的机器学习算法介绍。包括线性回归、决策树、随机森林、SVM 和聚类算法。"
    },
    {
        "title": "Kubernetes 集群管理",
        "content": "Kubernetes 是容器编排的事实标准。学习 Pod、Service、Deployment 和集群管理。"
    },
    {
        "title": "自然语言处理入门",
        "content": "NLP 是 AI 的重要分支。介绍分词、词向量、Transformer 和 BERT 等技术。"
    },
    {
        "title": "微服务架构设计",
        "content": "微服务架构的设计原则和实践。包括服务拆分、API 网关、服务发现和配置中心。"
    }
]


class TextSearchDemo:
    """文本语义搜索演示类"""

    def __init__(self):
        self.collection_name = "tech_articles"
        self.model = None
        self.collection = None
        self.embedding_dim = 384  # all-MiniLM-L6-v2 模型的维度

    def initialize(self):
        """初始化：加载模型和连接数据库"""
        print("=" * 60)
        print("初始化")
        print("=" * 60)

        # 1. 加载文本向量化模型
        print("📦 加载文本向量化模型...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ 模型加载完成")

        # 2. 连接 Milvus
        print("\n🔗 连接 Milvus...")
        connections.connect(alias="default", host="localhost", port="19530")
        print("✅ 连接成功")

    def create_collection(self):
        """创建集合"""
        print("\n" + "=" * 60)
        print("创建集合")
        print("=" * 60)

        # 删除已存在的集合
        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            print(f"🗑️  删除旧集合: {self.collection_name}")

        # 定义 Schema
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=500),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=2000),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.embedding_dim)
        ]

        schema = CollectionSchema(
            fields=fields,
            description="技术文章集合"
        )

        # 创建集合
        self.collection = Collection(
            name=self.collection_name,
            schema=schema
        )

        print(f"✅ 创建集合: {self.collection_name}")

    def insert_documents(self):
        """插入文档数据"""
        print("\n" + "=" * 60)
        print("插入文档")
        print("=" * 60)

        # 提取文本并生成向量
        titles = [doc["title"] for doc in DOCUMENTS]
        contents = [doc["content"] for doc in DOCUMENTS]

        # 合并标题和内容用于向量化
        texts = [f"{title}. {content}" for title, content in zip(titles, contents)]

        print(f"📝 正在向量化 {len(texts)} 个文档...")
        embeddings = self.model.encode(texts)
        print("✅ 向量化完成")

        # 准备插入数据
        data = [
            titles,
            contents,
            embeddings.tolist()
        ]

        # 插入
        insert_result = self.collection.insert(data)
        self.collection.flush()

        print(f"✅ 插入 {insert_result.insert_count} 条文档")

    def create_index(self):
        """创建索引"""
        print("\n" + "=" * 60)
        print("创建索引")
        print("=" * 60)

        index_params = {
            "metric_type": "IP",        # 内积（适合归一化向量）
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }

        self.collection.create_index(
            field_name="embedding",
            index_params=index_params
        )

        print("✅ 索引创建完成")

    def load_collection(self):
        """加载集合"""
        print("\n" + "=" * 60)
        print("加载集合")
        print("=" * 60)

        self.collection.load()
        print("✅ 集合已加载到内存")

    def semantic_search(self, query_text, top_k=3):
        """
        语义搜索

        Args:
            query_text: 查询文本
            top_k: 返回前 k 个最相似的结果
        """
        print("\n" + "=" * 60)
        print(f"语义搜索: '{query_text}'")
        print("=" * 60)

        # 1. 向量化查询文本
        print("🔍 向量化查询...")
        query_embedding = self.model.encode([query_text])

        # 2. 搜索
        search_params = {
            "metric_type": "IP",
            "params": {"nprobe": 10}
        }

        results = self.collection.search(
            data=query_embedding,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["title", "content"]
        )

        # 3. 显示结果
        print(f"\n✅ 找到 {len(results[0])} 个相关文档：\n")
        for i, hit in enumerate(results[0], 1):
            print(f"📄 结果 {i} (相似度: {hit.distance:.4f})")
            print(f"   标题: {hit.entity.get('title')}")
            print(f"   内容: {hit.entity.get('content')[:100]}...")
            print()

    def run_demo(self):
        """运行完整演示"""
        print("╔" + "═" * 58 + "╗")
        print("║" + " " * 18 + "文本语义搜索演示" + " " * 23 + "║")
        print("╚" + "═" * 58 + "╝\n")

        try:
            # 初始化
            self.initialize()

            # 创建集合
            self.create_collection()

            # 插入文档
            self.insert_documents()

            # 创建索引
            self.create_index()

            # 加载集合
            self.load_collection()

            # 演示多个查询
            queries = [
                "如何学习编程？",
                "容器化部署方案",
                "数据库性能调优",
                "人工智能技术",
                "前端框架开发"
            ]

            for query in queries:
                self.semantic_search(query, top_k=3)
                print("-" * 60)

            print("\n" + "=" * 60)
            print("✅ 演示完成！")
            print("=" * 60)

            print("\n💡 观察:")
            print("   - 查询'如何学习编程'会匹配到 Python、Java 等编程相关文档")
            print("   - 查询'容器化部署'会匹配到 Docker、Kubernetes")
            print("   - 即使查询词和文档词不完全相同，也能找到语义相关的内容")
            print("   - 这就是向量数据库的强大之处：语义搜索！")

        except Exception as e:
            print(f"\n❌ 错误: {str(e)}")
            import traceback
            traceback.print_exc()


def main():
    demo = TextSearchDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()
