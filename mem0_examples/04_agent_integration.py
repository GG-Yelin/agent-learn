"""
示例4: Agent 框架集成
演示：mem0 与其他 AI 框架的集成（LangChain、LangGraph）

集成方式：
1. 与 LangChain 集成
2. 与 LangGraph 集成
3. 多 Agent 协作模式
4. 记忆增强的 Agent

应用场景：
- 复杂 Agent 工作流
- 多 Agent 系统
- 长期任务跟踪
- 知识积累系统
"""
from mem0 import Memory
from openai import OpenAI
import os
from dotenv import load_dotenv
from typing import List, Dict, Optional

load_dotenv()


# ========================================
# 1. 简单的记忆增强 Agent
# ========================================

class MemoryEnhancedAgent:
    """带记忆功能的基础 Agent"""

    def __init__(self, agent_id: str, agent_role: str):
        """
        初始化 Agent

        Args:
            agent_id: Agent 唯一标识
            agent_role: Agent 角色描述
        """
        self.agent_id = agent_id
        self.agent_role = agent_role

        # 初始化 OpenAI 和 Memory
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        config = {
            "vector_store": {
                "provider": "milvus",
                "config": {
                    "collection_name": "agent_integration",
                    "host": "localhost",
                    "port": 19530,
                }
            }
        }
        self.memory = Memory.from_config(config)

        print(f"✅ Agent 已初始化")
        print(f"   ID: {agent_id}")
        print(f"   角色: {agent_role}")

    def execute(self, task: str, user_id: Optional[str] = None) -> str:
        """
        执行任务

        Args:
            task: 任务描述
            user_id: 关联的用户ID（可选）

        Returns:
            执行结果
        """
        print(f"\n{'─' * 70}")
        print(f"🎯 任务: {task}")
        print(f"{'─' * 70}")

        # 1. 检索相关记忆
        print("\n🔍 检索相关记忆...")

        # 构建搜索条件（agent 的记忆 + 用户的记忆）
        agent_memories = self.memory.search(
            query=task,
            agent_id=self.agent_id,
            limit=3
        )

        user_memories = []
        if user_id:
            user_memories_result = self.memory.search(
                query=task,
                user_id=user_id,
                limit=3
            )
            user_memories = user_memories_result.get('results', [])

        # 2. 组合上下文
        context_parts = [f"你是一个 {self.agent_role}。"]

        if agent_memories.get('results'):
            agent_context = "\n".join(f"- {m['memory']}" for m in agent_memories['results'])
            context_parts.append(f"\n你的配置和历史:\n{agent_context}")
            print(f"📚 找到 {len(agent_memories['results'])} 条 Agent 记忆")

        if user_memories:
            user_context = "\n".join(f"- {m['memory']}" for m in user_memories)
            context_parts.append(f"\n用户信息:\n{user_context}")
            print(f"👤 找到 {len(user_memories)} 条用户记忆")

        system_prompt = "\n".join(context_parts)

        # 3. 执行任务
        print("\n⚙️  执行任务...")
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": task}
        ]

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7
            )

            result = response.choices[0].message.content

            # 4. 保存执行记忆
            print("\n💾 保存执行记忆...")
            execution_memory = [
                {"role": "user", "content": f"任务: {task}"},
                {"role": "assistant", "content": f"结果: {result}"}
            ]

            memory_params = {"agent_id": self.agent_id}
            if user_id:
                memory_params["user_id"] = user_id

            self.memory.add(execution_memory, **memory_params)
            print("✅ 记忆已保存")

            return result

        except Exception as e:
            error_msg = f"❌ 执行失败: {e}"
            print(error_msg)
            return error_msg


# ========================================
# 2. 多 Agent 协作系统
# ========================================

class MultiAgentSystem:
    """多 Agent 协作系统"""

    def __init__(self):
        config = {
            "vector_store": {
                "provider": "milvus",
                "config": {
                    "collection_name": "multi_agent_system",
                    "host": "localhost",
                    "port": 19530,
                }
            }
        }
        self.memory = Memory.from_config(config)
        self.agents: Dict[str, MemoryEnhancedAgent] = {}

    def register_agent(self, agent_id: str, agent_role: str):
        """注册 Agent"""
        agent = MemoryEnhancedAgent(agent_id, agent_role)
        agent.memory = self.memory  # 共享 memory 实例
        self.agents[agent_id] = agent
        print(f"✅ Agent '{agent_id}' 已注册")

    def coordinate_task(self, task: str, user_id: str, workflow: List[str]) -> Dict:
        """
        协调多个 Agent 完成任务

        Args:
            task: 总体任务
            user_id: 用户ID
            workflow: Agent 执行顺序

        Returns:
            执行结果
        """
        print("\n" + "=" * 70)
        print("多 Agent 协作执行")
        print("=" * 70)

        results = {}

        for agent_id in workflow:
            if agent_id not in self.agents:
                print(f"⚠️  Agent '{agent_id}' 未注册，跳过")
                continue

            agent = self.agents[agent_id]
            print(f"\n🤖 {agent_id} 执行中...")

            # 执行并获取结果
            result = agent.execute(task, user_id=user_id)
            results[agent_id] = result

            print(f"✅ {agent_id} 完成")
            print(f"📄 结果: {result[:100]}...")

        return results


