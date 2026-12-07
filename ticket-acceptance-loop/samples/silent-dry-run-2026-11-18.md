# 静默验收样例分析（内部）

> **只读。未改 Jira、未发评论、未通知项目组。**  
> 目的：用真实 issue 试跑 Intake / 抽检框架，看现场有哪些情况。  
> 日期：2026-11-18  
> 方法：按 `项目组Ready-DoD` + `Intake退回清单` + REQ/FLOW/ISO 对照票面与评论；**未做 Stage 实操抽检**（本轮只测「材料层」能看出什么）。

---

## 总览

| Issue | 客户/范围 | 状态 | 静默 Intake | 若强制抽检会怎样 | 典型情况标签 |
| --- | --- | --- | --- | --- | --- |
| WISE2018-40238 | Chefman | Ready to release | **可进抽检**（材料相对最齐） | 主路径证据较足；ISO 依赖 QA 一句话 | 开关隔离写清 + QA/Support 有证据 |
| WISE2018-40289 | Chefman（范围含糊） | Released | **勉强可进 / 偏 BLOCKED** | 已发布；ISO「全局还是仅 Chefman」未钉死 | 范围漂移风险 + Verified 截图 |
| WISE2018-40304 | Chefman | Released | **BLOCKED→曾带洞发布** | PARTIAL 基线曾待确认；渠道限制事后才写 | 映射未定就开发；Verified 带 caveat |
| WISE2018-39989 | Lenovo Put Away | PO Review | **BLOCKED（证据不全）** | 两点需求只验到一点；曾 CONDITIONAL PASS | 双需求捆一张票；QA 打脸未齐仍推进 |
| WISE2018-40312 | 平台 Small Parcel | Ready to release | **应 BLOCKED / REJECT 倾向** | QA 自写 CONDITIONAL PASS，多项未过仍 Ready | **CONDITIONAL 进发布队列** |
| WISE2018-40395 | Chefman 收货 | New | 非验收态；作「客诉型」样本 | 客户流程（Skip OFFLOAD）与 Web/App 不一致 | **客诉驱动 + 客户特有流程** |
| WISE2018-39848 | Veritas | New | **Intake 不通过** | 描述仅 case+图，无预期/隔离 | 极薄缺陷票 |
| WISE2018-40392 | Chefman 入站 | New | 结构好，但无证据包 | 尚未开发完 | **AC 写得好的反例（上游可学）** |

---

## 1. WISE2018-40238 — 相对「好样本」

**摘要：** Chefman Load Task 藏 MBOL Tab；要开关；其它客户不受影响。

| Intake 项 | 观察 |
| --- | --- |
| 目标客户 / 预期 | 有 |
| 隔离层 | 票面写 Other customers not affected + toggle |
| 触点/FLOW | 未正式触点表，但路径清楚（Load → MBOL-Bol list） |
| QA 证据 | Kiya：验证通过 + 双开关冲突规则一句话；截图 |
| Support 抽检样 | Anna：明确「非全量」；主路径真机证据；ISO 声明交给 QA |

**静默结论：** `Intake PASS → 可抽检`。  
**缺口（若按严格 TAL）：** QA 对照客 / 关开关结果未表格化（只有冲突规则一句）；无正式 AC-ID 表。  
**情况标签：** 项目组有时能交证据；Support 已在用「只验主路径」——与我们的抽检模型一致。

---

## 2. WISE2018-40289 — 已 Released，范围含糊

**摘要：** BOL 拍照去掉 Unsigned，只要 Signed。

| 项 | 观察 |
| --- | --- |
| 范围 | 「至少 Chefman；若全局移除要评估影响」——**未最终钉死** |
| QA | Helen Verified 截图；Tracy 长文 Staging Chefman 路径较完整 |
| ISO | 未见「对照客户仍可见 Unsigned」的明确证据行 |

**静默结论：** 按 DoD，发布前应 `BLOCKED` 直到写明「仅配置开启的客户 / 全局」并交 ISO 证据。实际已 Released → **规范缺口：范围未关仍可关票**。  
**情况标签：** 对客微信确认推动开发；隔离验收可有可无。

---

## 3. WISE2018-40304 — 标签字段，带洞发布

**摘要：** ILP 显示 PLT NO / Qty / PARTIAL|FULL。

| 项 | 观察 |
| --- | --- |
| 需求 | 有 mockup 与字段规则 |
| 过程 | Tracy 问 FULL/PARTIAL 是否固定 60；Helen 指出需补后端数据不只改 ZPL |
| Verified | Helen：仅 App 生成的标签带这些字段（渠道限制**事后**声明） |

**静默结论：** 若当时 Intake：规则基线未定时应 `BLOCKED`；发布后才澄清「Web 路径可能没有」→ **FLOW/渠道覆盖未设计**。  
**情况标签：** 开发中改理解；Verified ≠ 全渠道；易对客二次投诉（Web 打标没有）。

---

## 4. WISE2018-39989 — 复杂 Lenovo，证据分裂

**摘要：** (1) 多 LP 一起上架 (2) 关单 Adjustment EDI 两道门禁。

