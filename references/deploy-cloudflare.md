# 发布到 Cloudflare Pages

## 前置条件

- Node 18+，项目能 `npm run build`
- 一个 Cloudflare 账号（免费套餐够用）
- Cloudflare 控制台创建一个最小权限 API Token，并将它安全地放入 `CLOUDFLARE_API_TOKEN`。生产认证固定走 REST API Bearer Token，不走 Wrangler OAuth，也不索取 Cloudflare 密码

## 首次部署（REST API）

先验证 token，再调用 Cloudflare Pages API。下面的请求只展示认证和项目创建，上传 `dist`、配置密钥和查询部署状态也必须沿用同一 Bearer token。

```bash
# PowerShell 示例。token 只从安全的本机 Secret/CI Secret 注入，不写入文件或日志。
$headers = @{ Authorization = "Bearer $env:CLOUDFLARE_API_TOKEN"; "Content-Type" = "application/json" }
Invoke-RestMethod "https://api.cloudflare.com/client/v4/user/tokens/verify" -Headers $headers

npm run build
$body = @{ name = "<project>"; production_branch = "main" } | ConvertTo-Json
Invoke-RestMethod "https://api.cloudflare.com/client/v4/accounts/$env:CLOUDFLARE_ACCOUNT_ID/pages/projects" -Method Post -Headers $headers -Body $body
```

后续更新通过 `POST /accounts/{account_id}/pages/projects/{project}/deployments` 上传构建产物，使用同一 `Authorization: Bearer` 请求头。用 `GET /accounts/{account_id}/pages/projects/{project}/deployments` 回读部署状态和 URL。项目已存在时不要重复创建，先查询再更新。

**禁止**在生产认证或部署步骤中运行 `npx wrangler login`、依赖 Wrangler OAuth token，或把 token 放进 `wrangler.toml`、`.env`、前端代码、日志和截图。Wrangler 仅可按本技能的本地 Pages Function 调试说明使用。

## 密钥分三类，别混

| 类别 | 放哪 | 例子 |
| --- | --- | --- |
| 构建期公开 | `.env`（会打进前端代码） | `PUBLIC_TURNSTILE_SITE_KEY` |
| 运行时密钥 | 本地 `.dev.vars`；生产通过 Pages API 或控制台项目设置写入 | `TURNSTILE_SECRET_KEY`、`RESEND_API_KEY`、`NOTIFY_EMAIL` |
| 绑定 | `wrangler.jsonc` | D1 的 `DB` |

**Pages 的密钥只对新的部署生效**：通过 API 或控制台设完密钥后，必须重新 `npm run build` 并调用 Pages Deployments API，否则线上仍没有这些变量。

## 询盘落库（D1）

```bash
npx wrangler d1 create landing-leads
# 把输出的 database_id 填进 wrangler.jsonc 的 d1_databases，binding 用 DB
npx wrangler d1 execute landing-leads --remote --file=./schema.sql -y
# 打开 src/config.ts 的 features.d1
```

查最近的询盘：

```bash
npx wrangler d1 execute landing-leads --remote --command "select created_at,name,email,company,country,mail_status from leads order by id desc limit 20"
```

### 本地调试 D1（不碰线上）

```bash
# 1. 先在 wrangler.jsonc 里声明绑定（本地模式 database_id 随便填，真实部署时换成 d1 create 输出的 id）
#    "d1_databases": [{ "binding": "DB", "database_name": "landing-leads", "database_id": "..." }]

# 2. 建本地库并建表
npx wrangler d1 execute landing-leads --local --persist-to .wrangler/state --file=./schema.sql -y

# 3. 起本地服务（不要传 --d1，见下面的坑）
npx wrangler pages dev dist --persist-to .wrangler/state --port 5215

# 4. 查本地数据
npx wrangler d1 execute landing-leads --local --persist-to .wrangler/state --command "select * from leads"
```

