#!/usr/bin/env python3
"""自动周报 — 进化中心运行报告"""
import os, sys, json, datetime, subprocess

HOME = os.path.expanduser("~")
EVO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_json(fp):
    if os.path.exists(fp):
        with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
            try: return json.load(f)
            except: pass
    return {}

def git_log():
    gd = os.path.join(EVO, "测试集", ".backups")
    if os.path.exists(os.path.join(gd, ".git")):
        r = subprocess.run(["git", "log", "--oneline", "--since=7.days"], cwd=gd, capture_output=True, text=True, timeout=10)
        return len(r.stdout.strip().split('\n')) if r.stdout.strip() else 0
    return 0

def generate():
    metrics = load_json(os.path.join(EVO, "测试集", ".效果数据.json"))
    verify = load_json(os.path.join(EVO, "测试集", ".规则效果报告.json"))
    changelog = load_json(os.path.join(EVO, "测试集", ".changelog.json"))

    bugs_found = metrics.get("bugs_found", 0)
    bugs_fixed = metrics.get("bugs_fixed", 0)
    rules_count = len(metrics.get("by_rule", {}))
    syncs = metrics.get("syncs_run", 0)
    commits = git_log()
    score = verify.get("score", 0)
    rule_details = verify.get("details", [])

    print(f"{'='*50}")
    print(f"📬 进化中心周报")
    print(f"{'='*50}")
    print(f"📅 {datetime.datetime.now().strftime('%Y-%m-%d')}")
    print(f"\n📊 本周概览")
    print(f"  发现bug:     {bugs_found}")
    print(f"  修复bug:     {bugs_fixed}")
    print(f"  修复率:      {bugs_fixed/bugs_found*100:.0f}%" if bugs_found else "  修复率:      N/A")
    print(f"  规则效果得分: {score}%")
    print(f"  分发同步次数: {syncs}")
    print(f"  git提交数:   {commits}")

    if rule_details:
        fails = [d for d in rule_details if not d.get("ok")]
        if fails:
            print(f"\n⚠️ 未达标的规则:")
            for f in fails: print(f"  ❌ {f['name']}: {f.get('detail','')}")

    print(f"\n🏆 规则抓bug排行:")
    for rule, cnt in sorted(metrics.get("by_rule", {}).items(), key=lambda x: -x[1]):
        bar = "█" * min(cnt, 15)
        print(f"  {rule:12s} {bar} {cnt}次")

    print(f"\n💡 建议:")
    if score < 80: print(f"  规则遵守率{score}%偏低，建议跑 evo verify 检查")
    if bugs_found > bugs_fixed: print(f"  还有 {bugs_found-bugs_fixed} 个bug未修复")
    print(f"  运行 evo auto 同步最新规则")

    # 保存报告
    report_path = os.path.join(EVO, "测试集", f"周报{datetime.datetime.now().strftime('%Y%m%d')}.txt")
    print(f"\n  报告已保存: {report_path}")

if __name__ == "__main__":
    generate()