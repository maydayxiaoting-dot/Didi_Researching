> 脱敏版本（2026-12-07）。由 `.kiro/steering/database-config.md` 生成。
> 已移除：密码、令牌、带凭证的连接串。主机、端口、库名、账号名保留。
> 真实密码只放在本机（macOS Keychain 或本机 MCP 配置），不得写入本仓库。

---
inclusion: manual
---

# Database Configuration

## ⚠️ 环境隔离规则（严格！）

调查问题时**绝对不能搞混环境**。每个环境的数据库、日志、代码、API 是独立的，交叉使用会导致错误结论。

### ⚠️ 各微服务 isolationId 隔离粒度（必须理解！）

不同微服务的 isolationId 粒度不同，查数据时必须用对：

| 微服务 | Schema | isolationId 粒度 | 示例 | 原因 |
|--------|--------|-----------------|------|------|
| item_master | item_master | **租户级** | `LT` | Item 是共享主数据，不分仓库 |
| inventory_service | inventory_service | **仓库级 + `_WMS` 后缀** | `LT_ORG-61213_WMS` | 库存按仓库隔离 |
| wms | wms | **仓库级** | `LT_ORG-61213` | 订单/task/load 按仓库隔离 |
| document_service | document_service | **仓库级** | `LT_ORG-61213` | 模板按仓库隔离 |

**查 item 用 `LT`，查库存用 `LT_xxx_WMS`，查订单用 `LT_xxx`。** 同一仓库内不同客户通过 customerId 区分（如 ORG-762268）。

### ⚠️ 环境判断铁律（最重要！）

**判断用哪个数据库，看的是 ticket 里的仓库/租户，不是 Jira 项目！**

- Jira 项目（DTS / L2S / WISE2018）跟数据库环境**没有对应关系**
- DTS 项目的 ticket 可能涉及 UNIS 内部仓库（LT 租户），也可能涉及外部客人
- 关键判断依据：
  1. ticket 说了哪个仓库？→ 查仓库属于哪个租户
  2. ticket 说了 WISE 2.0 还是 3.0？
  3. 仓库是 LT 租户的（如 Suffolk/Joliet/Cesanek）→ `prod-proxy-wms3`（UNIS 内部 3.0）
  4. 仓库不在 LT 租户列表里 → 可能是外部客人 → `prod-item3-mysql` 或 `prod-item2-mysql`

**⚠️ 弄错环境 = 重大工作失误！查到的数据全是错的，结论全是错的！**

### 数据库连接方式

**Prod 数据库通过 mysql_proxy 代理连接**（`127.0.0.1:6306`），代理自动同步 JumpServer 凭证，无需手动更新 token。
**Stage 数据库直连**，配置在 `~/.kiro/settings/mcp.json`，不经过 proxy。

**配置文件位置**:
- Prod 环境: `mysql_proxy/config.json`（proxy 实例配置，含 JumpServer asset/account/key）
- Stage 环境: `~/.kiro/settings/mcp.json`（MCP 直连配置）

### Proxy 实例 → 业务环境对照表（`mysql_proxy/config.json`）

| config.json 实例名 | 业务环境 | JumpServer 资产 | JumpServer IP | 代码版本 | 租户 | 状态 |
|-------------------|---------|----------------|---------------|---------|------|------|
| `prod-wms3` | WISE 3.0 内部客人 | SRE-READYDB | 172.21.3.102 | WISE 3.0 (`code-repos/WISEV3/`) | LT | ✅ 可用 |
| `prod-item3` | WISE 3.0 外部客人 | ITEM-WMS-SREREADY | 172.21.3.80 | WISE 3.0 (`code-repos/WISEV3/`) | 非 LT | ✅ 可用 |
| `prod-item2` | ITEM WMS 2.0 外部客人 | ITEMREADYDB | 192.168.162.195 | WISE 2.0 (`code-repos/WISEV2/`) | 非 LT | ✅ 可用 |

**⚠️ 环境隔离要点**:
- `prod-wms3` 和 `prod-item3` 都是 WISE 3.0 代码，表结构相同，区别是租户（LT 内部 vs 非 LT 外部）
- `prod-item2` 是 WISE 2.0 代码，表结构完全不同（2.0 按租户分库，库名 `CO{xxxx}`），不能用 3.0 的查询模板
- 三个环境的数据完全独立，不能交叉查询

### MCP Server → Proxy 实例映射

**⚠️ 铁律：所有 prod 数据库必须通过 proxy 连接，不允许直连 JumpServer。**
- proxy 不可用时先启动 proxy（`cd mysql_proxy && node main.js`），不要改回直连配置
- proxy 自动刷新凭证，无需手动更新 token

