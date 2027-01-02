#!/usr/bin/env python3
"""Keep a project's README the same as its website card, its tour and its latest release.

Usage: python sync_tour.py REPOSITORY README_FILE

A project describes itself once, in .github/website/:
  card.json   name, tagline, tags, colours, logo, pictures and links
  tour.json   the introduction, the guided tour, features, facts and install steps
  banner.png  drawn here from card.json, for the README and for shared links
The website reads the same files. The short description is the one in the About box on GitHub.

The README has two parts between comments: the header, and everything from "Meet" to the tour.
Only those are replaced. A free web tool has no such folder, and its part comes from sites.json on
the website. Problems with the network never fail the run: the next run tries again.
"""
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

OWNER = "alimul-avro"
SITE = f"https://{OWNER}.github.io"
SOURCE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}.github.io/main/"
API = f"https://api.github.com/repos/{OWNER}/"
HEADER = ("<!-- header:start (made from .github/website/card.json, so edit it there) -->", "<!-- header:end -->")
TOUR = ("<!-- tour:start (made from .github/website/tour.json and the release notes, so edit it there) -->", "<!-- tour:end -->")
TOOL = ("<!-- tour:start (made from the website's list of tools, so edit it there) -->", "<!-- tour:end -->")
FOLDER = ".github/website/"
SHOWN = 4  # pictures shown before the rest is folded away


def esc(text):
    return html.escape(text, quote=True)


def fetch(url, method="GET", body=None):
    """Three tries. A missing page gives None."""
    for wait in (2, 8, None):
        request = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None)
        if url.startswith(API) and os.environ.get("GITHUB_TOKEN"):
            request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        try:
            with urllib.request.urlopen(request, timeout=30) as answer:
                return answer.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if wait is None:
                raise
        except OSError:
            if wait is None:
                raise
        time.sleep(wait)


def whats_new(body):
    """The points under "What's new" (or a similar heading). The website's build.py reads them the same way."""
    points, start, level = [], False, 0
    lines = re.sub(r"```.*?```", "", (body or "").replace("\r", ""), flags=re.S).split("\n")
    wanted = re.compile(r"(what.?s (new|changed)|new\b|highlights|changes|changed|added|improve|fix)", re.I)
    any_heading = any(re.match(r"#+\s", x) and wanted.match(x.lstrip("# *")) for x in lines)
    for line in lines:
        head = re.match(r"(#+)\s+(.*)", line)
        if head:
            if start and len(head[1]) <= level and points:
                break
            if not start and wanted.match(head[2].lstrip("* ")):
                start, level = True, len(head[1])
            elif not any_heading and re.match(r"(download|install)", head[2], re.I):
                break
        elif (start or not any_heading) and re.match(r"[-*]\s", line):
            points.append(re.sub(r" by @\S+ in https?://\S+$", "", line[2:].strip()).rstrip(":"))
    return [p for p in points if p][:8]


def news(got):
    points = "\n".join(f"- {p}" for p in whats_new(got["body"])) if got else ""
    return f"## What's new in {got['tag_name']}\n\n{points}\n\n[Full release notes]({got['html_url']})" if points else ""


