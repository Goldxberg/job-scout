# job-scout

CLI tool that searches for job postings, then uses Claude AI to score each one by fit percentage against a candidate profile. Features rich terminal output with color-coded results.

## What it does

1. Scrapes job listings from RemoteOK and Hacker News "Who is Hiring?" threads
2. Filters by your search keywords
3. Sends each listing to Claude for fit scoring (0-100%) using weighted criteria
4. Displays color-coded ranked table with detailed panels for top matches

## Install

```bash
cd job-scout
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
```

## Usage

```bash
# Basic search
python main.py "solutions engineer"

# With location filter and result limit
python main.py "AI automation" --location canada --limit 5

# Short flags
python main.py "SaaS onboarding" -l remote -n 10
```

## Example Output

```
┌─── Job Scout ───────────────────────┐
│ Keywords:     solutions engineer     │
│ Location:     remote                 │
│ Max results:  10                     │
└─────────────────────────────────────┘

⠋ Searching job boards...
⠋ Scoring 8 jobs with Claude...

╭─── Job Scout Results ──────────────────────────────────╮
│  #  │ Score │ Title                    │ Company        │
├─────┼───────┼──────────────────────────┼────────────────┤
│  1  │  92%  │ Solutions Engineer       │ Wiz            │
│  2  │  85%  │ AI Implementation Spec.  │ Monday.com     │
│  3  │  71%  │ Technical Account Mgr    │ Papaya Global  │
╰─────────────────────────────────────────────────────────╯

╭─── #1 — Solutions Engineer ─────────────────────────────╮
│  Company:  Wiz                                          │
│  Location: Remote (Canada)                              │
│  Score:    92%                                          │
│  Why:      Israeli-founded cloud security SaaS with     │
│            strong API integration focus. Trilingual      │
│            skills valued for global customer base.       │
│  Link:     https://...                                  │
╰─────────────────────────────────────────────────────────╯
```

## Scoring Criteria

Each job is scored on a 100-point scale:

| Factor | Weight | Description |
|--------|--------|-------------|
| Role alignment | 30 pts | Match with target roles |
| Skill overlap | 25 pts | APIs, automation, AI, SaaS |
| Company type | 15 pts | Israeli-founded / SaaS bonus |
| Location | 15 pts | Remote / Canada compatible |
| Language fit | 15 pts | Hebrew, trilingual advantage |

## Customization

Edit the `PROFILE` dict in `main.py` to match your own background:

```python
PROFILE = {
    "target_roles": ["Your Target Role"],
    "skills": ["Your", "Skills", "Here"],
    "languages": ["Your", "Languages"],
    ...
}
```

## Project Structure

```
job-scout/
├── main.py           # CLI entry point and rich display
├── scraper.py        # Job fetching from multiple sources
├── scorer.py         # Claude API scoring engine
├── requirements.txt  # Python dependencies
└── README.md
```
