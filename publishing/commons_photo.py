"""Free-licensed player photos from Wikimedia Commons (james 12/3: thumbnails from real photos, credit line only).

  python3 commons_photo.py search "Son Heung-min"            # list files with license, author, size
  python3 commons_photo.py get "File:Son_Heung-min_-_2022_(52552243725)_(cropped).jpg" <outdir> [name]
      -> <outdir>/<name>.jpg + <name>.credit.json {"credit": "사진: <author> / Wikimedia Commons (CC BY-SA 2.0)", ...}

Only licenses that allow reuse with attribution are accepted (CC BY / CC BY-SA / CC0 / Public domain);
anything else (Getty, news agency, 'fair use') is refused. Put the credit line under the thumbnail in the post
(finalize: image caption or the ※ note) - CC BY-SA asks for author + license + link.
The Commons API rate-limits the cloud IP ("too many requests"), so this scrapes the normal HTML pages
politely (1 s between requests). Host allow-list: commons.wikimedia.org, upload.wikimedia.org (added 12/3).
Tips: search English Wikipedia spelling ("Kim Min-jae", "Lee Kang-in"), prefer '(cropped)' files and recent years;
check the photo still shows the CURRENT club kit if the thumb implies a club.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "FootballBlogThumb/1.0 (personal blog thumbnail tool)"}
BASE = "https://commons.wikimedia.org"
OK = re.compile(r"^(CC BY(-SA)? [0-9.]+|CC0|Public domain|PD.*|Attribution.*)", re.I)


def fetch(url, raw=False):
    for i in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
            time.sleep(1)
            return data if raw else data.decode("utf-8", "replace")
        except Exception:
            time.sleep(3 * (i + 1))
    raise RuntimeError("fetch failed: " + url)


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def info(title):
    """License, author, original URL and size for one File: page."""
    t = title if title.startswith("File:") else "File:" + title
    s = fetch(f"{BASE}/wiki/{urllib.parse.quote(t.replace(' ', '_'))}")
    lic = re.search(r'licensetpl(?:&#95;|_)short"[^>]*>([^<]*)<', s)
    lic = (lic.group(1).strip() if lic else "")
    aut = re.search(r'id="fileinfotpl(?:&#95;|_)aut".*?</td>\s*<td[^>]*>(.*?)</td>', s, re.S)
    aut = text(aut.group(1)) if aut else ""
    aut = re.sub(r"\s*\(talk.*?\)|\s*Other versions.*", "", aut)[:80]
    url = re.search(r'href="(https://upload\.wikimedia\.org/wikipedia/commons/[^"?]+)', s)
    size = re.search(r'class="fileInfo">\(([0-9,]+ × [0-9,]+) pixels', s)
    return {"title": t, "license": lic, "author": aut, "url": url.group(1) if url else None,
            "size": size.group(1) if size else "", "page": f"{BASE}/wiki/{urllib.parse.quote(t.replace(' ', '_'))}",
            "allowed": bool(OK.match(lic))}


def search(q, n=10):
    s = fetch(f"{BASE}/w/index.php?title=Special:Search&ns6=1&limit={n}&search={urllib.parse.quote(q)}")
    titles = []
    for m in re.findall(r'href="/wiki/(File:[^"#]+)"', s):
        t = urllib.parse.unquote(html.unescape(m))
        if t not in titles and re.search(r"\.(jpe?g|png|webp)$", t, re.I):
            titles.append(t)
    return [info(t) for t in titles[:n]]


def get(title, outdir, name=None):
    i = info(title)
    if not i["allowed"]:
        sys.exit(f"라이선스가 '{i['license']}'라 쓰지 않아요: {i['title']}")
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    name = name or re.sub(r"[^\w.-]+", "_", Path(i["title"][5:]).stem)[:60]
    ext = Path(i["url"]).suffix.lower() or ".jpg"
    (out / f"{name}{ext}").write_bytes(fetch(i["url"], raw=True))
    i["file"] = f"{name}{ext}"
    i["credit"] = f"사진: {i['author'] or '작성자 미상'} / Wikimedia Commons ({i['license']})"
    (out / f"{name}.credit.json").write_text(json.dumps(i, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(i, ensure_ascii=False))
    return i


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "search":
        for r in search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10):
            print(("OK " if r["allowed"] else "NO ") + f"{r['license']:<14} {r['size']:<22} {r['author'][:30]:<30} {r['title']}")
    elif len(sys.argv) >= 4 and sys.argv[1] == "get":
        get(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        sys.exit(__doc__)
