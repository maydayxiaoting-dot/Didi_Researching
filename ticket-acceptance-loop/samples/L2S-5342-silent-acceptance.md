# 静默验收报告 · L2S-5342（整轮重做）

> **silent** · 未改 Jira · 未通知任何人  
> 重做轮次：R3 · 2026-11-18（纠正 R2 代码门误判）  
> 顺序：**`git fetch` → 对 `origin/master` 核验 → Intake → 证据抽检 → 结论**  
> 「本机无 SDK」只挡真机/单测执行，**不等于**代码仓库没更新。

## 结论（一句话）

**仍不能 ACCEPT**——但原因已改：  
代码门 **已通过**（`3104ee7cf` 已在 `origin/master`，PR #2845）。卡在 **D'/E/F、美东仓、Approve→库存** 仍无本轮可复核的执行证据。  
R2 写「未进 master」是错的：当时比的是**过期本地** `master`（落后 remote 28 提交），不是 remote 真没有。

| 维度 | 结果 |
| --- | --- |
| 票面状态 | Close / Done（不作为放行依据） |
| 代码 vs 声称 | **CODE_MATCH** 且已在 `origin/master`（`d72acbe30` Merged in L2S-5342） |
| Scenario A（库证） | **PASS**（Stage 只读复核 Kiya 行） |
| D' / E / F / NY / mfgDate | **NOT_RUN**（无设备重跑；票上亦无完整结果） |
| 静默总判 | **REJECT**（证据不足，非「代码没合」） |

模式：P2 · P6 · P9 · P14 · P4（R2 的 `FIX_NOT_ON_MASTER` **撤销**）

---

## 0) 身份

| 项 | 值 |
| --- | --- |
| Issue | L2S-5342 |
| 客户 / 仓 | ALL MARKET VITA COCO · Ignition `LT_F37` · `America/New_York` |
| 现象 | Cycle Count 效期展示/批准后日历日 −1 天 |
| 根因（票面终稿） | cyclecount 未 `HttpService.updateFacility()` → 无 `Item-Time-Zone` → TIMESTAMP 按 UTC 写 |
| 修复声称 | wms-android `L2S-5342` @ `3104ee7cf` |

---

## 0.5) 代码核验（先做 · R3 纠偏）

仓库：`code-repos/WISEV3/wms-android`

