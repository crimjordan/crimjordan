"""Collect public posting links for independent review. No archive writes."""
import json
import os
import re
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, urljoin, parse_qsl, urlencode
from urllib.robotparser import RobotFileParser

SOURCES = {
    "ACJS": ("https://careers.acjs.org/jobs/", r"/jobs?/(?:view/)?(?:[^/]+/)?\d{4,}/?|/jobs/view/[^/]+/?"),
    "HigherEdJobs": ("https://www.higheredjobs.com/faculty/search.cfm?JobCat=156", r"/(?:faculty|admin|search)/details\.cfm"),
    "ASC": ("https://asc41.org/career-center/position-postings/", r"/wp-content/uploads/.+\.pdf"),
    "Wichita State": ("https://jobs.wichita.edu/jobs/search/faculty-search", r"/jobs/(?!search)[^/]+/?"),
    "Northern Illinois": ("https://employment.niu.edu/postings/search", r"/postings/\d+/?"),
    "UC Irvine": ("https://recruit.ap.uci.edu/apply", r"/(?:JPF|apply/JPF)\d+/?"),
    "UC Riverside": ("https://aprecruit.ucr.edu/apply", r"/(?:JPF|apply/JPF)\d+/?"),
    "UCLA": ("https://recruit.apo.ucla.edu/apply", r"/(?:JPF|apply/JPF)\d+/?"),
}
FIELD = re.compile(r"criminolog|criminal justice|crime (?:and|&) justice|justice studies|policing|criminal law|law enforcement|correctional|penology|juvenile justice|criminal procedure|forensic science|justice system|sociolegal", re.I)
BLOCK = re.compile(r"just a moment\.\.\.|verify (?:that )?you are human|access denied|request unsuccessful|incapsula incident|security verification|captcha challenge|checking your browser", re.I)


def safe(url, root):
    try:
        p = urlsplit(url)
        return (p.scheme == "https" and p.hostname == urlsplit(root).hostname
                and p.port in (443, None) and not p.username and not p.password
                and len(url) < 1100 and not re.search(r'[\x00-\x20\\]', url))
    except ValueError:
        return False


def extract(name, rows):
    root, pattern = SOURCES[name]
    found, nxt, scanned = {}, None, set()
    for href, label, context in rows:
        if not safe(href, root):
            continue
        parsed = urlsplit(href)
        label = " ".join(label.split())[:200]
        if re.fullmatch(r"next(?: page)?[ ›»→>]*|[›»]", label, re.I):
            if parsed.path == urlsplit(root).path:
                nxt = href.split("#")[0]
            continue
        if not re.fullmatch(pattern, parsed.path, re.I):
            continue
        query = [(k,v) for k,v in parse_qsl(parsed.query)
                 if k.lower() in ("jobcode","jobid","id","postingid")]
        if name == "HigherEdJobs" and not query:
            continue
        url = urlunsplit(("https",parsed.hostname,parsed.path,urlencode(query),""))
        scanned.add(url)
        if name == "ASC":
            if "position details" not in label.lower() and "position_ad" not in url.lower():
                continue
            label = context or label
        elif name not in ("ACJS","HigherEdJobs") and not FIELD.search(label+" "+context):
            continue
        if not label:
            continue
        found.setdefault(url, {"source":name,"url":url,"title":" ".join(label.split())[:200]})
    return found, nxt, scanned


LINKS = """() => {
 let heading = '';
 const out = [];
 for (const a of document.querySelectorAll('h2,a[href]')) {
   if (a.tagName === 'H2') {heading=a.innerText;continue}
   let label=a.innerText || a.getAttribute('aria-label') || a.title || '';
   let context=a.closest('tr,article,.job-result,.job-item,.posting')?.innerText || '';
   if (/position details/i.test(label)) context=heading+' • '+(a.closest('p')?.innerText || '').split(/area of specialization|website/i)[0];
   out.push([a.href,label.slice(0,250),context.slice(0,450)]);
 }
 return out;
}"""


