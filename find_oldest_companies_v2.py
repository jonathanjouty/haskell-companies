#!/usr/bin/env python3
"""
Find the oldest companies in the haskell-companies list by analyzing git diffs.
This script looks for actual line additions (+ prefix) in git history.
"""

import re
import subprocess
import sys
from datetime import datetime
from typing import Dict, List, Set, Tuple, Optional

def extract_company_names(readme_path: str) -> Set[str]:
    """Extract company names from the README.md file."""
    companies = set()
    with open(readme_path, 'r', encoding='utf-8') as f:
        for line in f:
            # Match lines that start with [CompanyName](url)
            match = re.match(r'\[([^\]]+)\]\(', line.strip())
            if match:
                company_name = match.group(1)
                companies.add(company_name)
    return companies

def extract_company_from_line(line: str) -> Optional[str]:
    """Extract company name from a line of the table."""
    # Match lines that start with [CompanyName](url)
    match = re.search(r'\[([^\]]+)\]\(', line)
    if match:
        return match.group(1)
    return None

def get_all_commits() -> List[Tuple[str, str, str]]:
    """Get all commits that modified README.md, oldest first."""
    try:
        result = subprocess.run(
            ['git', 'log', '--reverse', '--all', '--format=%H|%aI|%s', '--', 'README.md'],
            capture_output=True,
            text=True,
            check=True
        )

        commits = []
        for line in result.stdout.strip().split('\n'):
            if line:
                parts = line.split('|', 2)
                if len(parts) == 3:
                    commits.append((parts[0], parts[1], parts[2]))

        return commits

    except subprocess.CalledProcessError as e:
        print(f"Error getting commits: {e}", file=sys.stderr)
        return []

def get_added_companies_in_commit(commit_hash: str) -> Set[str]:
    """Get companies that were actually added (not just moved) in this commit."""
    try:
        result = subprocess.run(
            ['git', 'show', commit_hash, '--', 'README.md'],
            capture_output=True,
            text=True,
            check=True
        )

        added_companies = set()
        for line in result.stdout.split('\n'):
            # Look for lines that start with + (additions) in the diff
            # Ignore +++ which is part of diff header
            if line.startswith('+') and not line.startswith('+++'):
                # Remove the + prefix
                content = line[1:]
                company = extract_company_from_line(content)
                if company:
                    added_companies.add(company)

        return added_companies

    except subprocess.CalledProcessError:
        return set()

def main():
    readme_path = '/home/user/haskell-companies/README.md'

    print("Extracting current company names from README.md...")
    current_companies = extract_company_names(readme_path)
    print(f"Found {len(current_companies)} companies in the current list.\n")

    print("Getting all commits that modified README.md...")
    commits = get_all_commits()
    print(f"Found {len(commits)} commits to analyze.\n")

    print("Analyzing each commit to find when companies were first added...")
    company_first_seen = {}

    for i, (commit_hash, date, subject) in enumerate(commits, 1):
        print(f"[{i}/{len(commits)}] Analyzing commit {commit_hash[:8]}...", end='\r')

        added_companies = get_added_companies_in_commit(commit_hash)

        for company in added_companies:
            # Only record the first time we see each company
            if company not in company_first_seen:
                company_first_seen[company] = {
                    'commit': commit_hash[:8],
                    'date': date,
                    'subject': subject
                }

    print("\n\nFiltering to companies still in the current list...")
    oldest_companies = []

    for company in current_companies:
        if company in company_first_seen:
            info = company_first_seen[company]
            oldest_companies.append({
                'name': company,
                'commit': info['commit'],
                'date': info['date'],
                'subject': info['subject']
            })

    print(f"Found first-seen dates for {len(oldest_companies)} companies.\n")

    # Sort by date
    oldest_companies.sort(key=lambda x: x['date'])

    print("="*80)
    print("OLDEST COMPANIES STILL IN THE LIST (by first addition date)")
    print("="*80 + "\n")

    for i, entry in enumerate(oldest_companies[:10], 1):
        # Parse and format the date nicely
        try:
            date_obj = datetime.fromisoformat(entry['date'].replace('Z', '+00:00'))
            formatted_date = date_obj.strftime('%Y-%m-%d')
        except:
            formatted_date = entry['date']

        print(f"{i}. {entry['name']}")
        print(f"   First added: {formatted_date}")
        print(f"   Commit: {entry['commit']}")
        print(f"   Message: {entry['subject']}")
        print()

if __name__ == '__main__':
    main()
