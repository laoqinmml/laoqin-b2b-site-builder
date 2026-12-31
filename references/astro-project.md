# Astro 工程：结构、组件、多页、检查清单

## 起始工程怎么用

```bash
cp -r <skill>/starter ./my-landing-page && cd ./my-landing-page    # Windows: Copy-Item -Recurse
npm install
npm run dev        # http://localhost:4321
npm run check      # astro check：类型与常见错误
npm run build      # 产物在 dist/
```

只改两个文件就能换一个客户：

| 文件 | 改什么 |
| --- | --- |
| `src/config.ts` | 域名、品牌名、邮箱 / WhatsApp / 电话、四个开关（`noindex` / `turnstile` / `d1` / `emailNotification`） |
| `src/content.ts` | 所有文案 + 图片 URL（草稿用 placehold.co，见 [images.md](images.md)） |

## 目录结构

```
astro.config.mjs           站点域名 + sitemap 集成；output 保持 static
wrangler.jsonc             Pages 配置；D1 绑定写在注释里，需要时打开
schema.sql                 leads 表结构
functions/api/contact.ts   询盘接口（Pages Function，走 /api/contact）
public/_headers            noindex 第三层锁
public/webmcp.json         AI agent 可读的表单与工具 schema
public/favicon.svg         内联 SVG 图标，避免 favicon.ico 404
src/config.ts              品牌 / 联系方式 / 开关
src/content.ts             全部文案
src/layouts/Layout.astro   head、SEO meta、canonical、Organization JSON-LD
src/components/            Header / Hero / Section / ContactForm / Footer
src/pages/index.astro      落地页
src/pages/thank-you.astro  提交成功页（始终 noindex）
src/pages/robots.txt.ts    跟随 noindex 开关生成
src/pages/llms.txt.ts      生成 llms.txt
src/styles/tokens.css      设计令牌（配色、字号、间距、圆角、容器宽）
src/styles/global.css      基础排版与组件样式
```

## 组件规矩

博客与长文章单页使用 [博客单页布局规范](blog-single-layout.md) 和配套 Astro/CSS 模板：800px 正文、独立右侧浮动作者联系栏、文末表单入口，以及桌面滚动与手机排版验收。

- **页面里不写内联样式**，样式只出现在 `global.css` 或组件自己的 `<style>` 里。
- **不发明新组件形态**：先查 `src/components/`。缺能力就补进现有组件，而不是在页面里再写一份。
- 品牌名、电话、邮箱、域名只在 `config.ts` 出现一次；文案只在 `content.ts` 出现一次。
- 文案写在 HTML/组件里，不用 JS 拼正文（SEO 和无障碍都靠它）。
- 一页只有一个 H1（首屏标题），其余用 H2/H3。

## 设计令牌

`tokens.css` 里三件事必须成套：**底色 + 一个强调色 + 中性灰阶**；字号用 `clamp()` 做流体缩放；容器宽度 `--container` 统一。换主题只改这一个文件。

### 字号下限与链接反馈

- 全站可读文字最小为 **14px**，包含导航、页脚、图片说明、表单辅助文字和移动端样式。用 `clamp()` 时下界至少是 `14px`，并检查 Astro 组件的局部样式和所有媒体查询。
- 导航、页脚、产品卡片和可点击图片都提供可见的 hover 与 `:focus-visible` 反馈。键盘焦点样式要保留，不要只给鼠标 hover。
- 社交资料尚未提供链接时，卡片只展示平台标志、名称和边框。不要显示 “Coming soon” 或伪造可点击链接。
- 产品详情采用左侧产品相册、右侧产品信息的双栏布局。相册以大图为主图，缩略图排列在主图下方，缩略图容器与图片保持 `aspect-ratio: 1`；按参考图保留适量间距（通常 6–8px），不要挤成一整条连续色块。点击缩略图切换主图，同时更新选中状态与 `aria-pressed`。鼠标 hover 不显示暗色边框，键盘焦点保留清晰的 `:focus-visible` 指示。移动端改为上下排列。
- 产品长描述采用简洁的五点式卖点结构。先核对产品页已展示的标题、摘要、规格和图片内容，长描述补充页面尚未说明的产品价值与采购信息，避免重复；每个卖点只使用已核实的产品资料，不添加无法证实的效果、认证或供应能力。
- 产品重量、产品尺寸、电池容量和包装规格等可直接比较的数据应放入产品参数或专用字段，不重复写成长描述。若 CMS 尚无某项常用且有来源依据的参数字段，应在 schema 与前端参数列表中补齐，再通过 CMS 维护具体值。
- 自审时在桌面和 390px 手机宽度检查文字字号、链接反馈和页面横向溢出。

