"""python3 year.py     Draws the last year of contributions as one line: the ridge is high where the work was. Needs numpy and GITHUB_TOKEN (or gh)."""
import datetime, json, os, subprocess, urllib.request, numpy as np
from draw import svg
LOGIN = os.environ.get('LOGIN', '1curafu')
Q = 'query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
token = os.environ.get('GITHUB_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, check=True).stdout.strip()
req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': Q, 'variables': {'l': LOGIN}}).encode(), {'Authorization': 'Bearer ' + token, 'User-Agent': 'profile-line'})
cal = json.load(urllib.request.urlopen(req, timeout=60))['data']['user']['contributionsCollection']['contributionCalendar']
days = [d for w in cal['weeks'] for d in w['contributionDays']]; v = np.array([d['contributionCount'] for d in days], float)
k = np.exp(-.5 * (np.arange(-12, 13) / 3.2) ** 2); v = np.convolve(np.pad(v, 12), k / k.sum(), 'valid') ** .5; v *= 2.25 / max(v.max(), 1)     # a few days melt together
W = 13.6; x = np.linspace(0, W, len(v)); pts = [(-1.3, .02), (-.6, .0)] + [(a, b) for a, b in zip(x[::2], v[::2])] + [(W + .7, .0), (W + 1.4, .02)]
labels = []
for i, d in enumerate(days):
    t = datetime.date.fromisoformat(d['date'])
    if t.day == 1 and 6 < i < len(days) - 12: labels.append((130 + x[i] * 98, 322, 24, 'start', t.strftime('%b')))
svg('year', [pts], (1600, 340), 98, (130, 270), 6, .6, thin=.014, thick=.05, soft=.05, fade=1.4, labels=labels)
print(cal['totalContributions'], 'contributions,', days[0]['date'], 'to', days[-1]['date'])
