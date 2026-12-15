# Sanity 产品和文章接入 Astro 与 Cloudflare Pages

适合由运营人员维护产品、文章，由 Astro 为海外采购商生成静态页面的站点。Studio 是编辑后台，Sanity 保存内容，Cloudflare Pages 托管 Astro 构建出的 HTML。

## 从已有网站接入

1. 在父目录确认 Astro 应用与独立 Studio 的位置，例如 `site/` 和 `studio/`。已有项目沿用原 project ID 和 dataset。先检查是否已经初始化，再决定是否运行下面的创建命令。
2. 在父目录安装 Sanity 的项目级 Skill。Windows 下可使用 `npx.cmd skills add sanity-io/agent-toolkit --skill sanity-best-practices -y`。阅读其 `references/get-started.md` 和 `references/astro.md`。
3. 首次创建 Studio 时运行 `npm create sanity@latest -- --project <project-id> --dataset production --template clean --typescript --output-path studio`。用项目所属账号登录。在 Studio 目录运行 `npx sanity whoami` 和 `npx sanity dataset list`，核对身份与数据集可见性。
4. 在一个 Studio 注册 product、productCategory、article、articleCategory，将导航分为 Products 和 Articles。官网公司介绍如由代码维护，直接写入 Astro 的 About 页面。运行 `npx sanity schema deploy` 部署内容模型，再启动 `npm run dev`。部署模型、发布文档和部署网站是三个独立操作。
5. Astro 配置 `@sanity/astro`，指定项目、数据集和固定的 API 日期。在构建阶段使用 `useCdn: false` 获取最新发布内容。公开数据集可匿名读取已发布文档。写入凭据限于 Studio 登录会话或受信任的服务端环境。
6. 产品列表查询公开型号、slug、分类引用、规格、主图和图集。详情页通过 `getStaticPaths()` 按 slug 生成。文章列表和详情读取文章模型，正文通过 Portable Text 渲染，图片块配置对应渲染组件。仅在需要草稿实时预览时接入 Presentation Tool。

## 用一款真实产品验收

从整理好的资料底稿和图片索引选一款能与画册交叉核对的产品。分配品牌 SKU，给素材使用品牌文件名。供应商编号和采购价保存在内部映射表。公开数据集的已发布文档和图片元数据均可被查询。

先查目标型号和 slug 是否已有记录，再上传主图与图集、关联分类、发布产品。Studio 中可从 Products 打开该款继续编辑。同一产品从本地占位数据迁入 CMS 后，移除旧条目；分类逐步迁移时保留其他分类的入口。

生产构建读取 CMS。若项目有跳过网络查询的本地预览开关，构建前取消该开关。执行 `npm run check`、`npm run build` 并检查 `dist/products/<slug>/index.html`。部署至已有 Pages 项目的生产分支，使用正式域名实际访问产品总览、分类、详情与图片，核对型号、规格、图片和询价链接参数。需要验收邮件时单独验证收件结果。

## 实际遇到的故障

| 现象 | 怎样定位及处理 |
| --- | --- |
| 浏览器可以登录，CLI 报 `Login failed: fetch failed`，或 schema 部署超时 | 当天的 Windows 环境中，浏览器使用本地代理，Node 直连失败。查看系统实际代理地址。在支持环境代理的 Node 版本中，仅在当前 PowerShell 会话设置下方变量，重新执行同一个 CLI 命令。CLI 显示部署成功后再继续。 |
| npm 找不到依赖要求的 CLI 版本 | 用 `npm config get registry` 和 `npm view @sanity/cli versions --json` 核对当前源。本次所需 8.39.1 尚不可用，暂以 overrides 锁定已发布的 8.39.0，并经安装、Studio 构建和 schema 部署验证。其他项目按当时的版本与 registry 判断。 |
| `127.0.0.1:3333` 拒绝连接，端口却已占用 | 用 `Get-NetTCPConnection -LocalPort 3333 -State Listen` 查监听地址，并用 `npx sanity cors list` 核对允许的来源。本次 Studio 监听 IPv6 回环，已允许来源为 `http://localhost:3333`，使用这个地址可以加载登录页。 |
| 登录页能开，登录后提示动态导入 AuthenticatedStudio 失败 | 查看出错 JS 请求。本次响应是 `504 Outdated Optimize Dep`，刷新仍失败。关闭该项目的 dev 服务，按下方命令生成固定版本的静态 bundle，同一端口运行 preview。分别验证入口 JS 和新 AuthenticatedStudio 模块返回 200，最后由已登录用户打开编辑器。 |
| CLI 已登录，Studio 网页仍要求 Google 登录 | 两者各有会话。浏览器使用有权限的账号登录并返回 Studio。验证标准是能打开产品编辑器。 |
| PowerShell 查询出现 GROQ 语法错误，命令里原本有引号 | Windows 的 cmd shim 可能再次解析参数。复杂查询放进 JS 文件，使用 `client.fetch(query, params)`。脚本需要登录权限时，从 Studio 目录运行 `npx sanity exec <script> --with-user-token`。 |
| Sanity 已发布，官网详情页仍是 404 或显示旧数据 | 分别检查公开查询、构建时是否绕开 CMS、产物中是否有新路由，以及自定义域名指向哪个生产部署。Pages 只发布上传的静态产物。自动更新可用发布事件触发真实构建流程；Direct Upload 项目需由 CI 或脚本负责构建并上传。 |

仅在确认 Node 需要本机代理时使用实际地址替换占位符。

```powershell
$env:HTTPS_PROXY = 'http://<proxy-host>:<port>'
$env:HTTP_PROXY = $env:HTTPS_PROXY
$env:NODE_USE_ENV_PROXY = '1'
$env:NO_PROXY = 'localhost,127.0.0.1,::1'
```

本次解决 Studio 开发缓存问题的命令，在 Studio 目录执行。

```powershell
npx sanity build --no-auto-updates --yes
npx sanity preview --host localhost --port 3333
```

新版 CLI 提示构建开关已弃用时，可在 Studio 的 `sanity.cli.ts` 设置 `deployment.autoUpdates: false` 再构建。修改 Studio 结构后需重新构建这份预览。运行中的独立 Studio 可直接管理远程数据，供团队远程访问时再部署 Studio。

[Sanity AI coding agents 入门](https://www.sanity.io/docs/getting-started/ai-coding-agents) · [Sanity 与 Astro 教程](https://www.sanity.io/docs/developer-guides/sanity-astro-blog)
