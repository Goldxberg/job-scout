"""
job-scout web app — Flask server with live job scraping and Claude AI scoring.
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from scraper import fetch_jobs
from scorer import score_jobs, build_scoring_prompt

app = Flask(__name__)

PROFILE = {
    "name": "Ariel Goldberg",
    "target_roles": [
        "Solutions Engineer",
        "AI Automation Engineer",
        "Implementation Specialist",
    ],
    "skills": [
        "Claude API", "Anthropic SDK", "Zapier", "Make.com", "Twilio",
        "REST APIs", "Python", "JavaScript", "Next.js", "SaaS onboarding",
        "technical documentation", "client-facing communication",
    ],
    "languages": ["English", "Hebrew", "Russian"],
    "background": [
        "IDF Iron Dome operator",
        "Israeli Embassy Uzbekistan",
        "AI implementation consulting (SimpleGenAI, TelPilot)",
    ],
    "preferences": {
        "location": "Canada (remote)",
        "company_type": "Israeli-founded SaaS",
        "work_permit": "Canadian work permit until 2028",
    },
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search", methods=["POST"])
def search():
    data = request.json
    keywords = data.get("keywords", "")
    limit = min(int(data.get("limit", 8)), 15)

    if not keywords:
        return jsonify({"error": "Keywords required"}), 400

    jobs = fetch_jobs(keywords)

    # Score with Claude if API key is available
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key and jobs:
        scored = score_jobs(jobs[:limit], PROFILE, api_key=api_key)
    else:
        # Return jobs without scoring
        for job in jobs:
            job["score"] = None
            job["reasoning"] = "Set ANTHROPIC_API_KEY to enable AI scoring"
        scored = jobs[:limit]

    return jsonify({"jobs": scored, "total_found": len(jobs), "scored": api_key is not None})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