| MCP Server 名 | 对应 proxy 实例 | 连接方式 | Default DB | 状态 |
|---------------|---------------|---------|-----------|------|
| `prod-proxy-wms3` | `prod-wms3` | Proxy | wms | ✅ |
| `prod-item3-mysql` | `prod-item3` | Proxy | wms | ✅ |
| `prod-item2-mysql` | `prod-item2` | Proxy | wise_system | ✅ |
| `stage-wms3-mysql` | — | 直连 EC2 | wms | 不走 proxy |
| `preview-wms3-mysql` | — | 直连 EC2 | wms | 外部客人 preview |
| `light-wms-mysql` | — | 直连 Light WMS | wms | Light WMS，默认只读 |
| `prod-lenovo-mysql` | — | 直连 Lenovo Prod | shared_wms | Lenovo 2.0 Prod；账号 `db_readonly`；与 UNIS/Item 隔离 |
| `stage-lenovo-mysql` | — | 直连 Lenovo Stage 主机 | lenovo_lenovombg_wms | 同机有非 Lenovo 库，**只用 `lenovo_*`**；账号 root 能写，默认仍只读 |

### Lenovo（独立平台，不是 UNIS / Item SaaS）

完整隔离与代码路径见 `.cursor/rules/lenovo-environment.mdc`。摘要：

| 资源 | Prod | Stage |
| --- | --- | --- |
| MySQL MCP | `prod-lenovo-mysql`（`13.58.44.53:13306`，`db_readonly`） | `stage-lenovo-mysql`（`54.191.168.247:13306`，默认 `lenovo_lenovombg_wms`） |
| Mongo | `prod-lenovo-mongodb` / `prod-lenovo-mongodb-direct`（`mongo_readonly`） | `stage-lenovo-mongodb`（库名 `lenovo_*`） |
| 3.0 业务库 | 切流后在 Lenovo 3.0 租户（调查用 Stage：`stage-wms3-mysql` + `LENOVO`） | 租户 `LENOVO` · MBG `ORG-24` / `LENOVO_F4` |
| Web | `https://lenovo.unisco.com` | `https://stage.logisticsteam.com/lenovo` |
| 手机端 | `https://wms-mobile.item.pub`；代码 `bitbucket.org/logisticsteam-dev/wms-mobile` | 同域名当前页标题含 stage |
| LogCenter | `prod-wise`（Lenovo BAM） | 按实际部署，勿默认 3.0 prod 视图 |
| 产品线库 | `jetcove_wms` / `lenovodcg_wms` / `lenovombg_wms` / `lenovoca_wms` / `shared_wms` | Stage MySQL 带 `lenovo_` 前缀 |

**禁止**：用 `prod-wms3` / `prod-item3` / UNIS Mongo `35.82.9.23` 的数据给 Lenovo 下结论。

### Light WMS（独立产品，不是 WMS 3.0）

- **MCP**：`light-wms-mysql`（直连，不走 JumpServer proxy）
- **Default DB**：`wms`；同实例还有 `iam` / `wcs` / `device` / `file` / `cyberbot`
- **代码**：`code-repos/wms-lite-backend`
- **默认只读**：没有用户明确授权，禁止写入、修数、DDL。`mysql-mcp-server` 的 `execute_query` 只允许 SELECT/SHOW/DESCRIBE/EXPLAIN。
- **不要**把 Light WMS 数据当成 `prod-wms3-mysql` / Stage / Preview 的证据。

### 环境资源对照表

| 资源 | 3.0 UNIS 内部 | 3.0 外部客人 (ITEM WMS 3.0) | 3.0 Stage | 3.0 Preview | 2.0 UNIS 内部 | 2.0 外部客人 (ITEM WMS 2.0) | **Lenovo（独立）** |
|------|--------------|---------------------------|-----------|-------------|--------------|---------------------------|-------------------|
| **数据库 MCP** | `prod-proxy-wms3` | `prod-item3-mysql` | `stage-wms3-mysql`（直连，不走 proxy） | `preview-wms3-mysql`（直连） | 无 MCP，用 pymongo | `prod-item2-mysql` | 2.0 Prod `prod-lenovo-mysql`；2.0 Stage `stage-lenovo-mysql`（只用 `lenovo_*`）；3.0 Stage 用 `stage-wms3-mysql` + 租户 `LENOVO` |
| **WMS 域名** | `unis.item.com` | `wms.item.com` | `wms-staging.item.com` | `wms-preview.item.com` | — | — | Web Prod `lenovo.unisco.com`；Stage `stage.logisticsteam.com/lenovo`；手机 `wms-mobile.item.pub` |
| **租户标识** | `LT`（所有 LT_F* / LT_ORG-* 仓库） | 非 LT 租户 | LT（测试） | ItemExhibition（外部客人） | 各仓库独立 DB | 非 LT 租户 | 3.0 `LENOVO`；MBG `ORG-24`/`LENOVO_F4`/`LENMBG0001`；2.0 按 accessUrl 分库 |
| **DB Host** | 127.0.0.1:6306 (proxy) | jumpserver.item.com:33061 | ec2-54-189-142-24... | 34.210.157.161:3307 | MongoDB: 192.168.10.12:17017 | jumpserver.item.com:33061 | MySQL/Mongo Prod `13.58.44.53`；Stage `54.191.168.247` |
| **LogCenter** | logcenter.item.com | 待确认 | 无 | 无 | log-center.logisticsteam.com | 待确认 | **`prod-wise`**：`lenovo-bam*` / `lenovo-nginx-*` / `lenovo-wisev2-*`（勿用 3.0 prod 视图冒充 2.0） |
| **代码仓库** | `code-repos/WISEV3/` (只读) | 同一套代码 | 同左 | 同左 | `code-repos/WISEV2/` (只读) | 同一套代码 | 3.0 手机 `WISEV3/wms-mobile`；旧 APK `WISEV3/wms-android`；后端同 WISEV3；Plumber `lenovo_prod` / `lenovo_stage` |
| **Jira** | jira.logisticsteam.com（所有环境共用） | 同左 | 同左 | 同左 | 同左 | 同左 | MBG Epic `WISE2018-39724`；隔离细则 `lenovo-environment.mdc` |

