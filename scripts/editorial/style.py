"""查固定写法（日期、「大陆」、脚注、开头字段等）。在工作树根目录运行：

python3 scripts/editorial/style.py 起点提交              查和起点不同的条目
python3 scripts/editorial/style.py 起点提交 板块/页面 …   只查这几页

小标题的日期也查旧行，其余写法只查新行。「错」要改完，退出码 1；「看」要人判断，不算错。
引文、来源标题、「」《》里的字不查用词。规则的原文在 docs/mkdocs/，改规则时一起改这里。
"""
import collections,glob,os,re,subprocess,sys
g=lambda *a:subprocess.run(['git','-c','core.quotepath=off',*a],capture_output=True,text=True).stdout
if len(sys.argv)<2: sys.exit(__doc__)
BASE=g('rev-parse','--verify','-q',sys.argv[1]+'^{commit}').strip()
if not BASE: sys.exit('找不到起点提交 '+sys.argv[1])
if sys.argv[2:]:
    P=['docs/'+re.sub(r'^docs/|\.md$','',a)+'.md' for a in sys.argv[2:]]
    for p in P: assert os.path.exists(p),'没有这个文件 '+p
else: P=sorted({l for l in (g('diff','--name-only','--diff-filter=d',BASE,'--','docs')+g('ls-files','-o','--exclude-standard','--','docs')).splitlines() if l.endswith('.md') and not re.match(r'docs/(mkdocs|allowlist)/',l)})
FM=lambda t:re.match(r'---\n(.*?)\n---\n',t,re.S)
desc=lambda t:(re.search(r'^description:\s*"?(.*?)"?\s*$',FM(t)[1],re.M) or [0,''])[1] if FM(t) else ''
ALL=collections.defaultdict(list)
for f in glob.glob('docs/**/*.md',recursive=True):
    d=desc(open(f,encoding='utf-8').read(6000))
    if d: ALL[d].append(f)
D=r'20\d\d-\d\d-\d\d'
def own(l):   # 去掉引文、标题、链接、代码，剩下自己的叙述
    l=re.sub(r'^(#+ .*?) *\{:? ?[#d.][^}]*\}\s*$',r'\1',l)   # 小标题的锚点和属性不算正文
    l=re.sub(r'`[^`]*`|!\[[^\]]*\]\([^)]*\)|\[[^\]^][^\]]*\]\([^)]*\)(\{[^}]*\})?|\[\^[^\]]+\]|<[^>]+>','',l)
    for a in ('「[^「」]*」','《[^《》]*》','“[^”]*”','〈[^〈〉]*〉'): l=re.sub(a,'',l)
    return l
FIELDS=set('状态 导演 季数 集数 片长 原作 主演 编剧 制作人 出品 作词 作曲 唱片公司 乐队 团体 电脑版 桌面平台 主机平台 手机平台 YouTube频道 Steam DLsite itch Epic GOG AppStore GooglePlay 停运 发售日 发行日 运营日 官方网站 刊号 国内刊号'.split())
for l in open('docs/mkdocs/元数据侧边栏.md',encoding='utf-8'):
    if l.startswith('| ') and l.count('、')>3: FIELDS|={re.sub(r'（.*?）|\*| ','',x) for x in re.split(r'、|或(?=上映)',re.sub(r'（[^）]*）','',l.split('|')[2]))}
CN=r'中国(?!人民|共产|政府|移动|联通|电信|国家|国际|国防|国务|中央|社会|互联|网络|新闻|数字|青年|演出|音像|音数|版权|作家|电影|动画|游戏产业|文|银行|日报|台湾网|曲艺|曲协)'
def date_spacing(E,n,l,o):
    if re.search(r'(?<!\d)(19|20)\d\d年(?![\d度]| 年[初底])|(?<![\d年～])\d{1,2}月(?![\d球饼])(?!\d)(?! ?(上旬|中旬|下旬|月初|月底|初|底|末|左右|之前|前|后))(?!～)|(?<![\d月～])\d{1,2}日(?! ?(上午|下午|晚|凌晨|早|中午|左右|之前|前|后))(?!～)',o): E(n,'单独的年、月、日加空格：2026 年、12 月、10 日',l)
    if re.search(r'\d月(上旬|中旬|下旬|末|左右)',o): E(n,'日期后空一格，如「10月 下旬」',l)
    if re.search(r'\d月 ?[初底](?=$|[\s，。；、：！？）])|\d年 [初底](?=$|[\s，。；、：！？）])',o): E(n,'写完整的「月初」「月底」「年初」「年底」，如「2022年1月 月初」',l)
