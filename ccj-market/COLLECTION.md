# Public CCJ job discovery

[Dashboard](https://crimjordan.github.io/crimjordan/ccj-market/) · [Run history and manual dispatch](https://github.com/crimjordan/crimjordan/actions/workflows/ccj-boards.yml) · [Latest report](board-feed.json)

The scheduled GitHub Actions run starts at 13:17 UTC daily. Changes to collect.py on main also trigger it. To run manually choose **Run workflow** on main.

## How to interpret the feed

- The read-only job renders public pages in Chrome through Playwright and collects candidate titles and URLs. It checks publisher robots directives and stops at access challenges. It follows up to four same-path pages per source when recognizable Next links exist.
- The separate publication job writes only board-feed.json on main. Check the report's date, page counts and source status. A successful workflow confirms publication, even if individual sources blocked access.
- Scanned counts include recognized listing links. Matches are candidates before removing known URLs. A blocked source, a missing link or a page limit cannot establish a closure.
- The separate daily archive review checks candidate details against university listings, records pay, dates and local costs, and reconciles the archive on main and gh-pages. Until review, candidates are excluded from charts. A verified alternate URL belongs in the original record's crossPosts array. The next collection excludes those URLs. Unmatched candidates persist across runs.
- The collector does not hold board credentials. Do not add account cookies, tokens or personal information to the public feed.

## Local checks

From ccj-market with Python 3.12 and Google Chrome installed:

```sh
python -m pip install playwright==1.56.0
python -m unittest -v test_collect
python collect.py
```

If Google Chrome is unavailable, install Chromium with `python -m playwright install chromium` for the collector. The browser-specific test requires google-chrome. Running the collector locally replaces the local feed only.
