# 贡献指南 · Contributing

感谢你对 **Awesome YuE** 的关注！本仓库收录 YuE / YuE2 生态中的优秀开源项目、集成、工具、教程与最佳实践。欢迎任何人通过 Issue 或 Pull Request 提交新条目。

Thanks for your interest in contributing to **Awesome YuE**! This repo curates the best open-source projects, integrations, tools, tutorials and best practices in the YuE / YuE2 ecosystem. Anyone is welcome to submit new entries via Issue or Pull Request.

---

## ✅ 收录标准 · Inclusion Criteria

满足以下**至少一条**，且无下列排除项：

1. **与 YuE 直接相关**：项目名称、README 或代码中明确支持/集成 YuE 或 YuE2；
2. **解决真实痛点**：如显存优化、Windows/Mac 适配、LoRA 训练、DAW 桥接、云部署等；
3. **质量信号**：README 完整、有安装/使用说明、近期（6 个月内）有维护活动；
4. **开源可用**：代码仓库公开可访问。

**排除项 · Exclusions**

- 仅改了 README/模型名的 fork（无实质改动）；
- 空仓库、纯占位项目；
- 违反开源精神或含恶意内容的项目。

## 📐 Quick Picks 位序规则 · Position Rules

1. **按到达成本排序**：零安装在线体验 > 开箱即用的本地安装 > 需要自行配置的方案——读者最先看到的行，是 TA 听到第一首歌最快的那条路；
2. **维护者 own 的项目不因所有权获得位序豁免**：它出现在某一行，只是规则作用在它身上的结果；规则变更或位序调整必须在 commit message 中引用受影响的具体规则条款；
3. 规则本身保持三条以内，改规则比改位序需要更谨慎——位序是规则的推论，不是观点。

1. **Ordered by time-to-first-song**: zero-install online demo > out-of-the-box local install > configuration required — the first row a reader sees is the fastest route to their first song;
2. **Projects owned by the maintainer get no positional exemption based on ownership**: they appear on a row only as a consequence of rule 1; any rule change or reordering must cite the affected rule in the commit message;
3. The rules stay at three items — changing a rule takes more care than changing a position, because order is a consequence of the rules, not an opinion.

## 📝 提交方式 · How to Contribute

### 方式一：Issue（推荐新手）

> ⚠️ GitCode 不渲染 GitHub 的 Issue 表单（`.github/ISSUE_TEMPLATE/submission.yml` 只在
> GitHub 上生效），所以「选模板」这一步在这里没有。下面是同一份字段的纯文本版本：
> 打开 [New Issue](../../issues/new)，把它整块粘进正文，按提示填好即可。

```markdown
**项目链接 · Project URL**
https://…

**一句话说明 · One-line description**（≤50 字，中文优先）
它是什么？解决了什么问题？

**建议分类 · Suggested category**
界面 / 量化与加速 / ComfyUI 节点 / 移植（Mac·MLX）/ 教程 / 云服务 / 其他

**许可证 · License**
Apache-2.0 / MIT / GPL-3.0 / —（无 LICENSE 文件填「—」）

**自查清单 · Checklist**
- [ ] 项目与 YuE / YuE2 直接相关
- [ ] 仓库公开可访问，README 完整
- [ ] 近 6 个月有维护活动（经典存档项目请注明）
- [ ] 非无实质改动的 fork
```

维护者会尽快审核并收录。

### 方式二：Pull Request（推荐熟悉 Git 的贡献者）

1. Fork 本仓库；
2. 编辑 `README.md`，在合适的分类表格末尾**追加一行**（不要重排现有行）；
3. 提交 PR，标题格式：`Add: <owner>/<repo>`。

**条目格式 · Entry format**（中文优先，附英文原名即可）：

```markdown
| [owner/repo](https://github.com/owner/repo) | 一句话中文说明（≤50 字，讲清楚它解决什么问题） | 许可证或补充备注 |
```

**表格列约定**：

- 「GUI / ComfyUI / 平台适配」分类有 4 列（项目 / 说明 / 平台 / 备注），其余多为 3 列；
- 许可证一列：若仓库无 LICENSE 文件，填 `—`；
- 不要添加 Star 数（会过时）；
- 同一分类内新增条目追加在表格末尾即可，维护者会定期调整排序。

## 🌐 语言规范 · Language

- 本清单**以简体中文为主**，项目名、专有名词、代码保留英文原文；
- 说明文字请用中文撰写（英文 PR 也欢迎，维护者会协助翻译）；
- 提交信息（commit message）格式建议：`Add: owner/repo 一句话理由`。

## 🔍 审核流程 · Review Process

1. 维护者在 72 小时内响应 Issue / PR；
2. 审核点：链接有效性、是否符合收录标准、格式是否一致；
3. 通过后合并，并在必要时调整分类归属；
4. 被拒绝的条目会附上理由，欢迎补充材料后再次提交。

## 🧹 维护约定 · Maintenance

- 链接有效性与项目活性**每周自动巡检**：本机计划任务 `awesome-YuE weekly check`（周一全量）+ `awesome-YuE liveness rerun`（周二补跑上次被限流的条目），入口 `scripts/weekly_check.py`，变化自动提交并推送本仓库；
- **活性分级 · Liveness tiers**（每周自动产出 `docs/liveness-report.json`）：
  - 🟢 最近 6 个月内有 push；🟡 6–18 个月；🔴 超过 18 个月或已归档；API 拿不到记 `unknown`（限流降级，沿用上次标记并打 warning）；
  - 分级阈值以本节为准——`scripts/liveness.py` 与 README 统计行都是它的执行结果，改阈值只改这里；
  - **标记描述的是活跃度，不是推荐度**：慢工出细活的仓库（如半年一更的量化运行时）落在 🟡 不代表它不好；
  - 🔴 条目不自动删除——删除是维护者决策，标记是机器决策；🔴 条目欢迎提交接替者；
- 已删除 / 长期失修（>1 年无活动且无替代）的条目会移入文末「归档」或直接移除并注明原因；
- 重大生态变化（如 YuE3 发布）会开 Roadmap Issue 收集意见。

## 📄 许可 · License

提交即表示你同意本清单内容以 [CC0 1.0](LICENSE) 发布。收录项目保留其原有许可证，本仓库不对收录行为作商业背书。
