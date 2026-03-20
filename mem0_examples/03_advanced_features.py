"""
示例3: mem0 高级特性
演示：元数据过滤、多层级记忆、图记忆、自定义配置

高级功能：
1. 元数据（Metadata）和过滤
2. 多层级记忆（User、Agent、Session）
3. 图记忆（Graph Memory）- 实体和关系
4. 自定义类别（Custom Categories）
5. 高级搜索和过滤

应用场景：
- 多租户系统（按组织/项目隔离）
- 复杂实体关系管理
- 多 Agent 协作系统
- 企业级应用
"""
from mem0 import Memory
import os
from dotenv import load_dotenv

load_dotenv()


def demo_metadata_and_filtering():
    """演示元数据和过滤功能"""
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 20 + "元数据和过滤演示" + " " * 26 + "║")
    print("╚" + "═" * 68 + "╝\n")

    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "metadata_demo",
                "host": "localhost",
                "port": 19530,
            }
        }
    }

    memory = Memory.from_config(config)

    # ========================================
    # 1. 添加带元数据的记忆
    # ========================================
    print("=" * 70)
    print("添加带元数据的记忆")
    print("=" * 70)

    user_id = "user_metadata_demo"

    # 添加工作相关记忆
    print("\n💼 添加工作相关记忆...")
    work_messages = [
        {"role": "user", "content": "我在做一个电商项目，使用 Django 框架"},
        {"role": "assistant", "content": "了解了，Django 电商项目。"}
    ]

    memory.add(
        work_messages,
        user_id=user_id,
        metadata={
            "category": "work",
            "project": "ecommerce",
            "priority": 8
        }
    )
    print("✅ 工作记忆已添加（category=work, priority=8）")

    # 添加个人相关记忆
    print("\n🏠 添加个人相关记忆...")
    personal_messages = [
        {"role": "user", "content": "周末我喜欢去爬山和摄影"},
        {"role": "assistant", "content": "很棒的户外爱好！"}
    ]

    memory.add(
        personal_messages,
        user_id=user_id,
        metadata={
            "category": "personal",
            "type": "hobby",
            "priority": 5
        }
    )
    print("✅ 个人记忆已添加（category=personal, priority=5）")

    # 添加学习相关记忆
    print("\n📚 添加学习相关记忆...")
    learning_messages = [
        {"role": "user", "content": "我正在学习 LangGraph 和向量数据库"},
        {"role": "assistant", "content": "这是很前沿的 AI 技术！"}
    ]

    memory.add(
        learning_messages,
        user_id=user_id,
        metadata={
            "category": "learning",
            "topic": "AI",
            "priority": 9
        }
    )
    print("✅ 学习记忆已添加（category=learning, priority=9）")

    # ========================================
    # 2. 使用过滤器搜索
    # ========================================
    print("\n" + "=" * 70)
    print("使用过滤器搜索记忆")
    print("=" * 70)

    # 搜索工作相关记忆
    print("\n🔍 搜索: 仅工作相关记忆")
    work_results = memory.search(
        query="项目",
        user_id=user_id,
        filters={"category": "work"}
    )

    print(f"✅ 找到 {len(work_results['results'])} 条工作记忆：")
    for mem in work_results['results']:
        print(f"   - {mem['memory']}")
        print(f"     元数据: {mem.get('metadata', {})}")

    # 搜索高优先级记忆
    print("\n🔍 搜索: 优先级 >= 8 的记忆")
    high_priority_results = memory.search(
        query="",  # 空查询，主要靠过滤
        user_id=user_id,
        filters={
            "priority": {"gte": 8}  # greater than or equal
        },
        limit=10
    )

    print(f"✅ 找到 {len(high_priority_results['results'])} 条高优先级记忆：")
    for mem in high_priority_results['results']:
        print(f"   - {mem['memory']}")
        print(f"     优先级: {mem.get('metadata', {}).get('priority')}")

    # 复杂过滤：AND/OR 逻辑
    print("\n🔍 搜索: category=learning AND priority >= 8")
    complex_results = memory.search(
        query="学习",
        user_id=user_id,
        filters={
            "AND": [
                {"category": "learning"},
                {"priority": {"gte": 8}}
            ]
        }
    )

    print(f"✅ 找到 {len(complex_results['results'])} 条匹配记忆：")
    for mem in complex_results['results']:
        print(f"   - {mem['memory']}")

    print("\n" + "=" * 70)