## 动效基线

`starter` 自带一套极简动效，新项目不用从零写，也不要随手加更多：

| 动效 | 触发 | 位置 |
| --- | --- | --- |
| 首屏载入级联 | 页面加载 | `global.css` 的 `rise-in` 动画作用在 `.hero > *`（纯 CSS，避免首屏闪烁） |
| 区块滚动进场 | 容器进入视口 | 容器标 `data-reveal`；`Layout.astro` 的 IntersectionObserver 加 `.is-visible`；子元素按 `nth-child` 级联 60ms |
| hover 反馈 | 悬停 | 卡片描边变亮 + 上浮 2px；按钮上浮 1px；ghost 反色（不用阴影） |

四条硬规矩：

1. **减少动态效果时立即显示**：`@media (prefers-reduced-motion: reduce)` 里把进场动画、位移、hover 位移全部关掉。进场动画属于「自动播放」，必须关；而随滚动而变的效果（sticky 段、进度线）属于交互反馈，照常开。
2. **JS 失败不能让内容消失**：隐藏态只由 `<html class="js-reveal">` 触发，这个 class 由 head 内联脚本在首帧前加；`<noscript>` 里覆盖成可见；观察器 2.5 秒没任何回调就 `revealAll()` 兜底。
3. **动效只出现在标记过的地方**：容器加 `data-reveal` 才有进场，不做「全站自动扫一遍」的魔法。
4. **时长短**：160 / 320 / 620ms 三档 + 统一 `--ease-out`；超过这个量级的动效先问客户。

无头截图默认报 `prefers-reduced-motion: reduce`，所以**截图里内容齐全，就等于验证了第 1 条**；要单独验证滚动进场，用 CDP 把媒体特性模拟成 `no-preference` 再测（滚动前子元素 `opacity: 0`，滚动后变 `1`）。

**客户说"看不到动效"时的排查顺序**：① 控制台 `matchMedia("(prefers-reduced-motion: reduce)").matches`（`true` = 系统关了动画，Windows 在 设置 → 辅助功能 → 视觉效果 → 动画效果）；② 确认看的是动效版而不是克制版；③ 确认是刷新后看的首屏（载入动画只播一次）。演示/验收时可以在 URL 上加 `?motion=always` 临时无视系统设置（starter 已内置这个开关）。

**验证滚动/数字动画时别只看最终值**：数字滚动如果只检查"最后等于 2013"，即使动画抛异常也会假通过。要**中途采样**（例如 160ms 一次），看到 `2013 → 772 → 1468 → …` 这种中间值才算真的在动。

**选择器坑**：`js-reveal` 和 `force-motion` 都挂在同一个 `<html>` 上，覆盖规则必须写 `.force-motion.js-reveal [data-reveal]`（同一元素），写成 `.force-motion .js-reveal`（后代）永远不匹配，动效会被 reduce 的"立即可见"盖掉。

想要更花的动效（React Bits / Vengeance UI / Animata 这类第三方动效库）时，先读 [third-party-motion.md](third-party-motion.md) 再决定走哪条路——它们都是 React 组件，真嵌进来等于给项目加 React 运行时（Vengeance UI 和 Animata 还要 Tailwind）。

## 客户定位、导航与页面组织

先判断业务主体和买家，再写导航与页面文案。工厂项目应明确呈现工厂直接服务哪些采购角色，例如进口商、分销商、批发商或品牌采购团队；按项目事实确认，不要把工厂写成第三方目录或纯信息中介。定位不能代替证据：产能、MOQ、认证、定制能力、交期、客户案例等未核实信息不得编造，需逐单确认的事项要明说。

导航围绕买家的任务组织，控制在少量清晰入口。相近内容应合并到一个有代表性的页面，例如把 buying guide 与 FAQ 合到 `Sourcing guide`，按采购流程提供指南并在同页用折叠问答解答常见问题；不要让用户在两个语义重复的导航项之间猜区别。博客或内容中心需要稳定的导航入口，页脚至少保留 `Blog` 链接；合并页面时一并检查页眉、页脚、面包屑、站内链接和 404 页入口。

