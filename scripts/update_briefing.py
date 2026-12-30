import html
import re
import sys
import urllib.request
from pathlib import Path

SITE = "https://suanomics.everbegin.net"
START = "<!-- suanomics:start -->"
END = "<!-- suanomics:end -->"


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8")


def latest_date(sitemap):
    dates = re.findall(re.escape(SITE) + r"/d/(\d{4}-\d{2}-\d{2})/</loc>", sitemap)
    if not dates:
        raise ValueError("no briefing URL in sitemap")
    return max(dates)


def briefing_title(page, date):
    # The site answers unknown URLs with the home page and status 200, so check the canonical URL.
    if f'<link rel="canonical" href="{SITE}/d/{date}/">' not in page:
        raise ValueError(f"page is not the {date} briefing")
    match = re.search(r'<meta property="og:title" content="([^"]+)"', page)
    if not match:
        raise ValueError("no og:title in briefing page")
    title = " ".join(html.unescape(match.group(1)).removesuffix("｜掐指連總經").split())
    if not title:
        raise ValueError("empty briefing title")
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", title)


def render(readme, date, title):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("README markers missing or duplicated")
    head, rest = readme.split(START)
    tail = rest.split(END)[1]
    line = f"> 🔮 **{date}** · [{title}]({SITE}/d/{date}/)"
    return f"{head}{START}\n{line}\n{END}{tail}"


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
    date = latest_date(fetch(f"{SITE}/sitemap.xml"))
    title = briefing_title(fetch(f"{SITE}/d/{date}/"), date)
    path.write_text(render(path.read_text(encoding="utf-8"), date, title), encoding="utf-8")


if __name__ == "__main__":
    main()
