"""
示例2: 带记忆的聊天机器人
演示：构建一个能记住用户信息的智能聊天助手

核心功能：
1. 多轮对话管理
2. 自动记忆提取和存储
3. 基于历史记忆的个性化回复
4. 上下文感知对话

应用场景：
- 个人AI助手
- 客服机器人
- 教育辅导系统
- 健康咨询助手
"""
from mem0 import Memory
from openai import OpenAI
import os
from dotenv import load_dotenv
from typing import List, Dict

# 加载环境变量
load_dotenv()


class ChatbotWithMemory:
    """带记忆功能的聊天机器人"""

    def __init__(self, user_id: str):
        """
        初始化聊天机器人

        Args:
            user_id: 用户唯一标识
        """
        self.user_id = user_id
        self.conversation_history = []

        # 初始化 OpenAI 客户端
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        # 初始化 Memory
        config = {
            "vector_store": {
                "provider": "milvus",
                "config": {
                    "collection_name": "chatbot_memory",
                    "host": "localhost",
                    "port": 19530,
                }
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": "gpt-4o-mini",
                    "temperature": 0.7
                }
            }
        }

        self.memory = Memory.from_config(config)
        print(f"✅ 聊天机器人已初始化（用户: {user_id}）")

    def chat(self, user_message: str) -> str:
        """
        处理用户消息并返回回复

        Args:
            user_message: 用户输入

        Returns:
            助手回复
        """
        print(f"\n{'─' * 70}")
        print(f"👤 用户: {user_message}")

        # 1. 搜索相关记忆
        print("\n🔍 检索相关记忆...")
        relevant_memories = self.memory.search(
            query=user_message,
            user_id=self.user_id,
            limit=5
        )

        # 2. 构建上下文
        memories_context = ""
        if relevant_memories['results']:
            print(f"📚 找到 {len(relevant_memories['results'])} 条相关记忆：")
            memories_list = []
            for i, mem in enumerate(relevant_memories['results'], 1):
                print(f"   {i}. {mem['memory']}")
                memories_list.append(mem['memory'])

            memories_context = "\n".join(f"- {m}" for m in memories_list)
        else:
            print("📭 未找到相关记忆")

        # 3. 构建 Prompt
        system_prompt = f"""你是一个友好的 AI 助手。根据用户的历史记忆提供个性化的回复。

用户的历史记忆：
{memories_context if memories_context else "（暂无历史记忆）"}

请基于这些记忆，给出自然、个性化的回复。"""

        # 4. 调用 LLM 生成回复
        print("\n🤖 生成回复...")
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7
            )

            assistant_message = response.choices[0].message.content
            print(f"\n🤖 助手: {assistant_message}")

            # 5. 存储新的对话记忆
            print("\n💾 保存对话记忆...")
            conversation = [
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": assistant_message}
            ]

            memory_result = self.memory.add(conversation, user_id=self.user_id)

            if memory_result['results']:
                print(f"✅ 新增 {len(memory_result['results'])} 条记忆：")
                for mem in memory_result['results']:
                    print(f"   - {mem['memory']}")
            else:
                print("ℹ️  未提取到新记忆（对话内容可能不包含需要记住的信息）")

            # 6. 更新对话历史
            self.conversation_history.append({
                "user": user_message,
                "assistant": assistant_message
            })

            return assistant_message

        except Exception as e:
            error_msg = f"❌ 生成回复失败: {e}"
            print(error_msg)
            return error_msg

    def show_all_memories(self):
        """显示用户的所有记忆"""
        print("\n" + "=" * 70)
        print("所有记忆")
        print("=" * 70)

        all_memories = self.memory.get_all(user_id=self.user_id)

        if all_memories['results']:
            print(f"\n📚 {self.user_id} 的所有记忆（共 {len(all_memories['results'])} 条）：\n")
            for i, mem in enumerate(all_memories['results'], 1):
                print(f"  {i}. {mem['memory']}")
                print(f"     ID: {mem['id']}")
                if 'created_at' in mem:
                    print(f"     创建时间: {mem['created_at']}")
                print()
        else:
            print(f"\n📭 {self.user_id} 暂无记忆")

    def delete_all_memories(self):
        """删除用户的所有记忆"""
        print(f"\n🗑️  删除 {self.user_id} 的所有记忆...")
        self.memory.delete_all(user_id=self.user_id)
        print("✅ 删除完成")


def demo_chatbot():
    """演示聊天机器人"""
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 22 + "带记忆的聊天机器人" + " " * 24 + "║")
    print("╚" + "═" * 68 + "╝\n")

    try:
        # 创建聊天机器人
        chatbot = ChatbotWithMemory(user_id="alice_demo")

        # 模拟多轮对话
        conversations = [
            "你好！我是 Alice，一名产品经理",
            "我最近在学习 Python 和机器学习",
            "我工作中经常需要分析用户数据",
            "你能推荐一些数据分析的 Python 库吗？",  # 这里会用到之前的记忆
            "我对 AI Agent 框架也很感兴趣，有什么推荐？"
        ]

        print("\n" + "=" * 70)
        print("开始对话演示")
        print("=" * 70)

        for user_input in conversations:
            chatbot.chat(user_input)
            print()  # 空行分隔

        # 显示所有记忆
        chatbot.show_all_memories()

        # 演示记忆的持久性
        print("\n" + "=" * 70)
        print("演示记忆持久性")
        print("=" * 70)

        print("\n💡 创建新的聊天机器人实例（模拟程序重启）...")
        new_chatbot = ChatbotWithMemory(user_id="alice_demo")

        print("\n💬 新实例依然能访问之前的记忆：")
        new_chatbot.chat("我之前告诉过你我的职业，你还记得吗？")

        # 清理演示数据（可选）
        print("\n" + "=" * 70)
        print("清理演示数据")
        print("=" * 70)
        # chatbot.delete_all_memories()  # 取消注释以清理

        print("\n✅ 演示完成！")

        print("\n💡 关键特性：")
        print("   1. 自动记忆提取 - 无需手动标注")
        print("   2. 语义搜索 - 智能匹配相关记忆")
        print("   3. 持久化存储 - 跨会话保留")
        print("   4. 用户隔离 - 不同用户独立记忆")
        print("   5. 上下文感知 - 基于历史生成回复")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

        print("\n💡 常见问题：")
        print("   1. OPENAI_API_KEY 未设置")
        print("   2. Milvus 服务未启动")
        print("   3. 网络连接问题")


if __name__ == "__main__":
    demo_chatbot()
