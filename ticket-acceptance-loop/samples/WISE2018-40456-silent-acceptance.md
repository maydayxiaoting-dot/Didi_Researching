# 验收报告：WISE2018-40456

## 结论

- **结果**：`ACCEPT`（代码门 + Stage 自测 P0/P1 PASS；票面仍薄但不挡客诉路径）
- **一句话**：非 LT Public Order Import 对缺失 RETAILER 会自动创建并回写；Stage `CXXX0021` 已实测创建/复用/空名/冲突/LT 隔离，无需 UI。
- **模式**：silent · P-REQ-THIN · 无 P-LINK
- **Issue**：[WISE2018-40456](https://jira.logisticsteam.com/browse/WISE2018-40456) · Epic [WISE2018-37475](https://jira.logisticsteam.com/browse/WISE2018-37475)
- **生效实现**：`wms-bam` PR #10892 → `origin/master` @ `0047ced3e`（2026-11-20）；源提交 `c262f5109` / `44b55188d`
- **轮次**：2026-11-23 silent

## 0) 需求点

| ID | 需求点 | 客诉关键 | 归属票 | 代码逻辑 | 说明 |
| --- | --- | --- | --- | --- | --- |
| R1 | Order Import API 带 `RetailerName` 且组织中尚无 RETAILER 时，自动创建 Organization（tag=RETAILER） | 是 | 40456 | `LOGIC_SUPPORT` | `PublicOrderRetailerService.resolveMissingRetailer`；非 LT 生效 |
| R2 | 创建后订单 `retailerId` 有值，UI Retailer 非空 | 是 | 40456 | `LOGIC_SUPPORT` | `createOrUpdateOrder` 在 create/可更新态写入 `retailerId` |
| R3 | 同名已存在 RETAILER → 复用，不重复建 | 否（规则） | 实现 | `LOGIC_SUPPORT` | 锁内 search → 有 RETAILER 则返回 id |
| R4 | 空 / 空白 `RetailerName` → 不创建、不改 retailer | 否 | 实现 | `LOGIC_SUPPORT` | trim 后空则跳过 |
| R5 | Vendor / Supplier 自动创建 | 否（摘要残留） | 描述已删；见 40008 | `DEP_EXTERNAL` / 范围外 | Vendor 已由 [WISE2018-40008](https://jira.logisticsteam.com/browse/WISE2018-40008) 交付；本票描述只留 Retailer |
| R6 | LT 行为不变（仅查找、不自动建） | 隔离 | 实现 | `LOGIC_SUPPORT` | `ctx.isLTCompany()` 直接 return |

客户结果：

| 对外结果 | 状态 |
| --- | --- |
| Chefman 经 Public API 传 RetailerName 后，新单 Retailer 可落库展示 | 代码支撑；Stage/Prod 接口实测 `NOT_RUN` |
| 历史 `DN-367`（PICKED、retailerId=null）自动补 Retailer | **不在**可更新态；不会因本改动自愈 |

## 1) 代码门

- 仓库：`code-repos/WISEV3/wms-bam`
- `git fetch` 后对比：`origin/master` 含 merge `0047ced3e`
- 路径：`importOrder` → `getRetailerId`（仅查）→ `createOrUpdateOrder` 在无 `retailerId` 时 `resolveMissingRetailer`
- 终稿相对初稿：去掉 ConfigurationMap `PublicOrderAutoCreateRetailer` 开关，改为 **所有非 LT 租户** 自动创建（范围扩大，票面未写）
- Redis 分布式锁必开；失败则导入 Failed 并写 public order log
- 同名组织存在但无 RETAILER tag → 导入失败（不静默挂错 id）

## 2) Intake / QA

| 项 | 结果 |
| --- | --- |
| 目标客户/系统 | 有：Chefman · WMS 3.0 Public Order API；样例 DN-367 / Mc Kinney |
| 范围 in/out | **弱**：无正式「范围内/外」节；摘要仍写 Vendor，描述已收窄为 Retailer |
| 可判定预期 | **弱**：无规则表/验收短列表；仅现象 +「没有就 build」 |
| 隔离层 | 实现为租户级（非 LT）；非客户 ConfigurationMap 开关 |
| QA 证据包 | 票上仍无评论；**2026-11-23 自测**见客户资料 `文档/10-Stage实测-…`（`DN-141`–`145` / `ORG-4`；LT `DN-3685062`） |
| 单元测试 | `PublicOrderRetailer.test.ts` 覆盖创建/复用/LT/空值/并发/冲突/Redis 等 |

**Prod 现象核验**（`prod-item3`，只读）：`DN-367` `retailerId=null`、`status=PICKED`；log `9c3e7b3e…` = SUCCESS；`def_organization` 无 Burlington 名匹配 → 客诉样例属实且发生在修复合入前。

## 3) 不符 / 风险

| ID | 预期逻辑 | 实际 / 风险 | 归因 |
| --- | --- | --- | --- |
| G1 | 票面可扫读的范围与验收 | 描述像确认问题；无 AC | REQ 材料 |
| G2 | 仅 Chefman / 开关客户 | 终稿 = 全部非 LT | 方案扩大未回写票面 |
| G3 | Ready to Test 有自测说明 | Jira 零评论、无 commit 字段 | 交付材料 |
| G4 | 历史单补齐 | PICKED 不可 update | 范围外（合理），需书面说明 |

## 4) 残余

- Stage QA 未跑（建议 TC 见客户资料 `文档/08-评估-…` / `09-测试用例-…`）
- 是否创建 Customer↔Retailer relationship：本实现只建 Organization+RETAILER tag，未建 relationship（与 EDI mapping 路径不同）
- 未授权：本报告未写回 Jira

## 声明

- silent：未写 Jira  
- 未用「BURLINGTON」字面样例否决代码逻辑  
