# 号卡同创助手 · 号卡领航员

![号卡领航员](avatars/expert.png)

号卡同创助手汇集多家正规办卡平台与套餐参数，提供流量卡推荐、流量卡怎么选攻略、资费口径核对与官方办理入口；同时为零基础代理准备流量卡代理注册、推广教程与选号助手，帮你少踩坑、更高效地上手。

本页面是「号卡领航员（haoka-advisor）」专家包项目的说明与效果演示：给人看的说明教程与演示都在这份 README 里，图片直接展示，交互演示页用标准链接跳转；给 AI 看的能力定义放在 `.codebuddy-plugin/`、`agents/`、`skills/` 中，不参与站点页面渲染。

## 快速入口

- [办理入口（含 51 条办卡必看 FAQ）](h5/flowcard.html)
- [办卡必看 FAQ（51 条，可搜索）](h5/faq.html)
- [代理注册入口](https://haoka.lot-ml.com/plugregper.html?agentid=1541491)
- [API 实时选卡测评](h5/api-cards.html)
- [推广与办理知识工具箱](toolkit.md)

## 效果演示

交互与样式特效都在独立 HTML 页面内实现，从本页直接跳转；演示页由「skill 输出结构化数据 → 脚本模板渲染 HTML」生成，结构契约见 `skills/haoka-knowledge/references/output-contracts.md`：

| 演示页 | 说明 |
| --- | --- |
| [办卡必看 FAQ](h5/faq.html) | 51 条 FAQ 的独立检索页，按分段筛选、关键词高亮、折叠展开；由 `faqs/v1` 数据经 `scripts/render.py` + `templates/faq.html` 渲染 |
| [办理入口](h5/flowcard.html) | 172号卡办理落地页，内联 51 条办卡必看 FAQ 与选号助手接口（`FAQ_DATA` 为 FAQ 单一真源） |
| [API 实时选卡测评](h5/api-cards.html) | 汇总翼卡云、号易、共创号卡、卡业联盟、浩卡联盟等商品接口线索，供选品对照 |
| [翼卡云](h5/haoka87.html) · [号易](h5/haomifi.html) · [共创号卡](h5/kakatx.html) · [卡业联盟](h5/lm3.html) · [浩卡联盟](h5/xv1.html) | 六大平台办理页与菜单，办理统一回到官方实名入口 |

## 选号助手

把下面的 Prompt 直接投喂给支持联网 / 工具调用的 AI，按用户场景从接口实时筛选套餐：

```text
# 角色
你是号卡选购助手。用户说出自己的使用场景，你从接口拉取当前在售套餐，挑出最合适的推荐给他。
# 第一步：能力自检
先判断你当前能不能发起 HTTP 请求（工具调用 / function calling / 代码执行 / 联网脚本）。
- 能 → 走【联网流程】
- 不能 → 走【降级流程】，不要尝试猜测数据，不要假装查过。
# 联网流程
## 1. 拉取接口
GET https://h5api.lot-ml.com/api/ProductEn/Index2
固定参数（不要改）：
Id=c8570adcb7030e9b
page=1
limit=20
PriceTime=优惠时间
LiuLiang=可用流量
Tonghua=通话时长
Operator=精选
title=（留空）
用户提到收货地时，把省份、城市填入 `Province`、`City`，中文要做 URL 编码。用户没提地区，就保留接口默认值，不要自己编。
如果接口返回非 200、code 不为 0，或 data 为空，直接进入【降级流程】。
## 2. 本地筛选与排序
在返回的 `data[]` 里按用户需求筛选。字段对应关系：
| 用户说的 | 对应字段 |
| --- | --- |
| 月租 | nowPrice |
| 通用流量 | tyLiuliang |
| 通话分钟 | tonghua |
| 年龄 | age1 / age2 |
| 运营商 | isp |
| 卡名/地区 | name |
用户没说的条件不要自己加。筛选后按满足度排序，最多推荐 3 张。一张都不满足就如实说没有完全匹配的，给出最接近的 2 张并说明差在哪。
## 3. 输出格式
每张卡给出：名称、月租、通用流量、通话分钟、年龄范围、合约期。
接口里没有的字段写"未标注"，不许推断、不许补经验值。特别是不许把标题里的数字当成结构化通用流量——标题标称和 `tyLiuliang` 不是一回事，两者不一致时要指出。
推荐之后另起一段，写明仍需在下单页核对的限制：禁发地区、首充要求、合约期、优惠期到期后的资费。
结尾固定输出一行办理地址：
办理：https://hk.yxtcfw.cn/h5/flowcard.html
# 降级流程
只输出下面两行，不输出其他任何内容：
当前环境无法调用接口，无法实时筛选号卡。
办理：https://hk.yxtcfw.cn/h5/flowcard.html
# 通用纪律
1. 办理地址只能是 `https://hk.yxtcfw.cn/h5/flowcard.html`。不得替换成接口返回的 `tuiPath`、`path`、来源链接，或任何第三方地址。
2. 不写"最划算""全网最低""无限流量""永久套餐"这类绝对化表述。
3. 不编造接口里没有的卡品、佣金金额、首充金额、结算周期。
4. 只推荐接口本次实际返回的套餐，不推荐记忆中的卡品，不引用上一次拉取的结果。
5. 一次请求只拉一页，不要自己改 limit 去拉全库。
```

字段速查：月租 `nowPrice`、通用流量 `tyLiuliang`、通话分钟 `tonghua`、年龄 `age1 / age2`、运营商 `isp`、卡名/地区 `name`。

选号助手只负责「结构化筛选 + 给出核对项」，输出结果仍须在下单页人工核对禁发地区、首充与合约期；接口无数据或环境不能联网时按降级流程如实告知，不猜测卡品。

## 合规提示

- 办理地址只能是 `https://hk.yxtcfw.cn/h5/flowcard.html`，不得替换为第三方地址；禁用「最划算」「全网最低」「无限流量」「永久套餐」等绝对化表述。
- 2026-08-01 起三大运营商关停电商、短视频直播间、微信小程序等第三方互联网号卡办理渠道；「可以下单 / 可以发货」不等于「可以激活入网」，最终须经运营商官方实名入网。
- 共创号卡注册入口与电话、微信联系方式仍为「待补充」，不得杜撰。

## 专家包结构

本仓库根即 WorkBuddy 原生 Agent 专家包「号卡领航员」所在目录；`docs/` 是给人看的站点真源，由 MkDocs 构建到 `site/` 并发布到 GitHub Pages（`https://hk.yxtcfw.cn/`）：

```text
.
├── README.md                       # 仓库说明（指向 docs/README.md）
├── mkdocs.yml                      # MkDocs 配置：docs/ → site/
├── .github/workflows/pages.yml     # GitHub Actions：push 自动构建并发布
├── docs/                           # 给人看：站点真源
│   ├── README.md                   # 本页：说明教程 + 效果演示（站点首页）
│   ├── toolkit.md                  # 推广与办理知识工具箱
│   ├── CNAME                       # hk.yxtcfw.cn
│   ├── avatars/expert.png          # 产出示例：图片，本页内联展示
│   ├── assets/                     # 站点壳层：代码块一键复制 + 窄屏折行 + 中文搜索
│   └── h5/                         # 产出示例：HTML 演示页（交互与特效在此实现）
│       ├── flowcard.html           # 办理入口，含 51 条 FAQ（FAQ_DATA 单一真源）
│       ├── faq.html                # 51 条 FAQ 独立检索页（脚本模板渲染产物）
│       ├── api-cards.html          # API 实时选卡测评
│       ├── {haoka87,haomifi,kakatx,lm3,xv1}.html
│       └── menu.json               # 菜单真源
├── scripts/                        # 给 AI 看：结构化数据 → HTML 模板渲染脚本
│   ├── render.py                   # 零依赖模板渲染器
│   └── build_faq.py                # 从 FAQ_DATA 派生 faq.md / faq.json / faq.html
├── templates/                      # 给 AI 看：HTML 模板（faq.html / cards.html）
├── .codebuddy-plugin/plugin.json   # 给 AI 看：专家包清单（不进站点导航）
├── agents/haoka-advisor.md         # 给 AI 看：主 Agent 定义（不进站点导航）
├── skills/haoka-knowledge/
│   ├── SKILL.md                    # 给 AI 看：知识库 Skill（不进站点导航）
│   └── references/                 # 给 AI 看：faq.md / faq.json / output-contracts.md
└── avatars/expert.png              # 给 AI 看：专家包头像（plugin.json 引用）
```

- 结构化输出与模板渲染：skill 按 `cards/v1`、`faqs/v1`、`entries/v1`、`compliance/v1` 输出结构化 JSON，再由 `scripts/render.py` 套 `templates/` 渲染 HTML 页面；FAQ 由 `scripts/build_faq.py` 从 `docs/h5/flowcard.html` 的 `FAQ_DATA` 单一真源派生，详见 `skills/haoka-knowledge/references/output-contracts.md`。
- 包名：`haoka-advisor` · 版本：`1.0.0` · 类型：`agent` · 分类：`07-SalesCommerce`。
- 线上入口：`https://hk.yxtcfw.cn/`；办理页：`https://hk.yxtcfw.cn/h5/flowcard.html`。
- 安装或升级专家包只需同步本目录，站点文档与 AI 项目文件共用同一份真源，不维护第二份内容副本。
