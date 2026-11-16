#!/usr/bin/env python3
"""每周巡检驱动：check_links + liveness，有变化就提交并推送 GitCode。

由 Windows 计划任务 awesome-YuE-weekly-check 每周一 09:00 调用；
手动跑：python scripts/weekly_check.py [--no-push]

设计：
* 屏幕只留一行结论，流水全部进 %TEMP%/awesome-yue-weekly.log（控制台极简约定）；
* api.github.com 匿名 60/h 限流：默认走 127.0.0.1:7890 代理（可用 YUE_PROXY 覆盖，
  置空串则直连）；限流失败条目由 liveness.py 记 unknown 并沿用上次标记，不弄脏表；
* 只提交 README*/docs/liveness-report.json，不碰其它文件；push 走 SSH remote gitcode。
"""
from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOG = Path(os.environ.get("TEMP", "/tmp")) / "awesome-yue-weekly.log"
PROXY = os.environ.get("YUE_PROXY", "http://127.0.0.1:7890")
COMMIT_PATHS = ["README.md", "README_EN.md", "docs/liveness-report.json"]


def run(args, log, env=None, timeout=1800):
    r = subprocess.run(args, cwd=REPO, capture_output=True, text=True, encoding="utf8",
                       errors="replace", env=env, timeout=timeout)
    log.write(f"\n$ {' '.join(args)}\n[rc={r.returncode}]\n{r.stdout}\n{r.stderr}\n")
    return r


def main():
    no_push = "--no-push" in sys.argv
    stale_only = "--stale-only" in sys.argv
    env = dict(os.environ)
    if PROXY:
        env["HTTPS_PROXY"] = env["HTTP_PROXY"] = PROXY
    with open(LOG, "a", encoding="utf8") as log:
        log.write(f"\n===== weekly_check {datetime.now().isoformat(timespec='seconds')} stale_only={stale_only} =====\n")
        ok = True
        steps = []
        if not stale_only:
            steps.append(["python", "scripts/check_links.py", "--all"])
        lv = ["python", "scripts/liveness.py", "--json", "docs/liveness-report.json", "--update-readme"]
        if stale_only:
            lv.append("--stale-only")
        steps.append(lv)
        for step in steps:
            r = run(step, log, env=env)
            if r.returncode != 0:
                ok = False
                log.write(f"step failed rc={r.returncode}\n")
        dirty = run(["git", "status", "--porcelain", "--"] + COMMIT_PATHS, log).stdout.strip()
        if not dirty:
            print(f"weekly_check: 无变化 {'(检查有告警)' if not ok else '✅'} · 日志 {LOG}")
            return 0 if ok else 1
        run(["git", "add", "--"] + COMMIT_PATHS, log)
        msg = f"chore(check): 每周链接+活性巡检报告 {datetime.now():%Y-%m-%d}"
        if not ok:
            msg += "（部分条目限流记 unknown）"
        r = run(["git", "commit", "-m", msg], log)
        if r.returncode != 0:
            print(f"weekly_check: commit 失败，见日志 {LOG}")
            return 1
        if no_push:
            print(f"weekly_check: 已提交（--no-push 未推送）· 日志 {LOG}")
            return 0
        r = run(["git", "push", "gitcode", "main"], log, timeout=300)
        pushed = r.returncode == 0
        if not pushed:
            log.write("push failed; 下次运行会重试（提交已在本地）\n")
        print(f"weekly_check: {'已推送 GitCode ✅' if pushed else '已提交但推送失败，下次重试'} · 日志 {LOG}")
        return 0 if pushed else 1


if __name__ == "__main__":
    sys.exit(main())
