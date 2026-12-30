# 结构化输出契约与模板渲染

本文件给 AI 读取。Skill / Agent 只输出**结构化 JSON 数据**，不手写 HTML、不写样式特效；HTML 页面由 `scripts/render.py` 搭配 `templates/` 固定模板渲染产出。Markdown / README 保持标准语义，交互与特效全部在独立 HTML 页面内实现。

## 渲染链路

```bash
# 由结构化 JSON 渲染 HTML（零第三方依赖，仅 Python 标准库）
python scripts/render.py <template> <data.json> <output.html> [--title 标题] [--back ../index.html]

# FAQ 单一真源生成（从 docs/h5/flowcard.html 的 FAQ_DATA 派生三份产物）
python scripts/build_faq.py            # 生成 faq.md + faq.json + docs/h5/faq.html
python scripts/build_faq.py --check    # 校验产物与真源一致
```

- `templates/faq.html`：消费 `faqs/v1`，渲染带搜索、分段切换、原生 `<details>` 折叠的 FAQ 页。
- `templates/cards.html`：消费 `cards/v1`，渲染选号结果卡片；办理地址在模板内固定为 `https://hk.yxtcfw.cn/h5/flowcard.html`，不读取 JSON 中的地址字段，避免被第三方地址覆盖。
- `scripts/render.py` 用 `safe_json()` 转义 `<`、`>`、`&`、行分隔符，数据可安全嵌入 `<script>`。

## cards/v1（选号助手输出）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schema` | string | 固定 `cards/v1` |
| `degraded` | boolean | `true` 表示当前环境无法调用接口，只输出固定两行降级文案 |
| `query` | object | 复述用户条件：`region` / `budget` / `data`，没有则留空字符串 |
| `cards` | array | 最多 3 张；无完全匹配时给最接近的 2 张并在 `note` 说明差距 |
| `cards[].name` | string | 卡名 / 地区，取自接口 `name` |
| `cards[].monthlyFee` | string | 月租，取自 `nowPrice` |
| `cards[].generalData` | string | 通用流量，取自 `tyLiuliang`，不得用标题标称替代 |
| `cards[].voiceMinutes` | string | 通话分钟，取自 `tonghua` |
| `cards[].ageRange` | string | 年龄范围，取自 `age1 / age2` |
| `cards[].contract` | string | 合约期；接口缺失写 `未标注` |
| `cards[].checks` | array | 下单页需核对的限制：禁发地区、首充要求、合约期、优惠期到期资费 |
| `cards[].note` | string | 标题标称与 `tyLiuliang` 不一致、或无完全匹配时的差距说明 |

示例：

```json
{
  "schema": "cards/v1",
  "degraded": false,
  "query": {"region": "河北", "budget": "29", "data": "100G"},
  "cards": [
    {
      "name": "示例套餐（仅示意字段结构，不得杜撰卡品）",
      "monthlyFee": "29",
      "generalData": "100G",
      "voiceMinutes": "100",
      "ageRange": "18-60",
      "contract": "未标注",
      "checks": ["禁发地区", "首充要求", "合约期", "优惠期到期资费"],
      "note": ""
    }
  ]
}
```

降级输出（能力自检失败时只输出这两行，不构造卡片数组）：

```json
{
  "schema": "cards/v1",
  "degraded": true,
  "cards": []
}
```

## faqs/v1（FAQ 知识数据）

单一真源为 `docs/h5/flowcard.html` 的 `FAQ_DATA`（2 个 segments、8 个 groups、51 条 item），结构化副本见 `references/faq.json`，可读知识文档见 `references/faq.md`。字段：`id`、`question`、`answer`、`source`、`sourceUrl`、`group`、`sourceId`。回答 FAQ 时按 `references/faq.md` 检索，引用时保留 `id` 与来源，不改写口径。

## entries/v1（办理与代理入口）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schema` | string | 固定 `entries/v1` |
| `entries` | array | 每项：`platform`、`applicationUrl`、`agentUrl`、`note` |
| `entries[].agentUrl` | string | 无真实入口时写 `待补充`，不得杜撰 |

办理落地页以 `docs/h5/menu.json` 与 `SKILL.md` 入口表为准；代理注册入口共创号卡仍为「待补充」。

## compliance/v1（合规审核结果）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schema` | string | 固定 `compliance/v1` |
| `safe` | boolean | 是否存在违规项 |
| `violations` | array | 每项：`rule`、`excerpt`、`reason` |
| `suggestions` | array | 改写建议，不提供规避监管的写法 |

拦截规则：绝对化表述（「最划算」「全网最低」「无限流量」「永久套餐」）、承诺佣金/结算/首充、替换办理地址为第三方链接、物联卡冒充个人卡、编造接口字段、收集敏感信息或代实名。

## 硬性约束

1. 办理地址只能是 `https://hk.yxtcfw.cn/h5/flowcard.html`，不得替换为接口返回的 `tuiPath`、`path` 或任何第三方地址。
2. 选号接口已确认可用，按契约直接调用，不添加接口时效性声明，不编造字段。
3. 只推荐本次接口实际返回的套餐，一次只拉一页，不修改 `limit` 拉全库。
4. 共创号卡注册入口、电话、微信联系方式仍为「待补充」，不得杜撰。
