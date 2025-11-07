#!/usr/bin/env python3
"""
Get the actual original companies from 2017-08-07 commit.
"""

import re
import subprocess
import sys
from typing import Set

def extract_company_names_from_text(text: str) -> Set[str]:
    """Extract company names from README text."""
    companies = set()
    for line in text.split('\n'):
        # Match lines that start with [CompanyName](url)
        match = re.match(r'\s*\[([^\]]+)\]\(', line.strip())
        if match:
            company_name = match.group(1)
            companies.add(company_name)
    return companies

def get_companies_from_commit(commit_hash: str) -> Set[str]:
    """Get companies from a specific commit."""
    try:
        result = subprocess.run(
            ['git', 'show', f'{commit_hash}:README.md'],
            capture_output=True,
            text=True,
            check=True
        )
        return extract_company_names_from_text(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}", file=sys.stderr)
        return set()

def main():
    readme_path = '/home/user/haskell-companies/README.md'

    # Get current companies
    with open(readme_path, 'r') as f:
        current_text = f.read()
    current_companies = extract_company_names_from_text(current_text)
    print(f"Current list has {len(current_companies)} companies.\n")

    # Get companies from ACTUAL initial commit (2017-08-07)
    initial_commit = '3e1545cf'
    print(f"Getting companies from the actual initial commit ({initial_commit}, 2017-08-07)...")
    initial_companies = get_companies_from_commit(initial_commit)
    print(f"Initial commit had {len(initial_companies)} companies.\n")

    # Find companies that were in the initial commit and are still present
    surviving_companies = initial_companies & current_companies
    removed_companies = initial_companies - current_companies

    print(f"Found {len(surviving_companies)} companies from 2017 still present.")
    print(f"Found {len(removed_companies)} companies from 2017 that have been removed.\n")

    # Sort alphabetically for consistent output
    surviving_list = sorted(surviving_companies)
    removed_list = sorted(removed_companies)

    print("="*80)
    print("51 COMPANIES FROM AUGUST 7, 2017 STILL PRESENT TODAY")
    print("="*80)
    print()

    for i, company in enumerate(surviving_list, 1):
        print(f"{i}. {company}")

    print(f"\n\n{'='*80}")
    print("31 COMPANIES FROM AUGUST 7, 2017 THAT HAVE BEEN REMOVED")
    print("="*80)
    print()

    for i, company in enumerate(removed_list, 1):
        print(f"{i}. {company}")

if __name__ == '__main__':
    main()
