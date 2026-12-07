# Item WMS 2.0 Virtual Facility（虚拟仓）调研

调研日期：2026-11-25  
范围：Item WMS 2.0 / Opera8（SaaS），不含 OMS 4.0 位置类型「虚拟仓」、不含仓内 VLG。  
证据主来源：[WISE2018-9598](https://jira.logisticsteam.com/browse/WISE2018-9598)、后续 Vesync / Rii 支持票、账号计费配置。

---

## 1. 结论（一句话）

Item WMS 2.0 的 **Virtual Facility** 是给「客人自有仓 + 外部 3PL 仓」场景用的 **逻辑仓**：在 Item/Opera8 里建仓、接单、记账、发 DC/ASN，**不做拣货打包等仓内作业**；实物由 3PL WMS 执行，再通过 Public API 回传关单与改库存。

---

## 2. 业务定位

| 项 | 说明 |
| --- | --- |
| 谁用 | 在 Item/Opera8 管订单与库存的货主；部分履约外包给 3PL |
| 为什么建 | 要在同一套 WMS 里看到 3PL 侧库存与出入库结果，并继续走 EDI/Retailer DC |
| 做什么 | 订单/收货单镜像、库存同步、关单、对外 DC/ASN |
| 不做什么 | 拣货、打包、CLP、完整 Open→Picked→Packed→Shipped 作业链 |
| 计费语义 | Account 有 Virtual Facility Limit；On Demand 项含 *One Additional Virtual facility (for 3PL data sync)* |

与实体仓对比：

| | Physical Facility | Virtual Facility |
| --- | --- | --- |
| 作业 | 仓内完整流程 | 基本无仓内任务 |
| 订单状态（实践） | 完整状态机 | 以 Import / Shipped 为主（票述：Open 更易辨认，但页面回滚能力长期缺失） |
| 关单来源 | 仓内操作 / 内部确认 | 3PL `post-confirmation` |
| 库存模型假设 | 多库位、多 LP | 假定 **一个 location + 一个 pallet**，货都落在其上 |
| 标签打印 | 可走拣货后 UCC/托盘标 | 无 CLP、无 Picked，前置打标能力受限（LITE-6957 曾提需求后取消） |

---

## 3. 系统身份

- 创建时 `type = "Virtual"`（Facility 创建请求体，见 LITE-3210）。
- 与 Physical 共用同一套 company/facility、DN/RN、EDI 框架；差异在 **流程裁剪 + 3PL Public API**。
- 典型客户仓：Vesync 的 ONUS COI / Chino / Ontario 等（票中常写作 *3rd party facility / virtual facility*）；Rii Express 等亦按虚拟仓路径走 DC。

**易混概念（本调研明确排除）：**

| 名词 | 系统 | 含义 |
| --- | --- | --- |
| Virtual Facility | Item WMS 2.0 Facility | 本文对象 |
| VLG（Virtual Location Group） | WMS 仓内主数据 | 实体库位逻辑分组，与 Facility 类型无关 |
| OMS 4.0「虚拟仓」 | OMS Location type | 自建位置默认「可收货开、可履约/可售关」；另一产品线 |

---

## 4. 主流程

```mermaid
flowchart TD
  subgraph item["Item WMS 2.0 Virtual Facility"]
    A[建 Virtual Facility<br/>type=Virtual] --> B[导入/同步 DN / RN]
    B --> C[单据停留在 Import 等轻量状态]
    C --> D{3PL Public API}
    D -->|Receipt post-confirmation| E[关 RN + 加库存]
    D -->|Order post-confirmation| F[关 DN + 减库存<br/>写 Order Confirmation]
    F --> G[按渠道发 DC / Retailer ASN]
    D -->|Inventory Adjust / Sync| H[库存对齐]
  end
  subgraph tpl["3PL WMS"]
    T1[实物收货/发货] --> D
  end
```

### 4.1 入库

1. Item 侧有 RN（导入或同步）。
2. 3PL 收货完成后调用：
   `PUT .../public/edi/3pl/inbound/receipt/post-confirmation`
3. Item 关单并增加库存（验收：receipt closed 后库存有新增记录）。

### 4.2 出库

1. Item 侧有 DN（Import）。
2. 3PL 发货完成后调用：
   `PUT .../public/edi/3pl/outbound/order/post-confirmation`
3. Item 关单、扣库存，并落 Order Confirmation；再按 EDI/渠道配置发 DC（含 Amazon 1PPO 等 Retailer DC）。
4. DropShip 场景：订单上可不落 tracking#（WISE2018-9598 验收说明）。

### 4.3 库存

- 目标：在 Opera8/Item 中可查 3PL 库存。
- 能力包（9598 标题）：Receipt / Order Confirmation、Inventory Adjustment、Inventory Sync、Auto Close Order。
- 模型简化：单 location + 单 pallet。

---

## 5. 关键系统逻辑（按证据归纳）

### 5.1 关单与 DC

- 3PL 回传后产生 `status=true` 的 Order Confirmation；Retailer DC 组装会消费这些 confirmation。
- Amazon 1PPO：理想路径为 **单条** confirmation 时，可用 SSCC 重写 CartonNo；多条 confirmation 时曾被 `size > 1` 短路，CartonNo 仍为数字序号 → Amazon ASN 报错（WISE2018-38799，Vesync DN-64673）。
- 重复 / 分批 post confirmation（先 partial 再 full）会触发多次 DC，是虚拟仓高频故障模式。

### 5.2 回滚

- 3PL 数量有误需改 DN 时，历史做法多为 **开发手工 rollback**。
- 产品诉求（WISE2018-35291，New）：虚拟仓允许用户取消 DN、去掉 DC、回滚到 Open，并保留其它信息。
- 已有运维样例：WISE2018-34788（Vesync COI/Chino 多单 rollback）。

### 5.3 与 DF / tracking 的交叉

- DF 订单若已提前写入 tracking Nos，3PL 再推 DC 可能报 `exceeds order required qty`（WISE2018-23714 等）。
- 根因属流程叠加：虚拟仓依赖 3PL confirmation 关单，Order 上过早出现 shipment 信息会挡关单。

### 5.4 账号与配额

- 注册默认可带 1 个 Virtual Facility；再增受 Virtual Facility Limit / Subscription 约束。
- 计费文案明确用途：**for 3PL data sync**。

---

## 6. 代表证据

| Key | 作用 |
| --- | --- |
| [WISE2018-9598](https://jira.logisticsteam.com/browse/WISE2018-9598) | 产品定义 + 3PL Public API + 库存假设 |
| [LITE-6957](https://jira.logisticsteam.com/browse/LITE-6957) | 状态仅 Import/Shipped；无 CLP/无 Picked |
| [WISE2018-35291](https://jira.logisticsteam.com/browse/WISE2018-35291) | 虚拟仓 rollback 产品需求 |
| [WISE2018-38799](https://jira.logisticsteam.com/browse/WISE2018-38799) | 3PL 重复 confirmation → Retailer DC CartonNo/SSCC |
| [WISE2018-20944](https://jira.logisticsteam.com/browse/WISE2018-20944) / LITE-1593 | Account 层 Virtual Facility Limit |
| [LITE-3210](https://jira.logisticsteam.com/browse/LITE-3210) | 创建 body `type: Virtual` |

Public API 路径（9598 评论，环境前缀随部署变化）：

- `.../public/edi/3pl/inbound/receipt/post-confirmation`
- `.../public/edi/3pl/outbound/order/post-confirmation`

---

## 7. 待核实（本轮未用生产库钉死）

1. Facility `type=Virtual` 在 Mongo/组织主数据上的精确字段落点（本机 `facility` / `organization` 集合抽样未命中，可能落在公司级库或 BAM 封装层）。
2. Inventory Adjustment / Inventory Sync 的现行完整 API 契约与幂等规则。
3. Partial ship 官方支持口径（9598 验收曾问 3PL 是否有 partial/short；后续 Vesync 实际出现分两次 confirmation）。
4. Open 状态是否已对终端用户开放（35291 仍为 New）。

---

## 8. 排查口诀（Item2 虚拟仓）

1. 先确认 Facility 是否 Virtual / 3rd party，勿按实体仓拣货链路查。
2. 关单看 3PL `post-confirmation` 与 `auto-close-record` / Order Confirmation 条数，不先查 pick task。
3. Retailer ASN/CartonNo 异常：查 confirmation 是否重复、是否走了 SSCC 重写分支。
4. 要改已 shipped DN：默认无自助 rollback，需产品能力或开发回滚。
