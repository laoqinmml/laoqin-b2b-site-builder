# 图片：草稿用占位，确认后用真图

分两阶段，别混：

| 阶段 | 用什么 | 目的 |
| --- | --- | --- |
| 草稿 / 给客户看方向 | `placehold.co` 占位图 | 页面先有完整观感，版面、比例、截图自审都能做，不用等图 |
| 客户确认后 | 真实图片（客户实拍，或生图 API 出的图） | 上线交付 |

## 阶段一：草稿一律用 placehold.co

语法（来自 placehold.co 官方文档）：

| 用途 | 写法 | 说明 |
| --- | --- | --- |
| 指定宽高 | `https://placehold.co/600x400` | 只给宽度得到正方形，如 `https://placehold.co/400` |
| 尺寸范围 | —— | 最大 4000×4000，最小 10×10 |
| 指定格式 | `https://placehold.co/600x400/png` 或 `https://placehold.co/600x400.png` | 默认 SVG；支持 SVG / PNG / JPEG / GIF / WebP / AVIF |
| 指定颜色 | `https://placehold.co/600x400/000000/FFF` | 背景色/文字色；也可用 CSS 颜色名或 `transparent`。两个颜色必须一起给 |
| 指定文字 | `https://placehold.co/600x400?text=Hello+World` | 空格用 `+`，换行用 `\n` |
| 指定字体 | `https://placehold.co/600x400?font=roboto` | 默认 Lato，可用字体见官网下拉列表 |
| 二倍图 | `https://placehold.co/600x400@2x.png` | 支持 `@2x` / `@3x`，仅栅格格式（png/jpeg/gif/webp/avif） |
| 组合示例 | `https://placehold.co/1200x900/e6efe9/1f5f4a/png?text=Factory+photo` | 尺寸 / 背景 / 文字 / 格式 + 文字参数，可以叠加 |

### 尺寸怎么选

按版面实际占用像素 × 1.5–2 取整到整百，并且**和 CSS 里的 `aspect-ratio` 一致**，否则截图自审时看起来会变形。

上线资源还要按真实显示尺寸核算，不能只按占位图尺寸或原图尺寸决定：先从桌面和手机的 CSS 布局确认图片的最大显示宽度，再乘目标设备像素比（通常覆盖 2x；密集小图可按 2–3x），选择最接近的输出宽度。若同一图在不同视口的显示宽度差异明显，使用 `srcset` + `sizes` 或图片 CDN 的宽度变换提供多个候选；Sanity 等 CMS 图在查询/渲染时按卡片、缩略图、详情主图等位置分别请求适配宽度。缩略图不要下载 640–1000px 原图，卡片也不要复用整张原图尺寸。保留正确的宽高比、`width`/`height` 或 CSS `aspect-ratio`，让浏览器在下载前预留空间。

验证时用开发者工具确认 `currentSrc` 实际选中的 CDN 宽度、响应体积和 CSS 显示宽度，并检查 `srcset` 中每个本地资源都存在；优先处理首屏 LCP 图和重复出现的大图。使用 AVIF/WebP 与合理压缩质量。产品透明图在转码时保留 Alpha，并合成检查网站实际底色上的白边、灰边和边缘锯齿。**不能只检查源文件的 Alpha 通道或看白底预览**：还要把最终线上 `currentSrc` 合成到页面实际卡片/区块颜色上，检查 CSS 背景、CDN 转码和响应式候选是否让白底重新出现；部署后用真实视口截图复核。如果白色哑光背景仍可见，优先修复透明素材；CSS 混合模式仅在产品颜色与对比度经实图确认后使用。 替换过但文件 URL 未变的图片若仍显示旧版本，使用内容哈希/新文件名或清理 CDN 缓存，再验证线上实际请求的 URL 和截图，不能把“部署成功”当作缓存已更新的证据。首屏关键图使用 `fetchpriority="high"`（仅用于真正的 LCP 图）、`loading="eager"`、`decoding="async"`；首屏以下图片用 `loading="lazy"`。优化后重新运行构建、截图自审和 `node examples/_tools/perf.mjs ./dist`；报告体积与首屏指标，并确认所有变体都加载成功。

