"""构建时按需挂载标题提示和脚注预览，并保留图片链接、停用主题灯箱。

升级前后检查 maintaining/升级Zensical.md。不对未知 bundle 套用旧补丁。
"""

import hashlib

from .site import BuildError

# zensical-ui 0.0.48。校验整份原始脚本，升级时逐项核对补丁。
UPSTREAM_SHA256 = "7ed7bb52e87859b71be882abdf96150e860bb2171d37d3a147a5b5c97a9b1f83"


# 升级时核对函数定义，同一短名可能改指别的函数。
# j 是 Observable，oe 是 mergeMap（同时挂载多个标题），g 是 switchMap（只保留当前脚注）。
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
  }).pipe(oe(mount));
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
# 名称、上游片段、替换内容。按顺序应用，脚注弹窗依赖前面插入的挂载函数。
PATCHES = (
    ("停用主题灯箱", '...[w(".glightbox",e)].filter(a=>a.length>0).map(a=>uc(a)),', ""),
    # 刷新已还原左栏时跳过第一次居中，后续挂载照常处理。
    ("刷新后保留左栏位置",
     'f.scrollTo({top:p-d/2})',
     'f.hasAttribute("data-gg-restored")?f.removeAttribute("data-gg-restored"):f.scrollTo({top:p-d/2})'),
    ("插入提示挂载函数",
     "function xc(e,t){", TOOLTIPS + "function xc(e,t){"),
    ("按需挂载标题提示",
     '...w("[title]:not([data-preview])",e).filter(()=>J("content.tooltips")).map(a=>rt(',
     'ggTooltips(e,"[title]:not([data-preview])","content.tooltips",a=>rt('),
    ("按需挂载脚注预览",
     '...w(".footnote-ref",e).filter(()=>J("content.footnote.tooltips")).map(a=>Jr(',
     'ggFootnotes(e,(a,append)=>Jr('),
    ("接管脚注弹窗的插入",
     's.next(u),document.body.append(u),()=>u.remove()', 's.next(u),append(u),()=>u.remove()'),
    # 长表页由 image_layout.py 提前生成同样的滚动容器，换页时也不能再套一层。
    ("跳过已包装的长表",
     'w("table:not([class])",e).map(a=>bc(a))',
     'w("table:not([class]):not(.md-typeset__table > table)",e).map(a=>bc(a))'),
)


def patch_theme(text: str) -> str:
    hint = "请按 maintaining/升级Zensical.md 核查 scripts/sitebuild/theme_vendor.py"
    if hashlib.sha256(text.encode()).hexdigest() != UPSTREAM_SHA256:
        raise BuildError(f"主题脚本已变化，未应用本地补丁。{hint}")
    for name, before, after in PATCHES:
        count = text.count(before)
        if count != 1:
            raise BuildError(f"主题补丁「{name}」应匹配 1 处，实际匹配 {count} 处。{hint}")
        text = text.replace(before, after)
    return text


def run(site):
    bundles = list((site.root / "assets" / "javascripts").glob("bundle.*.min.js"))
    if len(bundles) != 1:
        raise BuildError(f"应该只有一个主题脚本 bundle.*.min.js，找到 {len(bundles)} 个")
    bundle = bundles[0]
    text = patch_theme(bundle.read_text(encoding="utf-8"))

    name = f"bundle.{hashlib.sha256(text.encode()).hexdigest()[:8]}.min.js"
    bundle.with_name(name).write_text(text, encoding="utf-8")
    pages = 0
    for page in site:
        if bundle.name in page.html:
            page.html = page.html.replace(bundle.name, name)
            pages += 1
    if not pages:
        raise BuildError(f"没有页面引用 {bundle.name}")
    bundle.unlink()
    return f"按需挂载提示和脚注预览、停用主题灯箱，{pages} 页"
