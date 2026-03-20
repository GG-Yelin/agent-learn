"""
示例1: mem0 基础记忆操作
演示：最基础的记忆添加、搜索、更新、删除操作

核心概念：
1. Memory 初始化和配置
2. 添加记忆（从对话中提取）
3. 搜索相关记忆
4. 更新和删除记忆
5. 用户级别的记忆管理

应用场景：
- 聊天机器人记住用户偏好
- 个人助手记住用户信息
- 客服系统记住客户历史
"""
from mem0 import Memory
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


def demo_basic_operations():
    """演示基础的记忆操作"""
    print("=" * 70)
    print("Mem0 基础记忆操作演示")
    print("=" * 70)

    # ========================================
    # 1. 初始化 Memory
    # ========================================
    print("\n📦 初始化 Mem0...")

    # 配置（使用 OpenAI + Milvus）
    # 注意：需要设置 OPENAI_API_KEY 环境变量
    config = {
        "vector_store": {
            "provider": "milvus",
            "config": {
                "collection_name": "basic_memory_demo",
                "host": "localhost",
                "port": 19530,
            }
        }
    }

    try:
        memory = Memory.from_config(config)
        print("✅ Memory 初始化成功")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        print("\n💡 提示：")
        print("   1. 确保已设置 OPENAI_API_KEY 环境变量")
        print("   2. 确保 Milvus 服务已启动（docker run -d -p 19530:19530 milvusdb/milvus:latest standalone）")
        return

    # ========================================
    # 2. 添加记忆
    # ========================================
    print("\n" + "=" * 70)
    print("添加记忆")
    print("=" * 70)

    # 用户A的对话
    user_id_a = "alice"
    print(f"\n👤 用户: {user_id_a}")

    messages_a = [
        {"role": "user", "content": "嗨，我是 Alice，我喜欢吃意大利菜"},
        {"role": "assistant", "content": "你好 Alice！我记住了，你喜欢意大利菜。"}
    ]

    print("💬 添加对话记忆...")
    result_a = memory.add(messages_a, user_id=user_id_a)
    print(f"✅ 添加成功！记忆数量: {len(result_a['results'])}")
    for mem in result_a['results']:
        print(f"   - {mem['memory']}")

    # 继续添加更多信息
    messages_a2 = [
        {"role": "user", "content": "我住在北京，是一名软件工程师"},
        {"role": "assistant", "content": "明白了，你在北京做软件开发。"}
    ]

    result_a2 = memory.add(messages_a2, user_id=user_id_a)
    print(f"\n💬 添加第二轮对话...")
    print(f"✅ 新增记忆: {len(result_a2['results'])} 条")
    for mem in result_a2['results']:
        print(f"   - {mem['memory']}")

    # 用户B的对话（不同用户，独立记忆）
    user_id_b = "bob"
    print(f"\n👤 用户: {user_id_b}")

    messages_b = [
        {"role": "user", "content": "我叫 Bob，喜欢看科幻电影和打篮球"},
        {"role": "assistant", "content": "Nice to meet you Bob! 我记下了你的爱好。"}
    ]

    result_b = memory.add(messages_b, user_id=user_id_b)
    print(f"✅ Bob 的记忆已添加: {len(result_b['results'])} 条")
    for mem in result_b['results']:
        print(f"   - {mem['memory']}")

    # ========================================
    # 3. 搜索记忆
    # ========================================
    print("\n" + "=" * 70)
    print("搜索记忆")
    print("=" * 70)

    # 搜索 Alice 的记忆
    print(f"\n🔍 搜索问题: 'Alice 喜欢什么？'")
    search_results = memory.search(
        query="Alice 喜欢什么？",
        user_id=user_id_a,
        limit=3
    )

    print(f"✅ 找到 {len(search_results['results'])} 条相关记忆：\n")
    for i, result in enumerate(search_results['results'], 1):
        print(f"  {i}. {result['memory']}")
        print(f"     相关度分数: {result.get('score', 'N/A')}")
        print()

    # 搜索 Bob 的记忆
    print(f"🔍 搜索问题: 'Bob 的爱好是什么？'")
    search_results_b = memory.search(
        query="Bob 的爱好是什么？",
        user_id=user_id_b,
        limit=3
    )

    print(f"✅ 找到 {len(search_results_b['results'])} 条相关记忆：\n")
    for i, result in enumerate(search_results_b['results'], 1):
        print(f"  {i}. {result['memory']}")
        print()

    # ========================================
    # 4. 获取所有记忆
    # ========================================
    print("=" * 70)
    print("获取所有记忆")
    print("=" * 70)

    print(f"\n📚 Alice 的所有记忆：")
    all_memories_a = memory.get_all(user_id=user_id_a)
    for i, mem in enumerate(all_memories_a['results'], 1):
        print(f"  {i}. {mem['memory']}")
        print(f"     ID: {mem['id']}")
        print()

    print(f"📚 Bob 的所有记忆：")
    all_memories_b = memory.get_all(user_id=user_id_b)
    for i, mem in enumerate(all_memories_b['results'], 1):
        print(f"  {i}. {mem['memory']}")
        print(f"     ID: {mem['id']}")
        print()

    # ========================================
    # 5. 更新记忆
    # ========================================
    print("=" * 70)
    print("更新记忆")
    print("=" * 70)

    # 获取第一条记忆的 ID
    if all_memories_a['results']:
        memory_id = all_memories_a['results'][0]['id']
        old_memory = all_memories_a['results'][0]['memory']

        print(f"\n🔄 更新记忆...")
        print(f"   旧记忆: {old_memory}")

        # 更新记忆
        updated_result = memory.update(
            memory_id=memory_id,
            data="Alice 喜欢吃意大利菜，尤其是披萨和意面"
        )

        print(f"   新记忆: {updated_result.get('message', '更新成功')}")
        print("✅ 更新完成")

    # ========================================
    # 6. 验证记忆持久化
    # ========================================
    print("\n" + "=" * 70)
    print("验证记忆持久化")
    print("=" * 70)

    print("\n💾 记忆已持久化到 Qdrant 数据库")
    print("   即使程序重启，记忆依然存在")
    print("   可以通过 user_id 随时检索")

    # ========================================
    # 7. 删除记忆（可选）
    # ========================================
    print("\n" + "=" * 70)
    print("清理演示（删除记忆）")
    print("=" * 70)

    print("\n🗑️  是否清理演示数据？")
    print("   注意：这会删除本次演示创建的所有记忆")

    # 这里不自动删除，用户可以手动运行
    # memory.delete_all(user_id=user_id_a)
    # memory.delete_all(user_id=user_id_b)
    # print("✅ 清理完成")

    print("   提示：取消注释上面的代码可以清理数据")

    # ========================================
    # 总结
    # ========================================
    print("\n" + "=" * 70)
    print("✅ 演示完成！")
    print("=" * 70)

    print("\n💡 核心要点：")
    print("   1. Memory 对象管理所有记忆操作")
    print("   2. user_id 用于隔离不同用户的记忆")
    print("   3. 记忆会自动从对话中提取关键信息")
    print("   4. 搜索使用语义相似度，不是关键词匹配")
    print("   5. 记忆持久化到向量数据库")

    print("\n📖 下一步：")
    print("   - 运行 02_chat_with_memory.py 看实际聊天应用")
    print("   - 运行 03_advanced_features.py 学习高级功能")


if __name__ == "__main__":
    demo_basic_operations()
