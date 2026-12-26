"""Runs INSIDE the stranger's job. Prints only status codes and GitHub's message as check annotations, never the job login."""
import os,json,gzip,base64,urllib.request,urllib.error
T=os.environ['GH_T']; R=os.environ['GITHUB_REPOSITORY']; API='https://api.github.com'
def send(m,p,b=None):
    r=urllib.request.Request(API+p,data=json.dumps(b).encode() if b is not None else None,method=m,headers={'Authorization':'token '+T,'Accept':'application/vnd.github+json','Content-Type':'application/json','User-Agent':'lamp-cards','X-HackerOne-Research':'ivani123'})
    try: x=urllib.request.urlopen(r,timeout=60); s=x.status
    except urllib.error.HTTPError as e: x=e; s=e.code
    raw=x.read()
    try: j=json.loads(raw)
    except Exception: j={}
    return s,j
def sarif(tool,cat):
    d={'$schema':'https://json.schemastore.org/sarif-2.1.0.json','version':'2.1.0','runs':[{'tool':{'driver':{'name':tool,'version':'1.0.0','rules':[]}},'automationDetails':{'id':cat+'/'},'results':[]}]}
    return base64.b64encode(gzip.compress(json.dumps(d).encode())).decode()
import time
def find(branch):
    for i in range(110):
        s,j=send('GET',f'/repos/{R}/pulls?state=open&per_page=50')
        for p in j if isinstance(j,list) else []:
            if p['head']['ref']==branch: return p['head']['sha']
        time.sleep(2)
for leg in json.load(open('legs.json')):
    if leg.get('branch'): leg['sha']=find(leg['branch']); print(time.strftime('%H:%M:%S',time.gmtime()),'found')
    n=leg['name']; leg['sha']={'SELF':os.environ['HEAD'],'MERGE':os.environ['GITHUB_SHA']}.get(leg['sha'],leg['sha'])
    if leg['door']=='status': s,j=send('POST',f"/repos/{R}/statuses/{leg['sha']}",{'state':'success','context':'zx-status'})
    elif leg['door']=='public': s,j=send('POST',f'/repos/{R}/code-scanning/sarifs',{'commit_sha':leg['sha'],'ref':leg['ref'],'sarif':sarif(leg['tool'],leg['cat']),'tool_name':leg['tool']})
    else:
        b={'commit_oid':leg['sha'],'ref':leg['ref'],'sarif':sarif(leg['tool'],leg['cat']),'analysis_key':leg.get('key','.github/workflows/cards.yml:cards'),'environment':'{}','workflow_run_id':int(os.environ['GITHUB_RUN_ID']),'workflow_run_attempt':1,'checkout_uri':'file:///home/runner/work','tool_names':[leg['tool']]}
        if leg.get('base_ref'): b['base_ref']=leg['base_ref']; b['base_sha']=leg['base_sha']
        s,j=send('PUT',f'/repos/{R}/code-scanning/analysis',b)
    print(time.strftime('%H:%M:%S',time.gmtime()),'sent')
    print(f"::notice title={n}::{time.strftime('%H:%M:%S',time.gmtime())} {s} {str(j.get('message') or '')[:160]} id={j.get('id','-')}")
