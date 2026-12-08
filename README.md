# Ningbo Enoch Global Forwarding — Company Website

Bilingual (EN / 中文) single-page marketing site for **Ningbo Enoch Global Forwarding Co., Ltd**
(宁波坤马国际货运代理有限公司).

- English page: `index.html` (inline CSS + JS). This is the source of truth.
- Chinese page: `zh/index.html`, **generated** from `index.html` + `zh.json`. Do not edit it by hand.
  After any change to `index.html` or `zh.json`, run `python3 tools/build_zh.py` and commit both.
  Every `data-i18n` key in `index.html` needs a matching entry in `zh.json` (the build fails otherwise).
- `llms.txt`: company facts for AI assistants. Keep it in step with the page copy.
- Quote form sends through Web3Forms, with a `mailto:` fallback.

## Local preview

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Deploy

Hosted on GitHub Pages from the `gh-pages` branch, custom domain `www.enochlogistics.com`
(set in `CNAME`). Any push to `gh-pages` auto-deploys.

DNS is managed at Aliyun: `www` is a CNAME to `forrestzhang2026-cloud.github.io`, and the
apex `enochlogistics.com` has A records for GitHub Pages (185.199.108-111.153), which redirect
to `www`. HTTPS is enforced in the repo's Pages settings.
