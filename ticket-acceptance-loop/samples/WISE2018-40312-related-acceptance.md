# 联验重做 · WISE2018-40312 / 40180 / DTS-11745（逻辑支撑口径）

> **silent** · 未改 Jira · 2026-11-18 · R4（纠正 R3「死盯 GRND」）  
> 口径：需求点提炼 → **逻辑能否支撑** → 关联链生效实现；样例码仅作说明。

## 结论（一句话）

**40312（当前 master 生效实现）：ACCEPT_WITH_DEPS** — 写回 Actual + DC Original* **逻辑可支撑** Tracy 方案；标准服务码（含 Ground→`GRND` 这类样例）**依赖 SP 返回**（DTS-11745），本票不做 WMS 映射表。  
**40180：** 原映射方案已 **revert** → 相对现网 **不交付**（不作 ACCEPT；旧 QA PASS 作废）。  
**整链对客「Fulfil 不再卡」：** 不单靠 40312 自含闭环 → 标依赖，不因「没跑出 GRND」否掉写回逻辑。

| 票 | 角色 | 结论 |
| --- | --- | --- |
| DTS-11745 | SP 返回实际承运商/服务 | **DEP**（New；WMS 透传其值） |
| WISE2018-40180 | 旧方案：映射 + 订单头不改 | **STALE**（已 revert；非当前生效） |
| WISE2018-40312 | 现方案：写回订单头 + Original DC | **ACCEPT_WITH_DEPS** |

模式：P-LINK · P-FORK · P20（禁止样例绑架）

---

## 客户结果总表（联验一层）

| 对外结果 | 要什么 | 本轮 |
| --- | --- | --- |
| C1 对外能给到**实际**承运商/服务（Fulfil 能认的传统承运商侧） | 逻辑上订单/DC 用 Actual，不再只塞死代理名 | **LOGIC_SUPPORT**（40312 写回 + DC 读订单头） |
| C2 仍能追溯代理户头 | Original* 或等价 | **LOGIC_SUPPORT**（DC Original*） |
| C3 作业不断（含部分发后再打） | 写回后仍可继续打单 | **残余**（QA 提过洞；未见专门修复 → 记风险，不单独用「没跑 GRND」否决 C1） |
| C4 样例：UPS Ground 对外像直连（说明用，常写 `GRND`） | SP 返回可用服务码或旧映射方案 | **DEP_EXTERNAL**（40312 透传；非本票自算映射） |

---

## 需求点 × 代码逻辑

### 生效实现：40312（bam PR #10772 等）

| ID | 需求点 | 客诉相关 | 代码逻辑 |
| --- | --- | --- | --- |
| T1 | 打单后订单头存 Actual，original* 留代理 | 是（对外 Actual） | **LOGIC_SUPPORT** — `SmallParcelStationService` 在 `realCarrier*` 存在且配置命中时写回 |
| T2 | DC 三层带 Original*，Actual 走订单头 | 是 | **LOGIC_SUPPORT** — `DeliverConfirmationService` + DTO |
| T3 | 服务码为 WMS 标准码（样例 `GRND`） | 是（说明样例） | **DEP_EXTERNAL** — 直接赋 `realCarrierServiceDesc`；**无**本仓 `ProxyCarrierServiceMapping`（随 40180 revert） |
| T4 | Partial ship 后仍可打单 | 是（作业） | **残余 / 待证** — QA 报过；本轮未见到针对修复的合入说明 |

### 废案：40180（逻辑曾支撑映射，现网无）

| ID | 需求点 | 现网 |
| --- | --- | --- |
| A1 面单落 realCarrier* | 已 revert 实体/Flyway | **NOT_IN_BRANCH** |
| A2 映射 ups_tyt_* → UPS/GRND | 映射服务已 revert | **NOT_IN_BRANCH** |
| A3 订单头不改 | 与 40312 **LOGIC_CONFLICT**（产品改方案） | 以 40312 为准 |

### DTS-11745

SP 需能给出实际承运商/服务；评论称部分已发 prod。WMS 40312 **透传**该返回 → 联验依赖此票，不在本报告代 ACCEPT SP。

---

## 与错误验收的区别

| 错误（R3） | 正确（R4） |
| --- | --- |
| 「没跑出 GRND → 整单 REJECT」 | GRND 是 C4 样例；C1/C2 逻辑已支撑 |
| 把 40180 映射验收句强加给 40312 | 40312 生效范围是写回+Original；映射属 DEP/废案 |
| 忽略 fetch/revert | 已标明 40180 revert、40312 为生效 |

---

## QA 怎么用（不笨）

- 40312：写回 + DC Original 在 MI 路径 **PASS** → 印证 T1/T2。  
- 「Ground 未打出 / 服务是原文」→ **环境或 DEP**，不升格为 T1/T2 逻辑失败。  
- Partial ship → 记 C3 残余；有代码修复前不假装无风险。

---

## 声明

- 未写 Jira。  
- `git fetch` 后对 bam/backend/web `origin/master`。  
- 本结论服务「逻辑支撑」验收；不宣称客户环境已 E2E 证明 Fulfil 全绿。  
