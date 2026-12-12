from pathlib import Path
import csv,lzma
from decimal import Decimal as D
from collections import Counter
p=Path(__file__).resolve().parents[1]/'simulation'
l=p/'budget-allocation'; n=p/'migration-with-intervention'
def read(f):
 with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s,delimiter='\t'))
c='joint search configuration code'; b='joint search budget code'
e='portfolio input validation error count'; sc='joint search scenario code'
sample={int(D(r[c])):r for r in read(n/'P5N_4255_FILE_SAMPLE.tab')}
a=['A65 69','A70 74','A75 79','A80 84','A85P']
share=[[f'normalized age sex budget allocation share[{age},{s}]' for s in ('Male','Female')] for age in a]
metrics=['cumulative nonfatal fall cases avoided by prevention','cumulative net public payer budget saving','cumulative intervention expenditure']
paths={'Main':l/'RESULTS/P5L_M0_SENS_FINAL.tab',**{s:n/f'RESULTS/P5N_{s.upper()}_SENS_FINAL.tab.xz' for s in ('Low','Zero','High')}}
runs={}
for name,f in paths.items():
 with (lzma.open(f,'rt',encoding='utf-8-sig') if f.suffix=='.xz' else f.open(encoding='utf-8-sig')) as s:
  rd=csv.reader(s,delimiter='\t'); h=next(rd); ix={k:i for i,k in enumerate(h)}
  assert len(h)==len(ix)
  def idx(k):return ix[k] if k in ix else ix['T121 '+k]
  def auditidx(k):return [i for i,v in enumerate(h) if v==k or v.endswith(' '+k) and v.startswith('T')]
  error=auditidx(e); overs=auditidx('annual public budget overspend')
  assert len(error)==len(overs)==(1 if name=='Main' else 121)
  assert all('T'+str(t)+' '+e in ix for t in range(1,122)) if name!='Main' else True
  cols={k:idx(k) for k in list(next(iter(sample.values())))+metrics+sum(share,[])}
  out={}
  maxover=D(0)
  for r in rd:
   assert len(r)==len(h)
   d={k:D(r[i]) for k,i in cols.items()}
   i=int(d[c]); assert d[c]==i and i not in out
   assert d[sc]==0 and d[b]==D(sample[i][b])
   assert all(D(r[j])==0 for j in error)
   maxover=max(maxover,max(D(r[j]) for j in overs))
   out[i]=d
 assert len(out)==4255 and out.keys()==sample.keys()
 print('AUDIT',name,len(out),Counter(int(r[b]) for r in out.values()),'maxoverspend',maxover,flush=True)
 runs[name]=out
main=runs['Main']; inputs=[k for k in next(iter(sample.values())) if k not in (c,b,sc)]
for name,rs in runs.items():
 assert all(rs[i][k]==main[i][k] for i in main for k in inputs)
def val(r):return tuple(r[k] for k in metrics)
def front(rs,pool):
 best=None; out=[]
 for i in sorted(pool,key=lambda i:val(rs[i])[:2],reverse=True):
  hf=val(rs[i])[:2]
  if best is None or hf[1]>best[1]:best=hf;out.append(i)
  elif hf==best:out.append(i)
 return sorted(out)
def config(r):
 return tuple(tuple((j,r[f'joint search programme participation[{age},{j}]']) for j in ('C01','C02','C03','C04') if r[f'joint search programme selection[{age},{j}]']==1) for age in a)
def shares(r):return tuple(sum(r[k] for k in pair) for pair in share)
for budget in range(1,5):
 pool=[i for i,r in main.items() if r[b]==budget]
 ids=front(main,pool)
 print('BUDGET',budget,'main',ids,'objectives',sorted(set(val(main[i]) for i in ids)),flush=True)
 for name,rs in runs.items():
  if name=='Main':continue
  fs=front(rs,pool)
  assert len(fs)==(12 if budget==1 and name=='Low' else len(ids)) and set(fs)<=set(ids)
  ds=[tuple(x-y for x,y in zip(val(rs[i]),val(main[i]))) for i in ids]
  def sig(rr,i):return (config(rr[i]),shares(rr[i]))
  print(name,'front',fs,'added',sorted(set(fs)-set(ids)),'removed',sorted(set(ids)-set(fs)),'delta_ranges',[(min(x[k] for x in ds),max(x[k] for x in ds)) for k in range(3)],'rep',val(rs[ids[0]]),'maxshare_matched',max(abs(x-y) for i in ids for x,y in zip(shares(rs[i]),shares(main[i]))),flush=True)
  for i in sorted(set(fs)^set(ids)):
   print('changed',i,config(rs[i]),shares(rs[i]),val(rs[i]),val(main[i]),flush=True)
# print age-specific configuration sets and conditional participation combinations
for budget in range(1,5):
 pool=[i for i,r in main.items() if r[b]==budget]
 for name in ('Main','Low'):
  rs=runs[name]; ids=front(rs,pool)
  print(budget,name,[sorted({config(rs[i])[j] for i in ids}) for j in range(5)],shares(rs[ids[0]]))
  if budget==1:print('qjoint',sorted({(config(rs[i])[1][0][1],config(rs[i])[2][0][1]) for i in ids}))