def demo_multi_level_memory():
    """演示多层级记忆（User、Agent、Session）"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 24 + "多层级记忆演示" + " " * 26 + "║")
    print("╚" + "═" * 68 + "╝\n")

    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "multilevel_demo",
                "host": "localhost",
                "port": 19530,
            }
        }
    }

    memory = Memory.from_config(config)

    # ========================================
    # 1. 用户级记忆
    # ========================================
    print("=" * 70)
    print("用户级记忆（User Memory）")
    print("=" * 70)

    print("\n💡 用途：长期用户偏好和特征")

    messages = [
        {"role": "user", "content": "我是产品经理 Alice，喜欢数据驱动决策"},
        {"role": "assistant", "content": "记住了！"}
    ]

    memory.add(messages, user_id="alice")
    print("✅ 用户记忆已添加（user_id='alice'）")

    # ========================================
    # 2. Agent 级记忆
    # ========================================
    print("\n" + "=" * 70)
    print("Agent 级记忆（Agent Memory）")
    print("=" * 70)

    print("\n💡 用途：Agent 特定的配置和状态")

    agent_messages = [
        {"role": "system", "content": "搜索 Agent 配置：优先使用 Google 搜索，结果限制 5 条"},
        {"role": "assistant", "content": "配置已记录"}
    ]

    memory.add(agent_messages, agent_id="search_agent")
    print("✅ Agent 记忆已添加（agent_id='search_agent'）")

    # ========================================
    # 3. Session 级记忆
    # ========================================
    print("\n" + "=" * 70)
    print("Session 级记忆（Run Memory）")
    print("=" * 70)

    print("\n💡 用途：单次会话的临时上下文")

    session_messages = [
        {"role": "user", "content": "我们正在讨论 Q4 的产品规划"},
        {"role": "assistant", "content": "好的，专注 Q4 规划。"}
    ]

    memory.add(session_messages, run_id="session_20240320_001")
    print("✅ Session 记忆已添加（run_id='session_20240320_001'）")

    # ========================================
    # 4. 组合记忆层级
    # ========================================
    print("\n" + "=" * 70)
    print("组合多层级记忆")
    print("=" * 70)

    print("\n💡 同时指定多个层级，实现精确隔离")

    combined_messages = [
        {"role": "user", "content": "在这次电商项目会议中，我们决定使用微服务架构"},
        {"role": "assistant", "content": "记录了这次会议决策。"}
    ]

    memory.add(
        combined_messages,
        user_id="alice",
        agent_id="meeting_assistant",
        run_id="meeting_20240320"
    )
    print("✅ 组合记忆已添加（user + agent + run）")

    # ========================================
    # 5. 按层级搜索
    # ========================================
    print("\n" + "=" * 70)
    print("按层级搜索记忆")
    print("=" * 70)

    print("\n🔍 搜索 Alice 的所有记忆：")
    alice_memories = memory.get_all(user_id="alice")
    print(f"✅ 找到 {len(alice_memories['results'])} 条")
    for mem in alice_memories['results']:
        print(f"   - {mem['memory']}")

    print("\n🔍 搜索 search_agent 的配置：")
    agent_memories = memory.get_all(agent_id="search_agent")
    print(f"✅ 找到 {len(agent_memories['results'])} 条")
    for mem in agent_memories['results']:
        print(f"   - {mem['memory']}")

    print("\n" + "=" * 70)


def demo_graph_memory():
    """演示图记忆功能"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 22 + "图记忆（Graph Memory）" + " " * 22 + "║")
    print("╚" + "═" * 68 + "╝\n")

    print("💡 图记忆用于跟踪实体和关系")
    print("   例如：Alice 是 Bob 的经理，Bob 负责前端开发")
    print()

    # 注意：图记忆需要额外配置 graph_store
    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "graph_demo",
                "host": "localhost",
                "port": 19530,
            }
        },
        "graph_store": {
            "provider": "neo4j",  # 需要 Neo4j 数据库
            "config": {
                "url": "neo4j://localhost:7687",
                "username": "neo4j",
                "password": "password"
            }
        },
        "version": "v1.1"  # 图记忆需要 v1.1
    }

    print("=" * 70)
    print("图记忆配置")
    print("=" * 70)

    print("\n📋 配置说明：")
    print("   vector_store: Milvus（存储向量）")
    print("   graph_store: Neo4j（存储实体和关系）")
    print()

    print("⚠️  注意：图记忆需要：")
    print("   1. 安装: pip install 'mem0ai[graph]'")
    print("   2. Neo4j 数据库运行中")
    print("   3. 设置 version='v1.1'")
    print()

    print("💡 使用示例代码：")
    print("""
    # 启用图记忆
    memory = Memory.from_config(config)

    # 添加时启用图功能
    result = memory.add(
        messages,
        user_id="alice",
        metadata={"enable_graph": True}
    )

    # 图记忆会自动提取：
    # - 实体（人物、地点、概念）
    # - 关系（谁是谁的什么）
    """)

    print("\n📚 示例场景：")
    print("   输入: 'Alice 是 TechCorp 的产品经理，她管理 Bob 和 Carol'")
    print("   图记忆会提取:")
    print("     节点: Alice, Bob, Carol, TechCorp")
    print("     关系: Alice -[管理]-> Bob")
    print("            Alice -[管理]-> Carol")
    print("            Alice -[工作于]-> TechCorp")

    print("\n" + "=" * 70)


