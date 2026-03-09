#!/usr/bin/env python3
"""
job-scout: CLI tool that finds and scores job postings by fit percentage.
Uses Claude AI to evaluate each posting against a candidate profile.
"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text
from rich import box

from scraper import fetch_jobs
from scorer import score_jobs

console = Console()

# Candidate profile — edit this to match your background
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


def score_color(score):
    """Return a rich color string based on score value."""
    if score >= 70:
        return "bold green"
    elif score >= 40:
        return "bold yellow"
    return "bold red"


def display_results(jobs):
    """Print scored results using rich tables and panels."""
    if not jobs:
        console.print("\n[yellow]No jobs found matching your criteria.[/yellow]\n")
        return

    # Summary table
    table = Table(
        title="Job Scout Results",
        box=box.ROUNDED,
        show_lines=True,
        title_style="bold cyan",
        header_style="bold white on dark_blue",
        padding=(0, 1),
    )
    table.add_column("#", style="dim", width=4, justify="center")
    table.add_column("Score", width=7, justify="center")
    table.add_column("Title", width=30)
    table.add_column("Company", width=20)
    table.add_column("Source", width=15, style="dim")

    for i, job in enumerate(jobs[:15], 1):
        score = job.get("score", 0)
        style = score_color(score)
        table.add_row(
            str(i),
            Text(f"{score}%", style=style),
            job["title"][:28],
            job["company"][:18],
            job.get("source", "—"),
        )

    console.print()
    console.print(table)

    # Detailed panels for top 3
    console.print()
    console.print("[bold cyan]Top Matches — Detailed View[/bold cyan]\n")

    for i, job in enumerate(jobs[:3], 1):
        score = job.get("score", 0)
        style = score_color(score)
        detail = (
            f"[bold]Company:[/bold]  {job['company']}\n"
            f"[bold]Location:[/bold] {job['location']}\n"
            f"[bold]Score:[/bold]    [{style}]{score}%[/{style}]\n"
            f"[bold]Why:[/bold]      {job.get('reasoning', 'N/A')}\n"
            f"[bold]Link:[/bold]     [link={job['url']}]{job['url']}[/link]"
        )
        console.print(Panel(
            detail,
            title=f"#{i} — {job['title'][:50]}",
            border_style="green" if score >= 70 else "yellow" if score >= 40 else "red",
            padding=(1, 2),
        ))


@click.command()
@click.argument("keywords")
@click.option("--location", "-l", default="remote", help="Job location filter.")
@click.option("--limit", "-n", default=10, help="Max jobs to score (API calls).")
def main(keywords, location, limit):
    """Search for jobs matching KEYWORDS and score them by fit."""
    console.print(Panel(
        f"[bold]Keywords:[/bold] {keywords}\n[bold]Location:[/bold] {location}\n[bold]Max results:[/bold] {limit}",
        title="[bold cyan]Job Scout[/bold cyan]",
        border_style="cyan",
    ))

    # Fetch jobs with progress spinner
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Searching job boards...", total=None)
        jobs = fetch_jobs(keywords, location)
        progress.update(task, description=f"Found {len(jobs)} listings")

    if not jobs:
        console.print("[yellow]No jobs found. Try different keywords.[/yellow]")
        return

    # Score jobs with progress
    jobs_to_score = jobs[:limit]
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task(
            f"Scoring {len(jobs_to_score)} jobs with Claude...", total=None
        )
        scored = score_jobs(jobs_to_score, PROFILE)
        progress.update(task, description="Scoring complete!")

    display_results(scored)


if __name__ == "__main__":
    main()
