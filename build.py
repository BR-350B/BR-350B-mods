"""Generate a static Euro Truck Simulator 2 mod release site from catalog.json."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent
VERSION = re.compile(
    r"v?(\d+)\.(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:-(?:alpha|beta|rc)\.?\d*)?",
    re.IGNORECASE,
)
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
IMAGE_NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\.(?:webp|jpe?g|png|svg)", re.IGNORECASE)


def version_parts(version):
    match = VERSION.fullmatch(version.strip())
    if not match:
        raise ValueError(f"版本号格式无效：{version}（示例：v1.2.0 或 1.5）")
    return tuple(int(part or 0) for part in match.groups())


def validate_url(link, label="链接"):
    if not isinstance(link, str) or any(ord(char) <= 32 for char in link):
        raise ValueError(f"{label}格式不正确（不能包含空格）：{link}")
    parts = urlsplit(link)
    if parts.scheme not in ("https", "http") or not parts.netloc:
        raise ValueError(f"{label}必须是完整的 http/https 链接：{link}")
    return link


def download_label(url):
    host = (urlsplit(url).netloc or "").lower()
    if "steamcommunity.com" in host:
        return "Steam 创意工坊订阅"
    if "github.com" in host:
        return "GitHub Releases 下载" if "/releases" in url else "GitHub 下载"
    if "pan.quark.cn" in host:
        return "夸克网盘下载"
    if any(k in host for k in ("123pan.com", "123865.com", "123912.com", "123684.com")):
        return "123云盘下载"
    if "baidu.com" in host:
        return "百度网盘下载"
    if "lanzou" in host or "ilanzou" in host:
        return "蓝奏云下载"
    if "xunlei.com" in host:
        return "迅雷云盘下载"
    if "drive.google.com" in host:
        return "Google Drive 下载"
    if "sharemods.com" in host:
        return "ShareMods 下载"
    if "steamcommunity.com" in host:
        return "Steam 创意工坊订阅"
    if "modhub.us" in host:
        return "ModHub 下载"
    return "点击下载"


def extract_password(item, url):
    if item.get("password"):
        return str(item["password"])
    return parse_qs(urlsplit(url or "").query).get("pwd", [""])[0]


def password_html(password):
    if not password:
        return ""
    safe = escape(password)
    return (
        f'<div class="pwd-row"><span>提取码</span><code>{safe}</code>'
        f'<button class="copy-btn" type="button" data-copy="{safe}">复制</button></div>'
    )


def archive_info(entry, label=""):
    archive = entry.get("archive")
    if not archive:
        return ""
    heading = f'<p class="archive-label"><strong>{escape(label)}</strong></p>' if label else ""
    filename = escape(archive["filename"])
    meta = ""
    if archive.get("bytes"):
        size = archive["bytes"]
        unit = f"{size / 2**30:.2f} GiB" if size >= 2**30 else (
            f"{size / 2**20:.1f} MiB" if size >= 2**20 else f"{max(1, round(size / 2**10))} KiB")
        meta += f"<p>文件大小：约 {escape(unit)}</p>"
    sha = archive.get("sha256")
    sha_html = (
        f'<p class="sha-label">SHA-256 校验值（可选核对）：</p><code class="sha">{escape(sha)}</code>'
        if sha else ""
    )
    return f'<div class="archive">{heading}<p class="filename">{filename}</p>{meta}{sha_html}</div>'


def mirror_links_html(item, compact=False):
    """Render primary download button + mirrors list + password."""
    out = []
    link = item.get("download")
    if link:
        label = escape(download_label(link))
        out.append(f'<a class="button primary" href="{escape(link)}" rel="noopener noreferrer">{label}</a>')
    for mirror in item.get("mirrors", []):
        m_url = mirror["url"]
        m_label = escape(mirror.get("label") or download_label(m_url))
        cls = "text-link" if compact else "button outline"
        out.append(f'<a class="{cls}" href="{escape(m_url)}" rel="noopener noreferrer">{m_label}</a>')
    body = "".join(out)
    if compact:
        return f'<div class="release-links">{body}</div>' if body else "<span>下载待开放</span>"
    pwd = password_html(extract_password(item, link))
    return body + pwd


def mod_title(mod):
    return f'{mod["title"]} · {mod["subtitle"]}' if mod.get("subtitle") else mod["title"]


def image_tag(src, alt, root="", extra=""):
    return f'<img src="{root}assets/{escape(src)}" alt="{escape(alt)}" {extra}>'


def document(title, main, site, description="", root="./"):
    full_title = site["name"] if not title else f"{title} | {site['name']}"
    github_link = ""
    if site.get("github_url"):
        github_link = (
            f'<a href="{escape(site["github_url"])}" rel="noopener noreferrer">GitHub</a>'
        )
    brand_icon = escape(site.get("brand_icon", "ETS2"))
    brand = escape(site.get("brand", "ETS2 Mods"))
    caption = escape(site.get("caption", ""))
    caption_html = f'<span class="brand-caption">{caption}</span>' if caption else ""
    footer_text = escape(site.get("footer", "Euro Truck Simulator 2 玩家自制模组 · 与 SCS Software 无关"))
    header = f"""