**踩过的坑**：`pages dev --d1 DB=<名字>` 会按这个名字另建一个本地库，和 `d1 execute` 按绑定 id 建的库不是同一个文件——表现就是接口一直报 `no such table: leads`，而 `d1 execute` 又能正常建表。两边都走 `wrangler.jsonc` 里的绑定 + 同一个 `--persist-to` 才对得上。

### 测带附件的表单

表单用 `multipart/form-data` 提交（可带参考图），接口按 `request.formData()` 解析：附件 ≤5MB、类型限定 jpg/png/webp/pdf，随 Resend 通知邮件一起发走；D1 里只存 `attachment_name` 与 `attachment_size`，**没配邮件时文件不留存**（要在交付说明里写清）。

本地实测**用 curl 发 multipart**：

```bash
curl -s -w "\nHTTP:%{http_code}\n" -X POST http://127.0.0.1:5222/api/contact \
  -F "name=Test Buyer" -F "email=buyer@example.com" -F "sport=Cycling" \
  -F "message=Cycling goggles, 2000 pairs" -F "submission_key=test-key-1" \
  -F "attachment=@public/images/lab-design.webp;type=image/webp"
```

预期：正常 → `{"ok":true,"stored":true,...}`；重复 `submission_key` → `{"duplicate":true}`；蜜罐 → `{"ignored":true}`；6MB → 413；改成 `-F "attachment=@schema.sql"` → 400。

**坑**：PowerShell 的 `Invoke-WebRequest -Form` 生成的 multipart 会被 Workers 判成 `Content-Disposition header in FormData part is missing a name`（连不带附件的也失败）——测 multipart 一律用 `curl -F`。接口遇到畸形 multipart 会返回 **400** 而不是 500。

本地跑通后应该看到：正常提交 → `{"ok":true,"stored":true,"mailed":false}`；重复 submission_key → `{"ok":true,"stored":false,"duplicate":true}`；蜜罐命中 → `{"ok":true,"ignored":true}`；邮箱格式错 → 400。D1 里只有一行记录。

## 表单链路（顺序不能错）

```
解析请求体 → 蜜罐(website) → 必填/格式校验 → Turnstile 服务端 siteverify
→ 频率限制 → 先写 D1 → 再发 Resend → 回写 mail_status / mail_error
```

- **D1 必须先于邮件**：邮件挂了不能丢询盘。
- `submission_key UNIQUE` 是幂等键（前端 `crypto.randomUUID()`），重复提交直接忽略。
- 有 D1：邮件失败也返回成功（询盘已留存），失败原因写进 `mail_status` / `mail_error`。
- 无 D1：邮件是唯一通道，发信失败必须返回 500，不能假装成功。
- 归因字段 `utm_*` / `gclid` / `fbclid` 从 URL 采集后写进 D1，用来判断哪个渠道来的询盘值钱。

## 人机验证（Turnstile）

1. Cloudflare 控制台 → Turnstile → 建站点，拿到 site key 与 secret key。
2. `.env` 写 `PUBLIC_TURNSTILE_SITE_KEY`，`src/config.ts` 的 `features.turnstile` 开成 `true`（组件才渲染 widget）。
3. 生产密钥：

通过 Cloudflare Pages API 或控制台项目设置写入 `TURNSTILE_SECRET_KEY`。请求使用 `Authorization: Bearer $CLOUDFLARE_API_TOKEN`，secret 内容只在请求体中传输，不落盘。

widget 和服务端 siteverify **两处都要有**，只做前端等于没做。测试密钥（`1x…`）任何 token 都通过，上线前必须换成真实密钥。

## 双邮件通知（Resend，默认必做）

按 [询盘双邮件规范](inquiry-email-defaults.md) 实现内部通知和客户确认，分别保存状态、幂等键与投递事件。旧 starter 的单个 `mail_status` 仅代表旧实现，必须扩展两通道后验收。发信域名验证不代表业务邮箱能收信；还需确认接收 MX、实际邮箱或转发目标。

