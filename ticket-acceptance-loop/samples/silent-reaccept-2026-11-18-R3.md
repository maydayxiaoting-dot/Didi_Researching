# 静默重验（R3）· 需求点提炼 → 代码比对

> **silent** · 未改 Jira · 未通知任何人 · 2026-11-18  
> 口径：从历史文字抽需求点；**客诉/关键路径优先对代码**；QA 无 comment ≠ FAIL（标 `QA_UNKNOWN`）；缺执行证不否定 `CODE_MATCH`。  
> 排除：L2S-5342（已单独 R3）。本轮对象 = 此前 dry-run 样例票。

## 总览

| Issue | 状态 | 代码门（关键需求） | QA 票面 | 静默结论 |
| --- | --- | --- | --- | --- |
| WISE2018-40238 | Ready to release | **PASS**（开关 + all-customer hide） | 有（Kiya + Anna 主路径） | **ACCEPT（代码+材料）** |
| WISE2018-40289 | Released | **PASS**（Unsigned 入口隐藏；**全局**） | 有 Verified + Tracy | **ACCEPT（代码）**；范围「仅 Chefman vs 全局」票面未钉死 → 记残余 |
| WISE2018-40304 | Released | **PARTIAL**（挂名提交偏 4×2 打印；`partialMark` 源码未见） | Helen Verified + 渠道 caveat | **REJECT / 代码不完全对齐票面** |
| WISE2018-39989 | PO Review | **PASS 分拆**：多 LP 三仓在 master；EDI 门禁在 Lenovo MBG 钩子 | 多 LP 未证；EDI Cassie PASS | **CONDITIONAL**：点2 可过；点1 代码有、执行证未知 |
| WISE2018-40312 | Ready to release | 见联验 R4 [WISE2018-40312-related-acceptance.md](WISE2018-40312-related-acceptance.md) | 写回+Original 逻辑通；标准码 DEP SP | **ACCEPT_WITH_DEPS**（纠正「死盯 GRND」误拒） |
| WISE2018-40395 | New | 尚无修复声称 | 调查完备 | **N/A（未到验收）**；需求点已可抽 |
| WISE2018-39848 | New | N/A | 无 | **BLOCKED Intake** |
| WISE2018-40392 | New | N/A | 无 | **N/A**；票面结构可作开票正例 |

---

## 1. WISE2018-40238 · Chefman 藏 MBOL Tab

### 需求点（票面 Expected）

| ID | 需求点 | 客诉/关键？ |
| --- | --- | --- |
| R1 | Chefman 开开关后 Load Task **无 MBOL Tab** | **是**（Chefman 出站只要 BOL） |
| R2 | **BOL / Preview / Complete Signature** 仍可用 | **是** |
| R3 | **其它客户不受影响**（开关） | **是（ISO）** |
| R4 | 可 ON/OFF | **是** |

### 代码（`wms-android` `origin/master`）

| 点 | 结论 | 位置 |
| --- | --- | --- |
| R1/R4 | **CODE_MATCH** | `BolListFragment`：`customers.all { hideMbolTabOnLoad == true }` 才藏；否则仍显示 |
| R2 | **CODE_MATCH** | 仅 `mbolRadioButton.GONE`；BOL 路径保留 |
| R3 | **CODE_MATCH** | 未开开关 / 混客非 all-true → 不藏（与 Kiya「双开冲突取未打开」一致） |
| 持久化 | **CODE_MATCH** | backend `hideMbolTabOnLoad` 已合入（PR #13911） |

### 结论

**ACCEPT（代码门）**。票面亦有 QA/Support 主路径；关开关对照未表格化 → `QA_PARTIAL`，不挡代码结论。

---

## 2. WISE2018-40289 · BOL 去掉 Unsigned

### 需求点

| ID | 需求点 | 关键？ |
| --- | --- | --- |
| R1 | App BOL 拍照 **看不到 / 不能选 Unsigned** | **是**（防未签文件扰客） |
| R2 | **Signed → COMPLETE/Sync** 仍正常 | **是** |
| R3 | 范围：至少 Chefman；若全局要评估 | ISO/范围 |

### 代码（`origin/master`）

| 点 | 结论 |
| --- | --- |
| R1 | **CODE_MATCH**：`BolCardAdapter` 在 `pictureRequired` 时 `unsignedRadioButton.GONE` + 强制 Signed；`BolUnsignedEntryTest`；注释 `WISE2018-40289` |
| R2 | **CODE_MATCH**：Signed 路径保留；未改 Sync 主干 |
| R3 | **CODE_SCOPE_GLOBAL**：隐藏**无客户开关**，全量开 BOL 拍照的客户都无 Unsigned |

已进 `origin/master`（PR #2867 / hotfix #2871）。

### 结论

**ACCEPT（代码对 R1/R2）**。若业务本意「仅 Chefman」，实现偏全局——记残余，不因缺 QA 长文否定代码。

---

## 3. WISE2018-40304 · 收货 ILP：PLT NO / Qty / PARTIAL|FULL

### 需求点

| ID | 需求点 | 关键？ |
| --- | --- | --- |
| R1 | 右上 **NO. PLT a/b** | **是**（客户至少要） |
| R2 | **Qty:实际/标准**（例 48/60） | **是** |
| R3 | **PARTIAL / FULL**（相对标准托） | **是** |
| R4 | 不挡 LP/条码/品名/PO | 是 |
| R5 | 保留 4″×2″ | 是 |

### 代码