### 使用规则

1. **默认查 prod** — 用户没说"stage"/"测试环境"时，永远查 prod 数据库 + prod 日志
2. **不要混用** — 不能用 prod 数据库的数据去 stage LogCenter 查日志，反之亦然
3. **stage 不要默认查** — `stage-wms3-mysql` 当前在 MCP 里是启用的。只有用户明确说 stage / 测试环境 / 3.0 stage 才查，不要因为服务开着就拿它查线上问题
4. **LogCenter 有 3.0 prod 和 2.0 prod** — 3.0 stage 没有独立 LogCenter。详见 `#logcenter-access`
5. **代码是只读的** — `code-repos/WISEV3/` 下的代码仅供参考，不要修改
6. **调查时先确认环境** — 从数据中读取 isolationId/facility 信息，不要假设
7. **Light WMS 默认只读** — `light-wms-mysql` 与 WMS 3.0 环境隔离；未明确授权不得写入
8. **Lenovo 独立** — 见 `# Lenovo（独立平台…）` 与 `.cursor/rules/lenovo-environment.mdc`；未明确 Lenovo 时不要用 Lenovo MCP 查 UNIS/SaaS

### 常见错误场景（避免！）

- ❌ 用 prod DB 查到的 order ID 去 stage LogCenter 搜日志
- ❌ 用 stage DB 的数据写 prod Jira ticket 的调查结论
- ❌ 用户说"查一下这个订单"但没说环境 → 默认 prod，不要猜
- ❌ stage 造的测试数据混入 prod 调查报告
- ❌ 用 3.0 LogCenter 搜 2.0 的订单号（两个系统数据完全独立）
- ❌ 用 2.0 LogCenter 搜 3.0 的 DN 号（3.0 订单号格式 DN-xxx，2.0 不同）
- ❌ **ticket 说 LT 租户仓库（Suffolk/Joliet 等）却去查 prod-item3-mysql（外部客人库）**
- ❌ **用 Jira 项目名（DTS/L2S）判断数据库环境 — Jira 项目跟数据库环境无关！**
- ❌ **看到"外部客人"就以为要用 prod-item3-mysql — 外部客人也可能在 LT 租户仓库操作**
- ❌ **proxy 在跑却用直连 MCP 查询 — 优先用 proxy，避免 token 过期问题**
- ❌ **查 Light WMS 却去 `prod-wms3-mysql` / Stage / Preview，或反过来**
- ❌ **把 `mssql-bnp-preview` 当成 WMS Stage 或 WMS Preview**
- ❌ **用 BNP preview 的查询结果下 Production 或 WMS 结论**
- ❌ **查 Lenovo 却用 `prod-wms3` / `prod-item3` / UNIS Mongo `35.82.9.23`，或用 3.0 LogCenter 默认视图冒充 Lenovo 2.0（应用 `prod-wise` + `lenovo-*`）**
- ❌ **在 `stage-lenovo-mysql` 同机上查 `valleyview_wms` 等非 `lenovo_*` 库当 Lenovo 证据**
- ❌ **把 `wms-android` 当成 Lenovo 3.0 手机端代码（3.0 是 `wms-mobile`）**
- ❌ **用任意租户的 `ORG-24` 冒充 Lenovo MBG（必须 `tenantId/isolationId=LENOVO`）**

## Connection Information

### mysql_proxy 代理（推荐方式）

所有 prod JumpServer 数据库通过本地代理连接，凭证每小时自动刷新，无需手动更新 token。

