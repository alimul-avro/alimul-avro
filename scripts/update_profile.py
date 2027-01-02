#!/usr/bin/env python3
"""Rebuild README.md and the level cards from live data.

The order of the projects comes from the portfolio repository, what each one says and
shows comes from .github/website/ in its own repository, and the
versions and downloads come from each project's latest GitHub release. If any of
them cannot be read, the script stops before it changes a file.

Usage: pip install pillow && python scripts/update_profile.py
Edit README.template.md, not README.md.
"""
import html
import io
import json
import os
import pathlib
import re
import urllib.error
import urllib.request

from PIL import Image, ImageChops, ImageDraw, ImageFont

OWNER = "alimul-avro"
SITE = f"https://{OWNER}.github.io"
SOURCE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}.github.io/main/"
GITHUB = f"https://github.com/{OWNER}"
ROOT = pathlib.Path(__file__).resolve().parent.parent
LEVELS = ROOT / "assets" / "levels"
VIOLET, NIGHT, INK, GOLD, LILAC, WHITE = "#3b1a78", "#1a1636", "#1d0c42", "#ffd700", "#e0d2ff", "#ffffff"
# What a card without a screenshot shows instead
WORDS = {
    "WinRust-FTP": ("ftp://<ip>:3721", "Copy and paste between computers,\ninside Windows Explorer"),
    "WinRust Contributions": ("2 changes accepted", "The ByteOn Stats mod, and mods\nin the Dynamic Island"),
}


def esc(text):
    return html.escape(text, quote=True)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": OWNER})
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as answer:
        return answer.read()


def head(repo):
    """The newest commit, because files read by branch name can be five minutes old."""
    return json.loads(fetch(f"https://api.github.com/repos/{OWNER}/{repo}/commits/HEAD"))["sha"]


def release(repo):
    """The latest published release, or None when the project has none."""
    try:
        found = json.loads(fetch(f"https://api.github.com/repos/{OWNER}/{repo}/releases/latest"))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    files = {}
    ends = ("setup.exe", "portable.zip", ".zip", ".exe", ".msi", ".apk")
    for end in ends:
        for asset in found["assets"]:
            if asset["name"].lower().endswith(end):
                files.setdefault("Android" if end == ".apk" else "Windows", asset["browser_download_url"])
    return {"version": found["tag_name"], "date": found["published_at"], "page": found["html_url"], "files": files}


def project(repo):
    """A project as it describes itself in .github/website/, or None when it does not."""
    root = f"https://raw.githubusercontent.com/{OWNER}/{repo}/{head(repo)}/.github/website/"
    try:
        card = json.loads(fetch(root + "card.json"))
        picture = fetch(root + "banner.png")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    page, got = f"{GITHUB}/{repo}", release(repo)
    links = [["Live Site", card["links"][0][1], ""]] if card["category"] == "website" and card.get("links") else [["Download", "", ""]] if got else []
    return {**card, "repo": repo, "tour": repo.lower(), "picture": picture, "release": got, "links": links + [["Code", page, ""]]}


def intro(repo):
    """The first plain sentences of a repository's README, for one without a description."""
    try:
        text = fetch(f"https://raw.githubusercontent.com/{OWNER}/{repo}/HEAD/README.md").decode("utf-8", "replace")
    except urllib.error.HTTPError:
        return ""
    for part in re.split(r"\n\s*\n", re.sub(r"```.*?```|<!--.*?-->", "", text, flags=re.S)):
        part = part.strip()
        if part and not re.match(r"[#<>|!*+\-\[=]|\d+\.", part):
            part = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", part)
            part = " ".join(re.sub(r"[*`]|<[^>]+>", "", part).split())
            return part if len(part) <= 180 else part[:180].rsplit(" ", 1)[0] + "..."
    return ""


# ---------- Pictures ----------

def font(size, name="Jersey10-Regular"):
    return ImageFont.truetype(str(ROOT / "assets" / "fonts" / f"{name}.ttf"), size)


def fitted(draw, text, size, width):
    while size > 16 and max(draw.textlength(line, font=font(size)) for line in text.split("\n")) > width:
        size -= 2
    return font(size)


def frame(width, height, fill, step):
    """A filled box with stepped, pixel-style corners."""
    image = Image.new("RGBA", (width, height), fill)
    for x in (0, width - step):
        for y in (0, height - step):
            image.paste((0, 0, 0, 0), (x, y, x + step, y + step))
    return image


