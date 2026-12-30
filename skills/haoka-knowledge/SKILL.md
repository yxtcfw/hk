---
name: haoka-knowledge
description: "Provides the real data-card selection API contract, six-platform application and agent registration entries, 51-item FAQ knowledge base, compliance copy rules, structured JSON output contracts (cards/v1, faqs/v1, entries/v1, compliance/v1), HTML template rendering, and repository path index. Trigger on: 选号/选卡/办卡/流量卡推荐/按地区月租流量筛选, 办理入口/代理注册/六大平台, FAQ/常见问题/办卡必看/售后/激活/实名/首充/注销/没网, 资费口径/通用流量/定向流量/避坑, 合规推广/违规文案/合规审核, 结构化数据/JSON 输出/模板渲染/生成 HTML 页面; English: pick or filter data card plans, application or agent entries, FAQ and troubleshooting, compliance audit or copy rewrite, structured JSON output, render HTML page from template."
metadata:
  title: "号卡领航员知识库"
  summary: "选号助手接口契约、六大平台办理与代理入口、51 条 FAQ 知识文档、结构化输出契约与模板渲染说明，支撑正规流量卡选号、售后与合规推广。"
  category: "办理导航"
  tags: "[\"选号助手\", \"合规办卡\", \"代理推广\", \"六大平台\", \"FAQ 售后\", \"结构化输出\", \"模板渲染\"]"
  keywords: "[\"流量卡办理入口\", \"代理注册\", \"选号助手接口\", \"合规口径\", \"号卡同创助手\", \"办卡必看 FAQ\", \"激活实名首充注销\", \"结构化数据\", \"cards/v1\", \"faqs/v1\", \"渲染 HTML 页面\"]"
  date: "2026-12-29"
  author: "号卡同创助手"
---

# 号卡领航员知识库

本 Skill 为「号卡领航员」提供可复用的事实口径、FAQ 知识文档、结构化输出契约与仓库路径索引。所有内容以仓库真源为准，不内嵌文章副本。

## 触发词

| 意图 | 中文触发词 | English triggers |
| --- | --- | --- |
| 选号与办卡 | 选号、选卡、办卡、流量卡推荐、套餐筛选、按地区/月租/流量选卡 | pick/filter data card, choose SIM plan by region/budget |
| 办理与代理入口 | 办理入口、落地页、六大平台、代理注册、成为代理 | application entry, agent registration, platform landing page |
| FAQ 与售后 | FAQ、常见问题、办卡必看、售后、激活、实名、首充、注销、没网、二次认证 | FAQ, troubleshooting, activation, after-sales, cancel |
| 资费与合规 | 资费口径、定向流量、避坑、合规推广、违规文案、合规审核 | plan terms check, compliance audit, rewrite promo copy |
| 结构化输出与渲染 | 结构化数据、JSON 输出、cards/v1、faqs/v1、模板渲染、生成 HTML 页面 | structured JSON output, render HTML page from template |

## 选号助手接口契约

```
GET https://h5api.lot-ml.com/api/ProductEn/Index2
Id=c8570adcb7030e9b&page=1&limit=20
```

- 用户提到收货地时，省市做 URL 编码填入 `Province`、`City`；未提则保留默认，不自行编造。
- 非 200、`code` 非 0 或 `data` 为空时转降级，只输出固定两行，不猜测数据。

| 用户说法 | 结构化字段 |
| --- | --- |
| 月租 | `nowPrice` |
| 通用流量 | `tyLiuliang` |
| 通话分钟 | `tonghua` |
| 年龄范围 | `age1` / `age2` |
| 运营商 | `isp` |
| 卡名 / 地区 | `name` |

筛选后按满足度排序，最多推荐 3 张；无完全匹配时给最接近的 2 张并说明差距。字段缺失写「未标注」，并指出标题标称与 `tyLiuliang` 不一致的情况。

## 办理与代理入口

| 平台 | 办理落地页 | 代理注册入口 |
| --- | --- | --- |
| 172号卡 | `https://hk.yxtcfw.cn/h5/flowcard.html` | `https://haoka.lot-ml.com/plugregper.html?agentid=1541491` |
| 翼卡云 | `https://hk.yxtcfw.cn/h5/haoka87.html` | `https://lingqu.87haoka.cn/r/93268555` |
| 号易 | `https://hk.yxtcfw.cn/h5/haomifi.html` | `https://ec.haomifi.com/#/pages/public/register?code=10503263` |
| 共创号卡 | `https://hk.yxtcfw.cn/h5/kakatx.html` | 待补充 |
| 卡业联盟 | `https://hk.yxtcfw.cn/h5/lm3.html` | `https://lm3.cn/TnBOH` |
| 浩卡联盟 | `https://hk.yxtcfw.cn/h5/xv1.html` | `https://2026.haokaxinyao.com/pages/signup/index?code=2237285` |

