"""Shared publication order, dates and author counts for the website and PDF."""
from datetime import date, datetime
import json
from pathlib import Path

SRC = Path(__file__).resolve().parent


def load_catalog():
    profile = json.loads((SRC / 'profile.json').read_text(encoding='utf-8'))
    papers = json.loads((SRC / 'papers.json').read_text(encoding='utf-8'))
    ids, dois = set(), set()
    for p in papers:
        key = p['id']
        doi = p['doi'].strip().casefold()
        if key in ids or doi in dois or doi.startswith('10.48550/arxiv.'):
            raise ValueError(f'Duplicate record or preprint in journal catalog: {key} / {doi}')
        ids.add(key)
        dois.add(doi)
        # Legacy IDs are date-shaped permalinks. Only explicit issue dates are
        # bibliographic metadata beyond the year. Never assign a missing day.
        issued = p.get('issued', key)
        if len(issued) == 7:
            datetime.strptime(issued, '%Y-%m')
        else:
            date.fromisoformat(issued)
        p['year'] = int(issued[:4])
        p['month'] = issued[:7]
        p['first_author'] = p['authors'][0] == profile['name']
        p['updated'] = p.get('feed_updated', key + 'T00:00:00Z')
        datetime.fromisoformat(p['updated'].replace('Z', '+00:00'))
        if profile['name'] not in p['authors'] or p['topic'] not in profile['topics']:
            raise ValueError(f'Check author list or topic for {key}')
    papers.sort(key=lambda p: p.get('issued', p['id']), reverse=True)
    return profile, papers
