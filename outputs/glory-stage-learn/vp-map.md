# Glory Vendor Portal — Stage 学习入口

## 业务（只做两种直发）

| 类型 | 货去哪 | 装箱 | 要点 |
| --- | --- | --- | --- |
| `DIRECT_SHIP_TO_RETAILER` | 工厂 → 零售商（不进 GW-RC） | PLT 或 CTN | 合单发运；船期后才能打 UCC；确认后库存 PICKED→SHIPPED，并摊 RN/发 RC |
| `DIRECT_SHIP_TO_FACILITY` | 工厂 → GW-RC | 固定 CTN | 有 SN 双单位须先上传箱唛；确认后发 ASN；后续仓收有待确认分叉 |

五步顺序（门户）：**1 商品 → 2 装箱 → 4 船期 → 3 打 UCC → 5 确认**（界面顺序 1→2→4→3→5）。

## Stage 入口

- **正确入口（WMS 同壳 Vendor Portal）**：https://vendor-portal-staging.item.com/
- 登录走 IAM（`id-staging.item.com`）
- 工厂仓：Henan=`GloryWisdom_F3`，Thailand=`GloryWisdom_F4`（不是 GW-RC F5）
- 勿与 https://vendorportal-staging.item.com/（另一套 Vendor 注册门户）混淆

## 账号现状（2026-11-19）

- `dididi` 登录 VP Stage 后落到 `/no-permission`
- 同账号在 `wms-staging` 可调部分 `/wms-bam/vendor-portal/*` API（例如读 `DN-261` process）
- UI 五步走通需先开通 `vendor-portal::*` 菜单/权限，或换有 VP 权限的账号

## 可用小单（Stage）

| DN | 仓 | 类型 | status | qty |
| --- | --- | --- | --- | --- |
| DN-802 | F3 Henan | DIRECT_SHIP_TO_RETAILER | IMPORTED | 1 |
| DN-1091 | F3 | DIRECT_SHIP_TO_FACILITY | IMPORTED | 5 |
| DN-261 | F4 Thailand | DIRECT_SHIP_TO_FACILITY | IMPORTED | 100（大，不适合首练） |

建议首练：**DN-802**（直发零售商、qty=1）。
