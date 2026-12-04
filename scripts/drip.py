#!/usr/bin/env python3
import argparse
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo
import email.utils
import xml.sax.saxutils

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

DAILY_QUEUE_PATH = DATA_DIR / "daily-queue.json"
DISPATCH_QUEUE_PATH = DATA_DIR / "dispatch-queue.json"
STATE_PATH = DATA_DIR / "state.json"

DAILY_FEED_PATH = DOCS_DIR / "daily-drip.xml"
DISPATCH_FEED_PATH = DOCS_DIR / "dispatch-drip.xml"

TIMEZONE_STR = "America/Fortaleza"
TZ = ZoneInfo(TIMEZONE_STR)

SITES_CONFIG = {
    "daily": {
        "queue_path": DAILY_QUEUE_PATH,
        "feed_path": DAILY_FEED_PATH,
        "title": "Daily Insight Desk — LinkedIn drip",
        "link": "https://dailyinsightdesk.com/",
        "description": "Slow drip of older Daily Insight Desk articles for LinkedIn. Not the site's live feed.",
        "feed_url": "https://edproservice-lang.github.io/linkedin-rss-drip/daily-drip.xml",
    },
    "dispatch": {
        "queue_path": DISPATCH_QUEUE_PATH,
        "feed_path": DISPATCH_FEED_PATH,
        "title": "Dispatch Cove — LinkedIn drip",
        "link": "https://dispatchcove.com/",
        "description": "Slow drip of older Dispatch Cove articles for LinkedIn. Not the site's live feed.",
        "feed_url": "https://edproservice-lang.github.io/linkedin-rss-drip/dispatch-drip.xml",
    },
}

def load_json(path):
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

def escape_xml(text):
    if not text:
        return ""
    return xml.sax.saxutils.escape(str(text), entities={'"': "&quot;", "'": "&apos;"})

def build_rss_xml(site_key, config, released_items, build_time):
    # Keep latest 20 released items, newest first
    latest_items = list(reversed(released_items[-20:]))
    
    last_build_date = email.utils.format_datetime(build_time)
    
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        '  <channel>',
        f'    <title>{escape_xml(config["title"])}</title>',
        f'    <link>{escape_xml(config["link"])}</link>',
        f'    <description>{escape_xml(config["description"])}</description>',
        f'    <lastBuildDate>{escape_xml(last_build_date)}</lastBuildDate>',
        f'    <atom:link rel="self" type="application/rss+xml" href="{escape_xml(config["feed_url"])}"/>',
    ]
    
    for item in latest_items:
        pub_dt = datetime.fromisoformat(item["released_at"])
        pub_date_str = email.utils.format_datetime(pub_dt)
        lines.extend([
            '    <item>',
            f'      <title>{escape_xml(item["title"])}</title>',
            f'      <link>{escape_xml(item["link"])}</link>',
            f'      <guid isPermaLink="true">{escape_xml(item["link"])}</guid>',
            f'      <pubDate>{escape_xml(pub_date_str)}</pubDate>',
            '    </item>'
        ])
        
    lines.append('  </channel>')
    lines.append('</rss>')
    return "\n".join(lines) + "\n"

def main():
    parser = argparse.ArgumentParser(description="Slow drip old articles into RSS 2.0 feeds for LinkedIn.")
    parser.add_argument("--dry-run", action="store_true", help="Perform release without writing files.")
    parser.add_argument("--sites", default="daily,dispatch", help="Comma-separated list of sites to process (default: daily,dispatch).")
    args = parser.parse_args()

    sites_to_process = [s.strip() for s in args.sites.split(",") if s.strip()]
    for s in sites_to_process:
        if s not in SITES_CONFIG:
            parser.error(f"Unknown site: {s}. Valid sites: {list(SITES_CONFIG.keys())}")

    state = load_json(STATE_PATH)
    if not state:
        state = {"timezone": TIMEZONE_STR, "sites": {s: {"released": []} for s in SITES_CONFIG}}

    now = datetime.now(TZ)
    released_at_iso = now.isoformat()

    summaries = []

    for site_key in sites_to_process:
        config = SITES_CONFIG[site_key]
        queue = load_json(config["queue_path"])
        if queue is None:
            queue = []
        
        site_state = state.setdefault("sites", {}).setdefault(site_key, {"released": []})
        released_list = site_state.setdefault("released", [])

        if queue:
            item = queue.pop(0)
            item_with_release = dict(item)
            item_with_release["released_at"] = released_at_iso
            released_list.append(item_with_release)
            summaries.append(f"[{site_key}] Released: '{item['title']}' ({item['link']})")
        else:
            summaries.append(f"[{site_key}] Queue is empty. Skipped.")

        # Rebuild feed XML
        xml_content = build_rss_xml(site_key, config, released_list, now)
        
        if not args.dry_run:
            save_json(config["queue_path"], queue)
            save_json(STATE_PATH, state)
            config["feed_path"].parent.mkdir(parents=True, exist_ok=True)
            with open(config["feed_path"], "w", encoding="utf-8") as f:
                f.write(xml_content)

    for summary in summaries:
        print(summary)

    if args.dry_run:
        print("Dry run completed. No files modified.")

if __name__ == "__main__":
    main()