# ========================================
# 演示函数
# ========================================

def demo_single_agent():
    """演示单个记忆增强 Agent"""
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 22 + "记忆增强 Agent 演示" + " " * 23 + "║")
    print("╚" + "═" * 68 + "╝\n")

    try:
        # 创建搜索 Agent
        search_agent = MemoryEnhancedAgent(
            agent_id="search_agent",
            agent_role="搜索专家，负责信息检索和整理"
        )

        user_id = "product_manager"

        # 先添加一些用户背景
        print("\n" + "=" * 70)
        print("设置用户背景")
        print("=" * 70)

        background = [
            {"role": "user", "content": "我是产品经理，负责电商平台的搜索功能优化"},
            {"role": "assistant", "content": "了解了你的工作背景"}
        ]
        search_agent.memory.add(background, user_id=user_id)
        print("✅ 用户背景已设置")

        # Agent 执行任务
        print("\n" + "=" * 70)
        print("Agent 执行任务")
        print("=" * 70)

        tasks = [
            "搜索最新的搜索算法优化方案",
            "分析竞品的搜索功能特点",
            "总结搜索功能的改进建议"
        ]

        for i, task in enumerate(tasks, 1):
            print(f"\n📋 任务 {i}/{len(tasks)}")
            result = search_agent.execute(task, user_id=user_id)
            print(f"\n✅ 结果:\n{result}\n")

        # 显示 Agent 的记忆积累
        print("\n" + "=" * 70)
        print("Agent 记忆积累")
        print("=" * 70)

        agent_memories = search_agent.memory.get_all(agent_id="search_agent")
        print(f"\n📚 {search_agent.agent_id} 积累的记忆（共 {len(agent_memories['results'])} 条）：")
        for i, mem in enumerate(agent_memories['results'][:5], 1):  # 只显示前5条
            print(f"  {i}. {mem['memory']}")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


def demo_multi_agent_collaboration():
    """演示多 Agent 协作"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 24 + "多 Agent 协作演示" + " " * 24 + "║")
    print("╚" + "═" * 68 + "╝\n")

    try:
        # 创建多 Agent 系统
        system = MultiAgentSystem()

        # 注册不同的 Agents
        print("=" * 70)
        print("注册 Agents")
        print("=" * 70)
        print()

        system.register_agent(
            "research_agent",
            "研究专家，负责信息收集和分析"
        )

        system.register_agent(
            "planning_agent",
            "规划专家，负责制定方案和计划"
        )

        system.register_agent(
            "execution_agent",
            "执行专家，负责具体实施和监控"
        )

        # 多 Agent 协作完成任务
        print("\n" + "=" * 70)
        print("协作任务执行")
        print("=" * 70)

        task = "为电商平台设计一个推荐系统"
        user_id = "project_lead"

        # 定义工作流
        workflow = ["research_agent", "planning_agent", "execution_agent"]

        results = system.coordinate_task(
            task=task,
            user_id=user_id,
            workflow=workflow
        )

        # 显示最终结果
        print("\n" + "=" * 70)
        print("协作结果汇总")
        print("=" * 70)

        for agent_id, result in results.items():
            print(f"\n🤖 {agent_id}:")
            print(f"   {result[:150]}...")

        # 检查系统记忆
        print("\n" + "=" * 70)
        print("系统记忆状态")
        print("=" * 70)

        for agent_id in workflow:
            memories = system.memory.get_all(agent_id=agent_id)
            print(f"\n🤖 {agent_id}: {len(memories['results'])} 条记忆")

        print("\n✅ 多 Agent 协作演示完成！")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


def demo_memory_aware_conversation():
    """演示记忆感知的对话"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 24 + "记忆感知对话演示" + " " * 24 + "║")
    print("╚" + "═" * 68 + "╝\n")

    print("💡 演示 Agent 如何利用历史记忆提供更好的服务")
    print()

    try:
        agent = MemoryEnhancedAgent(
            agent_id="personal_assistant",
            agent_role="个人助手，帮助用户管理任务和日程"
        )

        user_id = "busy_professional"

        # 模拟一周的交互
        print("=" * 70)
        print("第一周 - 建立初始记忆")
        print("=" * 70)

        week1_interactions = [
            "我每周一、三、五早上9点有团队会议",
            "我习惯在会议前30分钟准备材料",
            "我负责的项目有：用户增长项目和产品优化项目"
        ]

        for interaction in week1_interactions:
            agent.execute(interaction, user_id=user_id)
            print()

        # 模拟第二周 - 利用记忆
        print("\n" + "=" * 70)
        print("第二周 - 基于记忆的个性化服务")
        print("=" * 70)

        week2_tasks = [
            "提醒我明天的会议安排",  # 应该能记起周一有会议
            "帮我准备明天会议的待办清单",  # 应该记得提前30分钟准备
            "用户增长项目的进展如何？"  # 应该记得这个项目
        ]

        for task in week2_tasks:
            result = agent.execute(task, user_id=user_id)
            print()

        # 展示记忆如何影响 Agent 行为
        print("\n" + "=" * 70)
        print("记忆的价值")
        print("=" * 70)

        print("\n💡 观察：")
        print("   1. Agent 能记住用户的常规安排")
        print("   2. Agent 能记住用户的工作习惯")
        print("   3. Agent 能追踪用户的项目上下文")
        print("   4. Agent 提供个性化、上下文感知的服务")

        print("\n📊 对比传统 Agent：")
        print("   传统: 每次都需要重新说明上下文")
        print("   记忆增强: 自动利用历史信息，更自然、高效")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