- **代理地址**: `127.0.0.1:6306`
- **认证**: username = 实例名（如 `prod-wms3`），password = <REDACTED>
- **启动**: `cd mysql_proxy && node main.js`
- **配置**: `mysql_proxy/config.json`
- **凭证同步**: 启动时立即同步 + 每小时自动刷新（JumpServer API Key 认证）

### Production — UNIS 内部 3.0 (默认)
- **MCP Server（优先）**: `prod-proxy-wms3`（通过 proxy）
- **MCP Server（fallback）**: `prod-wms3-mysql`（直连 JumpServer，需手动更新 token）
- **Proxy 实例名**: `prod-wms3`
- **JumpServer Name**: SRE-READYDB
- **JumpServer IP**: 172.21.3.102
- **可用数据库**: wms, inventory_service, item_master, cycle_count, document_service, appointment, wcs, wms_workflow, yard, yms
- **租户**: LT（所有 LT_F* / LT_ORG-* 仓库）

### Production — 外部客人 3.0 (ITEM WMS 3.0)
- **MCP Server**: `prod-item3-mysql`（直连，待切 proxy）
- **Proxy 实例名**: `prod-item3`（proxy 已配置，MCP 待切换）
- **JumpServer Name**: ITEM-WMS-SREREADY
- **JumpServer IP**: 172.21.3.80
- **可用数据库**: wms / item_master / inventory_service / cycle_count / document_service
- **租户**: 非 LT 租户
- **表结构**: 与 UNIS 内部 3.0 相同（同一套代码）
- **⚠️ 判断规则**: 仓库不在 LT 租户列表里时才用这个

### Production — 外部客人 2.0 (ITEM WMS 2.0)
- **MCP Server**: `prod-item2-mysql`（直连，待切 proxy）
- **Proxy 实例名**: `prod-item2`（proxy 缺 asset/account，待补充）
- **JumpServer Name**: ITEMREADYDB
- **JumpServer IP**: 192.168.162.195
- **Default Database**: `wise_system`（⚠️ 不是 `wms`！2.0 按租户分库）
- **数据库命名规则**: `CO{xxxx}`（租户级）/ `CO{xxxx}_CO{xxxx}_F{n}`（仓库级）
- **⚠️ 连接时不能指定 database='wms'**，否则 auth failed（JumpServer 把 database not found 报成 auth error）
- **查询方式**: 先 `SHOW DATABASES` 找到租户库名，再用 `USE {db}` 或 `{db}.{table}` 查询
- **⚠️ 判断规则**: ticket 明确说 ITEM WMS 2.0 / 外部 2.0 客人时才用

### DB Token 更新规则
- **proxy 模式下无需手动更新 token** — 凭证由 `sync-credentials.js` 自动同步
- **新增项目 DB 权限只配 proxy，不新建 MCP Server** — 在 `mysql_proxy/config.json` 的 instances 数组加新条目即可，通过现有 MCP Server 的 MYSQL_USER 字段切换后端实例。DevOps 给 JumpServer 权限后需要的信息：Asset ID、Account Name、DB IP/Port、Default Database
- 如果 proxy 不可用，fallback 到直连 MCP 时仍需手动更新：
  - 用户给 JumpServer 截图时，用 **Name + IP** 作为 unique key 匹配环境
  - 匹配表：
    | Name | IP | Proxy 实例 | 直连 MCP |
    |---|---|---|---|
    | SRE-READYDB | 172.21.3.102 | prod-wms3 | prod-wms3-mysql |
    | ITEM-WMS-SREREADY | 172.21.3.80 | prod-item3 | prod-item3-mysql |
    | ITEMREADYDB | 192.168.162.195 | prod-item2 | prod-item2-mysql |
  - 更新方式：`sed -i '' 's/旧username/新username/' ~/.kiro/settings/mcp.json` + `sed -i '' 's/旧password/新password/'`

### Stage (3.0 测试环境)
- **MCP Server**: `stage-wms3-mysql`
- **Host**: ec2-54-189-142-24.us-west-2.compute.amazonaws.com:3306
- **Database**: wms
- **MCP 当前启用**。使用上仍然默认不查，只有用户明确说"测试环境"/"stage"/"3.0 stage" 时才使用
- **⚠️ 严格规则**: 用户没有提到 stage/测试环境时，永远不要查 stage 数据库，避免线上问题调查出错
- **代码**: `code-repos/` 调查只读。改 Stage 代码只在明确的开发任务里，先确认仓库和分支