<a class="skip" href="#content">跳到正文</a>
<header class="site-header"><div class="wrap nav-bar">
  <a class="brand" href="{root}index.html"><span aria-hidden="true" class="brand-icon">{brand_icon}</span><span>{brand}</span>{caption_html}</a>
  <nav aria-label="主要导航"><a href="{root}index.html">首页</a><a href="{root}mods.html">全部模组</a><a href="{root}about.html">关于</a>{github_link}</nav>
</div></header>"""
    footer_credit = site.get("footer_credit", "").strip()
    credit_html = f'<p class="credit">{escape(footer_credit)}</p>' if footer_credit else ""
    footer = f'<footer class="site-footer"><div class="wrap">{footer_text}<p class="credit">Powered by GitHub Pages</p>{credit_html}</div></footer>'
    script = """
<script>
document.addEventListener('click', function (e) {
  var btn = e.target.closest('[data-copy]');
  if (!btn || !navigator.clipboard) return;
  navigator.clipboard.writeText(btn.getAttribute('data-copy')).then(function () {
    var old = btn.textContent;
    btn.textContent = '已复制';
    setTimeout(function () { btn.textContent = old; }, 1500);
  });
});
</script>"""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description or site.get('description', ''))}">
  <meta name="theme-color" content="#0d2138">
  <title>{escape(full_title)}</title>
  <link rel="stylesheet" href="{root}assets/site.css?v=1">
</head>
<body>{header}{main}{footer}{script}</body>
</html>"""


def card(mod):
    releases = mod.get("releases", [])
    badge = releases[0]["version"] if releases else "独立工具"
    has_pending = bool(releases and releases[0]["download"] is None and not releases[0].get("mirrors"))
    action = "查看详情" if has_pending else "查看与下载"
    ets2_tag = (
        f'<span class="ets2-tag">{escape(mod["ets2_version"])}</span>'
        if mod.get("ets2_version") else ""
    )
    return f"""
<a class="card" href="{escape(mod['slug'])}.html">
  <div class="card-thumb">{image_tag(mod['cover'], mod_title(mod), extra='loading="lazy"')}</div>
  <div class="card-info">
    <div class="card-meta"><span>{escape(mod["category"])}</span><span class="version-tag">{escape(badge)}</span></div>
    <h4>{escape(mod_title(mod))}</h4>
    <div class="card-bottom">{ets2_tag}<span class="card-action">{action}</span></div>
  </div>
</a>"""


def homepage(catalog, site):
    mods = catalog["mods"]
    cards = "".join(card(m) for m in mods)
    eyebrow = escape(site.get("eyebrow", "EURO TRUCK SIMULATOR 2"))
    hero_title = escape(site.get("hero_title", "欧卡模组发布站"))
    hero_sub = escape(site.get("hero_sub", "Mod Workshop"))
    hero_desc = escape(site.get("description", ""))
    workshop_url = escape(site.get("steam_workshop") or "https://steamcommunity.com/workshop/browse/?appid=227300")
    bili_url = escape(site.get("bilibili_url") or "https://space.bilibili.com/")
    about_text = escape(site.get("about") or (
        "本站是 BR-350B 的个人欧卡模组发布页，同步我的 B 站动态，集中整理模组更新日志、"
        "适配版本与下载链接。所有模组均为玩家自制免费分享，下载后请核对文件校验信息并查看安装说明。"
    ))
    return document("", f"""
<main id="content">
  <section class="masthead">
    <div class="wrap">
      <div class="masthead-copy">
        <p class="eyebrow">{eyebrow}</p>
        <h1>{hero_title}<span>{hero_sub}</span></h1>
        <p>{hero_desc}</p>
      </div>
      <nav class="masthead-menu" aria-label="快捷入口">
        <a class="button menu-primary" href="mods.html">浏览我的模组<small>最新发布与历史版本</small></a>
        <a class="button menu-secondary" href="{workshop_url}" target="_blank" rel="noopener noreferrer">创意工坊<small>Steam Workshop</small></a>
        <a class="button menu-secondary" href="{bili_url}" target="_blank" rel="noopener noreferrer">哔哩哔哩<small>B 站动态与视频</small></a>
        <a class="button menu-secondary" href="about.html">关于<small>关于本站</small></a>
      </nav>
    </div>
  </section>
  <section id="mods" class="wrap mod-index">
    <h2>全部 Mod</h2>
    <div class="cards">{cards}</div>
  </section>
</main>""", site)