## 合规红线

1. 办理地址只能是 `https://hk.yxtcfw.cn/h5/flowcard.html`，不得替换为接口返回的 `tuiPath`、`path` 或第三方地址。
2. 禁用「最划算」「全网最低」「无限流量」「永久套餐」等绝对化表述。
3. 不编造卡品、佣金金额、首充金额、结算周期；只推荐本次接口实际返回的套餐。
4. 一次只拉一页，不修改 `limit` 拉全库。
5. 2026-08-01 起三大运营商关停第三方互联网号卡办理渠道；「可以下单 / 可以发货」不等于「可以激活入网」，最终须经运营商官方实名入网。
6. 共创号卡注册入口与联系方式仍为「待补充」，不得杜撰。

## FAQ 知识文档

51 条办卡必看 FAQ 的单一真源为 `docs/h5/flowcard.html` 的 `FAQ_DATA`（schema `faqs/v1`，2 segments / 8 groups / 51 items，官方 31 + 通用 20）。由 `scripts/build_faq.py` 派生三份产物（以下 `references/` 相对本 Skill 目录，`docs/`、`scripts/`、`templates/` 相对仓库根）：

- `references/faq.md`：给 AI 检索的结构化知识文档，按分段与分组列出全部 51 条，保留 `id`、问题、回答、来源与来源链接。
- `references/faq.json`：给脚本与模板消费的结构化数据副本（`faqs/v1`）。
- `docs/h5/faq.html`：给人看的交互演示页（搜索、分段切换、原生折叠），由 `scripts/render.py` 渲染，不进站点导航。

回答 FAQ / 售后问题时以 `references/faq.md` 为准，保留条目 ID 与来源，不改写口径、不杜撰接口或平台未说明的规则。

## 结构化输出契约与模板渲染

Skill / Agent 只输出结构化 JSON，不手写 HTML、样式与交互特效；HTML 页面由模板渲染器产出，Markdown / README 保持标准语义。四种契约字段与示例见 `references/output-contracts.md`：

| 契约 | 场景 | 关键字段 |
| --- | --- | --- |
| `cards/v1` | 选号结果 | `degraded`、`cards[]`（名称/月租/通用流量/通话/年龄/合约期/下单页核对项） |
| `faqs/v1` | FAQ 知识 | `segments[].groups[].items[]`（`id`/`question`/`answer`/`source`/`sourceUrl`） |
| `entries/v1` | 办理与代理入口 | `entries[]`（`platform`/`applicationUrl`/`agentUrl`/`note`） |
| `compliance/v1` | 合规审核 | `safe`、`violations[]`、`suggestions[]` |

渲染命令（零第三方依赖，仅 Python 标准库）：

```bash
python scripts/render.py <template> <data.json> <output.html> [--title 标题] [--back ../index.html]
```

- `templates/faq.html` 消费 `faqs/v1`；`templates/cards.html` 消费 `cards/v1`，且办理地址在模板内固定为 `https://hk.yxtcfw.cn/h5/flowcard.html`，不读取 JSON 中的地址字段。
- 选号接口已确认可用，按契约直接调用，不添加接口时效性声明。

## 仓库路径索引

| 用途 | 路径（相对本仓库根） |
| --- | --- |
| 首页与选号助手 Prompt | `docs/README.md` |
| 知识工具箱（入口/教程/避坑清单） | `docs/toolkit.md` |
| 落地页与注册入口菜单 | `docs/h5/menu.json` |
| 6 个 H5 办理页与 51 条 FAQ 真源 `FAQ_DATA` | `docs/h5/<id>.html` |
| 独立 FAQ 交互演示页（模板渲染产物） | `docs/h5/faq.html` |
| API 实时选卡测评页 | `docs/h5/api-cards.html` |
| 51 条 FAQ 结构化知识文档与 JSON | `skills/haoka-knowledge/references/faq.md`、`faq.json` |
| 结构化输出契约与模板渲染说明 | `skills/haoka-knowledge/references/output-contracts.md` |
| 模板渲染器与单一真源生成器 | `scripts/render.py`、`scripts/build_faq.py`、`templates/{faq,cards}.html` |
| 站点构建与发布配置 | `mkdocs.yml`、`.github/workflows/pages.yml` |