def demo_custom_categories():
    """演示自定义类别"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 26 + "自定义类别演示" + " " * 24 + "║")
    print("╚" + "═" * 68 + "╝\n")

    print("💡 自定义类别用于项目特定的记忆组织")
    print()

    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "custom_categories_demo",
                "host": "localhost",
                "port": 19530,
            }
        },
        "custom_categories": [
            {
                "name": "customer_preferences",
                "instruction": "提取客户的偏好、购买习惯、产品喜好"
            },
            {
                "name": "technical_context",
                "instruction": "提取技术栈、架构决策、技术问题"
            },
            {
                "name": "business_rules",
                "instruction": "提取业务规则、流程、政策决策"
            }
        ]
    }

    memory = Memory.from_config(config)
    user_id = "custom_cat_user"

    print("=" * 70)
    print("使用自定义类别")
    print("=" * 70)

    # 添加不同类别的记忆
    messages_1 = [
        {"role": "user", "content": "客户通常在促销期间购买，喜欢包邮"},
        {"role": "assistant", "content": "记录了客户购买偏好"}
    ]

    print("\n💬 添加客户偏好记忆...")
    memory.add(messages_1, user_id=user_id)
    print("✅ 已添加（自动分类到 customer_preferences）")

    messages_2 = [
        {"role": "user", "content": "我们决定使用微服务架构，前端用 React，后端用 Python FastAPI"},
        {"role": "assistant", "content": "技术栈已确定"}
    ]

    print("\n💬 添加技术决策记忆...")
    memory.add(messages_2, user_id=user_id)
    print("✅ 已添加（自动分类到 technical_context）")

    # 搜索所有记忆
    print("\n🔍 搜索所有记忆...")
    all_results = memory.get_all(user_id=user_id)

    print(f"\n📚 所有记忆（共 {len(all_results['results'])} 条）：")
    for i, mem in enumerate(all_results['results'], 1):
        print(f"  {i}. {mem['memory']}")
        print(f"     类别: {mem.get('metadata', {}).get('category', 'N/A')}")

    print("\n" + "=" * 70)


def demo_multi_agent_memory():
    """演示多 Agent 记忆管理"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 24 + "多 Agent 记忆演示" + " " * 24 + "║")
    print("╚" + "═" * 68 + "╝\n")

    print("💡 多 Agent 系统中，每个 Agent 有自己的记忆")
    print()

    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "multi_agent_demo",
                "host": "localhost",
                "port": 19530,
            }
        }
    }

    memory = Memory.from_config(config)

    print("=" * 70)
    print("多 Agent 协作场景")
    print("=" * 70)

    # Agent 1: 搜索 Agent
    print("\n🤖 Agent 1: 搜索 Agent")
    search_agent_msgs = [
        {"role": "system", "content": "搜索 Agent 配置：使用 DuckDuckGo，返回前5条结果"},
        {"role": "assistant", "content": "配置已保存"}
    ]
    memory.add(search_agent_msgs, agent_id="search_agent")
    print("✅ 搜索 Agent 配置已保存")

    # Agent 2: 分析 Agent
    print("\n🤖 Agent 2: 分析 Agent")
    analysis_agent_msgs = [
        {"role": "system", "content": "分析 Agent 配置：专注数据分析，使用 pandas 和 matplotlib"},
        {"role": "assistant", "content": "配置已保存"}
    ]
    memory.add(analysis_agent_msgs, agent_id="analysis_agent")
    print("✅ 分析 Agent 配置已保存")

    # Agent 3: 写作 Agent
    print("\n🤖 Agent 3: 写作 Agent")
    writer_agent_msgs = [
        {"role": "system", "content": "写作 Agent 配置：撰写技术博客，风格简洁清晰"},
        {"role": "assistant", "content": "配置已保存"}
    ]
    memory.add(writer_agent_msgs, agent_id="writer_agent")
    print("✅ 写作 Agent 配置已保存")

    # 为特定用户添加 Agent 交互记忆
    print("\n" + "=" * 70)
    print("用户与 Agent 交互记忆")
    print("=" * 70)

    user_id = "project_manager"

    # 用户 + 搜索 Agent
    print(f"\n👤 {user_id} 使用搜索 Agent")
    interaction_1 = [
        {"role": "user", "content": "搜索最新的 AI Agent 框架"},
        {"role": "assistant", "content": "已为你搜索到相关信息"}
    ]
    memory.add(interaction_1, user_id=user_id, agent_id="search_agent")
    print("✅ 交互记忆已保存（user + agent）")

    # 用户 + 分析 Agent
    print(f"\n👤 {user_id} 使用分析 Agent")
    interaction_2 = [
        {"role": "user", "content": "分析上周的用户增长数据"},
        {"role": "assistant", "content": "分析完成，增长率 15%"}
    ]
    memory.add(interaction_2, user_id=user_id, agent_id="analysis_agent")
    print("✅ 交互记忆已保存（user + agent）")

    # 检索不同 Agent 的记忆
    print("\n" + "=" * 70)
    print("检索 Agent 记忆")
    print("=" * 70)

    print("\n🔍 检索搜索 Agent 的所有记忆：")
    search_memories = memory.get_all(agent_id="search_agent")
    for mem in search_memories['results']:
        print(f"   - {mem['memory']}")

    print("\n🔍 检索用户与分析 Agent 的交互：")
    user_agent_memories = memory.search(
        query="分析",
        user_id=user_id,
        agent_id="analysis_agent",
        limit=5
    )
    for mem in user_agent_memories['results']:
        print(f"   - {mem['memory']}")

    print("\n" + "=" * 70)


