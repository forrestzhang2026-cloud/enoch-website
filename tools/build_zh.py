#!/usr/bin/env python3
"""Build zh/index.html (the standalone Chinese page) from index.html + zh.json.

Run after every change to index.html or zh.json:
    python3 tools/build_zh.py
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")
zh = json.loads((ROOT / "zh.json").read_text(encoding="utf-8"))
out = src
missing = []

# 1. element text: <tag data-i18n="key">English</tag>
def text_sub(m):
    key = m.group(2)
    if key not in zh:
        missing.append(key)
        return m.group(0)
    return m.group(1) + html.escape(zh[key], quote=False) + "<"
out = re.sub(r'(data-i18n="([^"]+)"[^>]*>)[^<]*<', text_sub, out)

# 2. placeholders: data-i18n-ph="key" placeholder="English"
def ph_sub(m):
    key = m.group(1)
    if key not in zh:
        missing.append(key)
        return m.group(0)
    return 'data-i18n-ph="%s" placeholder="%s"' % (key, html.escape(zh[key]))
out = re.sub(r'data-i18n-ph="([^"]+)" placeholder="[^"]*"', ph_sub, out)

# 3. fixed strings outside the dictionary (head tags, alt text, paths)
FIXED = [
    ('<html lang="en">', '<html lang="zh-CN">'),
    ('<title>Ningbo Enoch Global Forwarding Co., Ltd | China to USA Freight Forwarder</title>',
     '<title>宁波坤马国际货运代理有限公司 | 中国到美国货代 · 海运 空运 双清包税门到门</title>'),
    ('<meta name="description" content="Ningbo-based, FMC-registered NVOCC (OTI No. 029782) shipping from China and Southeast Asia to the USA: ocean FCL/LCL, air freight, US customs clearance, DDP door-to-door and Amazon FBA delivery." />',
     '<meta name="description" content="宁波坤马国际货运代理有限公司（Ningbo Enoch Global Forwarding）：总部宁波、FMC 备案（OTI 编号 029782）的无船承运人，专注中国及东南亚到美国的海运整柜/拼箱、空运、美国清关、双清包税门到门和亚马逊 FBA 派送。" />'),
    ('<meta name="author" content="Ningbo Enoch Global Forwarding Co., Ltd" />',
     '<meta name="author" content="宁波坤马国际货运代理有限公司" />'),
    ('<link rel="canonical" href="https://www.enochlogistics.com/" />',
     '<link rel="canonical" href="https://www.enochlogistics.com/zh/" />'),
    ('<meta property="og:title" content="Ningbo Enoch Global Forwarding | China to USA Freight Forwarder" />',
     '<meta property="og:title" content="宁波坤马国际货运代理 | 中国到美国货代" />'),
    ('<meta property="og:description" content="FMC-registered NVOCC. Ocean, air, US customs clearance and door-to-door delivery from China and Southeast Asia to the USA." />',
     '<meta property="og:description" content="FMC 备案无船承运人。中国及东南亚到美国的海运、空运、美国清关和门到门派送。" />'),
    ('<meta property="og:url" content="https://www.enochlogistics.com/" />',
     '<meta property="og:url" content="https://www.enochlogistics.com/zh/" />'),
    ('<meta property="og:site_name" content="Ningbo Enoch Global Forwarding" />',
     '<meta property="og:site_name" content="宁波坤马国际货运代理" />'),
    ('"description": "FMC-registered NVOCC (OTI No. 029782) in Ningbo, China, focused on ocean and air freight from China and Southeast Asia to the USA, US customs clearance and door-to-door delivery."',
     '"description": "总部位于中国宁波、FMC 备案（OTI 编号 029782）的无船承运人，专注中国及东南亚到美国的海运、空运、美国清关和门到门派送。"'),
    ('<a href="./" hreflang="en" lang="en" class="active" data-lang="en">EN</a>',
     '<a href="../" hreflang="en" lang="en" data-lang="en">EN</a>'),
    ('<a href="zh/" hreflang="zh-CN" lang="zh-CN" data-lang="zh">中文</a>',
     '<a href="./" hreflang="zh-CN" lang="zh-CN" class="active" data-lang="zh">中文</a>'),
    ('alt="WeChat QR — Ningbo Enoch Global Forwarding"', 'alt="微信二维码 — 宁波坤马国际货运代理"'),
    ('alt="Enoch Global Forwarding"', 'alt="宁波坤马国际货运代理"'),
    ('aria-label="Open menu"', 'aria-label="打开菜单"'),
    ('aria-label="Close"', 'aria-label="关闭"'),
    ('aria-label="Back to top"', 'aria-label="返回顶部"'),
]
for old, new in FIXED:
    if out.count(old) != 1:
        sys.exit("build_zh: expected exactly one match, found %d: %s" % (out.count(old), old[:70]))
    out = out.replace(old, new)

# 4. the page lives one folder down
out = re.sub(r'(src|href)="(img/|wechat-qr\.png|privacy\.html)', r'\1="../\2', out)

if missing:
    sys.exit("build_zh: keys missing from zh.json: " + ", ".join(sorted(set(missing))))
unused = sorted(set(zh) - set(re.findall(r'data-i18n(?:-ph)?="([^"]+)"', src)))
if unused:
    print("note: unused keys in zh.json:", ", ".join(unused))

dest = ROOT / "zh" / "index.html"
dest.parent.mkdir(exist_ok=True)
dest.write_text(out, encoding="utf-8")
print("wrote", dest.relative_to(ROOT), len(out.encode("utf-8")), "bytes")