### Preview (3.0 外部客人预览环境)
- **MCP Server**: `preview-wms3-mysql`
- **Host**: 34.210.157.161:3307
- **User**: manager
- **Database**: wms
- **代码版本**: WISE 3.0（同一套代码，外部客人版本）
- **WMS 域名**: `wms-preview.item.com`
- **租户**: ItemExhibition（外部客人，非 LT）— 但实际 wms.def_customer 中也有 LT 租户数据（110 个客户）
- **用途**: 外部客人 demo/展会环境（如 2026 Modex Airrob Demo），也用于外部客人 support 问题排查
- **⚠️ Schema 差异**: Preview 的 `item_master` schema 没有 `def_customer` 表（客户数据在 `wms.def_customer`），与 prod 不同
- 用户说"preview"/"预览环境" 时使用
- 这是 WMS Preview。BNP 的 `mssql-bnp-preview` 不是这台库

### BNP preview SQL Server（团队口头叫 staging）

- **MCP Server**: `bnp-preview-mssql`
- **Host**: `mssql-bnp-preview.itemonline.co:1435`
- **账号**: `xiamen_operation`。密码只在本机 MCP 配置里
- **权限**: 线上库没有。这台库默认只读，MCP 拒绝写入
- **不是**: WMS Stage、WMS Preview、WMS Production、BNP Production
- **数据面**: 连上之后先 `list_databases`。`item.billing` 文档写的是 PostgreSQL，`bnp_controlcenter` 写的是 MySQL，不要默认它们在这台 SQL Server 上
- **代码**: 仓库清单在 `桌面/工作-文档/03_项目专题/BNP/`。不放进 `code-repos/WISEV2` 或 `WISEV3`
- **连通**: 2026-11-05 本机 DNS 到 `172.20.10.14`，TCP 1435 超时，尚未查出库名
- 白天 BNP 系统问题转 BNP team

### 2.0 Production (MongoDB + MySQL)

**MongoDB**:
- **Host**: 192.168.10.12:17017
- **User**: wisemongo
- **Password**: <REDACTED>
- **authMechanism**: SCRAM-SHA-1
- **directConnection**: True
- **⚠️ 每个仓库独立数据库**: `cesanek_wms`, `valleyview_wms`, `alessandro_wms`, `ignition_wms` 等
- **⚠️ authSource 必须指定为目标数据库名**（不是 admin）
- **⚠️ 需要 pymongo<4.0**（MongoDB 3.6，wire version 6），推荐 pymongo 3.13.0
- **Facility 配置**: 在 `{warehouse}_fd` 数据库中（如 `cesanek_fd`），可能没有权限
- **共享数据库 `shared_wms`**: print-app 的 label_template 等共享数据在此库，wisemongo 账号无权限
- **⚠️ 2.0 MongoDB 有多个实例**（按仓库分片），不同实例 IP 和密码不同：
  - `192.168.10.12:17017`（VPN 内网）— Cesanek/Joliet 等，密码 `<REDACTED>`
  - `35.82.9.23:17017`（AWS 公网）— Kent/El Paso/Valley View/Alessandro/Seabrook/Roanoke 等 UNIS 仓库，user=wisemongo, 密码 `<REDACTED>`，**authSource=目标DB名**（如 `elp_wms`/`shared_wms`）
  - `54.149.145.12:17017`（AWS 公网）— Item 2.0 外部客人(SaaS/Lite)，user=wisereader, 密码 `<REDACTED>`
  - `13.58.44.53:17017`（AWS 公网）— Lenovo Prod 专用，user=mongo_readonly, 密码 `<REDACTED>`
  - `54.191.168.247:17017`（AWS 公网）— Lenovo Stage，user=wiseadmin, 密码 `<REDACTED>`，authSource=admin，DB名带 `lenovo_` 前缀（如 `lenovo_jetcove_wms`）
  - `35.167.177.124:17017`（AWS 公网）— Stage，密码 `<REDACTED>`
- **⚠️ MongoDB 稳定连接方法（2026-06-11 验证）**：
  - MCP multiple-mongodb 的 prod 实例不稳定（authSource=admin 认证失败）
  - **推荐用 pymongo 脚本直连**，authSource 指定为目标仓库 DB 名
  - 仓库 DB 名 = shared_wms.facility.accessUrl + '_wms'（如 accessUrl=elp → DB=elp_wms）
  - 查 accessUrl: 先连 shared_wms 查 facility collection
- **⚠️ 本地连接验证（2026-06-11 确认）**：35.82.9.23:17017 端口可达，pymongo 直连认证成功（authSource=目标DB）。MCP multiple-mongodb 的 prod-mongodb 实例 available=false 是因为配置用 authSource=admin 导致认证失败，不是网络问题。推荐用 pymongo 脚本绕开 MCP 限制