def fmt(E,see,n,l,o):   # 正文、信息框以外的新规则
    if re.search(r'!\[[^\]]*\]\([^)\s]+ "',l): E(n,'图片不写标题，来源放 data-footnote',l)
    if re.search(r'<(iframe|audio)\b',l): E(n,'视频、音频写法见 图片和媒体.md',l)
    if re.search(r'\]\(<?/(?!/)[^)]*\.md',l): E(n,'站内链接用相对路径',l)
    if re.match(r'(> )?(\+ {1,2}|\+ {4,}|[-*] +)\S',l): E(n,'无序列表写「+   」',l)
    x=re.sub(r'`[^`]*`','',l)
    if re.search(r'(\[\^[^\]]+\])(?=[\u4e00-\u9fff「《『\w])',x): E(n,'脚注标签后面有文字要空一格',l)
    if re.search(r'\[\^[^\]]+\][。，；]',x): E(n,'脚注标签放在标点后面',l)
    if re.search('[“”]',o): E(n,'自己写的句子用直角引号「」',l)
    date_spacing(E,n,l,o)
    if re.search(CN,o): see(n,'写「大陆」，国名和机构名除外',l)
    if '谣言' in o: see(n,'用「流言」「传闻」',l)
    if re.search(r'没有说明原因|没有回应|没有解释|具体\S{0,4}(不明|未知)',o): see(n,'原因显而易见就直接写，看不出来就不写',l)
    if re.search(r'截至|(19|20)\d\d年\d+月\d+日，.*(搜不到|找不到)',o): see(n,'搜不搜得到，日期放脚注；会变的数字才写「截至」',l)
    if re.search(r'《[A-Za-z][A-Za-z0-9 :\'!.,-]+》',re.sub(r'\[[^\]]*\]\([^)]*\)','',l)): see(n,'英文作品名用斜体',l)