def demo_advanced_search():
    """演示高级搜索功能"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 26 + "高级搜索演示" + " " * 26 + "║")
    print("╚" + "═" * 68 + "╝\n")

    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "advanced_search_demo",
                "host": "localhost",
                "port": 19530,
            }
        }
    }

    memory = Memory.from_config(config)
    user_id = "advanced_user"

    # 添加测试数据
    print("=" * 70)
    print("准备测试数据")
    print("=" * 70)

    test_data = [
        {
            "messages": [
                {"role": "user", "content": "完成了用户认证模块的开发"},
                {"role": "assistant", "content": "很好！"}
            ],
            "metadata": {"type": "task", "status": "completed", "priority": 8, "date": "2024-03-15"}
        },
        {
            "messages": [
                {"role": "user", "content": "需要优化数据库查询性能"},
                {"role": "assistant", "content": "记录下来了"}
            ],
            "metadata": {"type": "task", "status": "pending", "priority": 9, "date": "2024-03-18"}
        },
        {
            "messages": [
                {"role": "user", "content": "团队决定使用 Redis 做缓存"},
                {"role": "assistant", "content": "技术决策已记录"}
            ],
            "metadata": {"type": "decision", "category": "technical", "priority": 7, "date": "2024-03-16"}
        },
        {
            "messages": [
                {"role": "user", "content": "客户反馈希望增加深色模式"},
                {"role": "assistant", "content": "用户需求已记录"}
            ],
            "metadata": {"type": "feedback", "source": "customer", "priority": 6, "date": "2024-03-17"}
        }
    ]

    print(f"\n💾 添加 {len(test_data)} 条测试记忆...\n")
    for i, data in enumerate(test_data, 1):
        memory.add(data["messages"], user_id=user_id, metadata=data["metadata"])
        print(f"  {i}. 已添加: {data['messages'][0]['content'][:30]}...")

    print("\n✅ 测试数据准备完成")

    # ========================================
    # 高级搜索示例
    # ========================================
    print("\n" + "=" * 70)
    print("高级搜索示例")
    print("=" * 70)

    # 1. 基础搜索
    print("\n🔍 1. 基础搜索 - '数据库'")
    results = memory.search(query="数据库", user_id=user_id, limit=3)
    for mem in results['results']:
        print(f"   - {mem['memory']}")

    # 2. 元数据过滤 - 单条件
    print("\n🔍 2. 过滤 - 仅待办任务（status=pending）")
    results = memory.search(
        query="",
        user_id=user_id,
        filters={"status": "pending"},
        limit=10
    )
    for mem in results['results']:
        print(f"   - {mem['memory']}")
        print(f"     状态: {mem.get('metadata', {}).get('status')}")

    # 3. 元数据过滤 - 范围查询
    print("\n🔍 3. 过滤 - 高优先级（priority >= 8）")
    results = memory.search(
        query="",
        user_id=user_id,
        filters={"priority": {"gte": 8}},
        limit=10
    )
    for mem in results['results']:
        print(f"   - {mem['memory']}")
        print(f"     优先级: {mem.get('metadata', {}).get('priority')}")

    # 4. 复合过滤 - AND
    print("\n🔍 4. 复合过滤 - 高优先级的待办任务（AND）")
    results = memory.search(
        query="",
        user_id=user_id,
        filters={
            "AND": [
                {"status": "pending"},
                {"priority": {"gte": 8}}
            ]
        },
        limit=10
    )
    for mem in results['results']:
        print(f"   - {mem['memory']}")
        print(f"     {mem.get('metadata', {})}")

    # 5. 复合过滤 - OR
    print("\n🔍 5. 复合过滤 - 技术决策或客户反馈（OR）")
    results = memory.search(
        query="",
        user_id=user_id,
        filters={
            "OR": [
                {"type": "decision"},
                {"type": "feedback"}
            ]
        },
        limit=10
    )
    for mem in results['results']:
        print(f"   - {mem['memory']}")
        print(f"     类型: {mem.get('metadata', {}).get('type')}")

    print("\n" + "=" * 70)
    print("✅ 高级搜索演示完成")
    print("=" * 70)

    print("\n💡 过滤操作符：")
    print("   - 相等: {'field': 'value'}")
    print("   - 大于: {'field': {'gt': value}}")
    print("   - 大于等于: {'field': {'gte': value}}")
    print("   - 小于: {'field': {'lt': value}}")
    print("   - 小于等于: {'field': {'lte': value}}")
    print("   - AND: {'AND': [filter1, filter2]}")
    print("   - OR: {'OR': [filter1, filter2]}")
    print("   - NOT: {'NOT': filter}")


def main():
    """运行所有演示"""
    print("\n" + "=" * 70)
    print("Mem0 高级特性演示")
    print("=" * 70)

    try:
        # 1. 元数据和过滤
        demo_metadata_and_filtering()

        # 2. 多层级记忆
        demo_multi_level_memory()

        # 3. 图记忆（说明）
        demo_graph_memory()

        # 4. 自定义类别
        demo_custom_categories()

        # 5. 高级搜索
        demo_advanced_search()

        print("\n" + "=" * 70)
        print("✅ 所有演示完成！")
        print("=" * 70)

        print("\n💡 高级特性总结：")
        print("   1. 元数据 - 灵活的记忆标注和分类")
        print("   2. 多层级 - User/Agent/Session 隔离")
        print("   3. 图记忆 - 实体关系跟踪")
        print("   4. 自定义类别 - 项目特定的记忆组织")
        print("   5. 高级过滤 - 复杂查询条件")

        print("\n📖 实际应用建议：")
        print("   1. 根据业务需求选择合适的记忆层级")
        print("   2. 合理使用元数据进行分类和过滤")
        print("   3. 图记忆适合复杂实体关系场景")
        print("   4. 自定义类别提高记忆组织效率")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

        print("\n💡 检查事项：")
        print("   1. Milvus 服务是否运行")
        print("   2. OPENAI_API_KEY 是否设置")
        print("   3. 网络连接是否正常")


if __name__ == "__main__":
    main()