def collect(browser, name):
    root = SOURCES[name][0]
    report = {"source":name,"url":root,"status":"unavailable","pages":0}
    context = browser.new_context(accept_downloads=False, service_workers="block")
    page = context.new_page()
    # Restrict navigation and page traffic to the publisher. Ignore embeds from other sites.
    def guard(route):
        req = route.request
        if safe(req.url, root) and req.resource_type not in ("image","media","font") and req.method in ("GET","HEAD"):
            route.continue_()
        else:
            route.abort()
    context.route("**/*",guard)
    results, seen, scanned = {}, set(), set()
    try:
        def navigate(url):
            response = page.goto(url, wait_until="domcontentloaded", timeout=24000)
            if not response or not safe(page.url,root):
                raise RuntimeError("unavailable")
            if response.status in (401,403,429):
                raise RuntimeError("blocked HTTP "+str(response.status))
            if response.status >= 400:
                return response.status
            return 200
        robots = RobotFileParser()
        code = navigate(urljoin(root,"/robots.txt"))
        body = page.locator("body").inner_text(timeout=5000)
        if code==404:
            robots.parse([])
        elif code!=200 or BLOCK.search(body[:500]+page.title()) or not re.search(r"(?im)^\s*user-agent\s*:",body):
            raise RuntimeError("robots unavailable")
        else:
            robots.parse(body.splitlines())
        delay=max(2,robots.crawl_delay("*") or 0)
        url=root
        for _ in range(4):
            if not url or url in seen:
                break
            if not robots.can_fetch("*",url) or delay>30:
                raise RuntimeError("robots restricted")
            seen.add(url)
            time.sleep(delay)
            code=navigate(url)
            if code!=200:
                raise RuntimeError("HTTP "+str(code))
            page.wait_for_timeout(3500)
            body=page.locator("body").inner_text(timeout=5000)
            if BLOCK.search(page.title()+" "+body[:1200]) or page.locator('iframe[src*="_Incapsula_Resource"]').count():
                raise RuntimeError("verification screen")
            if re.search(r"sign in to (?:view|access)|login required",body[:800],re.I):
                raise RuntimeError("sign-in required")
            rows=[]
            for frame in page.frames:
                if safe(frame.url,root):
                    rows.extend(frame.evaluate(LINKS))
            batch,url,links=extract(name,rows)
            report["pages"]+=1
            results.update(batch)
            scanned.update(links)
            if not links:
                raise RuntimeError("no recognizable links")
            report["status"]="checked"
        if url and url not in seen:
            report["status"]="page limit"
    except RuntimeError as exc:
        report["status"]=str(exc) if len(str(exc))<60 else "render failed"
    except Exception as exc:
        report["status"]="request failed ("+type(exc).__name__+")"
    finally:
        context.close()
    report.update(scanned=len(scanned),matched=len(results))
    return report,results


def merge(old, archive, observed, day):
    # A missing link is never a closure. Preserve original dates across retries.
    known={x["url"] for x in archive["jobs"]}
    for job in archive["jobs"]:
        known.update(link for link in job.get("crossPosts",[]) if isinstance(link,str))
    queue={x["url"]:x for x in old.get("candidates",[]) if x["url"] not in known}
    for url,item in observed.items():
        if url not in known:
            queue[url]={**item,"first":queue.get(url,{}).get("first",day),"last":day}
    return sorted(queue.values(),key=lambda x:(x["last"],x["url"]),reverse=True)


def main():
    from playwright.sync_api import sync_playwright
    day=datetime.now(timezone.utc).date().isoformat()
    path=Path("board-feed.json")
    old=json.loads(path.read_text()) if path.exists() else {}
    archive=json.loads(Path("market.json").read_text())
    reports,observed=[],{}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which("google-chrome"),headless=True)
        for name in SOURCES:
            report,items=collect(browser,name)
            print(name,report["status"],report["matched"],flush=True)
            reports.append(report)
            observed.update(items)
        browser.close()
    queue=merge(old,archive,observed,day)
    feed={"checked":day,"reports":reports,"candidates":queue}
    path.write_text(json.dumps(feed,ensure_ascii=False,indent=2)+"\n")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as log:
            print("### Public board checks\n\nSource | Status | Links | Matches\n---|---|---:|---:",file=log)
            for r in reports:
                print(r["source"],r["status"],r["scanned"],r["matched"],sep=" | ",file=log)
            print("\nPending review:",len(queue),file=log)
    if not any(x["scanned"] for x in reports):
        print("::warning::No readable job links. The prior queue has been preserved.")


if __name__=="__main__":
    main()
