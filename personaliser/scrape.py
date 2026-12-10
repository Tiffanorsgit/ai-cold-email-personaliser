"""Read the parts of a company website that say what the company does and what is new."""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

UA = {"User-Agent": "Mozilla/5.0 (compatible; research-bot/1.0)"}
ABOUT_HINTS = ("about", "our-story", "company", "who-we-are")


def _get(url: str) -> str | None:
    try:
        r = requests.get(url, headers=UA, timeout=15)
        if r.ok and "text/html" in r.headers.get("Content-Type", ""):
            return r.text
    except requests.RequestException:
        return None
    return None


def extract(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "form"]):
        tag.decompose()
    meta = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
    headings = [h.get_text(" ", strip=True) for h in soup.find_all(["h1", "h2"])][:8]
    paras = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    paras = [p for p in paras if len(p) > 60][:6]
    return {
        "title": (soup.title.get_text(strip=True) if soup.title else "")[:150],
        "description": (meta.get("content", "") if meta else "")[:300],
        "headings": headings,
        "paragraphs": paras,
    }


def about_link(html: str, base: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    host = urlparse(base).netloc
    for a in soup.find_all("a", href=True):
        href = urljoin(base, a["href"])
        if urlparse(href).netloc == host and any(h in href.lower() for h in ABOUT_HINTS):
            return href
    return None


def research(website: str) -> dict | None:
    if not website:
        return None
    if not website.startswith("http"):
        website = "https://" + website
    home = _get(website)
    if not home:
        return None
    info = extract(home)
    link = about_link(home, website)
    if link:
        about = _get(link)
        if about:
            info["about"] = extract(about)["paragraphs"][:3]
    text = " ".join([info["title"], info["description"], *info["headings"], *info["paragraphs"], *info.get("about", [])])
    info["text"] = re.sub(r"\s+", " ", text)[:3500]
    return info
