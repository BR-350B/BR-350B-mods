# 欧卡 Mod 发布站模板（GitHub Pages）

基于开源项目 [kazusa000/fefw-mod-site](https://github.com/kazusa000/fefw-mod-site)（MIT 许可）深度改造，专为 **Euro Truck Simulator 2（欧卡 2）** Mod 作者设计的发布站模板。

不需要懂前端，也不用本地装 Node.js / Ruby：**你只需要改 `catalog.json`（数据）和替换 `assets/` 里的图片，GitHub Actions 会自动生成网页并发布到 GitHub Pages。**

## 相比原模板改了什么

- **彻底去除原游戏内容**：删掉了“游戏本体/转译版下载”模块，改为 **通用安装说明（`.scs` 路径与加载说明）**。
- **欧卡专属信息栏**：支持展示 **适配游戏版本**（如 `1.60 – 1.62.x`）、**所需 DLC**、**联机兼容性**（单机 / Convoy / TruckersMP）、**加载顺序建议**、**Steam 创意工坊订阅按钮**。
- **网盘不再限死夸克**：原版强制只能填夸克链接，现在支持 **GitHub Releases、夸克、123云盘、百度、蓝奏云、Google Drive、ShareMods** 等任意 http/https 链接，自动识别按钮文案；同一个版本支持填多个镜像链接（`mirrors`）。
- **版本号更宽松**：欧卡 Mod 常用 `v2.0`、`1.5` 这种写法，模板都支持，且自动按版本从新到旧排序。
- **图片不再限死 webp**：封面和截图支持 `.jpg`、`.jpeg`、`.png`、`.webp`、`.svg`，直接放游戏实拍截图即可。
- **文件校验自由填**：文件名支持 `.scs`、`.zip`、`.7z`、`.exe` 等任意后缀；SHA-256 可选填（填了会自动展示在下载框里供玩家核对）。
- **页面链接直达 `index.html`**：不仅线上好用，本地双击 `dist/index.html` 也能完整跳转浏览，不需要本地服务器。

---

## 一、3 分钟本地预览（马上看效果）

模板包里已经附带了构建好的 `dist/` 文件夹，**直接双击 `dist/index.html`** 就能在浏览器里看到首页和所有示例详情页。

如果改了 `catalog.json` 想重新生成，在电脑装有 Python 3 的前提下，在本文件夹打开终端运行：

```bash
# 本地预览（允许某些新版本还没填下载链接）
python build.py --preview

# 正式构建（会严格检查所有版本都已填写下载链接、图片存在）
python build.py
```

---

## 二、部署到 GitHub Pages（让全网能访问）

1. 在 GitHub 新建一个公开仓库（Public，免费账户开 Pages 需要公开仓库），比如叫 `ets2-mod-site`。
2. 把本模板**里面的全部文件**（包括 `.github`、`.nojekyll` 会由构建脚本自动生成、不用手动建）上传到仓库根目录。建议用 Git：
   ```bash
   git init
   git add .
   git commit -m "Initial ETS2 mod site"
   git branch -M main
   git remote add origin https://github.com/你的用户名/ets2-mod-site.git
   git push -u origin main
   ```
   （注意：第一次 push 前最好先把 `catalog.json` 里的示例链接换成你自己的，或者直接第一次部署看效果，之后再改。）
3. 进入仓库网页：**Settings → Pages → Build and deployment → Source**，选择 **GitHub Actions**（不是默认的 Deploy from a branch！这步最关键，选错就不会触发 workflow）。
4. 回到仓库顶部 **Actions** 标签页，等待 `GitHub Pages` 工作流跑完（约 1 分钟），就会变成绿色对勾。之后访问地址通常是：
   `https://你的用户名.github.io/ets2-mod-site/`
5. **以后每次更新 Mod**：只需在 GitHub 网页上编辑 `catalog.json`（或在本地改完 push），Actions 会自动重新生成并上线，一般 1~2 分钟内生效。

> 小提示：如果你想在 GitHub 网页上点一下就能复用这个模板，可以在仓库 **Settings → General** 最上方勾选 **Template repository**。

---

## 三、怎么把示例换成你自己的 Mod

### 1. 修改站点标题、主页大图、作者信息

打开 `catalog.json`，找到顶部的 `"site"` 段：

| 字段 | 说明 |
| --- | --- |
| `name` | 网站完整名称（浏览器标签页标题、页脚 SEO 用） |
| `brand` / `brand_icon` | 左上角导航栏文字 / 方块徽标里的字（如 `ETS2`）；如果 `brand` 写了完整站名，可把 `caption` 设为 `""` 去掉后面的分隔小字 |
| `caption` | 品牌旁边的灰色小字（如 `模组发布站`） |
| `hero_title` / `hero_sub` | 首页大横幅主标题 / 副标题 |
| `description` | 首页大横幅的介绍文案 |
| `about` | 首页底部「关于本站」区块的文字（页面上的「关于」按钮会跳到这里） |
| `bilibili_url` / `bilibili_label` | 你的 B 站个人空间链接（右上角导航出现「B 站动态」，首页右侧出现关注按钮）/ 按钮文字；请把示例 `https://space.bilibili.com/` 后面补上你的真实 UID |
| `github_url` | 你的 GitHub 仓库地址（右上角导航出现 GitHub 链接；留空 `""` 不显示） |
| `steam_workshop` | 「关于」页 Steam 联系卡与全站页脚 Steam 图标的跳转链接（首页右侧菜单已改为浏览模组 / 获取组合 / 关于本站） |
| `brand_logo` | 左上角站点 Logo 图片文件名（选填；留空 `""` 时使用 `brand_icon` 文字标） |
| `contact_email` | 联系邮箱（「关于」页联系卡和全站页脚图标按钮，点击可唤起邮件客户端；留空 `""` 不显示） |
| `discord` / `discord_url` | Discord 用户名（用于显示与一键复制 ID）/ Discord 邀请链接（选填；填上后「关于」页卡片和页脚图标会自动变成可跳转的超链接） |
| `trucky_id` / `trucky_url` | TruckyMods 用户名（显示与一键复制）/ TruckyMods 主页链接（选填，补链接后自动出现跳转按钮和页脚超链接） |

通用安装说明改 `"quick_start"` 段里的 `title`、`game_version`、`steps`（数组里每一条是一步）、`note`（底部黄色小提示）。

**组合排序独立页（不属于 Mod 列表）**：在 `catalog.json` 里与 `"mods"` 平级的 `"combo"` 字段用于维护「组合排序」专区（排序总表/地图组合项目）。填入后会在首页「全部 Mod」上方生成组合排序横幅、顶部导航出现「组合排序」入口，并单独生成 `combo.html` 页面；不需要时把 `"combo"` 整段删掉（或设为 `null`）即可。字段：`title`（标题）、`subtitle`（副标题）、`version` / `ets2_version`（版本标签）、`cover`（`assets/` 内封面图）、`description`（简介）、`intro`（详细介绍，支持 `\n` 换行）、`url` / `url_label`（排序表链接与按钮文字）、`highlights`（短标签数组）、`dlc_required` 与 `caution`（DLC 与使用注意事项）。

### 2. 添加 / 删除 / 修改一个 Mod

找到 `"categories"`（首页分类分组的显示顺序）和 `"mods"`（Mod 列表数组）。

- **想删掉示例**：把 `mods` 数组里不想要的 `{ ... }` 整块删掉（注意 JSON 最后一个元素后面不能有多余逗号），`categories` 里对应的分类名也可以删掉或留着（空分类不会显示）。
- **想新增一个 Mod**：复制一份现有的 Mod 对象，改掉它的 `slug`、`title` 等字段。`slug` 是网址路径，只能用**小写英文、数字和连字符**（例如 `volvo-fh16-sound`），每个 Mod 必须唯一。
- **作者信息**：在 `"authors"` 里填你的昵称和主页链接（B 站、抖音、GitHub 都行），然后在每个 Mod 里用 `"author": "你的昵称"` 关联。如果不想显示作者行，把 Mod 里的 `author` 字段删掉即可。

Mod 常用字段一览：

- **基本信息**：`title`（名称）、`subtitle`（副标题，可留 `""`）、`category`（分类名）、`description`（简介）。
- **欧卡参数展示**（不需要的字段直接删掉整行，页面上就不会显示该项）：
  - `ets2_version`：如 `"1.60 – 1.62.x"`（首页卡片也会显示这个标签）
  - `dlc_required`：如 `"需要 Going East! DLC"` 或 `"无需 DLC"`
  - `multiplayer`：联机支持说明
  - `load_order`：加载顺序建议
- **标签与正文**：`highlights`（特性短标签数组，建议 3~4 个）、`guide`（安装与使用说明，换行用 `\n`）、`compatibility_note`（已知问题/兼容性说明，可选）。
- **按钮类链接**（留空 `""` 或删掉该行就不显示）：
  - `steam_workshop`：Steam 创意工坊链接（蓝色按钮）
  - `video` 与 `video_label`：B站/YouTube 视频链接与按钮文字
  - `source`：GitHub 源码仓库链接

### 3. 下载链接与多网盘镜像怎么填？

有两种模式（**二选一，不能同时用**）：

**模式 A：有版本更新的 Mod（推荐）** —— 用 `"releases"` 数组，新版本放上面或下面都行（构建时会自动按版本号从新到旧排）：

```json
"releases": [
  {
    "version": "v1.2.0",
    "date": "2026-12-30",
    "notes": "更新说明，支持多行。修复了xxxx。",
    "download": "https://github.com/你的用户名/仓库/releases/download/v1.2.0/xxx.zip",
    "mirrors": [
      { "label": "夸克网盘", "url": "https://pan.quark.cn/s/xxxx" }
    ],
    "install_hint": "旧版用户升级前请先删掉旧文件。",
    "archive": {
      "filename": "xxx.zip",
      "bytes": 12345678,
      "sha256": "64位sha256字符串"
    }
  }
]
```

- `download`：主下载链接（会渲染成最醒目的琥珀黄大按钮，并根据网址自动写“GitHub Releases 下载 / 夸克网盘下载”等字样）。
- `mirrors`：备用下载镜像数组（渲染成白底按钮，可放夸克、百度、蓝奏云等）。`label` 可以自定义文案，不写则自动识别。
- `password`：提取码（可选）。填了会在下载按钮下方显示，并带一个“复制”按钮；如果夸克/百度链接本身带 `?pwd=xxxx`，也会自动识别提取码。
- 某个新版本链接还没准备好：先把 `download` 设为 `null`（不要写空字符串）且删掉 `mirrors`，这样页面会显示“下载待开放”。本地预览加 `--preview` 可正常生成，正式构建（GitHub Actions 跑的是不带 `--preview` 的 `python3 build.py`）会阻止未补全链接的版本上线，防止你忘了填链接就推上线。
- 历史版本列表里每一版也都可以填 `download` 和 `mirrors`，玩家可以直接下载老版本。

**模式 B：独立小工具（无版本记录）** —— 不用 `releases`，直接在 Mod 对象最外层写 `"download"`、`"mirrors"`、`"archive"`（参考 `catalog.json` 里最后一个 `scs-zip-checker` 示例）。

### 4. 怎么获取文件大小和 SHA-256？

模板自带了脚本，在终端运行：

```bash
python hash_file.py "D:\我的Mod\my_truck_v1.2.0.scs"
```

它会直接打印出 `"archive": { ... }` 这段 JSON，原样复制到对应版本花括号里即可（注意粘贴位置前后 JSON 逗号要正确）。嫌麻烦也可以不填 `archive` 字段，页面照样正常显示下载按钮。

### 5. 替换封面图、截图和首页大图

1. 把你的图片放进 `assets/` 文件夹，文件名只用**英文小写字母、数字、中划线或下划线**，例如 `truck-cover.jpg`、`truck-1.jpg`（不要用中文名或空格）。
2. 在 `catalog.json` 对应位置填文件名（不带 `assets/`，直接写 `"cover": "truck-cover.jpg"`）。
3. 截图写在 `"screenshots"` 对象里，格式是 `"图片文件名": "这张图的一句说明文字"`。
4. **尺寸与体积建议**：封面用 16:9 比例（如 1280×720），游戏截图宽度 1600px 左右即可，导出成质量 80 的 JPG/WebP，每张控制在 200~400KB，页面加载飞快。
   - 切勿把几个 GB 的 `.scs` 文件直接塞进 `assets` 上传到仓库！Pages 只放网页和图片，Mod 本体走 GitHub Releases 或网盘。

---

## 许可证与致谢

- 本模板基于 [kazusa000/fefw-mod-site](https://github.com/kazusa000/fefw-mod-site) 修改，遵循 **MIT License**（见 `LICENSE`）。
- 你发布到 GitHub Pages 的 Mod 介绍、图片版权与 Mod 本体归你或对应原作者所有。请遵守 SCS Software 的模组制作与商标规范（不要拿 SCS 官方素材商用倒卖）。


### 详情页结构（A / B / C 三区，对应手绘布局）

- **顶部**：`<` 返回按钮 + 模组标题（自动生成，链接回 `mods.html`）。
- **左栏**：上方封面大图；下方 **A 下载链接与更新日志**：读取 `releases` 数组，每个版本生成一条 `<details>` 折叠项（最新版默认展开，其余收起），展开后同时显示该版本下载按钮/网盘/提取码和 `notes` 更新日志。
- **右栏**：上方 **B 介绍**（优先读 `intro` 字段，没有则读 `description`，支持换行分段）；中部 **C 注意事项**（读 `caution` 字段，附 `guide` 安装步骤，浅黄提示框）；底部 **Need + 下载按钮行**（显示 `需要 ETS2 版本`、所需 DLC、作者，右侧蓝色下载按钮：有链接直跳下载，无链接跳到下方 A 列表）。
