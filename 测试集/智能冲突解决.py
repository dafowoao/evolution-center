#!/usr/bin/env python3
"""智能冲突解决 — NLP级规则矛盾检测"""
import os, sys, json, datetime

EVO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC = os.path.join(EVO, "测试集", "同步规则.py")

def analyze():
    """分析规则之间的语义冲突"""
    # 读取规则
    import ast, re
    with open(SYNC, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取所有规则名和描述
    rules = {}
    pattern = re.compile(r'"([^"]+)":\s*\{\s*"tools":\s*\[([^\]]+)\].*?"desc":\s*"([^"]+)"')
    for m in pattern.finditer(content):
        name, tools_str, desc = m.groups()
        tools = [t.strip().strip('"') for t in tools_str.split(',')]
        rules[name] = {"tools": tools, "desc": desc}

    conflicts = []

    # 检测1: 相反操作对
    opposites = [
        ("必须", "禁止"), ("要", "不要"), ("加", "删"),
        ("大", "小"), ("多", "少"), ("长", "短"),
        ("详细", "精简"), ("严格", "宽松"),
    ]
    for n1, r1 in rules.items():
        for n2, r2 in rules.items():
            if n1 >= n2: continue
            for a, b in opposites:
                if a in r1["desc"] and b in r2["desc"]:
                    shared = set(r1["tools"]) & set(r2["tools"])
                    if shared:
                        conflicts.append({
                            "type": "语义相反",
                            "rule1": n1, "rule2": n2,
                            "conflict": f"'{a}' vs '{b}'",
                            "affected": list(shared),
                            "severity": "高"
                        })

    # 检测2: 一个规则要求做X，另一个要求做Y，但X和Y互斥
    mutual_exclusive = [
        ("测试先行", "UI质量检查", "一个要求先测代码，一个要求先测UI，顺序冲突"),
    ]
    for r1, r2, reason in mutual_exclusive:
        if r1 in rules and r2 in rules:
            shared = set(rules[r1]["tools"]) & set(rules[r2]["tools"])
            if shared:
                conflicts.append({
                    "type": "互斥逻辑",
                    "rule1": r1, "rule2": r2,
                    "conflict": reason,
                    "affected": list(shared),
                    "severity": "中"
                })

    # 输出
    print("🔍 智能冲突分析")
    print("=" * 40)
    if conflicts:
        print(f"发现 {len(conflicts)} 条冲突:")
        for c in conflicts:
            severity = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(c["severity"], "⚪")
            print(f"  {severity} {c['type']}: {c['rule1']} ↔ {c['rule2']}")
            print(f"     理由: {c['conflict']}")
            print(f"     影响: {', '.join(c['affected'])}")
    else:
        print("✅ 无规则冲突")

    with open(os.path.join(EVO, "测试集", ".冲突报告.json"), 'w', encoding='utf-8') as f:
        json.dump({"time": datetime.datetime.now().isoformat(), "conflicts": conflicts}, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    analyze()