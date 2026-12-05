"""Rebuild the open funded-startups dataset from the live list at tailrcrm.com/funded-startups.

Runs every Monday from GitHub Actions (.github/workflows/weekly.yml) and can be run by hand:
    python build.py            fetch the live list, rewrite data/ and README.md
    python build.py file.json  build from a local copy instead

Standard library only. Company details only: the script stops if anything that looks like a
person's email address or LinkedIn profile appears in the data.
"""
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
LIVE = "https://tailrcrm.com/funded-startups/data.json"
PAGE = "https://tailrcrm.com/funded-startups"
REPO = os.environ.get("GITHUB_REPOSITORY", "shawn24061984/funded-startups")
UTM = "?utm_source=github&utm_medium=dataset&utm_campaign=funded-startups"
FIELDS = ["name", "website", "one_liner", "industry", "location", "region", "round", "amount", "usd", "date", "investors", "source_url"]
HEAD = ["company", "website", "what_they_do", "industry", "location", "region", "round", "amount_reported", "amount_usd",
        "date", "investors", "source_url"]
REGIONS = ["US", "Europe", "India", "Middle East"]
BAD = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|linkedin\.com/in/", re.I)


def load(argv):
    if len(argv) > 1:
        return json.load(open(argv[1], encoding="utf-8"))
    req = urllib.request.Request(LIVE + "?v=" + str(int(dt.datetime.now().timestamp())), headers={"User-Agent": "funded-startups-dataset"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def sort_key(r):
    d = r.get("date") or ""
    if d[:1].isdigit():
        return (1, d)                       # dated rounds first, newest on top
    # YC batches (listed after dated rounds): "Winter 2027" -> 2027-01, "Spring" -> 04, "Summer" -> 07, "Fall" -> 10
    m = re.match(r"(Winter|Spring|Summer|Fall)\s+(\d{4})", d)
    return (0, f"{m.group(2)}-{dict(Winter='01', Spring='04', Summer='07', Fall='10')[m.group(1)]}-01" if m else "0000")


def show_date(d):
    return d if d[:1].isdigit() else "YC " + d


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        for r in rows:
            w.writerow([r.get(k, "") for k in FIELDS])


def md(s):
    return (s or "").replace("|", "/").replace("\n", " ").strip()


def main(argv):
    rows = load(argv)
    if len(rows) < 100:
        sys.exit(f"only {len(rows)} rows - refusing to overwrite the dataset")
    for r in rows:
        for k in FIELDS:
            if BAD.search(str(r.get(k, ""))):
                sys.exit(f"personal data found in {r.get('name')} / {k} - not published")
    rows = sorted(rows, key=lambda r: (sort_key(r), r["name"].lower()), reverse=True)   # dated rounds, then YC batches
    old = set()
    p = os.path.join(DATA, "funded_startups.json")
    if os.path.exists(p):
        old = {re.sub(r"^https?://(www\.)?", "", x.get("website", "")).strip("/").lower() for x in json.load(open(p, encoding="utf-8"))}
    new = [r for r in rows if old and re.sub(r"^https?://(www\.)?", "", r.get("website", "")).strip("/").lower() not in old]

    os.makedirs(os.path.join(DATA, "by-region"), exist_ok=True)
    os.makedirs(os.path.join(DATA, "weekly"), exist_ok=True)
    clean = [{k: r.get(k, "") for k in FIELDS} for r in rows]
    json.dump(clean, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    write_csv(os.path.join(DATA, "funded_startups.csv"), clean)
    for reg in REGIONS:
        write_csv(os.path.join(DATA, "by-region", reg.lower().replace(" ", "-") + ".csv"), [r for r in clean if r["region"] == reg])
    today = dt.date.today()
    if new:
        write_csv(os.path.join(DATA, "weekly", f"{today.isoformat()}-new.csv"), [{k: r.get(k, "") for k in FIELDS} for r in new])

    counts = {reg: sum(1 for r in clean if r["region"] == reg) for reg in REGIONS}
    meta = {"updated": today.isoformat(), "companies": len(clean), "by_region": counts, "new_this_update": len(new),
            "source": PAGE, "license": "CC-BY-4.0"}
    json.dump(meta, open(os.path.join(DATA, "meta.json"), "w", encoding="utf-8"), indent=1)

    if new:
        ch = os.path.join(HERE, "CHANGELOG.md")
        prev = open(ch, encoding="utf-8").read() if os.path.exists(ch) else "# Changelog\n"
        body = prev.split("\n", 1)[1] if prev.startswith("# Changelog") else prev
        line = f"\n## {today:%d %b %Y}\n- {len(new)} new companies (total {len(clean)}). File: data/weekly/{today.isoformat()}-new.csv\n"
        open(ch, "w", encoding="utf-8").write("# Changelog\n" + line + body)

    tpl = open(os.path.join(HERE, "README.template.md"), encoding="utf-8").read()
    preview = ["| Company | What they do | Region | Round | Amount (USD) | Date | Source |", "|---|---|---|---|---|---|---|"]
    for r in clean[:40]:
        preview.append(f"| [{md(r['name'])}]({r['website']}) | {md(r['one_liner'])} | {r['region']} | {md(r['round'])} | "
                       f"{md(r['usd'] or r['amount'])} | {show_date(r['date'])} | [link]({r['source_url']}) |")
    out = (tpl.replace("{{UPDATED}}", f"{today:%d %b %Y}")
              .replace("{{BADGE_DATE}}", f"{today:%d_%b_%Y}")
              .replace("{{TOTAL}}", f"{len(clean):,}")
              .replace("{{US}}", f"{counts['US']:,}").replace("{{EUROPE}}", f"{counts['Europe']:,}")
              .replace("{{INDIA}}", f"{counts['India']:,}").replace("{{ME}}", f"{counts['Middle East']:,}")
              .replace("{{PREVIEW}}", "\n".join(preview))
              .replace("{{REPO}}", REPO)
              .replace("{{PAGE}}", PAGE + UTM))
    open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write(out)
    print(f"{len(clean)} companies | {len(new)} new | {counts}")


if __name__ == "__main__":
    main(sys.argv)