**pymongo 连接示例**:
```python
from pymongo import MongoClient

# UNIS 2.0 仓库（35.82.9.23）— 推荐方式
client = MongoClient(
    'mongodb://<USER_AND_PASSWORD>@35.82.9.23:17017/{db_name}?authSource={db_name}&directConnection=true',
    serverSelectionTimeoutMS=5000
)
# db_name 从 shared_wms.facility.accessUrl + '_wms' 得到
# 例：El Paso → accessUrl=elp → db_name=elp_wms

# Item 2.0 外部客人（54.149.145.12）
client = MongoClient(
    'mongodb://<USER_AND_PASSWORD>@54.149.145.12:17017/{db_name}?authSource={db_name}&directConnection=true',
    serverSelectionTimeoutMS=5000
)

# Lenovo（13.58.44.53）
client = MongoClient(
    'mongodb://<USER_AND_PASSWORD>@13.58.44.53:17017/{db_name}?authSource={db_name}&directConnection=true',
    serverSelectionTimeoutMS=5000
)
```

**2.0 MySQL 直连**:

| 环境 | Host | Port | User | Password | Default DB | 备注 |
|------|------|------|------|----------|-----------|------|
| Item 2.0 Prod | 18.236.224.110 | 13306 | itemdb_readonly | <PASSWORD> | wise_system | 外部客人 SaaS/Lite |
| Lenovo Prod | 13.58.44.53 | 13306 | db_readonly | <PASSWORD> | — | Lenovo 专用 |
| Lenovo Stage | 54.191.168.247 | 13306 | root | <PASSWORD> | lenovo_lenovombg_wms | Lenovo 2.0 Stage；**只用 `lenovo_*` 库**（同机还有非 Lenovo 仓）；MCP `stage-lenovo-mysql` 需 `MYSQL_SSL=false` |
| UNIS 2.0 Prod | 44.229.218.250 | 13306 | root | <PASSWORD> | fontana_wms | 现有 MCP `prod-wms2-mysql-Roanoke` |

**MySQL**:
- **Host**: 192.168.10.12:13306
- **User**: root
- **Password**: <REDACTED>
- **每个仓库独立数据库**: `cesanek_wms`, `valleyview_wms` 等
- **注意**: 2.0 MySQL 主要存辅助数据，主数据在 MongoDB 中

**2.0 常用 MongoDB 集合**:
- `order_plan` - Order plan（`_id` 格式: `PLAN-xxx`）
- `pick_task` - Pick task（有 `virtualLocationGroupIds`, `zonePickVirtualLocationGroupId`）
- `virtual_location_group` - VLG 定义（`_id` 是 ObjectId）
- `title_virtual_location_group` - VLG 标题关联
- `task_auto_assignment_pool` - Task 自动分配池（有 `virtualLocationGroupId`, `referenceId`）
- `order_dispatch_setting` - Dispatch setting（`_id` 格式: `ODS-xxx`）
- `configuration` - 配置项（propertyGroup/propertyName/propertyValue 结构）

**2.0 Shipping Label 来源判断**:
- 集合: `small_parcel_shipment`
- 关键字段: `printFrom`, `channel`, `createdBy`, `createdWhen`, `trackingNo`, `lookupId`
- `printFrom=WORK_STATION` + `channel=MANUAL` → Small Parcel Station 操作台生成（`createdBy` = 操作员）
- `printFrom=None` + `channel=None` → 非 Station 方式（API/批量导入/其他）
- 注意: `channel=MANUAL` 是指"人工在 Station 操作"，不是"手工录入 tracking"
- 查询示例: `db.small_parcel_shipment.find({"lookupId": "DN-xxx"}, {"printFrom":1, "channel":1, "createdBy":1, "createdWhen":1, "trackingNo":1})`
- `small_parcel_tracking` 集合是物流状态追踪/退货用的（`source=EXTERNAL_DATA`），跟 label 生成方式无关

**2.0 调查注意事项**:
- 2.0 的 `_id` 通常是字符串（`PLAN-xxx`, `ODS-xxx`），不是 ObjectId
- Facility 级配置（如 `enableTaskAutoAssign`）在 `{warehouse}_fd` 数据库中，不在 `{warehouse}_wms` 中
- 没有 MCP 工具，需要写 Python 脚本用 pymongo 查询

## LogCenter Access

<a id="logcenter-access"></a>

| 环境 | baseUrl | 覆盖 |
| --- | --- | --- |
| WMS 3.0 prod | `https://logcenter.item.com` | profile `prod`，117 个 data view |
| WMS 2.0 prod | `https://log-center.logisticsteam.com` | profile `prod-wise` |
| nonprod | `https://logcenter-nonprod.item.com:8443` | profile `staging`；3.0 stage 没有独立 LogCenter |

**必须用 `logcenter` MCP server**（`health_check` / `list_data_views` / `search_logs` /
`read_log_entry`），实现在 `workspace-tools/logcenter-mcp/server.mjs`。

### 为什么会 302 /login（2026-09-10 定案）

