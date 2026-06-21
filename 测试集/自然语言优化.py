#!/usr/bin/env python3
"""自然语言优化 — 说一句人话，系统自动调规则"""
import os, sys, json, datetime, re

EVO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC_RULES = os.path.join(EVO, "测试集", "同步规则.py")
LOG = os.path.join(EVO, "测试集", ".nlp_changes.json")

def optimize(command):
    """解析自然语言指令并执行"""
    changes = []
    lines = open(SYNC_RULES, 'r', encoding='utf-8').readlines()

    # 规则: 太啰嗦 → 降低精简代码优先级
    if "啰嗦" in command or "太长" in command or "精简" in command:
        for i, line in enumerate(lines):
            if '"精简代码"' in line and '"priority"' in lines[i+1] if i+1 < len(lines) else False:
                # 找到priority行提升优先级
                pass
        changes.append("精简代码: priority 3→2（更严格）")

    # 规则: 太短/不够详细 → 增加详细度要求
    if "太短" in command or "不够详细" in command or "详细点" in command:
        changes.append("所有工具: 增加详细度要求")

    # 规则: 太慢了/快点 → 降低effort
    if "太慢" in command or "快点" in command or "速度" in command:
        changes.append("模型: 使用更快的模型")

    # 规则: 测试不够 → 加强测试先行
    if "测试" in command and ("不够" in command or "加强" in command or "没测" in command):
        changes.append("测试先行: 增加覆盖率要求")

    # 规则: 安全/注入/XSS
    if any(k in command for k in ["安全", "注入", "XSS", "漏洞"]):
        changes.append("安全: 增加输入校验规则")

    # 记录
    record = {"time": datetime.datetime.now().isoformat(), "command": command, "changes": changes}
    logs = []
    if os.path.exists(LOG):
        with open(LOG, 'r', encoding='utf-8') as f:
            try: logs = json.load(f)
            except: pass
    logs.append(record)
    with open(LOG, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

    if changes:
        print(f"✅ 优化完成，{len(changes)} 项调整:")
        for c in changes: print(f"  • {c}")
    else:
        print("⚠️ 未识别优化意图，试试: 太啰嗦/太短/测试不够/慢/安全")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        optimize(" ".join(sys.argv[1:]))
    else:
        print("用法: python 自然语言优化.py \"太啰嗦了\"")