| 项 | 观察 |
| --- | --- |
| 需求质量 | 高（对照 2.0/3.0、代码位置、样例单） |
| 产品待确认 | EDI 是否对齐仍写在 Expected 里 |
| 开发交付 | 多仓 PR/注释很全（后端/BAM/Mobile） |
| QA | Kiya **CONDITIONAL PASS**：多 LP 与 EDI **都没验到**仍写条件通过；后 Cassie 补验 EDI 两道 PASS；多 LP 仍注明旧 App 未见 |

**静默结论：** Intake 对「整单 Ready」应 `BLOCKED`——两点中一点长期未证。  
**情况标签：** 一张票捆两个大点；CONDITIONAL PASS 语义被用松；开发文档强、验收闭环弱。

---

## 5. WISE2018-40312 — 高风险平台改动仍 Ready

**摘要：** 面单 Actual Carrier 写回订单头；影响 DC/BNP/API。

| 项 | 观察 |
| --- | --- |
| 隔离 | **平台级**写回 `doc_order`，天然跨客户 |
| QA | Kiya **CONDITIONAL PASS**：多项 (x)/(!)，写明不能 ALL PASS / Pass to Release |
| 状态 | 仍为 **Ready to release** |

**静默结论：** 按 TAL 应为 `REJECT` 或至少不得进发布队列；现状说明 **Ready ≠ 证据全 PASS**。  
**情况标签：** 最接近「上线后对客投诉」温床——下游都读订单头。

---

## 6. WISE2018-40395 — 客诉型，客户流程核心

**摘要：** Chefman Skip OFFLOAD；Web reopen 后 App 关不了任务。

| 项 | 观察 |
| --- | --- |
| 客户流程 | Skip OFFLOAD 是该客户收货骨架的一部分 |
| 调查质量 | Anna 评论已给时间线、根因、验收口径、关联票 |
| 状态 | New（尚未到验收） |

**静默价值：** 演示「必须按客户流程设计」——通用收货 happy path 测不到 reopen+Skip 组合。修好后必验：`AC-FLOW`（Skip 客户关单）+ `AC-ISO`（未 Skip 客户 reopen 行为不变）。  
**情况标签：** 外部已投诉；配置与 Web/App 不一致。

---

## 7. WISE2018-39848 — 极薄票

**摘要：** Veritas Stage RN-2 inbound inquiry 分页有问题。

**Intake：** 无范围内外、无预期分页行为、无隔离、无构建证据 → **直接退回级**。  
**情况标签：** 凭截图开工型缺陷；验收人若代测会变成免费 QA。

---

## 8. WISE2018-40392 — 需求写法反例（好）

**摘要：** Chefman 入站按 Receipt Unique Key 限制建任务；默认 OFF。

**观察：** 已有 AC 列表、ON/OFF、错误文案、范围外（不做 outbound）。  
**Intake：** 结构可过；缺的是实现后的证据包。  
**情况标签：** 证明「把 DoD 前移到开票」可行——这张票本身已接近可抽检骨架。

---

## 情况归类（本轮看到的模式）

1. **证据偶发有、结构不统一**（40238）：QA/Support 评论质量参差，没有强制 AC 表。  
2. **Verified / CONDITIONAL PASS 可进 Ready**（40312、39989）：状态机不挡「未全过」。  
3. **范围含糊仍 Released**（40289）：全局 vs 客户开关未关单。  
4. **客户特有流程才是雷**（40395）：Skip/Web/App；通用流测不到。  
5. **平台写回订单头**（40312）：ISO 本应最严，实际 CONDITIONAL 也 Ready。  
6. **极薄票**（39848）：Intake 应零成本退回。  
7. **好 AC 票存在**（40392）：说明规范可抄票面，不是做不到。  
8. **Support 已在「非全量」抽检**（40238 Anna）：与 TAL 抽检一致，可内部对齐话术，无需先通知开发。

---

## 对「自己先做」的启示

| 做法 | 建议 |
| --- | --- |
| 每周静默扫 | `Ready to release` + 客户 Epic 下最近更新；只填本目录样例表 |
| 你的时间 | 只做材料 Intake；看到 CONDITIONAL PASS 仍 Ready → 记红灯，不必代测 |
| 暂不对外 | 积累 5～10 张红灯样本后再决定是否拿数据推 DoD |
| 抽检实操 | 仅对「材料已齐」的票（如 40238 类）在 Stage 抽 1 条 ISO；本轮未做 |

---

## 本轮未执行

- 未改任何 issue / 评论 / 状态  
- 未 Stage 实操、未下载敏感附件内容到对外路径  
- 未通知项目组  

下一步若继续静默：可对 40238 做 1 条对照客户抽检（仍不写回 Jira），或再扫一轮 `Ready to release` 里带 `CONDITIONAL PASS` 评论的票做红灯清单。

---

## R2 扩样（同日）

新增对照：`40160`（配置解耦+存量翻转）、`39645`（AC 正例+未覆盖放过）、`40253`（CR 当验收）、`40301`（Ready 但 P1 未关）、`39163`（缺陷变需求）、ECDC 批改类、以及近 30 天 `CONDITIONAL PASS` 命中约 24 条。

完整模式表见 [situation-patterns-catalog.md](situation-patterns-catalog.md)（P1–P18）。  
已提炼 Skill：`.agents/skills/ticket-acceptance-loop/`（并同步 `~/.cursor/skills/ticket-acceptance-loop/`）。
