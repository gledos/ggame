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


# j 是 Observable。标题用 mergeMap (ne)，脚注用 switchMap (g)，换页退订时一起清理。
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

function ggFootnotes(root, mount) {
  if (!J("content.footnote.tooltips")) return x;
  return new j(subscriber => {
    const listeners = new AbortController();
    const options = {capture: true, signal: listeners.signal};
    let current = null;
    let dialog = null;
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.target === current && !entry.isIntersecting) select(null);
      }
    });
    function clear() {
      observer.disconnect();
      // 主题退订后仍会淡出 250ms。切换编号、主动关闭或换页时立即移除。
      dialog?.remove();
      dialog = null;
      current?.removeAttribute("aria-controls");
      current?.removeAttribute("aria-haspopup");
      current = null;
    }
    function select(ref) {
      if (ref === current) return;
      clear();
      current = ref;
      if (ref) observer.observe(ref);
      subscriber.next(ref ? mount(ref, node => {
        // 淡出时主题已清除 aria-controls，仍需能找到旧弹窗。
        if (ref !== current) return;
        dialog = node;
        const gap = document.createElement("span");
        gap.className = "gg-footnote-gap";
        node.append(gap);
        document.body.append(node);
      }) : x);
    }
    function start(event) {
      const ref = event.target.closest?.("a.footnote-ref");
      if (ref && root.contains(ref)) select(ref);
    }
    for (const type of ["mouseover", "focus", "touchstart"]) {
      root.addEventListener(type, start, {...options, passive: true});
    }
    document.addEventListener("pointerdown", event => {
      if (!current?.contains(event.target) && !dialog?.contains(event.target)) select(null);
    }, options);
    document.addEventListener("keydown", event => {
      if (event.key !== "Escape" || !current) return;
      if (dialog?.contains(document.activeElement)) current.focus({preventScroll: true});
      select(null);
    }, options);
    // 拖动链接后浏览器不会触发 click，焦点却仍在编号上。
    function release(event) {
      if (event.target.closest?.("a.footnote-ref") === document.activeElement)
        document.activeElement.blur();
    }
    root.addEventListener("dragend", release, options);
    document.addEventListener("mouseup", event => {
      if (current === document.activeElement && !current.contains(event.target)) current.blur();
    }, options);
    select(root.querySelector("a.footnote-ref:is(:hover, :focus)"));
    return () => {
      listeners.abort();
      clear();
    };
  }).pipe(g(preview => preview));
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
         'ggFootnotes(e,(a,append)=>Jr('),
        ('s.next(u),document.body.append(u),()=>u.remove()', 's.next(u),append(u),()=>u.remove()'),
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
