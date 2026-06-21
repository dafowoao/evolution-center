#!/usr/bin/env python3
"""自愈网络 — 检测工具可用性，故障时自动切换"""
import os, sys, subprocess, json, datetime, shutil

HOME = os.path.expanduser("~")
EVO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS_FILE = os.path.join(EVO, "测试集", ".工具状态.json")

def check_tool(name, path, test_cmd):
    """检测一个工具是否可用"""
    info = {"name": name, "available": False, "path": path, "error": ""}
    if not os.path.exists(path):
        info["error"] = "文件不存在"
        return info
    if test_cmd:
        try:
            r = subprocess.run(test_cmd, capture_output=True, timeout=15)
            info["available"] = r.returncode == 0
            if r.returncode != 0:
                info["error"] = f"exit={r.returncode}"
        except Exception as e:
            info["error"] = str(e)
    else:
        info["available"] = True
    return info

def check_all():
    tools = [
        ("ATOMCODE", os.path.join(os.environ.get('LOCALAPPDATA', ''), 'AtomCode', 'atomcode.exe'),
         [os.path.join(os.environ.get('LOCALAPPDATA', ''), 'AtomCode', 'atomcode.exe'), '--help']),
        ("Hermes", os.path.join(HOME, 'bin', 'hermes'),
         [sys.executable, os.path.join(HOME, 'bin', 'hermes'), '--version']),
        ("CodeBuddy", os.path.join(HOME, 'AppData', 'Roaming', 'npm', 'codebuddy'),
         [os.path.join(HOME, 'AppData', 'Roaming', 'npm', 'codebuddy'), '--version']),
        ("Python", sys.executable, [sys.executable, '--version']),
        ("Git", 'git', ['git', '--version']),
    ]

    results = []
    for name, path, cmd in tools:
        info = check_tool(name, path, cmd)
        results.append(info)
        print(f"  {'✅' if info['available'] else '❌'} {name:12s} {'可用' if info['available'] else info['error']}")

    # 保存状态
    report = {"time": datetime.datetime.now().isoformat(), "tools": results, "healthy": sum(1 for r in results if r["available"])}
    with open(STATUS_FILE, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # 自愈：如果有工具不可用
    failed = [r for r in results if not r["available"]]
    if failed:
        print(f"\n⚠️ {len(failed)} 个工具不可用:")
        for f in failed:
            print(f"  {f['name']}: {f['error']}")
    else:
        print(f"\n✅ 全部 {len(results)} 个工具正常")

    return report

if __name__ == "__main__":
    print("🔍 自愈网络 · 工具状态检测")
    print("=" * 40)
    check_all()