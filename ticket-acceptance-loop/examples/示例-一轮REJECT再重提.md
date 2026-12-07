# 示例：R1 REJECT（含跨客户）→ 重提 → R2 ACCEPT（虚构）

> 演示：按客户流程拆点，以及「本客户需求过了但对照客户被带崩」仍应 REJECT。

## 触点摘要（客户 A）

| 节点 | 标记 | 必验 |
| --- | --- | --- |
| N1 出库计划 Filter | TOUCHED | Y |
| N2 生成 Pick Task | ADJACENT | Y |
| N3 标签打印 | UNRELATED | N |

隔离层声称：仅客户 A 的 Customer Setting 开关。  
对照：客户 B（同 Stage、同功能、开关未开）。

---

## R1

**结论**：REJECT  
**构建**：`2026.11.18.1`

| AC-ID | 客户 | 预期 | 结果 | 归因码 |
| --- | --- | --- | --- | --- |
| AC-REQ-01 | A | 开关 Yes，样例单 A 入选 | PASS | — |
| AC-REQ-02 | A | 开关 Yes，样例单 B 不入选 | FAIL | IMPL_MISMATCH + QA_GAP_SCENARIO |
| AC-FLOW-01 | A | N2 仍能正常生成 Pick Task | PASS | — |
| AC-ISO-01 | B | 同路径结果与未改前一致 | FAIL | CROSS_CUST_IMPACT |

### 不符点

| AC-ID | 预期 | 实际 | 开发需补什么 |
| --- | --- | --- | --- |
| AC-REQ-02 | 单 B 不入选 | 仍入选 | 按规则表排除；评论写字段 |
| AC-ISO-01 | 客户 B 不变 | 客户 B 也按新规则过滤 | 收到客户 A 开关内；禁止改默认公共逻辑 |

### 重提条件

1. 修 REQ-02 与 ISO-01  
2. QA 场景补「客户 A 不入选样例」+「客户 B 回归」  
3. 新构建号  

---

## R2

**结论**：ACCEPT · 构建 `2026.11.18.2`

| AC-ID | 结果 |
| --- | --- |
| AC-REQ-02 重测 | PASS |
| AC-ISO-01 重测 | PASS |
| AC-FLOW-01 点名回归 | PASS |

R1 FAIL 行保留在历史中，不删除。
