# WISE2018-39756 Stage 验收测单（2026-11-23）

## 环境

| 项 | 值 |
| --- | --- |
| Host | `https://wms-staging.item.com` |
| Tenant | `Starmerx` |
| Facility | `Starmerx_F2`（UI 选 Starmerx PL） |
| Customer | `ORG-4` |
| 权限 | `wms::outbound::order::ucc_batch-void-sscc`（无权限看不到按钮） |
| 入口 | Outbound Order → 订单 → **UCC Item Detail** → **Batch Void SSCC** |

## 测单

### A. 主路径（短发批量 Void Case）— `DN-665`

已恢复 Beica 测后作废的 10 条 Case（API unvoid，未改业务库存）。

| 类型 | 活跃条数 | Item Name |
| --- | --- | --- |
| CARTON | 10 | `A3X7K-20260602-18036` |
| PALLET | 2 | 同上 |

建议步骤：

1. 打开 `DN-665` → UCC Item Detail，确认有 **Batch Void SSCC**
2. Item Name = `A3X7K-20260602-18036`，Type = **Case** → 应列出 10 行，无 Pallet
3. 表头全选（或逐条勾选）→ Void Selected → 确认文案含 `Case: 10, Pallet: 0`
4. 成功后弹窗列表清空；主表 Case 已作废；2 条 Pallet 仍在
5. Type = All / Pallet / Enter SSCC 精滤各点一眼

### B. 多 Item 筛选 — `DN-666`

| Item Name | CARTON | PALLET |
| --- | --- | --- |
| `A3X7K-20260602-18036` | 7 | 2 |
| `A3X7K-20260602-18037` | 4 | 0 |
| `A3X7K-20260602-18038` | 3 | 0 |

建议步骤：

1. 打开弹窗，候选应出现上述 3 个 Name（不要出现本单没有的型号）
2. 选 `…18037` → 仅 4 Case；换 `…18038` → 仅 3 Case；勾选不应跨型号残留
3. 可只 Void 其中一个型号的部分 Case，验证成功条数

### C. 对照（已作废不再出现）

测完 A 后，再开 `DN-665` 弹窗：已 Void 的 Case 不应再进列表；Pallet 仍可筛到（若未 Void）。

## 注意

- `DN-665` Case 被你 Void 后即消耗；需要再测可说一声帮你再 unvoid / 补造。
- 账号若看不到按钮：找人授 `wms::outbound::order::ucc_batch-void-sscc`。
- 字面「Select all matching (N)」按钮本期没有，用表头勾选即可验「当前筛选全选」。
