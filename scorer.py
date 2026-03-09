"""
Scorer module — uses Claude API to evaluate job fit.
"""

import json
import anthropic


def build_scoring_prompt(job, profile):
    """Build a prompt that instructs Claude to score a job against the profile."""
    skills = ", ".join(profile["skills"])
    roles = ", ".join(profile["target_roles"])
    languages = ", ".join(profile["languages"])
    background = "; ".join(profile["background"])
    prefs = profile["preferences"]

    return f"""You are a job-fit evaluator. Score how well this job matches the candidate.

JOB POSTING:
- Title: {job['title']}
- Company: {job['company']}
- Location: {job['location']}
- Description: {job['description'][:600]}

CANDIDATE PROFILE:
- Target roles: {roles}
- Skills: {skills}
- Languages: {languages}
- Background: {background}
- Location preference: {prefs['location']}
- Ideal company: {prefs['company_type']}

SCORING RULES (weight these factors):
- Role alignment with target roles: 30 points max
- Skill overlap (APIs, automation, AI, SaaS): 25 points max
- Company type (Israeli-founded or SaaS bonus): 15 points max
- Location compatibility (remote/Canada): 15 points max
- Language or cultural fit (Hebrew, trilingual): 15 points max

Return ONLY valid JSON, no markdown, no extra text:
{{"score": <0-100>, "reasoning": "<1-2 sentences explaining the score>"}}"""


def score_jobs(jobs, profile, api_key=None):
    """Score each job against the candidate profile using Claude."""
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
    scored = []

    for i, job in enumerate(jobs):
        prompt = build_scoring_prompt(job, profile)
        try:
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text.strip()
            result = json.loads(text)
            job["score"] = result.get("score", 0)
            job["reasoning"] = result.get("reasoning", "No reasoning provided.")
        except json.JSONDecodeError:
            job["score"] = 0
            job["reasoning"] = "Could not parse scoring response."
        except anthropic.APIError as e:
            job["score"] = 0
            job["reasoning"] = f"API error: {e}"
        scored.append(job)

    scored.sort(key=lambda j: j["score"], reverse=True)
    return scored
