"""Build a self-contained SVG from the public GitHub calendar."""
from pathlib import Path
from urllib.request import Request, urlopen
import re
url = 'https://github.com/users/SwastikAnchan/contributions'
html = urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode()
days = sorted(re.findall(r'data-date="([0-9-]+)"[^>]*?data-level="([0-4])"',html))
if len(days)<350:
    raise RuntimeError('Incomplete calendar, keeping previous animation')
from datetime import date
start=(date.fromisoformat(days[0][0]).weekday()+1)%7
grid={divmod(i,7):int(day[1]) for i,day in enumerate(days,start)}
targets={p for p in grid if grid[p]}
path=[(0,3)]
while targets:
    x,y=path[-1]
    a,b=min(targets,key=lambda p:(abs(x-p[0])+abs(y-p[1]),p))
    targets.remove((a,b))
    while (x,y)!=(a,b):
        if x!=a:x+=1 if x<a else -1
        else:y+=1 if y<b else -1
        path.append((x,y))
if len(path)<2:path.append((1,3))
duration=max(10,len(path)*.115)
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 172"><rect width="1000" height="172" rx="18" fill="#090e21"/>']
for (x,y),n in grid.items():
    color=['#1b2340','#53409c','#7c3aed','#af92ff','#22d3ee'][n]
    svg.append(f'<rect x="{22+x*18}" y="{25+y*18}" width="14" height="14" rx="3" fill="{color}">')
    if n and (x,y) in path[1:]:
        t=path.index((x,y))/(len(path)-1)
        svg.append(f'<animate attributeName="fill" values="{color};#1b2340;#1b2340" keyTimes="0;{t};1" calcMode="discrete" dur="{duration}s" repeatCount="indefinite"/>')
    svg.append('</rect>')
points=';'.join(f'{22+x*18} {25+y*18}' for x,y in path)
for i in reversed(range(8)):
    svg.append(f'<g opacity="{1-i*.105}"><animateTransform attributeName="transform" type="translate" values="{points}" dur="{duration}s" begin="-{duration-i*duration/(len(path)-1)}s" repeatCount="indefinite"/><rect width="14" height="14" rx="4" fill="#32ebff"/>')
    if not i:svg.append('<path stroke="#090e21" stroke-width="3" d="M4 4v4m6-4v4"/>')
    svg.append('</g>')
Path('assets/snake.svg').write_text(''.join(svg)+'</svg>')
