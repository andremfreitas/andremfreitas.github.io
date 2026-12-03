"""Fetch every physics.flu-dyn arXiv paper (primary + cross-lists) week by week."""
import csv, sys, time, datetime as dt, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

OUT = sys.argv[1]
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom",
      "o": "http://a9.com/-/spec/opensearch/1.1/"}
START = dt.date(2023, 10, 30)  # Monday of the ISO week containing 1 Nov 2023
TODAY = dt.date.today()


def get(q, start):
    url = ("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": start, "max_results": 1000,
         "sortBy": "submittedDate", "sortOrder": "ascending"}))
    req = urllib.request.Request(url, headers={"User-Agent": "arxiv-weekly-stats/0.1"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                root = ET.fromstring(r.read())
            total = int(root.find("o:totalResults", NS).text)
            return total, root.findall("a:entry", NS)
        except Exception as e:  # 429/503/timeouts: back off
            print("  retry", attempt, e, file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(url)


rows = []
wk = START
while wk <= TODAY:
    end = wk + dt.timedelta(days=6)
    q = f"cat:physics.flu-dyn AND submittedDate:[{wk:%Y%m%d}0000 TO {end:%Y%m%d}2359]"
    for attempt in range(5):
        entries, total, s = [], None, 0
        while True:
            t, e = get(q, s)
            total = t if total is None else total
            entries += e
            s += len(e)
            time.sleep(3.2)
            if not e or s >= total:
                break
        if len(entries) == total and total > 0:
            break
        print(f"  mismatch {wk}: got {len(entries)} of {total}, retrying", file=sys.stderr)
        time.sleep(5)
    for e in entries:
        rows.append({
            "week_start": wk.isoformat(),
            "id": e.find("a:id", NS).text.rsplit("/abs/", 1)[1].rsplit("v", 1)[0],
            "published": e.find("a:published", NS).text,
            "primary": e.find("x:primary_category", NS).get("term"),
            "categories": " ".join(c.get("term") for c in e.findall("a:category", NS)),
            "title": " ".join(e.find("a:title", NS).text.split()),
        })
    print(wk, len(entries), flush=True)
    wk += dt.timedelta(days=7)

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print("done", len(rows))
