import csv,re
from pathlib import Path
from collections import defaultdict
p=Path(__file__).resolve().parents[1]/'simulation/no-additional-intervention/RESULTS'
ages=['A0 4','A5 9','A10 14','A15 19','A20 24','A25 29','A30 34','A35 39','A40 44','A45 49','A50 54','A55 59','A60 64','A65 69','A70 74','A75 79','A80 84','A85P']
data={}
for i,s in enumerate(('MAIN','LOW','ZERO','HIGH')):
 with (p/f'P5O_{s}_SENS.tab').open(encoding='utf-8-sig') as f:
  r=list(csv.reader(f,delimiter='\t'))
 assert len(r)==2 and len(r[0])==len(r[1]) and len(set(r[0]))==len(r[0])
 d=defaultdict(dict); meta={}
 for k,v in zip(*r):
  m=re.match(r'^T(\d+) (.+)$',k)
  if m:d[m[2]][int(m[1])]=float(v)
  elif v:meta[k]=float(v)
 assert all(set(v)==set(range(1,122)) for v in d.values())
 def check(k,w):
  z=[v for n,ts in d.items() if n==k or n.startswith(k+'[') for v in ts.values()]
  if not z:z=[meta[k]]
  assert all(v==w for v in z),(s,k,max(z),min(z))
 for k in ('policy seed coverage increment','active prevention coverage','effective prevention coverage','budget feasible prevention coverage','population prevention reach','avoided nonfatal fall cases','cumulative nonfatal fall cases avoided by prevention','annual intervention expenditure','annual net public payer budget saving','portfolio input validation error count'):check(k,0)
 for k,w in [('policy seeding start year',2046),('policy implementation start year',2047),('joint search configuration code',51001+i),('joint search scenario code',i)]:check(k,w)
 assert sum(k.startswith('population[') for k in d)==36
 data[s]=d
 print('PASS',s,len(d),[k for k in d if k.startswith('nonfatal fall cases[')][:3])
def calc(d,t):
 pop=[sum(d[f'population[{a},{s}]'][t] for s in ('Male','Female')) for a in ages]
 tot=sum(pop); old=sum(pop[13:])
 agcases=[sum(v[t] for k,v in d.items() if k.startswith('nonfatal fall cases['+a+',')) for a in ages[13:]]
 cases=sum(agcases)
 cost=d['annual total fall medical cost'][t]; pub=d['annual public payer nonfatal fall medical cost'][t]
 return [tot,old,100*old/tot,100*old/sum(pop[3:13]),100*pop[-1]/old,cases,1000*cases/old,cost,cost/old,pub,pub/old],pop,agcases
for s,d in data.items():
 v,pop,c=calc(d,121)
 m=calc(data['MAIN'],121)[1][13:]
 std=1000*sum(x*y/z for x,y,z in zip(m,c,pop[13:]))/sum(m)
 cumcases=.25*sum(calc(d,t)[0][5] for t in range(41,121))
 cumcost=d['cumulative fall medical cost'][121]-d['cumulative fall medical cost'][41]
 cumpub=d['cumulative public payer nonfatal fall medical cost'][121]-d['cumulative public payer nonfatal fall medical cost'][41]
 print(s,'2045',*[round(x,6) for x in v], 'std',std,'cumulative2025_2044',cumcases,cumcost,cumpub)
 print('2025',[round(x,6) for x in calc(d,41)[0]])
print('2015',[round(x,6) for x in calc(data['MAIN'],1)[0]])