def mods_page(catalog, site):
    cards = "".join(card(m) for m in catalog["mods"])
    return document("全部模组", f"""
<main id="content" class="wrap subpage">
  <div class="page-head"><h1>全部模组</h1><p>共收录 {len(catalog["mods"])} 个模组，点击卡片查看版本说明与下载链接。</p></div>
  <div class="cards">{cards}</div>
</main>""", site)


def about_page(catalog, site):
    about_text = site.get("about") or "本站是 BR-350B 的个人欧卡模组发布页，同步我的 B 站动态，集中整理模组更新与下载链接。"
    paragraphs = "".join(
        f"<p>{escape(line.strip())}</p>" for line in about_text.splitlines() if line.strip()
    )
    links = []
    if site.get("bilibili_url"):
        links.append(f'<a class="button primary" href="{escape(site["bilibili_url"])}" target="_blank" rel="noopener noreferrer">前往我的 B 站空间</a>')
    if site.get("steam_workshop"):
        links.append(f'<a class="button outline" href="{escape(site["steam_workshop"])}" target="_blank" rel="noopener noreferrer">Steam 创意工坊</a>')
    link_html = f'<div class="about-links">{"".join(links)}</div>' if links else ""
    contact_email = (site.get("contact_email") or "").strip()
    email_html = (
        f'<p class="about-contact">联系邮箱：<a class="text-link" href="mailto:{escape(contact_email)}">{escape(contact_email)}</a></p>'
        if contact_email else ""
    )
    return document("关于", f"""
<main id="content" class="wrap subpage about-page">
  <div class="page-head"><h1>关于本站</h1></div>
  <div class="about-box about-card">{paragraphs}{link_html}{email_html}</div>
</main>""", site)


def spec_rows(mod):
    specs = [
        ("适配游戏版本", mod.get("ets2_version")),
        ("所需 DLC", mod.get("dlc_required")),
        ("联机兼容性", mod.get("multiplayer")),
        ("加载顺序建议", mod.get("load_order")),
        ("文件体积", mod.get("file_size_text")),
    ]
    rows = []
    for label, value in specs:
        if value:
            rows.append(f"<dt>{escape(label)}</dt><dd>{escape(value)}</dd>")
    if not rows:
        return ""
    return f'<dl class="spec-list">{"".join(rows)}</dl>'


