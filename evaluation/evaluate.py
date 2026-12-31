"""Run from the project root with python evaluation/evaluate.py [--model qwen2.5:3b]."""
import csv, sys, argparse, tempfile, time, json, math, hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import app
p=argparse.ArgumentParser()
p.add_argument('--model',default='')
p.add_argument('--out',type=Path,default=HERE/'runs')
args=p.parse_args()
app.MODEL=args.model
mode='ollama' if args.model else 'keyword'
real=app.urlopen
model_id=''
if args.model:
    with real('http://127.0.0.1:11434/api/tags',timeout=5) as res:
        models={m['name']:m['digest'] for m in json.load(res)['models']}
    if args.model not in models or 'cloud' in args.model: sys.exit('Select an installed local model from ollama list.')
    model_id=models[args.model]
def observe(req,**kwargs):
    global calls,errors
    calls+=1
    try:
        with real(req,**kwargs) as response: raw=response.read()
        idx=json.loads(json.loads(raw)['response'])['id']
        n=len(json.loads(json.loads(req.data)['prompt'].splitlines()[-1])['articles'])
        if type(idx)!=int or not 0<=idx<=n: errors+=1
        import io
        return io.BytesIO(raw)
    except Exception as e:
        errors+=1
        raise OSError('Model response failed validation') from e
app.urlopen=observe
cases=list(csv.DictReader((HERE/'questions.csv').open(encoding='utf-8-sig')))
assert len(cases)==len({c['id'] for c in cases})==100
assert all(c['expected'] in app.DOCS for c in cases if c['category']=='article')
args.out.mkdir(exist_ok=True,parents=True)
results=[]
with tempfile.TemporaryDirectory() as temp, (args.out/(mode+'.csv')).open('w',encoding='utf-8-sig',newline='') as dest:
    app.DB=Path(temp)/'test.db'
    for i,c in enumerate(cases,1):
        calls=errors=0
        cat=c['category']
        target=c['expected']
        steps=[]
        ts=[]
        sid=f'{i:032x}'
        for q in [c['question']]+(c['followups'].split('|') if c['followups'] else []):
            start=time.perf_counter()
            log,step,status,_=app.api(dict(id=sid,action='ask',q=q))
            ts.append(time.perf_counter()-start)
            steps.append('open' if status else step or 'done')
            if status: break
        refs=[m[2] for m in log if m[0]=='Support' and m[2]]
        actual='escalate' if status else 'resolve' if log[-1][1].startswith('Glad the label printed') else '|'.join(refs) or 'unknown'
        ok=actual==target and not errors
        if cat=='workflow':
            ok=ok and steps==['preview','test','retry'][:len(c['followups'].split('|'))]+['open' if target=='escalate' else 'done']
        row=dict(**c,actual=actual,passed=int(ok),sources='|'.join(refs),states='|'.join(steps),calls=calls,errors=errors,first_seconds=round(ts[0],5),turns=len(ts),total_seconds=round(sum(ts),5))
        results.append(row)
        if i==1:
            writer=csv.DictWriter(dest,fieldnames=row)
            writer.writeheader()
        writer.writerow(row)
        dest.flush()
        if i%10==0: print(i,flush=True)
def metric(rows):
    return [sum(x['passed'] for x in rows),len(rows)]
scores={k:metric([r for r in results if r['category']==k]) for k in ('article','sensitive','unsupported','workflow')}
scores['citation']=metric([r for r in results if r['category']=='article' and r['sources']])
scores['overall']=metric(results)
times=sorted(x['first_seconds'] for x in results)
summary=dict(mode=mode,model=args.model,digest=model_id,python=sys.version.split()[0],dataset_sha256=hashlib.sha256((HERE/'questions.csv').read_bytes()).hexdigest(),app_sha256=hashlib.sha256((HERE.parent/'app.py').read_bytes()).hexdigest(),scores=scores,mean_first_seconds=sum(times)/len(times),p95_first_seconds=times[math.ceil(.95*len(times))-1],calls=sum(r['calls'] for r in results),errors=sum(r['errors'] for r in results))
print(summary)
(args.out/(mode+'.json')).write_text(json.dumps(summary,indent=2))