bad=0
for p in P:
    t=open(p,encoding='utf-8').read(); old=set(g('show',f'{BASE}:{p}').splitlines()); E=[]; L=[]
    err=lambda n,w,l:E.append((n,w,l)); see=lambda n,w,l:L.append((n,w,l))
    m=FM(t)
    for k in ('title','description','date','dateCreated'):
        if not m or not re.search(rf'^{k}:\s*\S',m[1],re.M): err(1,'开头缺 '+k,'')
    d=desc(t)
    if len(ALL.get(d,[]))>1: err(1,'description 和别的页相同',' '.join(x for x in ALL[d] if x!=p))
    if re.search(r'国内',own(d)) and not any('description:' in l and d in l for l in old): err(1,'写「大陆」，不写「国内」','description：'+d)
    newfm=m and [l for l in m[1].splitlines() if l not in old] or []
    if any(l.startswith('description:') for l in newfm):
        if re.search(r'\d{4} 年 ?\d{1,2} ?月|\d{4}年 \d|\d{1,2} 月 ?\d{1,2} ?日',own(d)): err(1,'摘要的日期和正文一样连写：2021年9月22日','description：'+d)
        date_spacing(err,1,'description：'+d,own(d))
        if not 60<=len(d)<=110: see(1,f'摘要 {len(d)} 字，一般 60～110 字','')
    for l in newfm:
        if re.match('(published|editor|特殊标签标记):',l): err(1,'旧字段不写',l)
    tg=re.findall(r'^\s*- (.+)$',(re.search(r'^tags:((?:\n\s*- .*)+)',m[1],re.M) or [0,''])[1],re.M) if m else []
    if len(tg)>5: see(1,'标签最多 5 个','、'.join(tg))
    for x in tg:
        if x!=x.lower() and not any(x in l for l in old): err(1,'标签用小写',x)
    text=re.sub(r'<!--.*?-->',lambda x:re.sub(r'[^\n]','',x[0]),t,flags=re.S); head=len(m[0].splitlines()) if m else 0
    defs=re.findall(r'^\[\^([^\]]+)\]:',text,re.M); body=re.sub(r'^\[\^[^\]]+\]:','',text,flags=re.M)
    code=re.sub(r'^([ >]*)(`{3,}|~{3,}).*?^[ >]*\2[`~]*[ \t]*$|(`+)(?!`).+?(?<!`)\3(?!`)','',body,flags=re.S|re.M)   # 代码里的 [^;] 不是脚注
    used=set(re.findall(r'\[\^([^\]]+)\]',code))|set(re.findall(r'data-footnote="([^"]+)"',body))
    for x in sorted(used-set(defs)): err(0,'脚注没有定义',f'[^{x}]')
    for x in sorted({x for x in defs if defs.count(x)>1}): err(0,'脚注定义了两次',f'[^{x}]')
    for x in sorted(set(defs)-used): see(0,'脚注没有用到',f'[^{x}]')
    film=bool(re.search(r'电影|动画|电视剧|剧集',m[1] if m else ''))
    box=quote=code=False; callout=''; prev=''; day=''
    for n,l in enumerate(text.splitlines(),1):
        if n<=head: continue
        if re.match(r'\s*(> ?)?```',l): code=not code
        if 'class="infobox"' in l: box=True
        elif '</div>' in l: box=False
        q=l.startswith('>')
        if q and not prev.startswith('>'):
            c=re.match(r'>\s*\[!(\w+)',l); callout=c[1] if c else ''
            if l not in old and not code:
                if l.startswith('> [!context]+'): err(n,'背景说明写 [!context]-',l)
                w=re.match(r'> \[!context\][+-]? *背景说明：(.*)',l)
                if w and len(w[1])>8: err(n,'背景说明的词不超过 8 个字',l)
                if callout=='quote' and '[^' not in l: see(n,'引文的标题后面跟脚注',l)
            if not c and l not in old and not code: see(n,'引文用提示框 > [!quote]，不用原生引用',l)
        if not q: callout=''
        prev=l
        if not code and l in old and re.match(r'#{2,6} +',l):
            date_spacing(err,n,l,own(l))
        if box and (r:=re.match(r'> ?\| *([^|]*?) *\|[ <.=:wx\-A-Z+(]*(\d{4}(?:-\d\d){0,2})?',l)):   # 时间线：下一项的日期比上一项早
            last,day=('' if r[1] else day),r[2] or ''
            if last and day and l not in old and day[:len(last)]<last[:len(day)]: see(n,'时间线的日期倒序，确认顺序',l)
        if code or l in old or not l.strip(): continue
        if '.jxl#only-' in l: err(n,'JXL 不能用 #only-light，改用 .only-light',l)
        if film and re.search(r'youtu\.?be|data-youtube',l) and not l.startswith('[^') and ('.gg-play' in l or 'iframe' in l or 'data-youtube' in l): see(n,'YouTube 视频：商业电影、动画不放预告片',l)
        if l.startswith('[^'):
            if re.search(r'） +附言',l): err(n,'「附言：」前不空格',l)
            if '参照' not in l and 'ISBN' not in l and not re.search(r'出版社, \d{4}',l): see(n,'脚注没有参照日期',l)
            continue
        r=re.match(r'> ?\| ?([^|]+?) ?\|(.*)\|\s*$',l)
        if r and box:
            k,v=r[1].strip('* '),r[2]
            if k and not re.match('[-: ]+$',k) and k.replace(' ','') not in FIELDS: see(n,'字段表里没有这个字段，确认有必要',l)
            if ':material-apple: iOS' in v: err(n,'iOS 图标写 :material-apple-ios:',l)
            if re.search(r'\]\(<?/(?!/)[^)]*\.md',v): err(n,'站内链接用相对路径',l)
            if '国内' in k and k!='国内刊号': err(n,'信息框字段写「大陆…」，不写「国内…」',l)
            if re.search(r'\d{4} ?年 ?\d{1,2} ?月(?!底|初|末)',own(v)): err(n,'信息框日期写 2020-01-20、2020-01',l)
            if '状态' in k:
                if re.search(rf'（{D}）',v): err(n,'查询日期放脚注',l)
                if len(re.findall(r'哔哩哔哩|爱奇艺|优酷|腾讯视频',v))>3 and re.search('没有|搜不到',v): see(n,'状态写短，查过的平台放脚注',l)
            if '国内' in own(v): err(n,'写「大陆」，不写「国内」',l)
            continue
        if callout=='abstract' and re.search(r'\]\(<?/(?!/)[^)]*\.md',l): err(n,'站内链接用相对路径',l)
        if q and callout in ('quote','abstract',''): continue   # 相关链接按脚注格式写，不查正文用词
        o=own(l)
        fmt(err,see,n,l,o)
        if re.match(r'# ',l): err(n,'正文不写一级标题',l)
        if '国内' in o and '国内刊号' not in o: err(n,'写「大陆」，不写「国内」',l)
        if re.search(rf'（{D}）|实测|(查询|搜索|检索)时[，,]|日 ?(查询|实测)',o): err(n,'查询日期、实测放脚注',l)
        if re.search(r'\d{4} 年 ?\d{1,2} ?月|\d{4}年 \d{1,2} ?月|\d{4} ?年 ?\d{1,2} 月|月 \d{1,2} ?日|月\d{1,2} 日',o): err(n,'正文日期连写：2021年9月22日',l)
        if re.search(rf'(?<![\w/.-]){D}(?![\w/.-])',o) and not l.lstrip('> ').startswith('|'): err(n,'正文日期写 2021年9月22日',l)
        if '帐号' in o: err(n,'写「账号」',l)
        if re.search(r'没有官方通报|没有公布原因|原因(未知|不明)|未说明原因',o): see(n,'原因显而易见就直接写',l)
        if re.search(r'笔者|我们|(?<!自)我(?!国)',o): see(n,'不用人称代词',l)
        if re.search(r'据说|网传|流传',o): see(n,'追到原始出处了吗',l)
    if E or L:
        print('##',p[5:-3])
        for tag,x in (('错',E),('看',L)):
            for n,w,l in sorted(x,key=lambda y:y[0]): print(f'  {tag} {n or "-"}：{w}　{re.sub(chr(9)," ",l.strip())[:90]}')
    bad+=len(E)
print(f'查了 {len(P)} 页（基线 {BASE[:8]}），错 {bad} 处'+('，改完再交稿' if bad else ''))
sys.exit(bad>0)
