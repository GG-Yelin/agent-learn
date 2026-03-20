"""
依赖检查脚本
检查所有框架的依赖是否正确安装
"""
import sys


def check_package(package_name, min_version=None):
    """检查包是否安装"""
    try:
        module = __import__(package_name.replace('-', '_'))
        version = getattr(module, '__version__', 'unknown')
        status = "✅"

        if min_version and version != 'unknown':
            # 简单版本比较
            if version >= min_version:
                status = "✅"
            else:
                status = f"⚠️  (需要 >= {min_version})"

        print(f"{status} {package_name:30s} {version}")
        return True
    except ImportError:
        print(f"❌ {package_name:30s} 未安装")
        return False


def main():
    print("=" * 70)
    print("AI Agent 学习项目 - 依赖检查")
    print("=" * 70)

    all_ok = True

    # LangGraph 框架依赖
    print("\n📦 LangGraph 框架:")
    print("-" * 70)
    all_ok &= check_package("langgraph", "0.2.0")
    all_ok &= check_package("langchain_core", "0.3.0")
    all_ok &= check_package("langchain_openai")
    all_ok &= check_package("langgraph_checkpoint")

    # Milvus 向量数据库依赖
    print("\n📦 Milvus 向量数据库:")
    print("-" * 70)
    all_ok &= check_package("pymilvus", "2.4.0")
    all_ok &= check_package("sentence_transformers", "2.0.0")
    all_ok &= check_package("numpy", "1.26.0")
    all_ok &= check_package("pandas", "2.0.0")

    # Mem0 记忆系统依赖
    print("\n📦 Mem0 记忆系统:")
    print("-" * 70)
    all_ok &= check_package("mem0ai")
    all_ok &= check_package("openai", "1.0.0")
    all_ok &= check_package("qdrant_client", "1.0.0")

    # 通用依赖
    print("\n📦 通用依赖:")
    print("-" * 70)
    all_ok &= check_package("torch", "2.0.0")
    all_ok &= check_package("transformers", "4.0.0")
    all_ok &= check_package("tqdm")
    all_ok &= check_package("dotenv")

    # 总结
    print("\n" + "=" * 70)
    if all_ok:
        print("✅ 所有依赖检查通过！")
        print("\n🚀 可以开始学习:")
        print("   - LangGraph: cd langgraph_examples && python 01_simple_graph.py")
        print("   - Milvus:    cd milvus_examples && python 01_basic_operations.py")
        print("   - Mem0:      cd mem0_examples && python 01_basic_memory.py")
    else:
        print("❌ 部分依赖缺失或版本不匹配")
        print("\n🔧 修复建议:")
        print("   cd /Users/wangyubj15/py-project/agent-learn")
        print("   source .venv/bin/activate")
        print("   pip install -r langgraph_examples/requirements.txt  # 如果存在")
        print("   pip install -r milvus_examples/requirements.txt")
        print("   pip install -r mem0_examples/requirements.txt")
        return 1

    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