### 图片尺寸与 CLS 实战检查

每个输出到 HTML 的 `<img>` 都应有正数 `width` 和 `height` 属性，即使 CSS 用 `width:100%; height:auto` 做响应式缩放；只写 CSS `aspect-ratio` 不能让 Lighthouse 对 `<img>` 元素尺寸诊断消失。SVG `<img>` 也要写入与 `viewBox` 比例一致的尺寸。Astro Portable Text / Sanity 正文图片要在 GROQ 查询中取回 `asset->metadata.dimensions`，并把真实宽高传到组件，不能只给通用猜测尺寸。构建后扫描整个 `dist/**/*.html`，确认所有 `<img>` 均有 `width`、`height` 且大于 0；再抽查首页、文章页和产品页截图并线上复测 CLS。

| 位置 | 建议尺寸 | 比例 |
| --- | --- | --- |
| 首屏主图 | 1600×1200 或 1600×1067 | 4:3 / 3:2 |
| 产品卡图 | 800×600 | 4:3 |
| 场景 / 应用卡图 | 600×400 | 3:2 |
| 团队 / 人物竖图 | 600×800 | 3:4 |
| 客户 Logo 墙 | 240×120（SVG 或有底色） | 2:1 |
| 社交分享图（og:image） | 1200×630 | 1.91:1 |
| 站点图标 | 512×512 | 1:1 |

配色跟设计令牌走：底色用主题里的浅色，字色用强调色，`text=` 写明这一块要放什么图（`Factory+photo`、`CNC+parts`），这样草稿截图看起来也像一套设计。

草稿期要知道的两件事：

- 占位图是外链，客户看预览要联网；**上线前必须全部换掉**。
- 换完图要重新 `npm run build` + 重跑截图自审（重点看手机端和图片比例）。

## 阶段二：换成真实图片

客户给了实拍图：放进 `public/images/`，压缩到 ≤ 1800 px 宽 / JPEG q82，文件名用语义化 slug（`hero-factory.jpg`），`alt` 写清拍的是什么；`content.ts` 里的 URL 改成 `/images/hero-factory.jpg`。

### 首选：直接用客户自己网站上的图

客户要是已经有官网/落地页，**直接拉他们自己的图**——比 AI 生图真实、比占位图可信，而且图片本来就属于客户。

```bash
# 1. 从客户页面把所有图片地址抓出来（这里以 WordPress 站为例）
#    正则匹配 src/data-src 的图片后缀，再去重
# 2. 下载到项目里的 _downloads/（不要直接放进 public/，先压再放）
# 3. 用技能自带脚本压缩（见下）
# 4. content.ts 里改成 /images/<name>.webp，并在交付说明里写明图片来源
```

```bash
node examples/_tools/optimize-images.mjs _downloads public/images jobs.json
```

`jobs.json` 长这样（键是输出名，值是原文件名与目标宽度）：

```json
{
  "hero":         { "file": "raw-hero.webp", "width": 1200, "quality": 78, "avif": true },
  "sport-cycling":{ "file": "raw-cycling.webp", "width": 900, "quality": 78 }
}
```

实测数据（TaiWoo 单页，13 张图）：原图 **1012KB → 708KB**；首屏图 97KB → WebP 54KB → **AVIF 43KB**；整页首屏传输 108KB（占位图）→ 133KB（真图 + AVIF）。

### 可选流程：产品图去背

只有当真实产品图的背景残留明显影响页面效果时才使用。先挑一张有代表性的图片试处理，把透明结果合成到网站实际使用的品牌底色上检查；确认边缘和产品细节合格后，再按需处理其他图片。不要默认对整个产品目录批量去背。