def detail_page(mod, author, site):
    root = "./"
    history = mod.get("releases", [])
    latest = history[0] if history else None
    label = mod_title(mod)

    def long_download_bars(item, ver_label):
        """紧凑单行下载按钮；有提取码时与主按钮拼合成一个整体按钮"""
        bars = []
        link = item.get("download")
        pwd = extract_password(item, link)
        if link:
            p_label = escape(download_label(link))
            if pwd:
                safe_pwd = escape(pwd)
                bars.append(
                    f'<span class="dl-combo">'
                    f'<a class="dl-combo-link" href="{escape(link)}" target="_blank" rel="noopener noreferrer">'
                    f'<span aria-hidden="true">↓</span> {p_label}</a>'
                    f'<button type="button" class="dl-combo-pwd" data-copy="{safe_pwd}" '
                    f'title="点击复制蓝奏云提取码">密码 {safe_pwd} ⧉</button>'
                    f'</span>'
                )
            else:
                bars.append(
                    f'<a class="button primary" href="{escape(link)}" target="_blank" rel="noopener noreferrer">'
                    f'<span aria-hidden="true">↓</span> {p_label}</a>'
                )
        for mirror in item.get("mirrors", []):
            m_url = mirror["url"]
            m_label = escape(mirror.get("label") or download_label(m_url))
            bars.append(
                f'<a class="button outline" href="{escape(m_url)}" target="_blank" rel="noopener noreferrer">'
                f'{m_label}</a>'
            )
        extra_pwd = "" if (link and pwd) else password_html(pwd)
        group = f'<div class="dl-inline-group">{"".join(bars)}</div>' if bars else ""
        return f'{group}{extra_pwd}'

    # A: 独立可上下滚动的版本菜单（内部滚动，标题固定）
    acc_items = []
    for idx, release in enumerate(history):
        dl_bars = long_download_bars(release, release["version"])
        has_link = bool(release.get("download") or release.get("mirrors"))
        dl_html = (
            dl_bars if has_link
            else '<p class="pending-download">下载链接待补充，可先查看更新日志。</p>'
        )
        verify_html = archive_info(release, f'{release["version"]} 文件校验')
        note_lines = "".join(
            f"<p>{escape(line.strip())}</p>"
            for line in release["notes"].splitlines() if line.strip()
        )
        open_attr = " open" if idx == 0 else ""
        latest_badge = '<span class="latest-pill">最新</span>' if idx == 0 else ""
        acc_items.append(f"""
<details class="rel-acc"{open_attr}>
  <summary>
    <span class="rel-head-left"><strong class="rel-ver">{escape(release["version"])}</strong>{latest_badge}<time>{escape(release["date"])}</time></span>
    <span class="rel-caret" aria-hidden="true">↓</span>
  </summary>
  <div class="rel-body">
    <div class="rel-dl-area">{dl_html}{verify_html}</div>
    <div class="rel-log-area">{note_lines}</div>
  </div>
</details>""")
    acc_block = "".join(acc_items) or '<p class="pending-download">暂无版本记录。</p>'

    # B: 介绍
    intro_src = mod.get("intro") or mod["description"]
    intro_html = "".join(
        f"<p>{escape(line.strip())}</p>" for line in intro_src.splitlines() if line.strip()
    )

    # 右侧合并卡：需要 -> 下载链接 -> 注意事项
    req_label = mod.get("requires_label") or ("本体（需要）" if mod.get("requires_author") else "需要")
    base_dl_btn = ""
    if mod.get("requires_url"):
        base_dl_btn = (
            f'<a class="button outline base-trucky-btn" href="{escape(mod["requires_url"])}" '
            'target="_blank" rel="noopener noreferrer">truckymods 下载本体</a>'
        )
    elif latest and latest.get("download"):
        base_dl_btn = (
            f'<a class="button primary base-trucky-btn" href="{escape(latest["download"])}" '
            'target="_blank" rel="noopener noreferrer">创意工坊订阅</a>'
        )
    requires_text = mod.get("requires") or mod.get("dlc_required") or "无额外模组依赖"
    if mod.get("requires_options"):
        opts = [
            f'<a class="text-link req-opt-link" href="{escape(o["url"])}" target="_blank" rel="noopener noreferrer">{escape(o["label"])}</a>'
            for o in mod["requires_options"]
        ]
        req_val_html = '<span class="req-or-sep"> 或 </span>'.join(opts)
    elif mod.get("requires_url"):
        req_val_html = f'<a class="text-link" href="{escape(mod["requires_url"])}" target="_blank" rel="noopener noreferrer">{escape(requires_text)}</a>'
    else:
        req_val_html = escape(requires_text)
    ets2_ver = mod.get("ets2_version", "")
    author_name = escape(author["name"]) if author else escape(mod.get("author", "BR-350B"))
    req_author = mod.get("requires_author", "")
    meta_html = (
        f'<p class="mp-meta mp-author-line">原地图作者：{escape(req_author)}</p>'
        if req_author else ""
    )
    ver_text = latest["version"] if latest else ""


    caution_src = mod.get("caution") or mod.get("compatibility_note") or ""
    caution_html = "".join(
        f"<p>{escape(line.strip())}</p>" for line in caution_src.splitlines() if line.strip()
    )
    guide_html = ""
    if mod.get("guide"):
        steps = "".join(
            f"<li>{escape(re.sub(chr(94) + r'\s*\d+[\.、]\s*', '', line.strip()))}</li>"
            for line in mod["guide"].splitlines() if line.strip()
        )
        guide_html = f'<div class="caution-steps"><strong>安装与使用步骤</strong><ol>{steps}</ol></div>'

    subtitle_html = f'<span class="detail-sub">{escape(mod["subtitle"])}</span>' if mod.get("subtitle") else ""
    ver_tag_html = f'<span class="detail-ver-chip">ETS2 {escape(ets2_ver)}</span>' if ets2_ver else ""

    merged_panel_html = ""
    if not mod.get("hide_merged_panel"):
        merged_panel_html = f"""
      <section class="merged-panel" aria-label="依赖、下载与注意事项">
        <div class="mp-part mp-top">
          <div class="req-dl-row">
            <div class="req-text">
              <p class="mp-label">{req_label}</p>
              <p class="mp-require-val">{req_val_html}</p>
              {meta_html}
            </div>
            <div class="mp-dl-action">{base_dl_btn}</div>
          </div>
        </div>
        <div class="mp-part mp-caution">
          <p class="mp-label">注意事项</p>
          <div class="mp-caution-body">{caution_html or "<p>暂无特别注意事项。</p>"}{guide_html}</div>
        </div>
      </section>"""

    return document(label, f"""
<main id="content" class="wrap mod-detail">
  <header class="detail-head">
    <a class="back-btn" href="{root}mods.html" aria-label="返回全部模组" title="返回全部模组">&lt;</a>
    <h1>{escape(mod["title"])}{subtitle_html}</h1>
    {ver_tag_html}
  </header>
  <div class="detail-cols">
    <div class="detail-col-left">
      <figure class="cover-frame">{image_tag(mod["cover"], label + " 预览图", root=root, extra='fetchpriority="high"')}</figure>
      <section class="a-section" id="downloads" aria-labelledby="a-title">
        <h2 class="block-title" id="a-title">下载链接与更新日志</h2>
        <div class="a-scroll-menu" role="region" aria-label="历史版本菜单" tabindex="0">
          {acc_block}
        </div>
      </section>
    </div>
    <div class="detail-col-right">
      <section class="b-section" aria-labelledby="b-title">
        <h2 class="block-title" id="b-title">介绍</h2>
        <div class="intro-text">{intro_html}</div>
      </section>
      {merged_panel_html}
    </div>
  </div>
</main>""", site, mod["description"], root=root)



