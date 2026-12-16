# 博客单页：阅读列、排版与浮动创始人栏

适用于采购指南、供应商名单、知识文章等长内容页。沿用站点已确认的品牌、导航与页脚；正文与右侧联系卡片采用下列默认规格。用户另有设计要求时调整令牌，不把某个客户的品牌、人物或文章固化进通用模板。

可复用实现：[BlogArticleLayout.astro](../templates/blog-single/BlogArticleLayout.astro) 与 [blog-single.css](../templates/blog-single/blog-single.css)。复制两个文件到项目同一组件目录，放在现有 Layout 内使用；内容通过默认 slot 渲染，不包含站点导航或页脚。

## 页面结构与宽度

```text
站点导航
面包屑（横跨两列）
正文列，最大 800px                  右侧作者 / 创始人栏
  分类（可选）                       圆形头像
  H1 → 摘要 → 发布日期                姓名 → 品牌职位
  封面（有实际素材才显示）             专业介绍
  正文 H2 / H3、列表、图片、链接        联系按钮
  文末询盘 CTA
站点页脚
```

- **800px 是正文列上限，不含侧栏。** 宽屏用 `minmax(0, 800px) 256px`，列间距 64px，总内容宽 1120px；外侧各留至少 24px。窄桌面侧栏 220px、列间距 32px，正文自动收缩。
- 宽度不超过 820px 时改为单列，作者卡片进入正文之后的正常文档流，不能覆盖正文或表单。卡片最大 460px。
- 正文列必须有 `min-width: 0`；表格单独加横向滚动容器，图片 `max-width: 100%; height: auto`，长链接允许换行。
- H1 只有一个。正文大节用 H2、供应商或子题用 H3；不要为视觉大小跳过层级。作者卡片有自己的区域标题。

## 排版与链接

| 元素 | 默认规格 |
| --- | --- |
| H1 | 行高 1.08，下间距 .45em，最大约 22ch |
| H2 | 1.65–2.15rem，行高 1.17，上间距 2.1em、下间距 .62em |
| H3 | 1.2–1.5rem，行高 1.24，上间距 1.7em、下间距 .5em |
| H4–H6（确需时） | 1–1.15rem，行高 1.35，上间距 1.5em、下间距 .5em |
| 正文与列表 | 约 1.04rem，行高 1.78；段落下间距 1.15em |
| 摘要 | 1.16rem，行高 1.7；与标题和日期留出独立间距 |
| 日期、图片说明、卡片辅助文字 | 至少 14px，不能因侧栏紧凑而缩成难读小字 |
| 列表页文章卡片 | 标题行高约 1.25，标题与摘要间距 .65–.85rem，不能紧贴 |

标题间距使用文章作用域样式，避免全站 hero 的大字号规则侵入长文；文章列表的卡片标题与摘要也要单独验收。正文链接使用品牌色、持续可见的下划线、约 3px 的下划线偏移，hover 加强反馈，键盘焦点清晰可见。不能只靠颜色区分链接。

站外 HTTP(S) 链接默认 `target="_blank" rel="noopener noreferrer"`；站内链接、同页锚点仍在当前标签打开，`mailto:` / `tel:` 不强行新建标签。判定站外用 URL 的 origin 与站点 origin 比较，不用字符串前缀或域名子串。CMS 富文本通过统一 link renderer 应用同一规则，静态导航与页脚也应一致；优先构建时输出属性，避免依赖客户端 JS 才生效。

## 右侧浮动卡片

- 外层 aside 放在正文同一 Grid 行，`align-self: stretch`，高度随整篇正文延伸；内层卡片 `position: sticky`。不能把 sticky 放到只有卡片自身高度的父盒子里。
- 卡片默认 `top: 100px`，实际使用 `--blog-sticky-top` 对齐**真实导航高度 + 14px 左右留白**。滚过开头后，卡片在视窗右侧保持可见，读到正文结束时在容器边界内停止，不覆盖页脚。这个效果使用 sticky，不用脱离布局的 fixed 硬钉坐标。
- 关键排错：检查从卡片到根节点的所有祖先。`overflow-x: hidden` 会使另一轴计算为 auto，产生滚动祖先并让 sticky 看似失效。只需裁掉横向溢出时用 `overflow-x: clip`；避免中间容器 `overflow: hidden/auto/scroll`、错误的固定高度或过短父盒子。不能只看到 CSS 写了 sticky 就认为完成。
- 头像默认 88×88px 圆形，`object-fit: cover`，资源可请求约 176–264px；设置宽高、合适 alt。品牌标识回退与人像分别处理，不给人像加 logo 式内边距。
- 信息顺序：身份提示 → 姓名 → `Founder of <品牌>` 或实际职位 → 简洁专业介绍 → 联系按钮。创始人不是职业写作者时，不写 “She writes for…”；标签用 `Meet the founder` 等符合身份的措辞。
- 姓名、职位、头像、简介来自已确认资料或明确的用户设定；不得把本示例中的测试人物当真实品牌创始人复用，不虚构学历、研究资历或从业年数。
- 桌面卡片使用柔和底色、细边框、16px 圆角、约 26×22px 内边距。联系按钮通栏、至少 44px 高，保持品牌色对比、hover 和 focus 反馈。
- 简介建议 40–55 个英文词，侧栏避免变成第二篇文章。低高度视窗须检查头像、全文和按钮能同时访问；先压缩装饰留白和介绍长度。仍放不下时改正常流或提供可访问的滚动方案，不隐藏联系按钮或裁掉信息。

