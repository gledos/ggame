"""构建时修正主题的即时换页订阅，并保留图片链接、停用主题灯箱。

升级前后检查 maintaining/升级Zensical.md。不对未知 bundle 套用旧补丁。
"""

import hashlib
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
LIGHTBOX = '...[w(".glightbox",e)].filter(a=>a.length>0).map(a=>uc(a)),'


# zensical-ui 0.0.47。校验整份原始脚本，防止上游修好订阅后重复注册。
UPSTREAM_SHA256 = "3509a7a68b8fb07841ec17b5357503bcb187e90a0af83dd0b75e2ce2a54733d7"
TOC = (
    'let c=de(".md-sidebar--secondary");if(typeof c!="undefined"&&b(document.body,"click").subscribe(l=>'
    '{let u=l.target;if(!c.contains(u)){let f=de(".md-nav__toggle",c);typeof f!="undefined"&&(f.checked=!1)}}),'
)
MEDIA = 'wn(r=>t.addListener(()=>r(t.matches))).pipe(W(t.matches))'


# 两类预览共用主题的挂载函数。j 是 Observable，ne 是 mergeMap，换页退订时一起清理。
# 在捕获阶段挂载，目标上的监听器仍能收到第一次事件。
TOOLTIPS = """
function ggTooltips(root, selector, feature, mount) {
  if (!J(feature)) return x;
  return new j(subscriber => {
    const pending = new Set(w(selector, root));
    if (!pending.size) return subscriber.complete();
    function activate(element) {
      if (pending.delete(element)) subscriber.next(element);
    }
    function start(event) {
      for (let el = event.target; el && el !== root; el = el.parentElement) activate(el);
    }
    for (const el of pending) if (el.matches(":hover, :focus-within")) activate(el);
    const events = ["mouseover", "focus", "touchstart"];
    for (const type of events) root.addEventListener(type, start, {capture: true, passive: true});
    return () => {
      for (const type of events) root.removeEventListener(type, start, true);
    };
  }).pipe(ne(mount));
}
"""


def patch_theme(text: str) -> str:
    hint = "请按 maintaining/升级Zensical.md核查 scripts/theme_vendor.py"
    if hashlib.sha256(text.encode()).hexdigest() != UPSTREAM_SHA256:
        raise SystemExit(f"主题脚本已变化，未应用本地补丁。{hint}")
    for before, after in (
        (LIGHTBOX, ""),
        # 刷新已还原左栏时跳过第一次居中，后续挂载照常处理。
        ('f.scrollTo({top:p-d/2})',
         'f.hasAttribute("data-gg-restored")?f.removeAttribute("data-gg-restored"):f.scrollTo({top:p-d/2})'),
        # 正文链接使用 ~，站点地图写成 %7E。只在导航查找表里给同一地址增加别名。
        ('r.set(`${l[0]}`,l);',
         'r.set(`${l[0]}`,l);if(l[0].href.includes("%7E"))r.set(l[0].href.replace(/%7E/g,"~"),l);'),
        ("function xc(e,t){", TOOLTIPS + "function xc(e,t){"),
        ('...w("[title]:not([data-preview])",e).filter(()=>J("content.tooltips")).map(a=>rt(',
         'ggTooltips(e,"[title]:not([data-preview])","content.tooltips",a=>rt('),
        ('...w(".footnote-ref",e).filter(()=>J("content.footnote.tooltips")).map(a=>Jr(',
         'ggTooltips(e,".footnote-ref","content.footnote.tooltips",a=>Jr('),
        # 长表页由 image_layout.py 提前生成同样的滚动容器，换页时也不能再套一层。
        ('w("table:not([class])",e).map(a=>bc(a))',
         'w("table:not([class]):not(.md-typeset__table > table)",e).map(a=>bc(a))'),
        # 点击目录外关闭只需在 docs/js/toc.js 绑定一次，不能在每次换页捕获旧侧栏。
        (TOC, "if("),
        # 用主题现有的 fromEvent 和 map，退订时自动移除 change 监听器，仍发送初始值。
        (MEDIA, 'b(t,"change").pipe(m(()=>t.matches),W(t.matches))'),
    ):
        if text.count(before) != 1:
            raise SystemExit(f"主题补丁匹配数量异常。{hint}")
        text = text.replace(before, after)
    return text


def main() -> None:
    bundles = list((SITE / "assets" / "javascripts").glob("bundle.*.min.js"))
    if len(bundles) != 1:
        raise SystemExit(f"应该只有一个主题脚本 bundle.*.min.js，找到 {len(bundles)} 个")
    bundle = bundles[0]
    text = patch_theme(bundle.read_text(encoding="utf-8"))

    name = f"bundle.{hashlib.sha256(text.encode()).hexdigest()[:8]}.min.js"
    bundle.with_name(name).write_text(text, encoding="utf-8")
    pages = 0
    for page in SITE.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        if bundle.name in html:
            page.write_text(html.replace(bundle.name, name), encoding="utf-8")
            pages += 1
    if not pages:
        raise SystemExit(f"没有页面引用 {bundle.name}")
    bundle.unlink()
    print(f"theme_vendor：修正换页订阅、停用主题灯箱，{pages} 页")


if __name__ == "__main__":
    main()