- 最终 URL 扁平、稳定并与页面任务一致，例如 `/about/`、`/contact/`、`/products/`、`/articles/`、`/sourcing-guide/`。
- 小写英文 + 数字 + 连字符；不要中文、空格、下划线、大写，不要 `?id=123` 这种查询式 URL。
- 除非用户明确要求，避免 `/blog/category/topic/` 这类深路径。
- URL 发布后要变更时，更新所有站内入口、canonical、sitemap、面包屑和相关内容；旧 URL 设置永久重定向到新地址，并检查带斜线和不带斜线的旧形式，避免外部链接失效或重定向链。
- 将 FAQ 合并进指南页时，保留问答标题和内容，确保可访问的 `<details>/<summary>` 或等效交互、键盘操作及移动端可读性。

## 扩成多页时

页面类型与依赖规则（**首页永远有；选了产品页就必须有产品分类页，选了博客页就必须有博客分类页**）：

| 类型 | 用于 | 必须带 |
| --- | --- | --- |
| 博客详情页 | 文章、指南、教程 | 博客分类页 + 内链 + 配图建议 |
| 产品详情页 | 产品/服务详情 | 产品分类页 + 相关产品 |
| 产品分类页 | 产品列表 | 链到每个产品 |
| 博客分类页 | 文章列表 | 链到每篇 |
| 案例页 / FAQ / 资料下载页 | 可选 | 从导航或正文有入口 |

每页必须有来自其他页面的可点击入口；产品详情还必须有分类页或相关页面的正文入口，不能只靠 sitemap、页脚或隐藏菜单。**不允许有孤岛页。**

多页站继续按 [内链规则与验收](internal-linking.md) 实现系列/型号互链、可见面包屑和同一数据源的 BreadcrumbList、相关产品及配套设备入口；用检查脚本验证页面与片段链接、正文入链和首页点击深度。

## 每页都要过的检查

- [ ] title 唯一、长度合理
- [ ] meta description 唯一、长度合理
- [ ] 恰好一个 H1，与页面主题一致且全站不重复
- [ ] canonical 指向当前规范化 URL
- [ ] 图片有 alt，且写了 width/height 或 CSS 尺寸（控 CLS）
- [ ] 详情页归属分类页
- [ ] 至少一个入口，无孤岛
- [ ] 语义化地标：`header` / `nav` / `main` / `section` / `article` / `footer`
- [ ] 表单字段有 label、必要的 `autocomplete`、`data-webmcp-form` 注释
- [ ] 重要链接/按钮文字能看懂（不要「点击这里」）
- [ ] `robots.txt`、`sitemap-index.xml` 及其子 sitemap、`404`、`llms.txt`、`webmcp.json` 都在 `dist/`；sitemap index 与每个子 sitemap 均可访问
- [ ] Sitemap 只包含公开、canonical、允许索引且非重定向的页面；排除 404、后台、感谢页和带 noindex 的页面
- [ ] `robots.txt` 的 Sitemap 行指向正式域名下实际存在的 sitemap index；开放收录后向 Search Console 提交该准确 URL

## 表单与 AI 友好

- 表单接口是 Pages Function（`functions/api/contact.ts`），链路与开关见 [deploy-cloudflare.md](deploy-cloudflare.md)。
- `public/llms.txt` 与 `public/webmcp.json` 是给 AI agent 和浏览器自动化读的：站点用途、允许的引用方式、重要 URL、表单字段与工具 schema。模板见 [../templates/ai-accessibility-webmcp.md](../templates/ai-accessibility-webmcp.md)。

## 常见坑

1. `output: "hybrid"` 在 Astro 5.x 已移除，用默认 `static`。
2. 构建产物里要有 `/api/contact` 的 worker（Pages Function），别只做前端校验就说能收询盘。
3. 装饰性大图形要 `html, body { overflow-x: clip; }`，否则手机端横向滚动。
4. 卡片网格用 `minmax(0, 1fr)`，长单词和大数字不会撑破列。
5. 用 `@astrojs/sitemap` 时必须在 `astro.config.mjs` 设 `site`，否则 sitemap 里是空域名。Astro 默认生成 `sitemap-index.xml` 和编号子 sitemap（如 `sitemap-0.xml`），不要假设入口叫 `sitemap.xml`；`robots.txt` 与 Search Console 都应使用构建和线上实际存在的 sitemap index URL，并确认其中没有 noindex、重定向、后台、感谢页或 404。
6. 每次改完跑 `npm run check` 和 `npm run build`，别靠肉眼确认。