def save_release(got, path):
    """The release as a small file. The website reads it to show a new version within minutes."""
    plain = [re.sub(r"\*\*|`", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", p)) for p in whats_new(got["body"])]
    data = {"tag": got["tag_name"], "day": got["published_at"], "notes": plain,
            "files": [{"name": a["name"], "url": a["browser_download_url"], "size": a["size"]} for a in got["assets"]]}
    path.parent.mkdir(exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


def systems(got):
    """The systems that the latest release has a file for."""
    names = [a["name"].lower() for a in (got or {}).get("assets", [])]
    return [s for s, ends in (("Windows", (".zip", ".exe", ".msi")), ("Android", (".apk",))) if any(n.endswith(ends) for n in names)]


# ---------- README parts ----------

def label(text):
    return urllib.parse.quote(text.replace("-", "--").replace("_", "__"), safe="")


def header(card, tour, repo, got):
    # The grey can be read on both the light and the dark GitHub
    name, slug, grey, light = card["name"], repo.lower(), "57606a", card["colors"][0].lstrip("#")
    page, newest = f"{SITE}/projects/{slug}/", f"https://github.com/{OWNER}/{repo}/releases/latest"
    picture = f' <img src="{esc(card["logo"])}" height="44" align="top" alt="">' if card.get("logo") else ""
    marks = []
    if got:
        marks.append(f'<a href="{newest}"><img src="https://img.shields.io/github/v/release/{OWNER}/{repo}?style=flat-square&label=version&color={light}" alt="Latest version"></a>')
    marks += [f'<img src="https://img.shields.io/badge/{label(t)}-{grey}?style=flat-square" alt="{esc(t)}">' for t in [*systems(got), *(x for x in card["tags"] if x not in systems(got))]]

    def button(text, url, colour):
        return f'<a href="{esc(url)}"><img src="https://img.shields.io/badge/{label(text)}-{colour}?style=for-the-badge" alt="{esc(text)}"></a>'

    buttons = [button("Take the tour", page, light)]
    buttons += [button(f"Download for {s}", newest, light) for s in systems(got)]
    buttons += [button(text, url, grey) for text, url in card.get("links", [])]
    facts = " &nbsp;·&nbsp; ".join(f"<b>{esc(a)}</b> {esc(b)}" for a, b in tour.get("facts", []))
    return "\n\n".join([
        f'<p align="center"><a href="{page}"><img src="{FOLDER}banner.png" width="100%" alt="{esc(name)}: {esc(card["tagline"])}"></a></p>',
        f'<h1 align="center">{picture.strip()}{" " if picture else ""}{esc(name)}</h1>',
        f'<p align="center"><strong>{esc(card["tagline"])}</strong><br>{esc(card["description"])}</p>',
        '<p align="center">\n  ' + "\n  ".join(marks) + "\n</p>",
        '<p align="center">\n  ' + "\n  ".join(buttons) + "\n</p>",
        *([f'<p align="center"><sub>{facts}</sub></p>'] if facts else [])])


def rows(cells, wide):
    """A table with the same number of cells in each row."""
    cells = cells + [f'<td width="{100 // wide}%"></td>'] * (-len(cells) % wide)
    return "<table>\n" + "\n".join("<tr>\n" + "\n".join(cells[i:i + wide]) + "\n</tr>" for i in range(0, len(cells), wide)) + "\n</table>"


def meet(name, t):
    points = [f'<td width="33%" valign="top"><strong>{esc(a)}</strong><br />{esc(b)}</td>' for a, b in t.get("meet", {}).get("points", [])]
    return "\n\n".join([f"## Meet {name}", t.get("meet", {}).get("text") or t["answer"], *([rows(points, 3)] if points else [])])


def guided(name, slug, t):
    url = f"{SITE}/projects/{slug}/"
    out = ["## Guided tour", f"**[Take the interactive tour]({url})**, or see the steps here."]
    if t["kind"] not in ("Screenshot", "Terminal"):
        out.append(f"*Pictures: {t['kind'][0].lower() + t['kind'][1:]}.*")
    stops, codes = {}, []
    for step in t["steps"]:
        if "image" in step:
            stops.setdefault(step["image"], []).append(step)
        else:
            codes.append(step)
    cells = []
    for image, steps in stops.items():
        words = "<br />\n".join(f"<strong>{esc(s['title'])}.</strong> {esc(s['text'])}" for s in steps)
        cells.append(f'<td width="50%" valign="top">\n<a href="{url}"><img src="{FOLDER}{image}" width="100%" alt="{esc(name)}: {esc(steps[0]["title"])}" /></a>\n<p>{words}</p>\n</td>')
    if cells:
        out.append(rows(cells[:SHOWN], 2))
    if cells[SHOWN:]:
        count = sum(len(s) for s in list(stops.values())[SHOWN:])
        out.append(f"<details>\n<summary><b>See the other {count} steps</b></summary>\n\n{rows(cells[SHOWN:], 2)}\n\n</details>")
    for step in codes:
        out.append(f"**{step['title']}.** {step['text']}\n\n```text\n{step['code']}\n```")
    return "\n\n".join(out)


def tool(s):
    url = f"{SITE}/{s['slug']}/"
    steps = "\n".join(f"{n}. {text}" for n, text in enumerate(s.get("steps", []), 1))
    return "\n\n".join(["## Try it live", f"{s['short']} **[Open {s['name']}]({url})**. It is free and runs in your browser.",
                        f'<a href="{url}"><img src="{SITE}/home/img/tool-{s["slug"]}.webp" width="560" alt="{esc(s["name"])}" /></a>',
                        *([f"### How to use it\n\n{steps}"] if steps else [])])


def put(text, marks, part):
    """Replaces what stands between two comments. The first time, a header goes on top and a tour before the first heading."""
    block, begin = f"{marks[0]}\n{part}\n{marks[1]}", marks[0].split(" (")[0]
    if begin in text and marks[1] in text:
        before, rest = text.split(begin, 1)
        return before + block + rest.split(marks[1], 1)[1]
    if marks is HEADER:
        return f"{block}\n\n{text.lstrip()}"
    lines, fenced, at = text.split("\n"), False, None
    for n, line in enumerate(lines):
        fenced ^= line.startswith("```")
        if line.startswith("## ") and not fenced:
            at = n
            break
    at = len(lines) if at is None else at
    return "\n".join(lines[:at]).rstrip("\n") + f"\n\n{block}\n\n" + "\n".join(lines[at:])


def file_names(text, repo, got):
    """Download names and links in the hand-written part move on to the newest release's files."""
    number = r"\d+\.\d+\.\d+"
    for name in (a["name"] for a in got["assets"]):
        if re.search(number, name):
            old = number.join(re.escape(p) for p in re.split(number, name))
            text = re.sub(rf"(?<![\w.-]){old}(?![\w-])", lambda _: name, text)
        text = re.sub(rf"(github\.com/{OWNER}/{re.escape(repo)}/releases/download/)[^/\s]+(/{re.escape(name)})(?![\w.-])", lambda m: m[1] + got["tag_name"] + m[2], text)
    return text


# ---------- Banner ----------

def banner(root, card, tour, shown):
    """Draws banner.png with the website's own card style. Skipped when nothing that it shows has changed."""
    from PIL import Image, PngImagePlugin
    local = [root / card[k] for k in ("logo", "pc", "phone") if card.get(k) and not card[k].startswith("https://")]
    code = "\n\n".join(dict.fromkeys(s["code"] for s in tour["steps"] if "code" in s))
    facts = [3, card["name"], card["tagline"], card["colors"], card.get("logo"), card.get("pc"), card.get("phone"), shown, code]
    mark = hashlib.sha256(json.dumps(facts).encode() + b"".join(f.read_bytes() for f in local)).hexdigest()[:16]
    target = root / FOLDER / "banner.png"
    if target.exists() and Image.open(target).info.get("card") == mark:
        return
    chrome = os.environ.get("CHROME") or next((c for c in map(shutil.which, ("google-chrome", "chromium", "chrome")) if c), None)
    if not chrome:
        print("There is no Chrome here, so the banner stays as it is.")
        return
    where = lambda p: p if p.startswith("https://") else (root / p).resolve().as_uri()
    icons = fetch(SOURCE + "home/icons.svg")
    use = lambda n: f'<svg class="i" aria-hidden="true"><use href="#i-{n}"/></svg>'
    top = f'<img class="mark" src="{where(card["logo"])}">' if card.get("logo") else use(card.get("icon", "github"))
    on = "".join(use(s.lower()) for s in shown) or use("external" if card["category"] == "website" else "windows")
    pc = f'<img src="{where(card["pc"])}">' if card.get("pc") else f"<code>{esc(code)}</code>"
    phone = f'<span class="phone"><img src="{where(card["phone"])}"></span>' if card.get("phone") else ""
    page = f"""<!doctype html><html lang="en" data-theme="violet" data-mode="dark"><meta charset="utf-8"><link rel="stylesheet" href="{SITE}/home/style.css">
<style>html,body{{margin:0!important;padding:0!important;overflow:hidden;background:{card["colors"][1]}}}a.brand{{display:block!important;position:relative!important;width:1200px!important;height:630px!important;aspect-ratio:auto!important;border-radius:0!important;margin:0!important;overflow:hidden}}*{{transition:none!important;animation:none!important}}</style>
<body>{icons}<a class="shot brand{"" if phone else " wide"}" style="--one:{card["colors"][0]};--two:{card["colors"][1]}"><span class="who">{top}<b>{esc(card["name"])}</b><small>{esc(card["tagline"])}</small></span><span class="runs">{on}</span><span class="pc"><i></i>{pc}</span>{phone}</a></body></html>"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as box:
        box = pathlib.Path(box)
        (box / "card.html").write_text(page, encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--window-size=1200,630",
                        "--virtual-time-budget=9000", f"--user-data-dir={box / 'chrome'}", f"--screenshot={box / 'card.png'}", (box / "card.html").as_uri()],
                       check=True, capture_output=True, timeout=90)
        image = Image.open(box / "card.png").convert("RGB")
        # Without the website's style the page is almost empty: keep the old banner then
        if image.size != (1200, 630) or len(image.resize((120, 63)).getcolors(7560)) < 400:
            raise OSError("the banner did not come out right")
        note = PngImagePlugin.PngInfo()
        note.add_text("card", mark)
        image.quantize(256, dither=Image.Dither.NONE).save(target, optimize=True, pnginfo=note)
    print("Drew the banner again")


# ---------- All of it ----------

def sync(repo, path):
    root = path.resolve().parent
    found = fetch(f"{API}{repo}/releases/latest")
    got = json.loads(found) if found else None
    if got:
        save_release(got, root / ".github" / "latest-release.json")
    raw = path.read_bytes().decode("utf-8")
    text = raw.replace("\r\n", "\n")
    if got:
        text = file_names(text, repo, got)
    about = root / FOLDER / "card.json"
    if about.exists():
        card, t = json.loads(about.read_text(encoding="utf-8")), json.loads((root / FOLDER / "tour.json").read_text(encoding="utf-8"))
        said = (json.loads(fetch(API + repo) or "{}").get("description") or "").strip()
        if said and said != card.get("description"):
            card["description"] = said
            about.write_bytes((json.dumps(card, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        try:
            banner(root, card, t, systems(got))
        except (ImportError, OSError, subprocess.SubprocessError) as error:
            print(f"::notice::The banner stays as it is for now: {error}")
        text = put(text, HEADER, header(card, t, repo, got))
        text = put(text, TOUR, "\n\n".join(p for p in (meet(card["name"], t), news(got), guided(card["name"], repo.lower(), t)) if p))
        title = f"{card['name']} {got['tag_name'].lstrip('v')}" if got else ""
        if got and got["name"] != title and os.environ.get("GITHUB_ACTIONS"):
            fetch(f"{API}{repo}/releases/{got['id']}", "PATCH", {"name": title})
            print(f"The release is now called {title}")
    else:
        site = next((s for s in json.loads(fetch(SOURCE + "sites.json"))["sites"] if s["repo"].lower() == repo.lower()), None)
        if not site:
            print(f"{repo} has no {FOLDER}card.json, so nothing was changed.")
            return
        text = put(text, TOOL, "\n\n".join(p for p in (news(got), tool(site)) if p))
    new = (text.replace("\n", "\r\n") if "\r\n" in raw else text).encode("utf-8")
    print("The README is already up to date." if new == raw.encode("utf-8") else f"Updated {path}")
    path.write_bytes(new)


if __name__ == "__main__":
    try:
        sync(sys.argv[1].split("/")[-1], pathlib.Path(sys.argv[2]))
    except urllib.error.HTTPError as problem:
        print(f"::notice::GitHub answered {problem.code}, so the next run tries again.")
    except OSError as problem:
        if isinstance(problem, (FileNotFoundError, PermissionError)):
            raise
        print(f"::notice::No connection, so the next run tries again: {problem}")