def save(image, path):
    """Keep the old file when the picture is the same, so git sees no change."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = io.BytesIO()
    image.save(data, "WEBP", quality=86, method=6)
    if path.exists():
        old = Image.open(path).convert("RGBA")
        new = Image.open(io.BytesIO(data.getvalue())).convert("RGBA")
        if old.size == new.size and max(high for _, high in ImageChops.difference(old, new).getextrema()) < 12:
            return
    path.write_bytes(data.getvalue())


def card(number, item, action, note):
    image = frame(800, 620, VIOLET, 10)
    draw = ImageDraw.Draw(image)
    label = font(32, "Silkscreen-Regular")
    wide = int(draw.textlength(number, font=label)) + 26
    draw.rectangle((24, 22, 24 + wide, 68), fill=GOLD)
    draw.text((26 + wide / 2, 44), number, font=label, fill=INK, anchor="mm")
    draw.text((48 + wide, 45), item["name"], font=fitted(draw, item["name"], 60, 720 - wide), fill=WHITE, anchor="lm")
    draw.rectangle((10, 86, 789, 535), fill=GOLD)
    if item.get("picture"):
        shot = Image.open(io.BytesIO(item["picture"])).convert("RGB")
        scale = max(780 / shot.width, 440 / shot.height)
        shot = shot.resize((round(shot.width * scale), round(shot.height * scale)), Image.LANCZOS)
        left = (shot.width - 780) // 2
        image.paste(shot.crop((left, 0, left + 780, 440)), (10, 91))
    else:
        draw.rectangle((10, 91, 789, 530), fill=NIGHT)
        big, small = WORDS.get(item["name"], (item["name"], "\n".join(item["tags"][:3])))
        draw.text((400, 262), big, font=fitted(draw, big, 100, 700), fill=GOLD, anchor="mm")
        draw.multiline_text((400, 366), small, font=fitted(draw, small, 46, 700), fill=LILAC, anchor="mm", align="center", spacing=12)
    draw.polygon([(28, 560), (28, 588), (52, 574)], fill=GOLD)
    draw.text((66, 574), action, font=font(46), fill=GOLD, anchor="lm")
    draw.text((774, 574), note, font=font(38), fill=LILAC, anchor="rm")
    slug = "".join(c if c.isalnum() else "-" for c in item["name"].lower())
    save(image, LEVELS / f"{slug}.webp")
    return f"assets/levels/{slug}.webp"


def button(name, text, fill, ink):
    face = font(52)
    image = frame(int(face.getlength(text)) + 72, 84, fill, 6)
    draw = ImageDraw.Draw(image)
    draw.rectangle((6, 76, image.width - 7, 83), fill="#b8860b" if fill == GOLD else INK)
    draw.text((image.width / 2, 39), text, font=face, fill=ink, anchor="mm")
    save(image, ROOT / "assets" / "buttons" / f"{name}.webp")


# ---------- Words ----------

def link(label, url):
    return f'<a href="{esc(url)}">{esc(label)}</a>'


def badge(repo, kind="v/release"):
    """A small live label, so the README shows a new version before this script runs again."""
    alt = "Latest version" if kind == "v/release" else "Release date"
    return f'<img src="https://img.shields.io/github/{kind}/{OWNER}/{repo}?label=&amp;color=7b2bcf&amp;style=flat-square" alt="{alt}" />'


def newest(repo):
    return f"{GITHUB}/{repo}/releases/latest"


def level(number, item):
    got = item.get("release")
    links = []
    if item.get("tour"):
        links.append(("Take the tour", f"{SITE}/projects/{item['tour']}/"))
    for label, url, _ in item["links"]:
        if label != "Download":
            links.append((label, url))
        elif got:
            links.append((" ".join(["Download", *(["for " + " and ".join(sorted(got["files"], reverse=True))] if got["files"] else [])]), newest(item["repo"])))
    action = "Take the tour" if item.get("tour") else item.get("action", "See the changes")
    note = "Live website" if item["category"] == "website" else " + ".join(sorted(got["files"], reverse=True)) if got and got["files"] else "Open source"
    picture = card(number, item, action, note)
    facts = " · ".join(f"<code>{esc(t)}</code>" for t in item["tags"])
    if got:
        facts += f' · <a href="{newest(item["repo"])}">{badge(item["repo"])}</a>'
    alt = f"Level {number}, {item['name']}: {action.lower()}"
    return f"""<td width="50%" valign="top">
