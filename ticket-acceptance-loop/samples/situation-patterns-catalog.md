# 静默样例：情况模式目录（内部）

> 只读 Jira；未改票、未通知。样本轮次：2026-11-18 R1–R4。  
> 用途：支撑 Skill `ticket-acceptance-loop`。R4 起：**逻辑支撑优先**，禁止样例码绑架；关联链见 P-LINK。

## 样本池（节选）

| Key | 客户/范围 | 状态 | 模式 ID |
| --- | --- | --- | --- |
| WISE2018-40238 | Chefman | Ready to release | P1, P8 |
| WISE2018-40289 | Chefman | Released | P3 |
| WISE2018-40304 | Chefman | Released | P4, P5 |
| WISE2018-39989 | Lenovo | PO Review | P2, P6 |
| WISE2018-40312 / 40180 / DTS-11745 | 平台 SP | Ready / Hotfix / New | P2(拆), P7, P20, P21, P22 |
| WISE2018-40395 | Chefman | New（客诉） | P9 |
| WISE2018-39848 | Veritas | New | P10 |
| WISE2018-40392 | Chefman | New | P11（正例） |
| WISE2018-40160 | 配置解耦+MBG | Released | P12, P13 |
| WISE2018-39645 | Full CLP Scan | Released | P11, P5, P14 |
| WISE2018-40253 | Prop65/DG | Ready | P15 |
| WISE2018-40301 | Lenovo 库位流水 | Ready | P16 |
| WISE2018-39163 | Starmerx | Released | P14, P17 |
| WISE2018-39768 | GW 多点捆绑 | Released | P6 |
| WISE2018-40066 等 | ECDC 导出 | Released | P18 |

近 30 天评论含 `CONDITIONAL PASS` 的 issue ≥ 24（含 Epic 命中）；典型 Ready 仍带条件通过：`40312`、`39989`、`40180`、`39750`、`39664` 等。

---

## 模式定义

| ID | 名称 | 信号 | Intake 默认 | 抽检重点 |
| --- | --- | --- | --- | --- |
| P1 | 开关隔离写清 + 有证据 | toggle + other customers；QA/Support 有环境/单号 | 可进抽检 | ISO 一眼；主路径 1 条 |
| P2 | CONDITIONAL 进发布 | 评论 CONDITIONAL PASS / 不能 ALL PASS，状态仍 Ready/Hotfix | **拆开看**：环境/未跑+逻辑通→可 ACCEPT 记残余；逻辑洞→REJECT | 勿整单无脑否 |
| P3 | 范围含糊已关票 | 「至少客户 X；若全局再评估」未钉死却 Released | 记规范缺口 | 对照客是否仍旧行为 |
| P4 | 渠道洞事后声明 | Verified 后才说「仅 App / 仅某入口」 | 曾应 BLOCKED | FLOW 多渠道 |
| P5 | 开发中改口径 | 评论改 FULL/PARTIAL 基线、加枚举、改 pickType | 查是否批准进基线 | 升版 AC |
| P6 | 一张票多独立点 | Put Away 多 LP + EDI；或表内 5/7/8 点 | 按点拆；任一点无证则整单不齐 | 逐点结果表 |
| P7 | 平台写回头/公共路径 | doc_order、DC/BNP/API 共用 | **高风险**；无多客户证据则 BLOCKED | ISO 强制 |
| P8 | Support 非全量抽检 | 「只验主路径；ISO 交 QA」 | 与 TAL 一致；可学 | 核对 QA 是否真交 ISO |
| P9 | 客户特有流程客诉 | Skip step、零售商、EDI 线 | 非验收态也记 FLOW 骨架 | 修后 FLOW+ISO |
| P10 | 极薄缺陷 | 图+一句话，无预期 | **零测退回** | — |
| P11 | AC/矩阵写得好 | 测试要点表、行为矩阵、默认 OFF | 结构正例 | 实现后对表勾 |
| P12 | 存量配置行为翻转 | 解耦后现网组合行为变 | 要存量清单/确认 | 受影响客户抽样 |
| P13 | AI/自动化 ALL PASS | 「ALL VERIFIED PASS」但通用路径未 Stage 实跑 | 审未覆盖行 | 抽未覆盖组合 |
| P14 | 未覆盖写低风险放过 | FULL_CARTON 无数据；UI 子类型未人工确认 | 高影响则不可 WAIVE | 补数据或 BLOCKED |
| P15 | Code Review「无问题」当验收 | 仅 CR 通过进 Ready | 不算业务证据包 | 要业务场景证据 |
| P16 | Ready 但 P1 复审未关 | 性能/正确性 P1 仍开，状态 Ready | **BLOCKED** | P1 关闭证明 |
| P17 | 缺陷中途变需求 | Bug 评论追加展示需求 | 升版基线 | 新旧 AC 都验 |
| P18 | 多页面批改 | 10 个导出页统一格式 | 要矩阵覆盖或抽样规则 | 抽 2～3 页+声明其余 |

---

## 统计直觉（本轮）

- **Ready ≠ 证据全过** 反复出现（P2/P16）。  
- **客户特有配置/流程** 是客诉主因（P9），不是缺一次通用点测。  
- **正例存在**（P11：`40392`、`39645` 票面），说明 DoD 可抄，不是做不到。  
- **验收人代测** 会被极薄票（P10）与多点票（P6）吞掉时间 → Skill 默认 Intake 退回 + 抽检。