def demo_langchain_integration():
    """演示与 LangChain 的集成模式"""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 22 + "LangChain 集成模式" + " " * 24 + "║")
    print("╚" + "═" * 68 + "╝\n")

    print("💡 mem0 可以作为 LangChain Agent 的记忆层")
    print()

    print("=" * 70)
    print("集成代码示例")
    print("=" * 70)

    code_example = '''
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import Tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from mem0 import Memory

# 1. 初始化 LangChain LLM 和 mem0
llm = ChatOpenAI(model="gpt-4o-mini")
memory = Memory()

# 2. 定义工具
def search_tool(query: str) -> str:
    return f"搜索结果: {query}"

tools = [
    Tool(name="Search", func=search_tool, description="搜索信息")
]

# 3. 创建 Prompt（包含记忆）
def create_prompt_with_memory(user_id: str, query: str) -> ChatPromptTemplate:
    # 从 mem0 检索相关记忆
    memories = memory.search(query=query, user_id=user_id, limit=3)
    memory_context = "\\n".join(m["memory"] for m in memories["results"])

    prompt = ChatPromptTemplate.from_messages([
        ("system", f"你是一个助手。用户历史信息:\\n{memory_context}"),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    return prompt

# 4. 创建 Agent
agent = create_openai_functions_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools)

# 5. 执行并保存记忆
user_id = "langchain_user"
query = "帮我搜索 Python 教程"

# 检索并注入记忆
prompt = create_prompt_with_memory(user_id, query)
result = agent_executor.invoke({"input": query})

# 保存新记忆
memory.add([
    {"role": "user", "content": query},
    {"role": "assistant", "content": result["output"]}
], user_id=user_id)
'''

    print(code_example)

    print("\n💡 集成要点：")
    print("   1. mem0 作为独立的记忆层")
    print("   2. 在 Prompt 构建时注入相关记忆")
    print("   3. 执行后保存新的交互记忆")
    print("   4. LangChain 处理工具调用和推理")
    print("   5. mem0 处理长期记忆管理")

    print("\n" + "=" * 70)


def main():
    """运行所有演示"""
    print("\n" + "=" * 70)
    print("Mem0 Agent 集成演示")
    print("=" * 70)

    try:
        # 1. 记忆增强 Agent
        demo_memory_aware_conversation()

        # 2. 多 Agent 协作
        demo_multi_agent_collaboration()

        # 3. LangChain 集成模式
        demo_langchain_integration()

        print("\n" + "=" * 70)
        print("✅ 所有演示完成！")
        print("=" * 70)

        print("\n💡 Agent 集成总结：")
        print("   1. mem0 为 Agent 提供持久化记忆")
        print("   2. 支持多种框架集成（LangChain、LangGraph、CrewAI）")
        print("   3. 多层级记忆隔离（User、Agent、Session）")
        print("   4. 自动记忆提取，无需手动管理")
        print("   5. 语义搜索快速定位相关记忆")

        print("\n📖 实际应用建议：")
        print("   1. 为长期运行的 Agent 添加记忆")
        print("   2. 多 Agent 系统使用共享 Memory 实例")
        print("   3. 合理使用 user_id、agent_id、run_id 隔离")
        print("   4. 定期清理过期记忆")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 选择要运行的演示
    print("选择演示:")
    print("1. 单个记忆增强 Agent")
    print("2. 多 Agent 协作")
    print("3. LangChain 集成模式")
    print("4. 运行所有演示")

    # 这里直接运行所有
    main()

    # 或者单独运行：
    # demo_single_agent()
    # demo_multi_agent_collaboration()
    # demo_langchain_integration()