优先选择产品完整、边界清楚、只有一个主视图的最高分辨率原图。供应商拼图若包含手部示意、尺寸线、文字或多个视角，先裁取单个完整产品视图再去背；保留原图作为回退版本。去背只移除背景，不重绘产品，不改颜色、结构、比例或配件。无法可靠区分产品与背景时，改用供应商白底图并人工复核。

可以使用本地去背工具，或使用 BRIA 图片去背 API。BRIA RMBG 3.0 对细节和边缘的处理较好，接口为 `POST https://engine.prod.bria-api.com/v2/image/edit/remove_background`，提交原图 URL 或不带 data URL 前缀的 Base64、`model: "RMBG3"`，并通过 `api_token` 请求头认证。RMBG 3.0 不接受 `prompt`。默认使用异步请求，按返回的 `status_url` 轮询，完成后立即下载 `result.image_url`；结果链接是临时地址。批处理前核对当期价格和额度，API 密钥只从本机环境变量或密钥管理器读取，绝不放在聊天、源码、任务 JSON、截图或 Git 历史中。操作细节以 [BRIA 去背 API 文档](https://docs.bria.ai/image-editing/editing/background-remove) 和 [异步任务文档](https://docs.bria.ai/getting-started/async-requests) 为准。

检查透明 PNG 或 WebP 的边缘，再把图片放到实际页面底色上看是否残留白边、灰边、光晕或误删细节。确认 Alpha 保留了背景透明后，默认让产品图以正常透明合成显示；不要为消除白底而给所有产品图套 `mix-blend-mode: multiply`，深色或品牌色底会把产品压暗成剪影。混合模式只可作为单图例外，并须在实际背景及不同视口检查颜色、细节和边缘。通过后按该站图片系统需要等比适配画布；产品目录使用方图时可居中置于 1000×1000 透明画布，不拉伸、不补绘。保存透明 WebP，上传到对应 CMS 图片字段并只替换目标记录。Astro 静态站需要重新构建和部署后，线上页面才会显示更新。保留原图和已处理文件，逐页抽查线上产品卡片与详情图。

三条要点：

1. **首屏图一定出 AVIF**，页面用 `<picture><source type="image/avif"><img …></picture>` 兜底，再配 `loading="eager" fetchpriority="high" decoding="async"` 和正确的 width/height。
2. **其余图全部 `loading="lazy"`**，并按版面比例写死宽高或 CSS `aspect-ratio`（证书这类竖图用 `object-fit: contain`，别裁掉文字）。
3. 图片是客户资产，但**交付说明里仍要写明来源**（"图片取自客户官网 xxx 页面"），别让客户以为是 AI 生成的。

没有实拍、需要 AI 出图：用技能自带的生图脚本 `examples/_tools/gen_images.py`（OpenAI 兼容接口，带重试，出图即压缩）。

```bash
IMG_API_KEY=xxx python examples/_tools/gen_images.py <输出目录> jobs.json [只出某个任务名]
```

jobs JSON 结构：

```json
{
  "base_url": "https://jojocode.com/v1/images/generations",
  "model": "gpt-image-2",
  "style_suffix": " Photorealistic, high detail, natural colour grading. No text, no watermark, no brand logos.",
  "jobs": {
    "hero":       { "prompt": "…", "size": "1536x1024", "max_w": 1800 },
    "product-01": { "prompt": "…", "size": "1024x1024", "max_w": 1200 }
  }
}
```

出图四条规矩：

1. 提示词里**把比例写成数字**（画幅、各段长度），否则 AI 容易画歪；
2. 用同一个 `style_suffix` 让一批图看起来是一套；
3. key 只从环境变量 `IMG_API_KEY` 读，绝不写进 jobs JSON 或产物；
4. 并发别超过 2–3，高了整批容易被截断。

边界：

- **AI 生成的图要在交付说明里写明**，不能当实拍图宣传。
- 没有授权的客户名、真实商标、真实产品外观不要生成。
- 换完图再跑一次 `npm run build` 和截图自审，确认没有拉伸、变形、超宽。