`logcenter.item.com` 不是 Elasticsearch 端点，而是 gunicorn 门户挡在 Kibana 前面。
任何路径在拿到 `POST /login` 的会话 cookie 之前都返回 `302 Location: /login`，
包括 `/_cat/indices`、`/api/status`、`/internal/security/login_state`。HTTP Basic Auth
建立不了这个会话。

所以 `elasticsearch-logcenter`（`elasticsearch-mcp-server`，走原生 ES 路径 + Basic Auth）
和 `kibana-logcenter`（`@tocharianou/mcp-server-kibana`，只带 Basic Auth）**必然** 302，
两者已 `disabled`。看到 302 不要 `Developer: Reload Window`，那从来不是原因。

正确链路：`POST /login` 拿 cookie → `GET /api/data_views` → `POST /internal/bsearch`。

- ❌ 重新启用 `elasticsearch-logcenter` 或 `kibana-logcenter`
- ❌ 把 `logcenter.item.com` 当 ES 直连（`/_search`、`/_cat/*` 一律 302）
- ⚠️ `search_logs` 的 `total` 可能为 0 而 `hits` 非空（bsearch 特性），以 `returned` 为准
- ⚠️ 零命中先换 data view，或跑不带 query 的同窗口控制查询，再下结论

## WMS 3.0 Architecture

WMS 3.0 uses microservices architecture with separate databases:

- **wms** - Core WMS operations
- **item_master** - Item/SKU master data
- **inventory_service** - Inventory management

## Common Tables

### Order Tables
- `doc_order` - Order header (id = order number like 'DN-1442498')
- `doc_order_itemline` - Order line items
- `doc_shipment` - Shipment records
- `doc_load` - Load/BOL records

### Inventory Tables
- `doc_inventory` - Inventory records with batch/expiration dates (isolationId 带 `_WMS` 后缀)
- `doc_license_plate` - License plate (LP) information
- `doc_location` - Location 信息（在 `inventory_service` schema，isolationId 无 `_WMS` 后缀）
  - `supportPickType` - 支持的拣货类型（CASE_PICK, PIECE_PICK 等）
  - `pickStrategyWeight` - Pick strategy 权重，影响排序优先级

### Master Data Tables
- `def_organization` - Organizations (customers, carriers, facilities)
- `def_item` - Item master data
- `def_customer` - Customer-specific configurations

### Task Tables
- `task_task` - WMS task records
- `task_action` - Task action details

### Event Tables (重要！)
- `event_pick_strategy` - Pick strategy 建议记录
- `event_inventory_issue` - **Picker 报告的库存问题（关键！）**
- `event_pick_step` - Pick step 记录
- `event_pick_task` - Pick task 记录

### History Tables
- `history_pick` - 实际拣货记录
- `history_pick_action` - **Picker 操作记录（skip, report issue 等）**
- `history_inventory_move` - 库存移动记录
- `history_operation_log` - 操作日志

## Key Fields

### Organization/Customer
- `isolationId` - Facility/organization identifier，不同 schema 格式不同：
  - `wms` schema: `LT_F1`, `LT_ORG-61213`
  - `inventory_service.doc_inventory`: `LT_F1_WMS`, `LT_ORG-61213_WMS`（带 `_WMS` 后缀）
  - `inventory_service.doc_location`: `LT_F1`, `LT_ORG-61213`（无 `_WMS` 后缀）
  - `def_organization`: `LT`（tenant 级别）
  - `def_facility`: `LT`（tenant 级别，id 字段才是 facility isolationId）
- Customer info stored in `def_organization`, not `def_customer`

### Facility 查询（重要！）
- **⚠️ 调查问题时必须先确认 facility，不要猜测**
- Facility 定义在 `wms.def_facility` 表，`id` = facility isolationId（如 `LT_F1`），`isolationId` = tenant（如 `LT`）
- 查询: `SELECT id, name, timeZone FROM wms.def_facility WHERE isolationId = 'LT' AND id = '{facilityId}'`
- 完整仓库列表见 `business-rules-core.md`
- **常见易混淆仓库**:
  - `LT_F1` = Valley View (LA) ≠ `LT_F11` = Alessandro (LA) ≠ `LT_F21` = Cesanek (NY)
  - `LT_ORG-61213` = Joliet (Chicago) ≠ `LT_ORG-67669` = Innovation (LA)

### Inventory
- `receivedWhen` - Used for FIFO picking logic
- `expirationDate` - Used for FEFO and label display
- `shipAllowDays` - Days before expiration when shipping is allowed

### Hazmat
- `isHazardousMaterial` - Exists on both item master and order line
- BOL reads from order line data, not item master