通过 Cloudflare Pages API 或控制台项目设置写入 `RESEND_API_KEY`、`NOTIFY_EMAIL`、`FROM_EMAIL`。请求使用 `Authorization: Bearer $CLOUDFLARE_API_TOKEN`，secret 内容只在请求体中传输，不落盘。

发件域名先在 Resend 里验证，否则只能从 `onboarding@resend.dev` 发测试邮件。MailChannels 免费发信已停服，不要照抄老教程。

### DMARC：默认不发送报告邮件

- 配置邮件域名时检查 SPF、DKIM 和 DMARC；新建 DMARC 记录采用与现有邮件策略兼容的策略，默认不配置 `rua`（汇总报告）或 `ruf`（失败报告），不把业务收件邮箱或 `NOTIFY_EMAIL` 自动用作报告接收地址。只有用户明确要求报告时才配置指定地址。
- 接管已有站点时，先读取当前 DNS，保留已有报告配置，除非用户要求关闭或更改；不因新站默认值覆盖现有记录。
- 用户要求关闭 DMARC 提醒时，先备份当前记录，只移除对应的 `rua` / `ruf` 报告地址，保留其他标签及其值，不删除整条 DMARC 记录，也不降低原有认证策略。
- 保存后通过 Provider 回读验证；DNS 生效后停止请求报告，已排队的报告仍可能短暂到达。询盘通知邮件继续按原配置发送。

## noindex 三层锁（预售期）

三处必须同时改，漏一处就白锁：

1. `src/config.ts` 的 `features.noindex` → 页面 meta 与 `robots.txt`
2. `public/_headers` 的 `X-Robots-Tag`

（第三层是提交成功页自身始终 noindex，starter 里已经写死。）

客户确认上线时：`features.noindex` 改 `false`、删掉 `_headers` 里的 `X-Robots-Tag`、重新部署，然后：

```bash
curl -I https://<domain>/ | findstr /i robots     # Windows；macOS/Linux 用 grep -i robots
```

确认响应头里没有 `x-robots-tag`。

## 绑定自定义域名

Pages 项目 → Custom domains → 添加域名，按提示在 DNS 里加 CNAME（域名也托管在 Cloudflare 时通常自动完成）。绑定后把 `astro.config.mjs` 的 `SITE` 和 `src/config.ts` 的 `domain` 改成正式域名，重新构建部署——canonical 和 sitemap 都靠它。

## 上线验证清单

- [ ] 线上首页能打开，手机能看，无横向滚动
- [ ] `curl -I` 看响应头，robots 状态与预期一致（预售期有 `x-robots-tag`，上线后没有）
- [ ] `/robots.txt`、`/sitemap-index.xml`、`/llms.txt`、`/webmcp.json` 都能访问
- [ ] 表单能提交，内部通知和客户确认分别核对投递及实际收件（不是只看到接口 200）；缺项记为待办
- [ ] D1 里有记录，`mail_status` 有值
- [ ] 表单四态都测过：正常 / 蜜罐命中 / 伪造 token 被拒 / 重复提交被忽略
- [ ] Google Search Console 接上并提交 sitemap（解锁 noindex 之后）

## 常见错误

1. Cloudflare API 返回 401/403 时，先检查 token 是否过期、账户 ID 是否正确、权限是否覆盖目标资源，禁止改回 Wrangler OAuth。
2. Pages 项目未先通过 REST API 创建或查询，部署会报项目不存在。
3. 设完密钥没重新部署，线上还是旧变量。
4. Cloudflare 的 Email Address Obfuscation 默认开着，会把页面上的 `mailto:` 改写成 `/cdn-cgi/l/email-protection`；邮箱点不了就去 Scrape Shield 关掉。
5. 忘了给 `/api/contact` 配 Turnstile secret，病毒式刷单会直接进 D1。

