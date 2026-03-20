"""
示例4: 知识库开发（RAG - Retrieval Augmented Generation）
演示：构建一个完整的知识库问答系统

RAG 流程：
1. 文档预处理（分块）
2. 向量化并存储到 Milvus
3. 用户提问 -> 检索相关文档
4. 结合检索结果生成答案

应用场景：
- 企业知识库问答
- 技术文档助手
- 客服机器人
- 法律/医疗咨询系统
"""
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict
import hashlib


# 模拟的知识库文档（实际应用中从文件、数据库读取）
KNOWLEDGE_BASE = [
    {
        "title": "Python 基础语法",
        "content": """
        Python 是一门解释型、面向对象的编程语言。

        基础语法：
        1. 变量定义：不需要声明类型，直接赋值即可，如 x = 10
        2. 条件语句：使用 if/elif/else，注意缩进
        3. 循环：for 循环和 while 循环
        4. 函数定义：使用 def 关键字
        5. 类定义：使用 class 关键字

        Python 的特点是语法简洁，可读性强，适合初学者。
        """,
        "category": "编程语言",
        "tags": ["Python", "基础", "语法"]
    },
    {
        "title": "Python 数据类型",
        "content": """
        Python 的基本数据类型包括：

        1. 数字类型：int（整数）、float（浮点数）、complex（复数）
        2. 字符串：str，使用单引号或双引号
        3. 列表：list，使用方括号，可变序列
        4. 元组：tuple，使用圆括号，不可变序列
        5. 字典：dict，键值对映射
        6. 集合：set，无序不重复元素集
        7. 布尔：bool，True 或 False

        Python 支持动态类型，变量类型在运行时确定。
        """,
        "category": "编程语言",
        "tags": ["Python", "数据类型"]
    },
    {
        "title": "Milvus 是什么",
        "content": """
        Milvus 是一个开源的向量数据库，专门用于存储、索引和查询大规模向量数据。

        核心特点：
        1. 高性能：毫秒级查询亿级向量
        2. 可扩展：支持分布式部署
        3. 多种索引：IVF、HNSW、ANNOY 等
        4. 混合搜索：向量 + 标量过滤
        5. 云原生：容器化部署，K8s 支持

        Milvus 适用于语义搜索、推荐系统、问答系统等场景。
        """,
        "category": "数据库",
        "tags": ["Milvus", "向量数据库", "AI"]
    },
    {
        "title": "向量数据库的应用",
        "content": """
        向量数据库在 AI 时代有广泛应用：

        1. 语义搜索：根据意思而不是关键词搜索
        2. 推荐系统：找到相似的商品或内容
        3. 问答系统：检索相关知识回答问题（RAG）
        4. 图像搜索：以图搜图，相似图片检索
        5. 去重：检测重复或相似内容
        6. 异常检测：识别异常行为模式

        向量数据库是 LLM 应用的重要基础设施。
        """,
        "category": "数据库",
        "tags": ["向量数据库", "应用场景", "AI"]
    },
    {
        "title": "Docker 基础",
        "content": """
        Docker 是一个容器化平台，用于打包、分发和运行应用。

        核心概念：
        1. 镜像（Image）：应用的只读模板
        2. 容器（Container）：镜像的运行实例
        3. Dockerfile：构建镜像的脚本
        4. Docker Hub：镜像仓库

        常用命令：
        - docker run：运行容器
        - docker ps：查看容器
        - docker images：查看镜像
        - docker build：构建镜像

        Docker 简化了应用部署，实现了环境一致性。
        """,
        "category": "DevOps",
        "tags": ["Docker", "容器", "部署"]
    },
    {
        "title": "RESTful API 设计",
        "content": """
        RESTful API 是一种 Web 服务设计风格。

        设计原则：
        1. 资源导向：URL 表示资源，如 /users/123
        2. HTTP 方法：
           - GET：获取资源
           - POST：创建资源
           - PUT：更新资源
           - DELETE：删除资源
        3. 无状态：每个请求包含所有必要信息
        4. 统一接口：标准化的交互方式

        最佳实践：
        - 使用名词而不是动词
        - 使用复数形式
        - 提供过滤、排序、分页
        - 返回恰当的 HTTP 状态码
        - 版本控制
        """,
        "category": "后端开发",
        "tags": ["API", "REST", "Web"]
    },
    {
        "title": "机器学习基础",
        "content": """
        机器学习是人工智能的核心分支，让计算机从数据中学习。

        主要类型：
        1. 监督学习：有标签数据训练（分类、回归）
        2. 无监督学习：无标签数据（聚类、降维）
        3. 强化学习：通过奖励学习决策

        常用算法：
        - 线性回归：预测连续值
        - 逻辑回归：二分类
        - 决策树：分类和回归
        - 随机森林：集成学习
        - 神经网络：深度学习基础
        - SVM：支持向量机

        机器学习广泛应用于推荐、预测、识别等领域。
        """,
        "category": "人工智能",
        "tags": ["机器学习", "AI", "算法"]
    },
    {
        "title": "SQL 查询优化",
        "content": """
        SQL 查询优化是数据库性能调优的重要部分。

        优化技巧：
        1. 索引优化：
           - 在 WHERE、JOIN、ORDER BY 字段建索引
           - 避免过多索引影响写入性能
           - 使用覆盖索引

        2. 查询优化：
           - 避免 SELECT *，只查询需要的字段
           - 使用 LIMIT 限制结果集
           - 避免在 WHERE 中使用函数
           - 用 EXISTS 代替 IN

        3. 表结构优化：
           - 合理的数据类型
           - 适当的范式化
           - 分区表

        4. 执行计划分析：使用 EXPLAIN 查看查询计划
        """,
        "category": "数据库",
        "tags": ["SQL", "优化", "性能"]
    }
]


