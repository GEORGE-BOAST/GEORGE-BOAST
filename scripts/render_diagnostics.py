#!/usr/bin/env python3
"""Rewrite the diagnostics section of README.md.

Lists every public project owned by OWNER and writes one table row for each
between the DIAGNOSTICS markers. With no public projects the section is left
empty, so nothing shows on the profile until there is something to show.

Standard library only. Set GITHUB_TOKEN for the larger API rate limit.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

OWNER = os.environ.get("PROFILE_OWNER", "GEORGE-BOAST")
README = os.environ.get("PROFILE_README", "README.md")
EXCLUDE = {OWNER.lower()}  # the profile repo itself; add names here to hide a project

START, END = "<!-- DIAGNOSTICS:START -->", "<!-- DIAGNOSTICS:END -->"
SHIELDS = "https://img.shields.io"
API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# Badges a project already shows in its own README, recognised by part of the URL.
HARVEST = (
    ("quality", "codefactor.io"),
    ("coverage", "codecov.io"),
    ("coverage", "coveralls.io"),
    ("coverage", "coverage-badge"),
    ("downloads", "pepy.tech"),
    ("downloads", "/pypi/dm/"),
    ("downloads", "/npm/dm/"),
)
BADGE = re.compile(r"(\[!\[[^\]]*\]\([^)]+\)\]\([^)]+\)|!\[[^\]]*\]\([^)]+\))")


def fetch(url, accept=None):
    headers = {"User-Agent": "profile-diagnostics"}
    if accept:
        headers["Accept"] = accept
    if TOKEN and url.startswith(API):
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8", "replace"), r.headers


def count(path):
    """Size of a collection in one request: with one item a page, the last page number is the total."""
    try:
        body, headers = fetch(f"{API}{path}?per_page=1", "application/vnd.github+json")
    except urllib.error.HTTPError:
        return 0
    last = re.search(r'[?&]page=(\d+)>;\s*rel="last"', headers.get("Link", ""))
    return int(last.group(1)) if last else len(json.loads(body))


def projects():
    found, page = [], 1
    while True:
        body, _ = fetch(f"{API}/users/{OWNER}/repos?type=owner&per_page=100&page={page}",
                        "application/vnd.github+json")
        batch = json.loads(body)
        if not batch:
            break
        found += [r for r in batch
                  if not r["private"] and not r["fork"] and not r["archived"]
                  and r["name"].lower() not in EXCLUDE]
        page += 1
    return sorted(found, key=lambda r: r["name"].lower())


def harvested(repo):
    """quality / coverage / downloads badges, copied from the project's own README."""
    cells = {}
    try:
        text, _ = fetch(f"https://raw.githubusercontent.com/{repo}/HEAD/README.md")
    except (urllib.error.HTTPError, urllib.error.URLError):
        return cells
    for badge in BADGE.findall(text):
        for kind, fragment in HARVEST:
            if fragment in badge and kind not in cells:
                cells[kind] = badge
    return cells


def row(r):
    repo, url = r["full_name"], r["html_url"]
    own = harvested(repo)

    def live(path, alt, target):
        return f"[![{alt}]({SHIELDS}/github/{path}/{repo}?label=)]({target})"

    name = f"[{r['name']}]({url})"
    if r.get("homepage"):
        name += f" · [live]({r['homepage']})"
    cells = [
        name,
        own.get("quality", "—"),
        own.get("coverage", "—"),
        own.get("downloads", "—"),
        live("issues", "open issues", f"{url}/issues"),
        live("issues-pr", "open pull requests", f"{url}/pulls"),
        str(count(f"/repos/{repo}/branches")),
        str(count(f"/repos/{repo}/releases")),
        (f"[![latest release]({SHIELDS}/github/v/release/{repo}?label=&sort=semver)]({url}/releases/latest)"
         if count(f"/repos/{repo}/releases") else "—"),
        live("last-commit", "last commit", f"{url}/commits"),
    ]
    return "| " + " | ".join(cells) + " |"


def section(rows):
    if not rows:
        return ""
    head = ["### Diagnostics", "",
            "Every public project, with what is still open. Regenerated nightly.", "",
            "| | quality | coverage | downloads | issues | pull requests | branches | releases | latest | last commit |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    return "\n".join(head + rows)


def main():
    text = open(README, encoding="utf-8").read()
    if START not in text or END not in text:
        sys.exit(f"{README} has no {START} / {END} markers")
    body = section([row(r) for r in projects()])
    block = f"{START}\n{body}\n{END}" if body else f"{START}\n{END}"
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    open(README, "w", encoding="utf-8").write(new)
    print(f"{OWNER}: {body.count(chr(10)) - 5 if body else 0} project(s)")


if __name__ == "__main__":
    main()
