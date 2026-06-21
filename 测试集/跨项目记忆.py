#!/usr/bin/env python3
"""跨项目记忆 — 把 memory 从 I:/1 扩展到全局"""
import os, sys, json, datetime, shutil

# 全局记忆目录（换项目也能访问）
GLOBAL_MEMORY = os.path.expanduser("~/.claude/global_memory")
EVO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def init():
    os.makedirs(GLOBAL_MEMORY, exist_ok=True)
    index = os.path.join(GLOBAL_MEMORY, "INDEX.md")
    if not os.path.exists(index):
        with open(index, 'w', encoding='utf-8') as f:
            f.write("# 全局记忆\n\n跨项目翻车记录和经验沉淀。\n\n")
    print(f"✅ 全局记忆已初始化: {GLOBAL_MEMORY}")

def sync():
    """把进化中心的反馈日志同步到全局记忆"""
    init()
    feedback = os.path.join(EVO, "反馈日志.md")
    if os.path.exists(feedback):
        with open(feedback, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        target = os.path.join(GLOBAL_MEMORY, "反馈日志.md")
        with open(target, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ 反馈日志已同步到全局记忆")
    else:
        print("⚠️ 反馈日志不存在")

def list_memories():
    """列出所有全局记忆"""
    init()
    files = [f for f in os.listdir(GLOBAL_MEMORY) if f.endswith('.md')]
    if files:
        print(f"\n📚 全局记忆 ({len(files)} 条):")
        for f in files:
            path = os.path.join(GLOBAL_MEMORY, f)
            size = os.path.getsize(path)
            print(f"  {f:30s} ({size} bytes)")
    else:
        print("暂无记忆")

if __name__ == "__main__":
    if "--sync" in sys.argv:
        sync()
    elif "--list" in sys.argv:
        list_memories()
    else:
        init()
        print(f"\n  用法:")
        print(f"    python 跨项目记忆.py        初始化")
        print(f"    python 跨项目记忆.py --sync  同步反馈日志")
        print(f"    python 跨项目记忆.py --list  查看记忆")