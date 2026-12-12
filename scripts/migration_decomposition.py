import no_intervention as a
import csv
from pathlib import Path
rows=[]
for sc in ('LOW','HIGH'):
 for cost in (False,True):
  vals=[]
  for s in ('MAIN',sc):
   d=a.data[s];n=[];y=[]
   for age in a.ages[13:]:
    for sex in ('Male','Female'):
     key=f'[{age},{sex}'
     n.append(d['population'+key+']'][121])
     y.append(sum(v[121] for k,v in d.items() if (k.startswith('nonfatal medical cost by group'+key+',') or k=='fatal medical cost by group'+key+']') if cost) if cost else sum(v[121] for k,v in d.items() if k.startswith('nonfatal fall cases'+key+',')))
   vals.append((sum(n),[x/sum(n) for x in n],[z/x for z,x in zip(y,n)]))
  def f(n,w,r):return n*sum(x*y for x,y in zip(w,r))
  n,w,r=vals[0];N,W,R=vals[1]
  x=[f(n,w,r),f(N,w,r),f(N,W,r),f(N,W,R)]
  effects=[v-u for u,v in zip(x,x[1:])]
  total=x[-1]-x[0]
  expected={('LOW',False):(-58263,11652,4,-46606),('HIGH',False):(87379,-17470,1,69910),('LOW',True):(-1.71,.41,0,-1.30),('HIGH',True):(2.57,-.62,0,1.95)}
  scale=1e9 if cost else 1
  assert tuple(round(v/scale,2 if cost else 0) for v in (*effects,total))==expected[sc,cost]
  rows.append((sc,'2024 USD/year' if cost else 'cases/year',*effects,total))
Path('outputs').mkdir(exist_ok=True)
with open('outputs/migration_decomposition.csv','w',encoding='utf-8',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['scenario_vs_main','unit','scale','composition','within_stratum','total'])
 writer.writerows(rows)