<a href="{esc(links[0][1])}"><img src="{picture}" width="100%" alt="{esc(alt)}" /></a>
<p><strong>{esc(item["name"])}</strong><br />{esc(item["description"])}</p>
<p>{facts}</p>
<p>{" · ".join(link(*one) for one in links)}</p>
</td>"""


def world(number, items):
    cells = [level(f"{number}-{n}", item) for n, item in enumerate(items, 1)]
    if len(cells) % 2:
        cells.append('<td width="50%"></td>')
    rows = "\n".join("<tr>\n" + "\n".join(cells[i:i + 2]) + "\n</tr>" for i in range(0, len(cells), 2))
    return f"<table>\n{rows}\n</table>"


def main():
    projects = json.loads(fetch(SOURCE + "home/projects.json"))
    config = json.loads(fetch(SOURCE + "sites.json"))
    repos = json.loads(fetch(f"https://api.github.com/users/{OWNER}/repos?per_page=100&sort=created"))
    if not projects or not repos:
        raise SystemExit("The project list came back empty, so nothing was changed.")

    listed = [(p if isinstance(p, str) else p.get("repo") or "") for p in projects]
    more = [r["name"] for r in repos if r["name"].lower() not in {n.lower() for n in listed} | {s["repo"].lower() for s in config["sites"]} and not (r["fork"] or r["archived"] or r["private"])]
    found = [project(name) if name else {**p, "release": None} for name, p in zip(listed, projects)]
    if None in found:
        raise SystemExit(f"{listed[found.index(None)]} has no card, so nothing was changed.")
    projects = found + [p for p in map(project, more) if p]
    portfolio = {"name": "Portfolio", "category": "website", "tags": ["HTML", "CSS", "JavaScript"], "action": "Visit the site",
                 "description": "All my projects in one place, with guided tours, free browser tools and my CV.",
                 "picture": fetch(SOURCE + "home/img/share.png"),
                 "links": [["Visit the site", SITE + "/", ""], ["Project tours", SITE + "/projects/", ""], ["Code", f"{GITHUB}/{OWNER}.github.io", ""]]}

    # Public repositories that the portfolio does not list yet
    known = {r.lower() for r in config.get("featured_repos", [])} | {s["repo"].lower() for s in config["sites"]}
    known |= {(p.get("repo") or "").lower() for p in projects} | {OWNER, f"{OWNER}.github.io"}
    fresh, released = [], [(p["name"], p["repo"], p["release"]) for p in projects if p["release"]]
    for repo in repos:
        if repo["name"].lower() in known or repo["fork"] or repo["archived"] or repo["private"]:
            continue
        got = release(repo["name"])
        if got:
            released.append((repo["name"], repo["name"], got))
        # One without a description appears once it has a release
        if repo["description"] or got:
            fresh.append({**repo, "description": repo["description"] or intro(repo["name"]) or "A new project."})
    released.sort(key=lambda one: one[2]["date"], reverse=True)
    latest = ["| Project | Version | Released | Download |", "| --- | --- | --- | --- |"]
    for name, repo, got in released[:5]:
        systems = " and ".join(sorted(got["files"], reverse=True)) or "Release page"
        latest.append(f"| **{name}** | [{badge(repo)}]({newest(repo)}) | {badge(repo, 'release-date')} | [{systems}]({newest(repo)}) |")

    new = ""
    if fresh:
        new = "## New levels\n\n" + "\n".join(f"- **[{r['name']}]({r['html_url']})**: {r['description']}" for r in fresh)
    tools = ["| Play | What it does | Code |", "| --- | --- | --- |"]
    tools += [f"| **[{s['name']}]({SITE}/{s['slug']}/)** | {s['short']} | [Code]({GITHUB}/{s['repo']}) |" for s in config["sites"]]

    button("portfolio", "Visit my portfolio", GOLD, INK)
    button("tours", "Project tours", "#7b2bcf", WHITE)
    button("cv", "CV", "#7b2bcf", WHITE)
    pick = lambda kind: [p for p in projects if p["category"] == kind]
    parts = {"LATEST": "\n".join(latest), "NEW": new, "TOOLS": "\n".join(tools),
             "WEBSITES": world(1, pick("website") + [portfolio]), "APPS": world(2, pick("app")), "WINDOWS": world(3, pick("windows"))}
    text = (ROOT / "README.template.md").read_text(encoding="utf-8")
    for name, value in parts.items():
        text = text.replace("{{" + name + "}}", value)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    (ROOT / "README.md").write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(projects)} projects, {len(released)} with releases, {len(fresh)} new repositories")


if __name__ == "__main__":
    main()
