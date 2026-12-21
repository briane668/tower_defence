import sys,json
for l in sys.stdin:
  if l.startswith('{'):
    r=json.loads(l);print(r['n'],r['sec'],'hp',r['hpStart'],'min',r['minHp'],'/',r['max'],'dmg',r['dmg'],'gold',r['gold'],'lv',r['lv'],'fl',r['fl'],'cLv',r['cLv'],'OVER' if r['over'] else '',r['left'][:200],r.get('ko'))
  else:print(l.strip()[:200])
