#!/usr/bin/env python3
"""
Find the oldest companies in the haskell-companies list.
This script traces through git history to find when each company was first added.
"""

import re
import subprocess
import sys
from datetime import datetime
from typing import Dict, List, Tuple

def extract_company_names(readme_path: str) -> List[str]:
    """Extract company names from the README.md file."""
    companies = []
    with open(readme_path, 'r', encoding='utf-8') as f:
        for line in f:
            # Match lines that start with [CompanyName](url)
            match = re.match(r'\[([^\]]+)\]\(', line.strip())
            if match:
                company_name = match.group(1)
                companies.append(company_name)
    return companies

def find_first_commit_for_company(company_name: str) -> Tuple[str, str, str]:
    """
    Find the first commit where this company was added.
    Returns (commit_hash, date, subject) or None if not found.
    """
    # Use git log with -S to find commits that added/removed this string
    # We'll search for the company name in brackets [CompanyName]
    search_pattern = f"[{company_name}]"

    try:
        # Get all commits that mention this company
        result = subprocess.run(
            ['git', 'log', '--all', '--format=%H|%aI|%s', '-S', search_pattern, '--', 'README.md'],
            capture_output=True,
            text=True,
            check=True
        )

        commits = result.stdout.strip().split('\n')
        if not commits or commits[0] == '':
            return None

        # The last commit in the list is the first one chronologically
        # (git log returns newest first)
        first_commit = commits[-1]

        if first_commit:
            parts = first_commit.split('|', 2)
            if len(parts) == 3:
                commit_hash, date, subject = parts
                return (commit_hash, date, subject)

    except subprocess.CalledProcessError as e:
        print(f"Error searching for {company_name}: {e}", file=sys.stderr)

    return None

def main():
    readme_path = '/home/user/haskell-companies/README.md'

    print("Extracting company names from README.md...")
    companies = extract_company_names(readme_path)
    print(f"Found {len(companies)} companies in the current list.\n")

    print("Searching git history for each company's first appearance...")
    company_history = []

    for i, company in enumerate(companies, 1):
        print(f"[{i}/{len(companies)}] Searching for {company}...", end='\r')
        result = find_first_commit_for_company(company)
        if result:
            commit_hash, date, subject = result
            company_history.append({
                'name': company,
                'commit': commit_hash[:8],
                'date': date,
                'subject': subject
            })

    print("\n\nSorting by date...")
    company_history.sort(key=lambda x: x['date'])

    print("\n" + "="*80)
    print("OLDEST COMPANIES STILL IN THE LIST")
    print("="*80 + "\n")

    for i, entry in enumerate(company_history[:10], 1):
        # Parse and format the date nicely
        date_obj = datetime.fromisoformat(entry['date'].replace('Z', '+00:00'))
        formatted_date = date_obj.strftime('%Y-%m-%d')

        print(f"{i}. {entry['name']}")
        print(f"   First added: {formatted_date}")
        print(f"   Commit: {entry['commit']}")
        print(f"   Message: {entry['subject']}")
        print()

if __name__ == '__main__':
    main()