| 点 | 结论 |
| --- | --- |
| 挂名提交 `WISE2018-40304` | 主改是 **4×2 标签在 2×1 打印机上打**（`PrintLp*` / `PrinterManager`）+ backend `LabelSize` — **对齐 R5，难直接证明 R1–R3** |
| `partialMark` 标识符 | 在 `wms-android` / `wms-backend` **全文未检出** |
| `palletLabelSeq` | backend `DocumentData` 等有字段，**不等同**票面「NO. PLT 24/45 + PARTIAL」完整规则 |

Helen Verified 称 App 打标才带 `palletLabelSeq`/`partialMark`，并声明 Web 渠道没有 —— **渠道缺口票面事后才钉**。

### 结论

**REJECT（代码不完全对齐票面 R1–R3）**。不是「没 QA comment」，而是**可分析到的提交与需求字段对不齐**；客户若走 Web 打标仍可能没有这些字段（Helen 已写）。

---

## 4. WISE2018-39989 · Put Away 多 LP + 关单 EDI

### 需求点

| ID | 需求点 | 关键？ |
| --- | --- | --- |
| R1 | 连续扫多 LP → 一起上架 | **是**（对齐 2.0 作业） |
| R2 | 关单门禁① MANUAL RN 允许 Adjustment EDI | **是**（Lenovo） |
| R3 | 关单门禁② Put Away 触发点 EDI SUCCESS | **是** |
| R4 | 未开相关开关行为不变 | ISO |

### 代码（均已在对应 `origin/master`）

| 点 | 结论 |
| --- | --- |
| R1 | **CODE_MATCH**：backend `PUT_AWAY_MULTI_LP_BY_ITEM` + `put-away-batch`；bam 建议/扫描；mobile `by-item-multi/*`（PR mobile #49、backend #13692） |
| R2/R3 | **CODE_MATCH（Lenovo MBG 钩子）**：`LenovoMbgHanmovService.prepareClose` + `allowSendManualRNEDIOnPutAway`；文案与 Cassie TC 一致 |
| R4 | 新类型追加；旧 BY_ITEM/BY_LP 路径保留（开发声称） |

### QA 票面

- Kiya：多 LP **未看到**（旧包）→ `QA_UNKNOWN` 于新包是否已验  
- Cassie：EDI 两道 **PASS**

### 结论

**CONDITIONAL**：  
- 点2（EDI）→ 代码 MATCH + QA PASS → **可接受该点**  
- 点1（多 LP）→ **代码 MATCH**；执行证仍未知 → **不整单 ACCEPT**，也不因无 comment 判代码 FAIL  

---

## 5. WISE2018-40312 · Small Parcel Actual Carrier 写回订单头

### 需求点

| ID | 需求点 | 关键？ |
| --- | --- | --- |
| R1 | 打单后 **carrierId/deliveryService = Actual** | **是**（平台级，下游全读） |
| R2 | **originalCarrierId / originalDeliveryService** 保留代理户头 | **是** |
| R3 | DC 三层输出 Actual + Original | **是** |
| R4 | deliveryService 映射成 WMS 码（如 GRND） | 票面/QA 争议点 |
| R5 | 非本路径订单不受损 | ISO（平台改动，天然高） |

### 代码

| 点 | 结论 |
| --- | --- |
| R1–R3 | **CODE_MATCH（方向）**：`wms-bam` PR #10772：`SmallParcelStationService` 用 `realCarrier` 写回；DC DTO 增 original 字段 |
| R4 | **CODE_PARTIAL / 与 QA 一致风险**：写回用 `realCarrierServiceDesc` 原文；Kiya 明示写回「UPS Mail Innovations」而非 `GRND` → **未满足其验收点** |
| R5 | 平台写 `doc_order` → ISO 必须严；QA 自写 **不能 Pass to Release** |

### 结论

**REJECT**。代码做了主方案骨架，但 **QA 已记录未过项仍 Ready**；按 TAL / 客户「不再出问题」→ 不得放行。

---

## 6–8. 未到验收态

| Issue | 结论 |
| --- | --- |
| **40395** Skip OFFLOAD + Web reopen → 20044 | 需求点已清晰（reopen 须守 skip；App/Web 对称）。**无修复代码可对。** 客诉关键，修完必验 FLOW+ISO。 |
| **39848** 分页截图 | **BLOCKED Intake**（无预期/范围/隔离）。 |
| **40392** Item Check on LP Picking 三档 | 结构好；**无实现** → 不做代码门。 |

---

## 方法备注（本轮刻意）

1. **先需求点 → 再代码**；客诉关键路径单独标出。  
2. **QA 无/少 comment** → `QA_UNKNOWN`，不用来否定 `CODE_MATCH`。  
3. **QA 明文 CONDITIONAL / 未过仍 Ready** → 直接 **REJECT**（40312）。  
4. **声称 commit 与需求字段对不齐** → **REJECT/PARTIAL**（40304），即使已 Released。  
5. 未写 Jira、未 @ 人、未 Stage 代测全量。

## 相对 R1 dry-run 的纠偏

| 票 | R1 材料层 | R3（+代码） |
| --- | --- | --- |
| 40238 | 可抽检 | **ACCEPT（代码）** |
| 40289 | 范围含糊偏 BLOCKED | 代码 R1/R2 **ACCEPT**；范围残余另记 |
| 40304 | 带洞发布 | **代码门未过清** → 比「已 Released」更应警惕 |
| 39989 | 证据分裂 BLOCKED | **拆点**：EDI 可过；多 LP 代码有、执行未知 |
| 40312 | REJECT 倾向 | **维持 REJECT**（证据+代码缺口） |
