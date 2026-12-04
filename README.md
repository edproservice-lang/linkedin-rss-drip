# LinkedIn RSS Drip Feeds

Slow drip RSS 2.0 feeds for backfilling older articles from [Daily Insight Desk](https://dailyinsightdesk.com) and [Dispatch Cove](https://dispatchcove.com) into LinkedIn company updates via Zapier (RSS by Zapier -> LinkedIn Create Company Update).

## Public Feed URLs
- **Daily Insight Desk:** `https://edproservice-lang.github.io/linkedin-rss-drip/daily-drip.xml`
- **Dispatch Cove:** `https://edproservice-lang.github.io/linkedin-rss-drip/dispatch-drip.xml`

## Purpose & Architecture
Live site RSS feeds already power Zapier zaps for newly published articles. These drip feeds operate independently on older archived content, releasing articles slowly (1 item per run, twice daily) to prevent flooding LinkedIn feeds.

- **Live site feeds are completely untouched.**
- **Queue Source of Truth:** `data/daily-queue.json` and `data/dispatch-queue.json` (filtered to exclude recent articles published on 2026-12-03 and 2026-12-04).
- **State tracking:** `data/state.json`.

## Schedule & Backfill Duration
- **Schedule:** Twice a day at **10:00** and **16:00 America/Fortaleza** (UTC-3), corresponding to cron `0 13 * * *` and `0 19 * * *` in UTC.
- **Rate:** 1 article per site per run (2 articles per day per site).
- **Queued counts:** 36 older Daily Insight Desk articles and 13 older Dispatch Cove articles (excluding items published on 2026-12-03 and 2026-12-04, which the live site zaps already cover).
- **Seeded now:** 1 item per feed is already present so Zapier can test the trigger.
- **Remaining after the seed:** 35 Daily articles (~18 days at 2 per day) and 12 Dispatch Cove articles (6 days at 2 per day). The workflow stops on its own when a site's queue is empty.

## Running Locally
To run the drip script manually:
```bash
python3 scripts/drip.py
```
To perform a dry run (no files modified):
```bash
python3 scripts/drip.py --dry-run
```
To run for a specific site only:
```bash
python3 scripts/drip.py --sites daily
```

## Manual GitHub Actions Workflow Trigger
You can trigger the drip workflow manually from the GitHub Actions tab by selecting **"Drip old articles to RSS"** and clicking **Run workflow**.
