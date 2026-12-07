# 静默验收 · WISE2018-40238

> **silent** · 未改 Jira · 2026-11-18  
> 口径：需求点 → 逻辑支撑；关联 40234 不同题，不并入本票范围。

## 结论

**ACCEPT**

Chefman 开开关后 Load 页藏 MBOL、保留 BOL/签名；未开/混客不藏——**代码逻辑可支撑**，且已进 `origin/master`。QA/Support 主路径有证；关开关/对照客未表格化 → 残余 `QA_UNKNOWN`，不挡代码门。

| 项 | 值 |
| --- | --- |
| Issue | [WISE2018-40238](https://jira.logisticsteam.com/browse/WISE2018-40238) |
| 状态 | Ready to release |
| 客户 | Chefman（Epic WISE2018-37475） |
| 生效实现 | android PR #2857；backend PR #13911；web Outbound 开关 |
| 模式 | P1 · P8 |

---

## 0) 需求点（票面 Expected）

| ID | 需求点 | 客诉/关键 | 代码逻辑 |
| --- | --- | --- | --- |
| R1 | Chefman（开开关后）Load Task **不显示 MBOL Tab** | **是** | **LOGIC_SUPPORT** |
| R2 | **BOL Tab / Preview / Complete Signature** 仍可用 | **是** | **LOGIC_SUPPORT** |
| R3 | **其它客户不受影响** | **是（ISO）** | **LOGIC_SUPPORT**（默认 false；未全 true 不藏） |
| R4 | **可 ON/OFF** | **是** | **LOGIC_SUPPORT**（配置字段 + Web 开关） |

客户结果：开 → 无 MBOL、有 BOL；关/非目标客 → 行为与改前一致（仍可见 MBOL）。

---

## 0.5) 代码门（`origin/master`）

| 层 | 证据 |
| --- | --- |
| App | `BolListFragment`：`customers.all { hideMbolTabOnLoad == true }` 才 `mbolRadioButton.GONE`，并切到 BOL；否则仍走 MBOL 默认 |
| 模型 | `OutboundSettingEntity.hideMbolTabOnLoad` |
| Backend | `OutboundSetting.hideMbolTabOnLoad` 默认 `false`；单测缺省关闭 / round-trip |
| Web | `outbound-setting.vue` 开关 `hideMbolTabOnLoad` |
| 合入 | android `a11520b98` Merged #2857；backend `5f02b306f6` Merged #13911；均为 `origin/master` ancestor |

双客规则：代码是 **all true 才藏** → 与 Kiya「有开有关取未打开（不藏）」一致 → **LOGIC_SUPPORT（ISO）**。

关联 **WISE2018-40234**（Print BOL 页序）：不同需求，**不纳入本票 ACCEPT 范围**。

---

## Intake / QA

| 项 | 结果 |
| --- | --- |
| 预期/范围/开关隔离 | 齐 |
| Kiya | 「验证通过」+ 双客冲突规则一句 |
| Anna Support | 主路径真机：ORG-2 开开关、TASK-39 无 MBOL、有 BOL/COMPLETE |
| 关开关 / 对照客表格 | Support 明确不在本轮；交 QA → **QA_UNKNOWN**（不升 LOGIC_GAP） |

---

## 残余（不挡 ACCEPT）

- 对照客 / 关开关无独立结果表（逻辑已覆盖，执行证薄）。  
- Stage 测的是 `CXXX0021` / ORG-2；Prod 身份以客户资料为准（`CHEFMAN` / 主客 ORG-1 等）——属发布配置核对，非本票逻辑洞。

## 声明

- 未写 Jira、未通知。  
- 未 Stage 代测；以代码逻辑 + 票面已有证为准。  