def validate_archive(archive, label):
    filename = archive.get("filename", "")
    if not filename or "/" in filename or "\\" in filename or ".." in filename:
        raise ValueError(f"{label}：archive.filename 只能填文件名，不能带路径。")
    if "bytes" in archive and (type(archive["bytes"]) is not int or archive["bytes"] <= 0):
        raise ValueError(f"{label}：archive.bytes 必须是正整数（字节数）。")
    if archive.get("sha256") and not re.fullmatch(r"[a-fA-F0-9]{64}", archive["sha256"]):
        raise ValueError(f"{label}：archive.sha256 必须是 64 位十六进制字符串（或删掉该字段）。")


def check_download_item(item, label, *, preview):
    link = item.get("download")
    mirrors = item.get("mirrors", [])
    if link is not None:
        validate_url(link, f"{label} 下载链接")
    if not isinstance(mirrors, list):
        raise ValueError(f"{label}：mirrors 必须是数组。")
    for mirror in mirrors:
        validate_url(mirror.get("url"), f"{label} 镜像链接")
    if link is None and not mirrors and not preview:
        raise ValueError(f"{label}：尚未填写下载链接（本地预览请加 --preview，或补充 download / mirrors）。")


def check_image(filename, label):
    if not IMAGE_NAME.fullmatch(filename) or ".." in filename:
        raise ValueError(f"{label}：图片文件名仅限字母/数字/-/_，支持 jpg/png/webp/svg，不能带目录。")
    if not (ROOT / "assets" / filename).is_file():
        raise ValueError(f"{label}：assets 文件夹中找不到图片 {filename}")


