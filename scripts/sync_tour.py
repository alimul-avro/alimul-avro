#!/usr/bin/env python3
"""Keep two parts of a project's README up to date: what is new in the latest release, taken from
its release notes, and the guided tour, taken from the website.

Usage: python sync_tour.py REPOSITORY README_FILE
Only the text between the two tour comments is replaced. The first time, the part is added
before the first "## " heading. Nothing is written when the tour has not changed.
"""
import html
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

SITE = "https://alimul-avro.github.io"
SOURCE = "https://raw.githubusercontent.com/alimul-avro/alimul-avro.github.io/main/"
START = "<!-- tour:start (made from the release notes and the tour on alimul-avro.github.io, so edit it there) -->"
END = "<!-- tour:end -->"
SHOWN = 4  # pictures shown before the rest is folded away


def esc(text):
    return html.escape(text, quote=True)


def load(name):
    with urllib.request.urlopen(SOURCE + name, timeout=30) as answer:
        return json.loads(answer.read().decode("utf-8"))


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


def latest(repo):
    """The latest published release, or None."""
    request = urllib.request.Request(f"https://api.github.com/repos/alimul-avro/{repo}/releases/latest")
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            return json.loads(answer.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def news(got):
    points = "\n".join(f"- {p}" for p in whats_new(got["body"])) if got else ""
    return f"## What's new in {got['tag_name']}\n\n{points}\n\n[Full release notes]({got['html_url']})\n\n" if points else ""


def save_release(got, path):
    """The release as a small file. The website reads it to show a new version within minutes."""
    plain = [re.sub(r"\*\*|`", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", p)) for p in whats_new(got["body"])]
    data = {"tag": got["tag_name"], "day": got["published_at"], "notes": plain,
            "files": [{"name": a["name"], "url": a["browser_download_url"], "size": a["size"]} for a in got["assets"]]}
    path.parent.mkdir(exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


def table(cells):
    if len(cells) % 2:
        cells = cells + ['<td width="50%"></td>']
    rows = "\n".join("<tr>\n" + "\n".join(cells[i:i + 2]) + "\n</tr>" for i in range(0, len(cells), 2))
    return f"<table>\n{rows}\n</table>"


def tour(slug, t):
    url = f"{SITE}/projects/{slug}/"
    out = ["## Guided tour", f"{t['tagline']} **[Take the interactive tour]({url})**"]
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
        cells.append(f'<td width="50%" valign="top">\n<a href="{url}"><img src="{SITE}/home/img/tour/{image}-s.webp" width="100%" alt="{esc(t["name"])}: {esc(steps[0]["title"])}" /></a>\n<p>{words}</p>\n</td>')
    if cells:
        out.append(table(cells[:SHOWN]))
    if cells[SHOWN:]:
        count = sum(len(s) for s in list(stops.values())[SHOWN:])
        out.append(f"<details>\n<summary><b>See the other {count} steps</b></summary>\n\n{table(cells[SHOWN:])}\n\n</details>")
    for step in codes:
        out.append(f"**{step['title']}.** {step['text']}\n\n```text\n{step['code']}\n```")
    return "\n\n".join(out)


def tool(s):
    url = f"{SITE}/{s['slug']}/"
    steps = "\n".join(f"{n}. {text}" for n, text in enumerate(s.get("steps", []), 1))
    return "\n\n".join(["## Try it live", f"{s['short']} **[Open {s['name']}]({url})**. It is free and runs in your browser.",
                        f'<a href="{url}"><img src="{SITE}/home/img/tool-{s["slug"]}.webp" width="560" alt="{esc(s["name"])}" /></a>',
                        *([f"### How to use it\n\n{steps}"] if steps else [])])


def main():
    repo, path = sys.argv[1].split("/")[-1], pathlib.Path(sys.argv[2])
    project = next((p for p in load("home/projects.json") if (p.get("repo") or "").lower() == repo.lower() and p.get("tour")), None)
    site = next((s for s in load("sites.json")["sites"] if s["repo"].lower() == repo.lower()), None)
    if project:
        part = tour(project["tour"], load("home/walkthroughs.json")[project["tour"]])
    elif site:
        part = tool(site)
    else:
        print(f"{repo} has no tour on the website yet, so nothing was changed.")
        return
    got = latest(repo)
    if got:
        save_release(got, path.parent / ".github" / "latest-release.json")
    part = news(got) + part
    raw = path.read_bytes().decode("utf-8")
    text = raw.replace("\r\n", "\n")
    block = f"{START}\n{part}\n{END}"
    if "<!-- tour:start" in text and END in text:
        before, rest = text.split("<!-- tour:start", 1)
        new = before + block + rest.split(END, 1)[1]
    else:
        lines, fenced, at = text.split("\n"), False, None
        for n, line in enumerate(lines):
            fenced ^= line.startswith("```")
            if line.startswith("## ") and not fenced:
                at = n
                break
        at = len(lines) if at is None else at
        new = "\n".join(lines[:at]).rstrip("\n") + f"\n\n{block}\n\n" + "\n".join(lines[at:])
    if new == text:
        print("The tour is already up to date.")
        return
    path.write_bytes((new.replace("\n", "\r\n") if "\r\n" in raw else new).encode("utf-8"))
    print(f"Updated the tour in {path}")


if __name__ == "__main__":
    main()