| 项 | R2（误） | R3（`git fetch` 后） |
| --- | --- | --- |
| 对比基准 | 本地 `master` @ `d32382826`（behind 28） | `origin/master` @ `fd826a01d` |
| `3104ee7cf` 是否 ancestor | 对**本地** master：否 | 对 **`origin/master`：是** |
| 合入证据 | — | `d72acbe30` Merged in L2S-5342 (PR #2845)，2026-11-11 06:05 UTC |
| 源码现状 | 误标 CODE_MISSING | `CcLoginActivity` / `CcDeepLinkActivity` 已 `updateFacility`；`CcFacilityResolver` 已在 master |

`origin/master` 关键命中（节选）：

- `CcLoginActivity`：进登录 `updateFacility(null)`；设仓后 `updateFacility(facilityEntity)`
- `CcDeepLinkActivity`：`updateFacility(facility)`
- `CcFacilityResolver.kt` + `CcFacilityResolverTest.kt` 存在

代码 AC：

| 项 | `origin/master` |
| --- | --- |
| 登录后带时区头 | CODE_MATCH |
| deeplink 带时区 / 不串旧仓 tz | CODE_MATCH |
| WMS 传 facilityTimeZone | CODE_MATCH（随同提交进 master） |
| 进登录页清上会话 tz | CODE_MATCH |
| AC-CODE-01 修复在发布主干 | **PASS** |

本机 **无 SDK/JDK** → `./gradlew …CcFacilityResolverTest` 仍 **NOT_RUN**（与「代码是否在 remote master」无关）。

---

## 1) Intake

| 项 | 结果 |
| --- | --- |
| 预期可判定 | 有：选日 = 结果/Excel/库存日历日 |
| 客户流程触点 | 提交 → 展示 → Approve → 库存 |
| 隔离/影响面 | 独立 cyclecount App；美国时区仓；非单客户开关 |
| QA 证据包 | 仅 A；缺 D'/E/F |
| 构建与主干一致 | **代码已在 origin/master**；Stage 包是否同提交未在本轮对 APK 指纹 |

Intake：可抽检；**不能**仅因 Close + 代码合入就 ACCEPT。

---

## 2) 抽检 / 重测矩阵

### 本轮实际执行了什么

| 动作 | 结果 | 证据类 |
| --- | --- | --- |
| `git fetch` + 对 `origin/master` 核验 | 修复已合入 | 代码 |
| Stage 只读查 `cycle_count.event_count_result` | 见下 A | DB |
| Stage 查 `def_facility` 时区 | LT_F3=LA，LT_F37=NY | DB |
| 真机重跑 A/B/C/D'/E/F | **未执行** | 本机无 cyclecount Stage APK / SDK / adb |
| Prod 操作 | **未执行** | 规则禁止 |

### AC 结果

| AC-ID | 预期 | 本轮 | 结果 |
| --- | --- | --- | --- |
| AC-CODE-01 | 修复在发布分支 | `origin/master` contains `3104ee7cf`（PR #2845） | **PASS** |
| AC-REQ-01 场景 A | 清数据登录直提 → UTC 为仓日界非 00:00 | Stage 行 `ad367291…`：`exp_utc_hms=08:00:00`，LA=`2026-11-11 00:00:00`，lot=`LOT5342R084029`，TASK-557 | **PASS** |
| AC-REQ-02 展示日历日 | Count Result/Excel = 所选日 | 未重跑 UI | **NOT_RUN** |
| AC-FLOW-01 场景 F Approve→库存 | 批后库存日历日正确 | 未重跑 | **NOT_RUN**（高风险） |
| AC-FLOW-02 场景 E deeplink | 提交带 tz | 代码 MATCH；真机无 | **NOT_RUN** |
| AC-FLOW-03 场景 D' 冷启动再登录 | 提交带 tz | 代码 MATCH；真机无 | **NOT_RUN** |
| AC-ISO-01 美东 Ignition | 与客诉仓一致正确 | 客诉 NY；A 在 LA | **NOT_RUN** |
| AC-ISO-02 mfgDate | 同机制 | 未核 | **NOT_RUN** |
| AC-ISO-03 app-wms 收货路径 | 不受损 | 未抽 | **NOT_RUN** |

### Scenario A 库证（本轮只读）

```
id=ad367291169b547df09c9ca783d85de2
task=TASK-557 ticket=TICKET-600 lp=ILP-6553765
exp_utc=2026-11-11 08:00:00 → LA 日界 00:00（所选 11/11）
status=DRAFT createdBy=kiyal
facility LT_F3 timeZone=America/Los_Angeles（已核 def_facility）
```

---

## 3) 不符点（REJECT 清单）

1. ~~修复未合入 `master`~~ → **R3 撤销**（已在 `origin/master`）。  
2. **Approve→库存（F）无本轮/票面执行证** — 客诉伤害面。  
3. **deeplink / 冷启动无真机证** — prod 常用入口。  
4. **未在 `America/New_York` 复测** — 客诉仓。  
5. **历史 PENDING / 已错批库存** — 范围外但关票后仍无归属证明（记风险，非本修 AC）。

---

## 4) 若内部自己继续静默（仍不惊动项目组）

1. ~~等合入~~ → 已合入；下一步只差证据。  
2. 有 Stage cyclecount APK + 设备时静默补：A（回归）、D'、E、F，并加一条 NY（或 Stage 上等价 `LT_F37`）。  
3. 继续 **不** 写 Jira、不 @ 人。

---

## 声明

- 未写 Jira，未改状态，未通知开发/QA。  
- 未对 Stage/Prod 做写操作。  
- R2「未进 master」为验收侧 **fetch 不及时** 造成的误判，已在 R3 更正。  
- 真机场景仍因本机无 SDK/APK 为 **NOT_RUN**，与代码是否已合入无关。  
