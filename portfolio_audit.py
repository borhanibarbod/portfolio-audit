#!/usr/bin/env python3
"""Read-only readiness report for a GitHub public portfolio."""
import argparse
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class GitHubError(Exception):
    pass


def get_json(path):
    request = Request('https://api.github.com' + path, headers={
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'portfolio-audit-cli',
        'X-GitHub-Api-Version': '2022-11-28',
    })
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        remaining = exc.headers.get('X-RateLimit-Remaining')
        suffix = ' (rate limit reached; retry after reset)' if remaining == '0' else ''
        raise GitHubError(f'GitHub returned HTTP {exc.code}{suffix}') from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise GitHubError(f'Could not retrieve GitHub data: {exc}') from exc


def audit(username, fetch=get_json):
    if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?', username):
        raise ValueError('Enter a valid GitHub username.')
    rows = []
    page = 1
    while True:
        params = urlencode({'type': 'owner', 'per_page': 100, 'page': page, 'sort': 'full_name'})
        repos = fetch(f'/users/{username}/repos?{params}')
        if not isinstance(repos, list):
            raise GitHubError('Unexpected repository response.')
        for repo in repos:
            if repo.get('private'):
                continue
            license_data = repo.get('license') or {}
            rows.append({
                'name': repo['full_name'], 'url': repo['html_url'],
                'description': bool((repo.get('description') or '').strip()),
                'topics': len(repo.get('topics') or []),
                'license': license_data.get('spdx_id') or None,
                'archived': bool(repo.get('archived')), 'fork': bool(repo.get('fork')),
                'default_branch': repo.get('default_branch'),
            })
        if len(repos) < 100:
            break
        page += 1
    return sorted(rows, key=lambda row: row['name'].lower())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('username', help='GitHub username')
    parser.add_argument('--json', action='store_true', help='Emit machine-readable results')
    args = parser.parse_args()
    try:
        rows = audit(args.username)
    except (GitHubError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print(f'{len(rows)} public repositories for {args.username}')
        for row in rows:
            desc = 'yes' if row['description'] else 'missing'
            license_id = row['license'] or 'not detected'
            flags = ', '.join(key for key in ('archived', 'fork') if row[key]) or 'original/active'
            print(f"{row['name']} | description: {desc} | topics: {row['topics']} | license: {license_id} | {flags}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
