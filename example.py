"""Messe Duesseldorf exhibitor lists (MEDICA, COMPAMED, K, interpack, ProWein, wire, Tube, A+A...) to CSV,
plus a stand-visit plan grouped by hall.

Usage:
    python example.py medica --countries DE KR --email-only
    python example.py k interpack --keyword extrusion --limit 0
    python example.py --from-json sample.json        # offline, no token needed

Set APIFY_TOKEN in your environment (or edit TOKEN below) for live runs.
"""
import argparse
import csv
import json
import os
import re
from collections import Counter, defaultdict

TOKEN = os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>")
ACTOR = "rel8ble/messe-duesseldorf-exhibitors-scraper"


def fetch(fairs, countries, tags, keyword, email_only, limit):
    from apify_client import ApifyClient

    client = ApifyClient(TOKEN)
    run_input = {"fairs": fairs, "maxResultsPerFair": limit, "withEmailOnly": email_only}
    if countries:
        run_input["countries"] = countries
    if tags:
        run_input["tags"] = tags
    if keyword:
        run_input["keyword"] = keyword
    run = client.actor(ACTOR).call(run_input=run_input)
    return list(client.dataset(run["defaultDatasetId"]).iterate_items())


def hall_key(hall):
    # "Hall 7a" -> (7, "a") so halls sort 1, 2, ... 7, 7a, 10 instead of 1, 10, 2
    m = re.search(r"(\d+)\s*([a-z]?)", hall or "", re.I)
    return (int(m.group(1)), m.group(2).lower()) if m else (999, hall or "")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fairs", nargs="*", default=["medica"], help="medica, compamed, k, interpack, prowein, wire, tube, aplusa ...")
    p.add_argument("--countries", nargs="*", default=[], help="country names or ISO codes: Germany, DE, KR ...")
    p.add_argument("--tags", nargs="*", default=[], help="exhibitor types: Manufacturer, Distributor, Service, OEM")
    p.add_argument("--keyword", default="", help="the fair's own search, e.g. catheter, extrusion, riesling")
    p.add_argument("--email-only", action="store_true")
    p.add_argument("--limit", type=int, default=100, help="max exhibitors per fair, 0 = all")
    p.add_argument("--from-json", help="read rows from a saved dataset instead of running the actor")
    p.add_argument("--out", default="exhibitors.csv")
    a = p.parse_args()

    if a.from_json:
        with open(a.from_json, encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = fetch(a.fairs, a.countries, a.tags, a.keyword, a.email_only, a.limit)

    cols = ["fair", "hallStand", "companyName", "country", "city", "email", "phone", "website", "types", "coExhibitorOf", "profileUrl"]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for e in sorted(rows, key=lambda e: (hall_key(e.get("hall")), e.get("stand") or "")):
            w.writerow([" / ".join(e.get("tags") or []) if k == "types" else (e.get(k) or "") for k in cols])

    with_email = sum(1 for e in rows if e.get("email"))
    makers = sum(1 for e in rows if "Manufacturer" in (e.get("tags") or []))
    print(f"{len(rows)} exhibitors, {with_email} with e-mail, {makers} tagged Manufacturer -> {a.out}")

    print("Top countries:")
    for country, n in Counter(e.get("country") or "?" for e in rows).most_common(5):
        print(f"  {n:4}  {country}")

    pavilions = Counter(e["coExhibitorOf"] for e in rows if e.get("coExhibitorOf"))
    if pavilions:
        print(f"{sum(pavilions.values())} exhibit on a shared stand (pavilion or association):")
        for host, n in pavilions.most_common(3):
            print(f"  {n:4}  {host}")

    # Stand-visit plan: one block per hall, stands in order, so a day on the floor is one walk per hall.
    by_hall = defaultdict(list)
    for e in rows:
        by_hall[e.get("hall") or "?"].append(e)
    print("Stand-visit plan by hall:")
    for hall in sorted(by_hall, key=hall_key):
        stands = sorted(by_hall[hall], key=lambda e: e.get("stand") or "")
        names = ", ".join(f"{e.get('stand')} {e['companyName']}" for e in stands[:3])
        more = f" (+{len(stands) - 3} more)" if len(stands) > 3 else ""
        print(f"  {hall:8} {len(stands):3}  {names}{more}")


if __name__ == "__main__":
    main()