def load_catalog(path, *, preview=False):
    catalog = json.loads(path.read_text(encoding="utf-8"))
    site = catalog.get("site", {})
    if "name" not in site:
        catalog["site"] = site = {"name": "ETS2 Mod 发布站"}
    site.setdefault("description", "Euro Truck Simulator 2 玩家自制模组发布页。")
    if site.get("hero_image"):
        check_image(site["hero_image"], "主视觉 hero_image")
    for site_key in ("bilibili_url", "steam_workshop", "github_url"):
        if site.get(site_key):
            validate_url(site[site_key], f"site.{site_key}")
    if site.get("contact_email") and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", site["contact_email"]):
        raise ValueError(f"site.contact_email 邮箱格式不正确：{site['contact_email']}")

    authors = {}
    for author in catalog.get("authors", []):
        if author["name"] in authors:
            raise ValueError(f"作者名称重复：{author['name']}")
        if author.get("url"):
            validate_url(author["url"], "作者主页链接")
        authors[author["name"]] = author

    seen_slugs = set()
    for mod in catalog["mods"]:
        slug = mod["slug"]
        if not SLUG.fullmatch(slug) or slug in seen_slugs:
            raise ValueError(f"Mod slug 重复或格式无效（仅限小写字母、数字、连字符）：{slug}")
        seen_slugs.add(slug)
        if not mod.get("category") or not mod.get("title") or not mod.get("description"):
            raise ValueError(f"{slug}：category、title、description 不能为空。")
        if mod.get("author") and mod["author"] not in authors:
            raise ValueError(f"{slug}：作者 {mod['author']} 未在 authors 列表中定义。")
        check_image(mod["cover"], f"{slug} 封面")
        for image, alt in mod.get("screenshots", {}).items():
            check_image(image, f"{slug} 截图")
            if not alt.strip():
                raise ValueError(f"{slug}：每张截图都需要一句 alt 说明文字。")
        for key in ("steam_workshop", "video", "source", "requires_url"):
            if mod.get(key):
                validate_url(mod[key], f"{slug} 的 {key}")
        for opt in mod.get("requires_options", []):
            validate_url(opt.get("url"), f"{slug} 前置地图链接")
        for key in ("ets2_version", "dlc_required", "multiplayer", "load_order"):
            if key in mod and not isinstance(mod[key], str):
                raise ValueError(f"{slug}：{key} 应为字符串。")
        if "highlights" not in mod:
            raise ValueError(f"{slug}：请至少填写一条 highlights 特性标签。")

        releases = mod.get("releases", [])
        if releases and mod.get("download"):
            raise ValueError(f"{slug}：releases 和顶层 download 不能同时用（二选一）。")
        if not releases:
            if not mod.get("download") and not mod.get("mirrors"):
                raise ValueError(f"{slug}：无版本记录时，请提供顶层 download 或 mirrors 下载链接。")
            check_download_item(mod, f"{slug} 独立工具", preview=preview)
            if mod.get("archive"):
                validate_archive(mod["archive"], f"{slug} archive")
        else:
            seen_versions = set()
            for release in releases:
                version = release["version"]
                version_parts(version)
                if version in seen_versions:
                    raise ValueError(f"{slug}：版本 {version} 重复。")
                seen_versions.add(version)
                if date.fromisoformat(release["date"]).isoformat() != release["date"]:
                    raise ValueError(f"{slug} {version}：日期必须是 YYYY-MM-DD 格式。")
                if not release.get("notes", "").strip():
                    raise ValueError(f"{slug} {version}：请填写更新内容 notes。")
                check_download_item(release, f"{slug} {version}", preview=preview)
                if release.get("archive"):
                    validate_archive(release["archive"], f"{slug} {version} archive")
            # Newest version first, regardless of insertion order in JSON.
            releases.sort(key=lambda r: version_parts(r["version"]), reverse=True)
    return catalog, authors


def build(output, catalog_path, *, preview=False):
    catalog, authors = load_catalog(catalog_path, preview=preview)
    site = catalog["site"]
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(homepage(catalog, site), encoding="utf-8")
    (output / "mods.html").write_text(mods_page(catalog, site), encoding="utf-8")
    (output / "about.html").write_text(about_page(catalog, site), encoding="utf-8")
    (output / ".nojekyll").touch()
    assets_out = output / "assets"
    if assets_out.exists():
        shutil.rmtree(assets_out)
    shutil.copytree(ROOT / "assets", assets_out, dirs_exist_ok=True)
    stale_mods_dir = output / "mods"
    if stale_mods_dir.is_dir():
        shutil.rmtree(stale_mods_dir)
    for mod in catalog["mods"]:
        author = authors.get(mod.get("author"))
        page = detail_page(mod, author, site)
        (output / f"{mod['slug']}.html").write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate static ETS2 Mod release pages from catalog.json.")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--catalog", type=Path, default=ROOT / "catalog.json")
    parser.add_argument("--preview", action="store_true", help="允许暂未填写下载链接的版本用于本地预览")
    args = parser.parse_args()
    build(args.output, args.catalog, preview=args.preview)
    print(f"Site generated in: {args.output.resolve()}")


if __name__ == "__main__":
    main()
