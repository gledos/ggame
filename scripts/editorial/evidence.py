"""核对条目依据：python3 scripts/editorial/evidence.py 依据.json 快照文本目录 [--qwen]（在工作树根目录运行）
依据是 [{"page": "板块/页面", "text": "条目里的句子", "ev": [["快照名", "摘句"], …]}, …]，存在仓库外。
1. 每句仍在条目里；2. 每条摘句逐字出现在快照文本里；3. 句中的数字都能在摘句里找到；
4. 直角引号里的话（引语）能在摘句里找到；5. --qwen：本机 Qwen 逐句判断有没有说过头（eco 关着时跳过）。"""
import json,os,re,sys,pathlib,subprocess
from concurrent.futures import ThreadPoolExecutor
ev=json.load(open(sys.argv[1])); D=pathlib.Path(sys.argv[2])
sq=lambda x:re.sub(r'[\s\u200b]+','',x)
q=lambda x:re.sub(r'[「」『』“”‘’"\'《》〈〉]','',sq(x))
strip=lambda x:re.sub(r'\[\^[^\]]+\]','',re.sub(r'\]\([^)]*\)','',x)).replace('[','')
bad=0; cache={}
def src(k):
    if k not in cache: cache[k]=sq((D/(k if '.' in k else k+'.txt')).read_text(errors='replace'))
    return cache[k]
def say(e,m):
    global bad; bad+=1; print(f"✗ {e['page']}｜{m}\n    {strip(e['text'])[:90]}")
for e in ev:
    p=pathlib.Path('docs')/(e['page']+'.md'); cur=q(strip(p.read_text()))
    if q(strip(e['text'])) not in cur: say(e,'句子已不在条目里（改过就要更新依据）')
    allq=''.join(x[1] for x in e['ev'])
    for k,t in e['ev']:
        if sq(t) not in src(k): say(e,f'摘句不在快照 {k}：{t[:40]}')
    txt=strip(e['text']); nums=set(re.findall(r'\d+',allq)); nums|={y for n in list(nums) if len(n) in (8,14) for y in (n[:4],n[4:6],n[6:8])}; nums|={n.lstrip('0') for n in nums}
    miss=[n for n in re.findall(r'\d+',txt) if n not in nums]
    if miss: say(e,f'数字没有依据：{miss}')
    for c in re.findall(r'「([^」]{5,})」',txt):
        if q(c) not in q(allq): say(e,f'引语与原文不同：{c[:40]}')
print(f'机器核对：{len(ev)} 句，{sum(len(e["ev"]) for e in ev)} 条摘句，{bad} 处要看')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import eco
if '--qwen' in sys.argv and not eco.enabled(): print(f'Qwen：{eco.OFF}，没有逐句判断，改由子 agent 核对')
elif '--qwen' in sys.argv:
    def ask(e):
        m=('判断【句子】是否完全被【原文摘句】支持。只看有没有编造、夸大、张冠李戴、因果或时间弄错；省略细节、简繁转换、同义改写都算支持。'
           '支持就只答「支持」；否则答「存疑：」加一句理由。\n【句子】'+strip(e['text'])+'\n【原文摘句】\n'+'\n'.join('- '+x[1] for x in e['ev']))
        try: return subprocess.run(['qwen4-ask',m],capture_output=True,text=True,timeout=50).stdout.strip().replace('\n',' ').replace('*','')
        except subprocess.TimeoutExpired: return '超时，没有判断'
    with ThreadPoolExecutor(2) as T: R=list(T.map(ask,ev))
    n=0
    for e,r in zip(ev,R):
        if not r.startswith('支持'): n+=1; print(f"? {e['page']}｜{strip(e['text'])[:70]}\n    {r[:200]}")
    print(f'Qwen：{len(ev)} 句，{n} 句存疑')
