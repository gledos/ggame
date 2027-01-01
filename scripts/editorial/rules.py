"""打印写条目要用的规则（在工作树根目录运行）。原文在 docs/mkdocs/，这里只挑选和压缩。

python3 scripts/editorial/rules.py 影视      写作规范、脚注常用部分和信息框（只印这一类的字段）
                                             类型：游戏 公司 网站 软件 人物 影视 书籍 音乐 播客 法规
python3 scripts/editorial/rules.py --轻改    改错字、链接、格式时够用的部分
python3 scripts/editorial/rules.py --新建    标题和文件名、开头字段、草稿、分类首页
python3 scripts/editorial/rules.py --脚注    脚注格式全页
python3 scripts/editorial/rules.py --媒体    选标志和封面，图片、视频、音频的写法
python3 scripts/editorial/rules.py --字数    必读的篇幅，超过上限时退出码为 1

类型和 --轻改、--新建、--脚注、--媒体 可以写在一起，依次印出来，例如 rules.py 软件 --新建 --媒体。
"""
import os,re,sys
D='docs/mkdocs/'; A=sys.argv[1:]
def secs(f):
    """按二、三级标题切开，代码块里的 # 不算标题"""
    r=[]; code=False
    for l in open(f,encoding='utf-8').read().split('\n'):
        if re.match(r'\s*(> ?)?```',l): code=not code
        if not code and re.match(r'#{2,3} ',l): r.append([l.lstrip('# ').strip(),[]])
        if r: r[-1][1].append(l)
    return [(t,'\n'.join(b).rstrip()) for t,b in r]
def pick(f,keep=None,skip=()):
    S=secs(f); T=[t for t,_ in S]
    for t in [*(keep or ()),*skip]: assert t in T,(f+' 改了标题',t)
    return [p for t,p in S if (t in keep if keep else t not in skip)]
def out(x):   # 压掉表格里对齐用的空格和横线
    print(re.sub(r'(?m)^(> )?\|.*$',lambda m:re.sub(r'-{4,}','---',re.sub(r' {2,}',' ',m[0])),'\n\n'.join(x)))
KINDS='游戏 公司 网站 软件 人物 影视 书籍 音乐 播客 法规'.split()
FLAGS='--轻改 --新建 --脚注 --媒体'.split()
kinds=[a for a in A if not a.startswith('-')]
if bad:=[a for a in A if a.startswith('-') and a not in (*FLAGS,'--字数')]+[k for k in kinds if k not in KINDS]+kinds[1:]: sys.exit('不认识，或多写了：'+' '.join(bad)+'\n\n'+__doc__)
if '--字数' in A and len(A)>1: sys.exit('--字数 要单独用')
LIMIT={'.github/LIA-WORKFLOW.md':7000,'.github/LIA-ARCHIVE.md':7500,'AGENTS.md':2000,'按类型打印的规则':17000}   # 字符数；要超过时先合并、删旧的
if '--字数' in A:
    import subprocess
    size={f:len(open(f,encoding='utf-8').read()) for f in LIMIT if f.endswith('.md')}
    size['按类型打印的规则']=max(len(subprocess.run([sys.executable,__file__,k],capture_output=True,text=True,check=True).stdout) for k in KINDS)
    for k,v in size.items(): print(f'{k}　{v}／{LIMIT[k]} 字'+('　超过上限' if v>LIMIT[k] else ''))
    sys.exit(any(v>LIMIT[k] for k,v in size.items()))
BOX=D+'元数据侧边栏.md'; SK={'简介','图片'}
def extras():   # 各个 -- 选项，按固定顺序印
    if '--轻改' in A: out(pick(D+'写作规范.md',('通用','日期','标点和 Markdown','链接','更新时间'))+pick(D+'脚注格式.md',('脚注标签的位置',)))
    if '--新建' in A: out(pick(D+'新建页面.md',skip=('简介',)))
    if '--脚注' in A: out(pick(D+'脚注格式.md'))
    if '--媒体' in A: out(pick(BOX,('图片',))+pick(D+'图片和媒体.md',skip=('简介',)))
if A and not kinds: extras(); sys.exit()
kind=kinds[0] if kinds else ''
rows=[l for l in open(BOX,encoding='utf-8') if l.startswith('| ') and '名称、' in l or re.match(r'\| (书籍|法规)',l)]
if kind:
    assert any(l.split('|')[1].find(kind)>=0 for l in rows),('没有这个类型',kind)
    if kind not in ('影视','动画','音乐','播客'): SK|={'播放入口'}
    if kind not in ('网站','平台'): SK|={'GFW 状态'}
B='\n\n'.join(pick(BOX,skip=SK))
if kind: B=''.join(l for l in B.splitlines(True) if l not in rows or kind in l.split('|')[1])
out(pick(D+'写作规范.md',skip=('简介','新建页面'))+pick(D+'脚注格式.md',('脚注标签的位置','搜索和实测'))+['# 信息框\n\n'+B]+(pick(D+'平台和商店.md',skip=('简介',)) if kind in ('','游戏','软件') else []))
extras()
rest=[t for f,t in (('--新建','新建条目看 --新建'),('--媒体','要放图片、视频、音频时看 --媒体'),('--脚注','脚注细则看 --脚注')) if f not in A]+([] if kind else ['加条目类型可以少印信息框'])
if rest: print('\n（没有印：'+'，'.join(rest)+'）')