## 文末按钮与 CMS 接线

右侧按钮用于随时联系；**正文末尾仍需一个明确的询盘按钮**，如 `Send a Trade Enquiry`。可指向联系页表单的真实锚点，例如 `/contact-us/#brief-form`。根据实际站点配置 href，不照抄不存在的路径。目标表单应有对应 id，并设置导航偏移，按钮点击后可以直接开始填写。

内容由 Sanity 管理时：

1. 在文章模型中增加可选 author 对象或独立 author 引用，包含 name、role、bio、avatar；多篇共用同一个人时优先复用 author 文档。联系目标可用站点配置；文章专属 CTA 在模型中配置。
2. GROQ 投影显式读取作者字段；若用引用则解引用。前端类型、图片 URL 构建和组件 props 同步更新。不能只改 schema 而查询仍漏字段。
3. 无作者时使用真实品牌团队回退，缺头像可省略，不虚构人物。外部 CMS 图片使用尺寸变换，富文本由 renderer 输出链接与图片。
4. 发布后回读，只修改所需字段，保留正文、图片与内链。Astro 静态站需要读取最新 CMS **重新构建、部署到生产分支**；CMS 写入成功不代表前台已更新。

## 使用模板

```astro
---
import Layout from '../layouts/Layout.astro';
import BlogArticleLayout from '../components/blog/BlogArticleLayout.astro';
// article 与 author 由现有 CMS 查询或站点内容层提供。
const {article, author} = Astro.props;
---
<Layout title={article.title}>
  <BlogArticleLayout
    title={article.title}
    excerpt={article.excerpt}
    publishedAt={article.publishedAt}
    breadcrumbs={[{label: 'Home', href: '/'}, {label: 'Articles', href: '/articles/'}]}
    author={author}
    contactHref="/contact-us/#brief-form"
    bottomCta={{label: 'Send a Trade Enquiry', href: '/contact-us/#brief-form'}}
  >
    <!-- 放入现有 Markdown / Portable Text 渲染组件；链接规则由 renderer 负责。 -->
    <slot />
  </BlogArticleLayout>
</Layout>
```

模板的 author 包含 name、role、bio、avatarUrl?、isFounder?；是否创始人使用明确布尔值，不依赖英文职位字符串判断。品牌颜色可用 `--blog-accent` / `--blog-accent-hover` 等 CSS 令牌覆盖。模板不含真实客户资料，不生成图片，不绑定 CMS 项目或供应商名单。

## 验收：必须实际滚动

- 构建成功；检查产物的标题、正文、作者、图片和 CTA 已输出。
- 1440×900：正文不超 800px，右栏不挤压正文；从文章开头滚到中部、后半部，分别记录卡片 bounding rect。中段 top 应保持设定偏移，头像、简介与联系按钮始终可见；接近正文结束允许容器约束卡片上移。
- 1024×768：侧栏正常收缩、按钮可见、导航不遮卡片；另测较矮桌面，卡片不能超出视窗而无法访问。
- 390px 手机：无横向溢出，卡片回到正常流，正文与表单不被遮挡。
- 实际点击右侧联系按钮与文末 CTA，核实真实表单及锚点；站外链接新标签、站内链接当前标签，键盘焦点可见。
- 截图前等待字体、图片、懒加载与页面进场完成，关闭遮挡弹窗。截图不要带滚动条；若有大量空白、图片未加载或浮层残留，修正后重截，不能把失败截图当交付证据。滚动条隐藏只能用于截图，不改变访客的正常滚动能力。
- 若模板配有官网截图或供应商资料，内容的采集、去弹窗和加载验收交给对应文章 Skill；本规范负责页面壳和呈现，不把未经验证的名单写入建站模板。
