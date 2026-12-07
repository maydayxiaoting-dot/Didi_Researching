# 验收报告：WISE2018-39756

## 结论

- **结果**：`ACCEPT`（关键路径逻辑支撑 + QA Stage 主链路 PASS；残余不挡 hotfix）
- **一句话**：UCC Item Detail 可按 Item Name + Type 筛本单未作废 UCC 并批量 Void；权限独立；走既有 `updateUcc`。字面「Select all matching (N) / Clear selection」按钮未做，表头 selection 可全选当前 `filteredList`（无分页），短发批量作废主路径可放行。
- **模式**：silent · P2（CONDITIONAL 材料进 Ready 拆开看）· 无 P-LINK
- **Issue**：[WISE2018-39756](https://jira.logisticsteam.com/browse/WISE2018-39756) · Epic [WISE2018-38158](https://jira.logisticsteam.com/browse/WISE2018-38158)（PowerMax Go-Live）
- **生效实现**：`wms-web` PR #7716 → `origin/master` @ `92289a955`（2026-11-23）；源提交 `5bdbfbb48`
- **轮次**：2026-11-23 silent（未写 Jira）

## 0) 需求点

| ID | 需求点 | 客诉关键 | 归属票 | 代码逻辑 | 说明 |
| --- | --- | --- | --- | --- | --- |
| R1 | 顶栏 Batch Void SSCC，独立权限无则不展示 | 是 | 39756 | `LOGIC_SUPPORT` | `can('wms::outbound::order::ucc_batch-void-sscc')` + `v-if` |
| R2 | 弹窗按 Item Name 筛；候选仅本单有 UCC 的 Item；不按 Item ID | 是 | 39756 | `LOGIC_SUPPORT` | `itemNameCandidates` 来自 `rawData` 未作废项；无 Item ID 控件 |
| R3 | Type = All / Case / Pallet | 是 | 39756 | `LOGIC_SUPPORT` | `CARTON` / `PALLET` / `All` |
| R4 | Enter SSCC 在当前结果内精滤 | 否（便利） | 39756 | `LOGIC_SUPPORT` | 选 Item 后出现；等值 trim |
| R5 | Select all matching (N) + Clear selection：一次勾选当前筛选全部（含滚动外） | 是（大单效率） | 39756 | `LOGIC_SUPPORT`* | *无字面按钮；`el-table` selection 表头对整份 `filteredList` 全选（弹窗无分页）。Clear 靠取消勾选/换筛时 `clearSelection`。与 mockup 文案不完全一致 → 残余 |
| R6 | Void Selected → 二次确认（总/Case/Pallet）→ 逐条既有 Void → 成功/失败汇总 | 是 | 39756 | `LOGIC_SUPPORT` | `popup.confirmDel` + 串行 `orderApi.updateUcc`；部分失败留弹窗列原因 |
| R7 | 主表 Enter SSCC / 行上 Void / 既有权限不变 | 隔离 | 39756 | `LOGIC_SUPPORT` | 父页既有控件保留；新权限只挡新按钮 |

客户结果：

| 对外结果 | 状态 |
| --- | --- |
| 短发可按型号一次作废多余 Case UCC，再打托盘 | 代码支撑；Stage `DN-665` 10 Case 全成、2 Pallet 未误废 |
| 无权限看不到批量入口 | 代码支撑；QA 无权限对照 `NOT_RUN`（`wise` 含 key） |
| 粘贴 SSCC 列表本期不做 | 符合范围外 |

## 1) 代码门

- 仓库：`code-repos/WISEV3/wms-web`
- `git fetch` 后：`92289a955` 已在 `origin/master`（ancestor OK）；无 revert
- 路径：`ucc-item-detail.vue` 入口 → `batch-void-sscc-dialog.vue` 筛选/勾选/串行 Void
- 权限 key（开发评论）：`wms::outbound::order::ucc_batch-void-sscc`
- 候选口径：代码按 `!isVoided` 收 Item Name，**未**按 `isPrinted===true` 过滤（见残余）

## 2) Intake / QA

| 项 | 结果 |
| --- | --- |
| 目标客户/系统 | 有：平台通用；触发例 PowerMax / WMS 3.0；测在 Stage Starmerx_F2 |
| 范围 in/out | 有，可扫读 |
| 可判定预期 | 有规则表 + 验收短列表 + mockup |
| 隔离 | 独立权限；无新配置页 |
| QA 证据包 | Beica 评论 + 附件 `test-result.md`：Stage `Starmerx` / `Starmerx_F2` / `DN-665`（对照 `DN-663`）；构建声明 item stage wms-web |
| QA | 主链路 PASS；明文未过：字面 Select all matching / Clear selection（记 P2）；未测：无权限、`isPrinted` 候选、部分失败实造 |

## 3) 不符点（逻辑）

| ID | 预期逻辑 | 实际 | 归因 |
| --- | --- | --- | --- |
| — | （无挡放行的 LOGIC_GAP / CONFLICT） | — | — |

字面「Select all matching (N)」按钮缺失不升格为关键 LOGIC_GAP：弹窗表无分页，表头 selection 可覆盖「当前筛选全部勾选」。

## 4) 残余（不挡 ACCEPT）

1. Mockup / AC 字面按钮 `Select all matching (N)`、`Clear selection` 未做 — 可跟版补或书面接受表头全选。
2. Item Name 候选未按 `isPrinted` 收窄 — 需产品确认「已打印」= 有未作废 UCC 记录即可，还是必须 `isPrinted=1`（QA 在 `DN-663` 见 `isPrinted=0` 仍进候选）。
3. 无权限对照、部分失败造数：`NOT_RUN` / `QA_UNKNOWN`。
4. 主表 Enter SSCC 在 Starmerx 未出现：QA 判非本票引入；隔离项，不进本票否决。
5. Hotfix 前确认目标租户已授 `wms::outbound::order::ucc_batch-void-sscc`（PowerMax 等）。

## 声明

- silent：未写 Jira、未 @ 项目组  
- 未用单一样例码否决整单；未把「未跑无权限」当成代码不支持  
- 抽检：本轮以代码门 + QA 证据包为准，未再代跑全量 Stage UI  
