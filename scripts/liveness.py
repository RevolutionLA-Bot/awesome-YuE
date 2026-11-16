#!/usr/bin/env python3
"""收录项目的活性分级巡检（issue #3/#4）。

用法：
    python scripts/liveness.py                 # 只打印统计
    python scripts/liveness.py --json docs/liveness-report.json
    python scripts/liveness.py --json docs/liveness-report.json --update-readme
    python scripts/liveness.py --stale-only    # 只重查上次 unknown/stale 的条目（限流补跑）

分级规则的唯一事实源是 CONTRIBUTING.md「维护约定」：
  🟢 pushed_at 距今 <6 个月 · 🟡 6–18 个月 · 🔴 >18 个月或 archived · ⚪ unknown

设计原则与 check_links.py 同源：
* 限流/网络失败记 unknown，并沿用上一份报告的旧标记（宁可不更新，不弄脏整张表）；
* 只读公开仓库，GITHUB_TOKEN 够（匿名 60/h 会限流，CI 里必带）；
* 本仓库自己（清单条目不含它）不参与分级；
* README 统计行以 `<!-- liveness:stats -->` 锚点整行替换，锚点丢失即报错，绝不改错行。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

FILES = ["README.md", "README_EN.md"]
SELF = "revolutionla/awesome-yue"
GH_API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
UA = {"User-Agent": "awesome-YuE-liveness", "Accept": "application/vnd.github+json"}

LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")
GH_RE = re.compile(r"^https?://github\.com/([^/]+)/([^/#?)]+)")
STATS_ANCHOR = re.compile(r"^> .*<!-- liveness:stats -->$", re.MULTILINE)

GREEN_MONTHS, YELLOW_MONTHS = 6, 18


def collect_repos():
    repos = {}
    for path in FILES:
        try:
            text = open(path, encoding="utf-8").read()
        except FileNotFoundError:
            continue
        for m in LINK_RE.finditer(text):
            g = GH_RE.match(m.group(1))
            if not g:
                continue
            key = f"{g.group(1)}/{g.group(2).removesuffix('.git')}"
            if key.lower() == SELF:
                continue
            # 大小写不同的路径取首次出现者，key 统一小写防重复计数
            repos.setdefault(key.lower(), key)
    return repos


def fetch_repo(slug: str):
    headers = dict(UA)
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(f"{GH_API}/repos/{slug}", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
            return {"pushed_at": d.get("pushed_at"), "archived": bool(d.get("archived")),
                    "renamed_to": d.get("full_name")}, ""
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return None, type(e).__name__


def tier_of(pushed_at: str | None, archived: bool, now: datetime):
    if archived:
        return "red"
    if not pushed_at:
        return "unknown"
    pushed = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
    months = (now - pushed).days / 30.44
    if months < GREEN_MONTHS:
        return "green"
    if months <= YELLOW_MONTHS:
        return "yellow"
    return "red"


def load_previous(path: str):
    """限流降级用：旧报告里每条的 tier，unknown 不覆盖新数据。"""
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
        return {e["repo"]: e for e in old.get("entries", [])}, old.get("checked_at")
    except Exception:  # noqa: BLE001
        return {}, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="docs/liveness-report.json")
    ap.add_argument("--update-readme", action="store_true")
    ap.add_argument("--stale-only", action="store_true",
                    help="只重新请求上次 unknown/stale 的条目，其余原样沿用（匿名 60/h 限流下分两天刷全表）")
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    repos = collect_repos()
    prev_entries, _ = load_previous(args.json)

    entries, warns = [], []
    for key in sorted(repos):
        prev = prev_entries.get(key)
        if args.stale_only and prev and not (prev.get("stale") or prev.get("tier") == "unknown"):
            e = dict(prev)
            e["stale"] = False  # 上次就是新数据，本轮沿用不算 stale
            entries.append(e)
            continue
        data, err = fetch_repo(repos[key])
        if data is None:
            prev = prev_entries.get(key)
            tier = prev["tier"] if prev and prev.get("tier") != "unknown" else "unknown"
            warns.append(f"{key}: {err}（{'沿用上次 ' + tier if tier != 'unknown' else '记 unknown'}）")
            entries.append({"repo": key, "tier": tier, "pushed_at": (prev or {}).get("pushed_at"),
                            "archived": (prev or {}).get("archived", False), "stale": True})
            continue
        tier = tier_of(data["pushed_at"], data["archived"], now)
        entries.append({"repo": key, "tier": tier, "pushed_at": data["pushed_at"],
                        "archived": data["archived"], "renamed_to": data["renamed_to"], "stale": False})

    totals = {t: sum(1 for e in entries if e["tier"] == t) for t in ("green", "yellow", "red", "unknown")}
    report = {"checked_at": now.strftime("%Y-%m-%d"), "source": "scripts/liveness.py",
              "tiers_defined_in": "CONTRIBUTING.md#-维护约定--maintenance",
              "total_repos": len(entries), "totals": totals, "entries": entries}

    os.makedirs(os.path.dirname(args.json) or ".", exist_ok=True)
    with open(args.json, "w", encoding="utf8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    line_zh = (f"> 🫀 项目活性（{len(entries)} 个 GitHub 仓库参与分级）：🟢 {totals['green']} · "
               f"🟡 {totals['yellow']} · 🔴 {totals['red']} · ⚪ {totals['unknown']}"
               f" · 巡检 {report['checked_at']} · 分级只看活跃度，不看推荐度，阈值见 "
               f"[贡献指南](CONTRIBUTING.md#-维护约定--maintenance) · 明细 "
               f"[liveness-report.json](docs/liveness-report.json) <!-- liveness:stats -->")
    line_en = (f"> 🫀 Project liveness ({len(entries)} GitHub repos): 🟢 {totals['green']} · "
               f"🟡 {totals['yellow']} · 🔴 {totals['red']} · ⚪ {totals['unknown']}"
               f" · checked {report['checked_at']} · tiers measure activity, not recommendation; "
               f"thresholds in [CONTRIBUTING](CONTRIBUTING.md#-维护约定--maintenance); details in "
               f"[liveness-report.json](docs/liveness-report.json) <!-- liveness:stats -->")
    if args.update_readme:
        for path, line in ((FILES[0], line_zh), (FILES[1], line_en)):
            text = open(path, encoding="utf-8").read()
            if not STATS_ANCHOR.search(text):
                sys.exit(f"{path}: 找不到 <!-- liveness:stats --> 锚点行，拒绝改写（宁缺勿错）")
            open(path, "w", encoding="utf8").write(STATS_ANCHOR.sub(line, text, count=1))
        print(f"README 统计行已更新 -> {line_zh}")
    print(f"检查 {len(entries)} 个仓库：🟢{totals['green']} 🟡{totals['yellow']} 🔴{totals['red']} ⚪{totals['unknown']}")
    for w in warns:
        print("  warning:", w)
    if not TOKEN:
        print("  warning: 未设置 GITHUB_TOKEN，匿名 60/h 大概率限流——CI 外本地跑请带 token")
    return 0


if __name__ == "__main__":
    sys.exit(main())
