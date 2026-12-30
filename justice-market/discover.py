"""Collect leads only. Human or agent review is required before archiving."""
import datetime
import json
import pathlib
import re
import urllib.request

boards = 'verainstituteofjustice recidiviz aclu axon robinhood lithic signifyd95 charlesriverassociates'.split()
terms = re.compile(r'justice|polic(?:e|y|ing)|research|data analyst|analyt|evaluat|advocacy|criminal|intelligence|fraud|investigat|sanction|aml\b|financial crime|trust (?:&|and) safety|public safety|privacy|civil rights|litigation|correction|surveillance|risk operations', re.I)
path = pathlib.Path(__file__).with_name('board-feed.json')
prior = json.loads(path.read_text()) if path.exists() else {}
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
leads = {j['id']: j for j in prior.get('candidates', [])}
reports = {}
for board in boards:
    try:
        url = 'https://boards-api.greenhouse.io/v1/boards/' + board + '/jobs'
        with urllib.request.urlopen(url, timeout=30) as response:
            jobs = json.load(response)['jobs']
        if not jobs:
            raise ValueError('Empty board')
        count = 0
        for row in jobs:
            if board not in ('verainstituteofjustice', 'recidiviz') and not terms.search(row['title']):
                continue
            key = board + '/' + str(row['id'])
            leads[key] = dict(id=key, title=row['title'].strip(), location=row['location']['name'],
                              url=row['absolute_url'], published=row.get('first_published'),
                              first=leads.get(key, {}).get('first', today), last=today)
            count += 1
        reports[board] = dict(total=len(jobs), matched=count)
    except Exception as error:
        reports[board] = dict(error=type(error).__name__)
print(reports)
rows = sorted(leads.values(), key=lambda j: (j['first'], j['id']), reverse=True)
path.write_text(json.dumps(dict(checked=today, reports=reports), separators=(',', ':'))[:-1]
                + ',"candidates":[\n' + ',\n'.join(json.dumps(j, ensure_ascii=False, separators=(',', ':')) for j in rows) + '\n]}\n')
