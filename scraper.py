"""
Job scraper module — fetches postings from multiple sources.
Uses requests + BeautifulSoup to parse job listings.
"""

import requests
from bs4 import BeautifulSoup


def scrape_remoteok(keywords):
    """Scrape RemoteOK job listings via their JSON API."""
    url = "https://remoteok.com/api"
    headers = {"User-Agent": "job-scout/1.0"}
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        jobs = data[1:] if len(data) > 1 else []
        results = []
        search_terms = [k.lower() for k in keywords.split()]
        for job in jobs:
            text = f"{job.get('position', '')} {job.get('description', '')} {job.get('company', '')} {' '.join(job.get('tags', []))}".lower()
            if any(term in text for term in search_terms):
                results.append({
                    "title": job.get("position", "Unknown"),
                    "company": job.get("company", "Unknown"),
                    "location": job.get("location", "Remote"),
                    "description": BeautifulSoup(
                        job.get("description", ""), "html.parser"
                    ).get_text()[:500],
                    "url": f"https://remoteok.com/remote-jobs/{job.get('slug', '')}",
                    "source": "RemoteOK",
                })
        return results
    except (requests.RequestException, ValueError) as e:
        return []


def scrape_hn_whoishiring(keywords):
    """Scrape Hacker News 'Who is Hiring?' threads via Algolia API."""
    url = "https://hn.algolia.com/api/v1/search"
    params = {
        "query": f"who is hiring {keywords}",
        "tags": "story",
        "hitsPerPage": 5,
    }
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        stories = resp.json().get("hits", [])
        if not stories:
            return []
        story_id = stories[0].get("objectID")
        comments_params = {
            "query": keywords,
            "tags": f"comment,story_{story_id}",
            "hitsPerPage": 20,
        }
        resp = requests.get(url, params=comments_params, timeout=15)
        resp.raise_for_status()
        comments = resp.json().get("hits", [])
        results = []
        for comment in comments:
            text = comment.get("comment_text", "")
            plain = BeautifulSoup(text, "html.parser").get_text()
            lines = plain.strip().split("\n")
            company = lines[0][:80] if lines else "Unknown"
            results.append({
                "title": company,
                "company": company.split("|")[0].strip() if "|" in company else company[:40],
                "location": "See posting",
                "description": plain[:500],
                "url": f"https://news.ycombinator.com/item?id={comment.get('objectID', '')}",
                "source": "HN Who's Hiring",
            })
        return results
    except (requests.RequestException, ValueError):
        return []


def fetch_jobs(keywords, location="remote"):
    """Aggregate job listings from all sources."""
    all_jobs = []
    sources = [
        ("RemoteOK", scrape_remoteok),
        ("HN Who's Hiring", scrape_hn_whoishiring),
    ]
    for name, scraper in sources:
        all_jobs.extend(scraper(keywords))
    return all_jobs
