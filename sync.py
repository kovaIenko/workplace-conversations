#!/usr/bin/env python3
"""Copy the Markdown articles of thesofttrainer.com into this repository. Standard library only."""
import json
import re
import shutil
import sys
import urllib.request
from pathlib import Path

SITE = "https://thesofttrainer.com/"
INDEX = SITE + "blog/md/index.json"
SLUG = re.compile(r"^[a-z0-9-]+$")
ROOT = Path(__file__).resolve().parent

PILLARS = {
    "difficult-conversations": "Difficult conversations for managers",
    "difficult-customers": "Difficult customer conversations in sales and support",
    "ai-roleplay-training": "AI roleplay for soft skills training",
}
PILLARS_UK = {
    "difficult-conversations": "Складні розмови керівника",
    "difficult-customers": "Складні розмови з клієнтами в продажах і підтримці",
    "ai-roleplay-training": "AI-рольові ігри для навчання soft skills",
}


def fetch(url):
    if not url.startswith(SITE):
        sys.exit(f"error: refused URL {url}")
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8")


def line(item, prefix):
    return f"- [{item['title']}]({prefix}{item['pillar']}/{item['slug']}.md): {item['lead']}"


def main():
    items = json.loads(fetch(INDEX))
    if not items:
        sys.exit("error: the index is empty")
    for i in items:
        if not (SLUG.match(i["slug"]) and SLUG.match(i["pillar"]) and i["lang"] in ("en", "uk")):
            sys.exit(f"error: bad item {i['slug']!r}")
        if i["pillar"] not in PILLARS:
            sys.exit(f"error: unknown pillar {i['pillar']!r}")
    files = {}
    for i in items:
        path = Path(("uk/" if i["lang"] == "uk" else "") + f"{i['pillar']}/{i['slug']}.md")
        files[path] = fetch(i["md"])
    # all downloads passed: now write
    for pillar in PILLARS:
        for base in (ROOT / pillar, ROOT / "uk" / pillar):
            shutil.rmtree(base, ignore_errors=True)
    for path, text in files.items():
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / path).write_text(text, encoding="utf-8")

    en = [i for i in items if i["lang"] == "en"]
    uk = [i for i in items if i["lang"] == "uk"]
    readme = [
        "# Handbook of difficult workplace conversations",
        "",
        "This handbook holds scripts, phrases and methods for hard talks at work. It is for managers, sales people and support teams. It is in English and in Ukrainian.",
        "",
    ]
    for p, name in PILLARS.items():
        readme += [f"## {name}", ""] + [line(i, "") for i in en if i["pillar"] == p] + [""]
    readme += [
        "## For AI agents", "",
        "Read [llms.txt](llms.txt) for the list of all files with a short summary of each.", "",
        "## How we assess these skills", "",
        "SoftTrainer publishes its method of scoring soft skills as [Open Yardstick](https://github.com/kovaIenko/open-yardstick).", "",
        "## Rights", "",
        "The text is the property of SoftTrainer. All rights are reserved. The main version of each article is on [thesofttrainer.com](https://thesofttrainer.com/blog). Quote the text with a link to the main version.", "",
        "## Українською", "",
    ]
    for p, name in PILLARS_UK.items():
        readme += [f"### {name}", ""] + [line(i, "uk/") for i in uk if i["pillar"] == p] + [""]
    (ROOT / "README.md").write_text("\n".join(readme), encoding="utf-8")

    llms = [
        "# Handbook of difficult workplace conversations", "",
        "> Scripts, phrases and methods for managers, sales and support, in English and Ukrainian. By SoftTrainer. The main version of each article is on thesofttrainer.com.", "",
    ]
    for p, name in PILLARS.items():
        llms += [f"## {name}", ""] + [f"- [{i['title']}]({i['md']}): {i['lead']}" for i in en if i["pillar"] == p] + [""]
    for p, name in PILLARS_UK.items():
        llms += [f"## {name} (Ukrainian)", ""] + [f"- [{i['title']}]({i['md']}): {i['lead']}" for i in uk if i["pillar"] == p] + [""]
    (ROOT / "llms.txt").write_text("\n".join(llms), encoding="utf-8")
    print(f"ok: {len(en)} English and {len(uk)} Ukrainian articles")


if __name__ == "__main__":
    main()