class KnowledgeBase:
    """知识库系统"""

    def __init__(self, collection_name="knowledge_base"):
        self.collection_name = collection_name
        self.collection = None
        self.model = None
        self.embedding_dim = 384

    def initialize(self):
        """初始化系统"""
        print("=" * 70)
        print("初始化知识库系统")
        print("=" * 70)

        # 1. 加载向量化模型
        print("\n📦 加载文本向量化模型...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ 模型加载完成")

        # 2. 连接 Milvus
        print("\n🔗 连接 Milvus...")
        connections.connect(alias="default", host="localhost", port="19530")
        print("✅ 连接成功")

    def create_collection(self):
        """创建知识库集合"""
        print("\n" + "=" * 70)
        print("创建知识库集合")
        print("=" * 70)

        # 删除已存在的集合
        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            print(f"🗑️  删除旧集合")

        # 定义 Schema
        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=64, is_primary=True),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=500),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=5000),
            FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.embedding_dim)
        ]

        schema = CollectionSchema(
            fields=fields,
            description="知识库集合",
            enable_dynamic_field=True
        )

        self.collection = Collection(
            name=self.collection_name,
            schema=schema
        )

        print(f"✅ 创建集合: {self.collection_name}\n")

    def chunk_text(self, text: str, chunk_size: int = 200, overlap: int = 50) -> List[str]:
        """
        文本分块（简单实现）

        Args:
            text: 原始文本
            chunk_size: 块大小（字符数）
            overlap: 重叠大小

        Returns:
            文本块列表
        """
        chunks = []
        start = 0
        text = text.strip()

        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            if chunk.strip():
                chunks.append(chunk.strip())
            start += (chunk_size - overlap)

        return chunks if chunks else [text]

    def generate_doc_id(self, title: str, chunk_idx: int) -> str:
        """生成文档唯一 ID"""
        raw_id = f"{title}_{chunk_idx}"
        return hashlib.md5(raw_id.encode()).hexdigest()[:32]

    def build_knowledge_base(self, documents: List[Dict]):
        """
        构建知识库

        Args:
            documents: 文档列表
        """
        print("=" * 70)
        print("构建知识库")
        print("=" * 70)

        all_ids = []
        all_titles = []
        all_contents = []
        all_categories = []
        all_embeddings = []

        print(f"\n📚 处理 {len(documents)} 个文档...\n")

        for doc_idx, doc in enumerate(documents, 1):
            title = doc['title']
            content = doc['content']
            category = doc['category']

            # 文本分块（长文档分成多个块）
            chunks = self.chunk_text(content, chunk_size=200, overlap=50)

            print(f"  {doc_idx}. {title}")
            print(f"     分成 {len(chunks)} 个文本块")

            for chunk_idx, chunk in enumerate(chunks):
                # 生成唯一 ID
                doc_id = self.generate_doc_id(title, chunk_idx)

                # 向量化（标题 + 内容）
                text_to_embed = f"{title}. {chunk}"
                embedding = self.model.encode([text_to_embed])[0]

                all_ids.append(doc_id)
                all_titles.append(title)
                all_contents.append(chunk)
                all_categories.append(category)
                all_embeddings.append(embedding.tolist())

        # 批量插入
        print(f"\n💾 插入 {len(all_ids)} 个文本块到数据库...")
        data = [
            all_ids,
            all_titles,
            all_contents,
            all_categories,
            all_embeddings
        ]

        self.collection.insert(data)
        self.collection.flush()

        print(f"✅ 知识库构建完成！共 {len(all_ids)} 个文本块\n")

    def create_index_and_load(self):
        """创建索引并加载"""
        print("=" * 70)
        print("创建索引并加载")
        print("=" * 70)

        index_params = {
            "metric_type": "IP",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }

        print("\n🔨 创建索引...")
        self.collection.create_index(
            field_name="embedding",
            index_params=index_params
        )
        print("✅ 索引创建完成")

        print("\n📂 加载集合到内存...")
        self.collection.load()
        print("✅ 集合加载完成\n")

    def search(self, query: str, top_k: int = 3, category_filter: str = None) -> List[Dict]:
        """
        知识库检索

        Args:
            query: 用户问题
            top_k: 返回前 k 个结果
            category_filter: 类别过滤

        Returns:
            检索结果列表
        """
        # 1. 向量化查询
        query_embedding = self.model.encode([query])

        # 2. 构建搜索参数
        search_params = {
            "metric_type": "IP",
            "params": {"nprobe": 10}
        }

        # 3. 构建过滤表达式
        expr = None
        if category_filter:
            expr = f'category == "{category_filter}"'

        # 4. 执行搜索
        results = self.collection.search(
            data=query_embedding,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=expr,
            output_fields=["title", "content", "category"]
        )

        # 5. 格式化结果
        formatted_results = []
        for hit in results[0]:
            formatted_results.append({
                "title": hit.entity.get('title'),
                "content": hit.entity.get('content'),
                "category": hit.entity.get('category'),
                "score": hit.distance
            })

        return formatted_results

    def answer_question(self, question: str, top_k: int = 3) -> Dict:
        """
        回答问题（RAG 模式）

        Args:
            question: 用户问题
            top_k: 检索相关文档数量

        Returns:
            答案和来源
        """
        print("\n" + "=" * 70)
        print(f"问题: {question}")
        print("=" * 70)

        # 1. 检索相关文档
        print("\n🔍 检索相关知识...")
        results = self.search(question, top_k=top_k)

        if not results:
            return {
                "answer": "抱歉，我在知识库中没有找到相关信息。",
                "sources": []
            }

        # 2. 显示检索结果
        print(f"\n📚 找到 {len(results)} 个相关文档：\n")
        for i, result in enumerate(results, 1):
            print(f"  {i}. 【{result['category']}】{result['title']}")
            print(f"     相似度: {result['score']:.4f}")
            print(f"     内容片段: {result['content'][:100]}...")
            print()

        # 3. 组合上下文（实际应用中会调用 LLM）
        context = "\n\n".join([
            f"来源: {r['title']}\n{r['content']}"
            for r in results
        ])

        # 4. 生成答案（这里是模拟，实际应该调用 LLM）
        answer = self._generate_answer_simple(question, results)

        return {
            "answer": answer,
            "sources": [r['title'] for r in results],
            "context": context
        }

    def _generate_answer_simple(self, question: str, results: List[Dict]) -> str:
        """
        简单的答案生成（模拟）

        实际应用中，应该：
        answer = llm.generate(
            prompt=f"基于以下信息回答问题：\n\n{context}\n\n问题：{question}"
        )
        """
        # 这里只是简单返回最相关的内容
        if results:
            return f"""基于知识库的信息：

{results[0]['content']}

💡 这是从知识库检索到的相关内容。实际应用中，会使用 LLM（如 GPT、Claude）
   结合检索到的上下文生成更自然、准确的答案。

📚 相关来源：{', '.join([r['title'] for r in results])}
"""
        return "未找到相关信息"

    def get_statistics(self):
        """获取知识库统计信息"""
        print("\n" + "=" * 70)
        print("知识库统计")
        print("=" * 70)

        print(f"\n📊 统计信息：")
        print(f"   集合名称: {self.collection_name}")
        print(f"   文本块数量: {self.collection.num_entities}")

        # 统计类别
        categories = {}
        results = self.collection.query(
            expr="id != ''",
            output_fields=["category"],
            limit=1000
        )

        for result in results:
            cat = result['category']
            categories[cat] = categories.get(cat, 0) + 1

        print(f"\n   类别分布:")
        for cat, count in categories.items():
            print(f"     - {cat}: {count} 个文本块")

        print()


