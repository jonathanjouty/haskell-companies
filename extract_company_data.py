#!/usr/bin/env python3
"""
Extract current data from README for the 65 original companies.
"""

import re
import subprocess
from typing import Dict, Set, List

def extract_company_names_from_text(text: str) -> Set[str]:
    """Extract company names from README text."""
    companies = set()
    for line in text.split('\n'):
        match = re.match(r'\s*\[([^\]]+)\]\(', line.strip())
        if match:
            company_name = match.group(1)
            companies.add(company_name)
    return companies

def get_companies_from_commit(commit_hash: str) -> Set[str]:
    """Get companies from a specific commit."""
    result = subprocess.run(
        ['git', 'show', f'{commit_hash}:README.md'],
        capture_output=True,
        text=True,
        check=True
    )
    return extract_company_names_from_text(result.stdout)

def parse_company_line(line: str) -> Dict[str, str]:
    """Parse a company line from the README table."""
    # Extract company name
    name_match = re.match(r'\[([^\]]+)\]\([^\)]+\)', line)
    if not name_match:
        return None

    name = name_match.group(1)

    # Split by | to get columns
    parts = [p.strip() for p in line.split('|')]

    if len(parts) < 4:
        return None

    return {
        'name': name,
        'location': parts[1] if len(parts) > 1 else '',
        'sector': parts[2] if len(parts) > 2 else '',
        'source': parts[3] if len(parts) > 3 else '',
        'remote': parts[4] if len(parts) > 4 else ''
    }

def get_current_company_data(readme_path: str) -> Dict[str, Dict]:
    """Get current data for all companies from README."""
    with open(readme_path, 'r') as f:
        lines = f.readlines()

    company_data = {}
    for line in lines:
        if line.strip().startswith('['):
            data = parse_company_line(line.strip())
            if data:
                company_data[data['name']] = data

    return company_data

def main():
    readme_path = '/home/user/haskell-companies/README.md'

    # Get original 2017 companies
    initial_commit = '3e1545cf'
    initial_companies = get_companies_from_commit(initial_commit)

    # Get current company data
    current_data = get_current_company_data(readme_path)

    # Filter to only original companies still present
    original_still_present = []
    for name in sorted(initial_companies):
        if name in current_data:
            original_still_present.append(current_data[name])

    print(f"Found {len(original_still_present)} original companies still present\n")

    # Print in CSV format for easy processing
    print("Name|Location|Sector|Remote")
    print("-" * 80)
    for company in original_still_present:
        print(f"{company['name']}|{company['location']}|{company['sector']}|{company['remote']}")

if __name__ == '__main__':
    main()
