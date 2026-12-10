"""CLI.

python -m personaliser personalise samples/leads.csv          -> output/personalised.csv
python -m personaliser push output/personalised.csv           -> split A/B and add to Instantly
python -m personaliser compare                                -> reply-rate comparison from Instantly analytics
python -m personaliser compare --a 412 31 --b 405 14          -> same, with numbers you enter
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from . import instantly, llm, scrape, stats, writer  # noqa: E402


def variant(email: str) -> str:
    """Stable 50/50 split: the same lead always lands in the same group."""
    return "A" if int(hashlib.md5(email.lower().encode()).hexdigest(), 16) % 2 == 0 else "B"


def personalise(path: str) -> Path:
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    out = Path("output")
    out.mkdir(exist_ok=True)
    dest = out / "personalised.csv"
    fields = list(rows[0].keys()) + ["variant", "personalization", "research_status"] if rows else []
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            r["variant"] = variant(r["email"])
            r["personalization"], r["research_status"] = "", ""
            if r["variant"] == "A":
                research = scrape.research(r.get("website", ""))
                if not research:
                    r["research_status"] = "site unreachable"
                elif not llm.is_configured():
                    r["research_status"] = "no LLM key"
                else:
                    line = writer.first_line(r.get("first_name", ""), r.get("company", ""), research)
                    r["personalization"] = line or ""
                    r["research_status"] = "ok" if line else "nothing specific"
            w.writerow(r)
            print(f"{r['variant']}  {r['email']:<35} {r['research_status']}  {r['personalization'][:70]}")
    return dest


def push(path: str):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    a = [r for r in rows if r["variant"] == "A" and r["personalization"]]
    # A-leads without a usable line go to B, so group A only contains truly personalised emails
    b = [r for r in rows if r["variant"] == "B" or not r["personalization"]]
    custom = {r["email"]: {"personalization": r["personalization"]} for r in a}
    for rows_, cid, name in ((a, os.environ["INSTANTLY_CAMPAIGN_PERSONALISED"], "personalised"),
                             (b, os.environ["INSTANTLY_CAMPAIGN_GENERIC"], "generic")):
        leads = [{"email": r["email"], "first_name": r.get("first_name", ""), "last_name": r.get("last_name", ""),
                  "company": r.get("company", ""), "website": r.get("website", ""), "title": r.get("title", ""),
                  "city": r.get("city", "")} for r in rows_]
        print(f"{name}: added {instantly.add_leads(leads, cid, custom)} / {len(leads)}")


def compare(a_nums=None, b_nums=None):
    if a_nums and b_nums:
        a = {"name": "Personalised", "sent": a_nums[0], "replies": a_nums[1]}
        b = {"name": "Generic", "sent": b_nums[0], "replies": b_nums[1]}
    else:
        def get(cid, name):
            d = instantly.campaign_analytics(cid)
            return {"name": name, "sent": d.get("contacted_count", 0), "replies": d.get("reply_count", 0)}
        a = get(os.environ["INSTANTLY_CAMPAIGN_PERSONALISED"], "Personalised")
        b = get(os.environ["INSTANTLY_CAMPAIGN_GENERIC"], "Generic")
    print(stats.report(a, b))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("personalise"); s1.add_argument("csv")
    s2 = sub.add_parser("push"); s2.add_argument("csv")
    s3 = sub.add_parser("compare"); s3.add_argument("--a", nargs=2, type=int); s3.add_argument("--b", nargs=2, type=int)
    args = ap.parse_args()
    if args.cmd == "personalise":
        personalise(args.csv)
    elif args.cmd == "push":
        push(args.csv)
    else:
        compare(args.a, args.b)
