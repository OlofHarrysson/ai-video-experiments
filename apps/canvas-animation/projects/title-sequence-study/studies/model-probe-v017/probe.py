"""Usage, from the repository root: OPENROUTER_API_KEY=... python3 probe.py STUDY_DIR (needs STUDY_DIR/output-stills)."""
import json,base64,os,sys,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; key=os.environ['OPENROUTER_API_KEY']
pr={k['id']:k['prompt'] for k in json.load(open(S+'/prompts.json'))['keyframes']}
old='data:image/png;base64,'+base64.b64encode(open('apps/canvas-animation/projects/title-sequence-study/studies/art-direction-v012/reference/billions.png','rb').read()).decode()
ref=[{'type':'image_url','image_url':{'url':old}}]
G='openai/gpt-image-2.6-sunburst';N='google/gemini-nano-banana-3'
g={'aspect_ratio':'16:9','quality':'high'};n={'aspect_ratio':'16:9','resolution':'4K'}
orn='Remove all eight letters from this artwork and keep everything else exactly as it is: same framing, position, linework and colours. Complete the guilloche, ribbons and filigree that the letters were hiding, as continuous finished engraving, so the ornament stands alone as a whole piece. No letters, no letter-shaped holes. Transparent background.'
let='Keep only the eight ivory letters of BILLIONS from this artwork, in exactly the same position, size, shape and engraving. Remove every ornament, ribbon, medallion and background line. Each letter is complete with clean smooth outer edges. Transparent background.'
jobs=[('billions-g',G,pr['billions'],g),('billions-n',N,pr['billions'],n),('nine-g',G,pr['nine'],g),('nine-n',N,pr['nine'],n),
('ornament-n',N,orn,{**n,'background':'transparent','input_references':ref}),('letters-n',N,let,{**n,'background':'transparent','input_references':ref}),
('ornament-g',G,orn,{**g,'background':'transparent','input_references':ref}),('letters-g',G,let,{**g,'background':'transparent','input_references':ref})]
def run(j):
    id,m,p,x=j;t=time.time()
    r=urllib.request.Request('https://openrouter.ai/api/v1/images',json.dumps({'model':m,'prompt':p,**x}).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try: d=json.loads(urllib.request.urlopen(r,timeout=560).read())
    except urllib.error.HTTPError as e: print('FAIL',id,e.code,e.read()[:300]);return 0
    open(f'{S}/output-stills/{id}.png','wb').write(base64.b64decode(d['data'][0]['b64_json'])); c=(d.get('usage') or {}).get('cost') or 0
    print('ok',id,c,round(time.time()-t),'s'); return c
print('total',sum(ThreadPoolExecutor(8).map(run,jobs)))
