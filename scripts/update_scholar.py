#!/usr/bin/env python3
"""Refresh Google Scholar links and citation counts in data/publications.json.

Reads the public Google Scholar profile named by "scholar_user", matches each
titled entry by title, and stores its Scholar page and citation count under
"scholar". Entries that Scholar does not list (or lists with no citations) get
no count, so the homepage shows no "Citations" label for them.

Run python3 scripts/generate_publications.py afterwards to update the pages.
Google Scholar sometimes refuses automated requests; when that happens nothing
is changed and the script exits with an error, so just try again later.
"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "publications.json"
SCHOLAR = "https://scholar.google.com"
PROFILE_URL = SCHOLAR + "/citations?hl=en&user={user}&view_op=list_works&sortby=pubdate&pagesize=100"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def normalize(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", title.lower())


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "en"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def parse_profile(page: str, user: str) -> dict[str, dict[str, object]]:
    works: dict[str, dict[str, object]] = {}
    for row in re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', page, re.S):
        title = re.search(r'<a href="([^"]+)" class="gsc_a_at">(.*?)</a>', row, re.S)
        if not title:
            continue
        view_id = re.search(r"citation_for_view=([^&\"]+)", html.unescape(title.group(1)))
        if not view_id:
            continue
        record: dict[str, object] = {
            "url": f"{SCHOLAR}/citations?view_op=view_citation&hl=en&user={user}&citation_for_view={view_id.group(1)}",
        }
        cites = re.search(r'<a href="([^"]*)" class="gsc_a_ac gs_ibl"[^>]*>([^<]*)</a>', row)
        count = cites.group(2).strip() if cites else ""
        if count.isdigit() and int(count) > 0:
            record["citations"] = int(count)
            if cites.group(1):
                record["citations_url"] = html.unescape(cites.group(1))
        plain_title = html.unescape(re.sub(r"<[^>]+>", "", title.group(2)))
        works[normalize(plain_title)] = record
    return works


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    user = data.get("scholar_user")
    if not user:
        sys.stderr.write('data/publications.json needs a top-level "scholar_user" (the Scholar profile id).\n')
        return 1

    try:
        page = fetch(PROFILE_URL.format(user=user))
    except OSError as error:
        sys.stderr.write(f"Could not reach Google Scholar ({error}). Nothing changed.\n")
        return 1

    works = parse_profile(page, user)
    if not works:
        sys.stderr.write("Google Scholar returned no publications (possibly a CAPTCHA). Nothing changed.\n")
        return 1

    for section in data["sections"]:
        for entry in section["entries"]:
            if not entry.get("title"):
                continue
            record = works.get(normalize(entry["title"]))
            if record:
                entry["scholar"] = record
            else:
                entry.pop("scholar", None)
            count = record.get("citations", 0) if record else "not on Scholar"
            sys.stdout.write(f"{count!s:>14}  {entry['title']}\n")

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