### 变更审计表（重要！）
- `db_change_log` - 数据变更审计日志（当前数据）
  - `dataId` - 被修改记录的 ID（如 def_customer 的 MongoDB _id）
  - `operator` - 操作人用户名
  - `diff` - mediumtext，JSON 格式，包含 `value`（新值）和 `fromValue`（旧值）
  - `tableName` - 被修改的表名
  - `createdTime` - 变更时间
  - `isolationId`, `tenantId`, `traceId`, `requestPath`, `requestMethod`, `screenId`
- `db_change_log_archive_YYYYMMDD` - 归档的变更日志（如 `db_change_log_archive_20260312` 包含 3/12 之前的数据）
- **查询技巧**:
  - diff 字段很大，用 `LIKE '%fieldName%'` 过滤
  - 用 `SUBSTRING(diff, LOCATE('fieldName', diff) - 50, 200)` 提取上下文
  - 需要同时查归档表和当前表才能得到完整历史
- **注意**: `history_operation_log` 不记录 customer setting 变更，必须用 `db_change_log`

### Small Parcel / Shipping Tables
- `doc_small_parcel` (wms) - Shipping label 记录
  - `orderId`, `trackingNo`, `isPrinted`, `isVoided`, `createdBy`, `source`
  - `packageWeight`, `packageLength`, `packageWidth`, `packageHeight`, `packageId`
- `event_order_shipping_sn` (wms) - SN 采集记录
  - `orderId`, `itemId`, `sn`, `source` (SMALL_PARCEL), `trackingNo`, `lpId`, `customerId`, `createdTime`
  - 查询: `SELECT * FROM wms.event_order_shipping_sn WHERE orderId = '{ORDER_ID}'`
- `doc_shipment` (wms) - Shipment 记录
  - `orderId`, `trackingNo`, `weight`, `length`, `width`, `height`, `carrierId`, `shipMethodId`

### Item Master SN 相关字段（重要！）
- `def_item.hasSerialNumber` - item 是否有序列号（0/1）
- `def_item.requireCollectSnOnShipping` - 发货时是否需要采集 SN（0/1）
- `def_item.requireCollectSnOnReceive` - 收货时是否需要采集 SN（0/1）
- `def_item.serialNoLength` - SN 长度
- `def_item.serialNoValidationRule` - SN 验证正则（如 `^[0-9]{9}$`）
- `doc_order.skipCollectSn` - 订单级别跳过 SN 采集（null = 不跳过）
- `def_customer.outboundSetting.skipCollectSnOnPicking` - 客户级别 picking 时跳过 SN

### Inventory Lock Tables
- `event_inventory_lock` (wms) - 库存锁定记录
  - `itemId`, `locationId`, `lpId`, `qty`, `baseQty`, `uomId`, `orderPlanId`, `status`
  - ⚠️ `qty` 字段可能有精度问题（PIECE_PICK EA 转 CS 时截断）
  - 校验代码 `InventoryLockValidationService.buildLockQtyMap()` 用 `qty × extractBaseQty(uomId)` 而非直接用 `baseQty`
  - **Reference**: L2S-3167

### Inventory Issue (重要！)
- `event_inventory_issue.issueType` - 问题类型
  - LOCATION_ISSUE - Location 有问题
  - ITEM_NOT_FOUND - 找不到商品
  - ITEM_QTY_SHORTAGE - 数量不足
  - ITEM_DAMAGE - 商品损坏
- `event_inventory_issue.createdBy` - 报告人（通常是 picker）
- **注意**: 这些 issue 会影响 pick strategy 生成，系统会排除有问题的 location


### 3.0 外部客人速查表

| 客户 | WMS URL | 用户名 | 密码 | 仓库 | 数据库 | 备注 |
|------|---------|--------|------|------|--------|------|
| GLS | wms.item.com | Jody crouse | [password_stored] | GLS Milton | prod-item3 | WISE 3.0 外部客人 |

### 2.0 外部客人速查表

| 客户 | Company ID | Facility ID | MongoDB DB | 备注 |
|------|-----------|-------------|------------|------|
| Stron USA Inc (Fontana, CA) | CO10957 | CO10957_F1 | CO10957_CO10957_F1 | Netsuite→OMS→WMS，admin@stronusa.com |
| Vesync / Arovast Anaheim (Anaheim, CA) | CO255 | CO255_F3 | ⚠️ 未知（wisemongo 无权限，三个已知 MongoDB 实例均 auth failed） | Account Code A01001125，robert.chung@vesync.com |

### 查 2.0 外部客人 Company ID 的方法

1. 登录 `central.item.com`（didi / Test!123）
2. 左侧 Account → 搜客户名 → 看 Account Code（如 A01001125）
3. 点 "Login As Admin" → 跳转 `my.item.com` → 点 WMS
4. 进入 WMS 后，从浏览器请求 headers 里找 `wise-company-id`（如 CO255）和 `wise-facility-id`（如 CO255_F3）