def demo_rag_system():
    """演示完整的 RAG 系统"""
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 20 + "知识库系统（RAG）演示" + " " * 25 + "║")
    print("╚" + "═" * 68 + "╝\n")

    try:
        # 1. 初始化
        kb = KnowledgeBase()
        kb.initialize()

        # 2. 创建集合
        kb.create_collection()

        # 3. 构建知识库
        kb.build_knowledge_base(KNOWLEDGE_BASE)

        # 4. 创建索引
        kb.create_index_and_load()

        # 5. 测试问答
        test_questions = [
            "Python 有哪些基本数据类型？",
            "Milvus 是做什么的？",
            "如何优化 SQL 查询性能？",
            "Docker 的核心概念是什么？",
            "什么是机器学习？"
        ]

        for question in test_questions:
            result = kb.answer_question(question, top_k=2)
            print(f"\n{'─' * 70}")
            print(f"💬 答案：\n")
            print(result['answer'])
            print(f"\n{'─' * 70}\n")

        # 6. 显示统计信息
        kb.get_statistics()

        print("=" * 70)
        print("✅ 演示完成！")
        print("=" * 70)

        print("\n💡 RAG 系统的关键点：")
        print("   1. 文档预处理：分块、清洗")
        print("   2. 向量化：使用合适的模型")
        print("   3. 存储：Milvus 向量数据库")
        print("   4. 检索：语义搜索找到相关文档")
        print("   5. 生成：LLM 结合上下文生成答案")
        print()
        print("💡 实际应用中的改进：")
        print("   1. 使用更好的文本分块策略")
        print("   2. 集成真实的 LLM（OpenAI、Claude 等）")
        print("   3. 添加答案质量评估")
        print("   4. 实现多轮对话")
        print("   5. 添加引用和溯源")

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    demo_rag_system()
