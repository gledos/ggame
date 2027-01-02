"""在本机 Chrome 回归换页和窄屏抽屉。"""
import subprocess
import sys
from pathlib import Path


def check_drawer(browser, base):
    """窄屏抽屉：焦点进出、背后内容停用、换页后收起。"""
    from playwright.sync_api import expect

    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    errors = []
    page.on("pageerror", errors.append)
    with page.expect_response("**/sitemap.xml") as sitemap:
        page.goto(base + "game/防沉迷系统.html")
    sitemap.value.finished()
    opener = page.locator(".md-header__button:is([for=__drawer], [data-md-component=drawer])")
    drawer = page.locator(".md-sidebar--primary")
    behind = [page.locator(selector) for selector in (".md-header", ".md-content", ".md-footer")]

    def expect_state(is_open):
        expect(opener).to_have_attribute("aria-expanded", str(is_open).lower())
        expect(drawer).to_have_js_property("inert", not is_open)
        for part in behind:
            expect(part).to_have_js_property("inert", is_open)
        if is_open:
            expect(drawer.locator("a[href]").first).to_be_focused()

    expect_state(False)
    for key in ("Enter", "Space"):
        opener.focus()
        page.keyboard.press(key)
        expect_state(True)
        page.keyboard.press("Escape")
        expect_state(False)
        expect(opener).to_be_focused()
    opener.click()
    expect_state(True)
    page.mouse.click(380, 600)  # 抽屉外的遮罩
    expect_state(False)
    page.evaluate("window.sameDocument = true")
    opener.click()
    link = drawer.locator('a.md-nav__link[href*="/game/"]:not([href$="index.html"], .md-nav__link--active):visible').first
    target = link.evaluate("el => el.href")
    link.click()
    page.wait_for_url(target)
    assert page.evaluate("window.sameDocument"), "抽屉里的链接触发了整页加载"
    expect_state(False)

    # 窄屏加载、拉宽再换页。新左栏应按现在的宽度启用，不能沿用初始值。
    page.set_viewport_size({"width": 1440, "height": 900})
    expect(drawer).to_have_js_property("inert", False)
    page.go_back()
    expect(page.locator("article h1")).to_contain_text("防沉迷系统")
    expect(drawer).to_have_js_property("inert", False)
    page.set_viewport_size({"width": 390, "height": 844})
    expect_state(False)

    # 主题在点击外部时直接取消勾选，目录按钮的读屏状态也应同步。
    toc = page.locator(".md-sidebar--secondary .md-sidebar-button")
    toc.press("Space")
    expect(toc).to_have_attribute("aria-expanded", "true")
    page.locator("article h1").click()
    expect(toc).to_have_attribute("aria-expanded", "false")
    toc.press("Enter")
    expect(toc).to_have_attribute("aria-expanded", "true")
    page.keyboard.press("Escape")
    expect(toc).to_have_attribute("aria-expanded", "false")
    expect(toc).to_be_focused()
    assert not errors, errors
    page.close()


def check_search_navigation(browser, base):
    """搜索结果已改地址，分别模拟请求挂起、响应缺正文和正常慢加载。"""
    from playwright.sync_api import expect

    target = base + "game/Minecraft.html"
    for case in ("timeout", "missing", "slow"):
        page = browser.new_page()
        page.clock.install()
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        pending = []
        reloads = []

        def intercept(route):
            if route.request.resource_type == "xhr":
                pending.append(route)
            else:
                if route.request.resource_type == "document":
                    reloads.append(route.request.url)
                route.continue_()

        page.route(target, intercept)
        with page.expect_response("**/sitemap.xml") as sitemap:
            page.goto(base)
        sitemap.value.finished()
        page.keyboard.press("/")
        page.locator('input[name="search"]').fill("Minecraft")
        result = page.locator('a[role="option"]').first
        expect(result).to_have_attribute("href", target)
        result.click()
        expect(page.locator(".gg-loading")).to_be_visible()
        assert len(pending) == 1, case
        if case == "timeout":
            page.clock.fast_forward(16000)
        elif case == "missing":
            pending[0].fulfill(content_type="text/html", body="<html><body>Busy</body></html>")
        else:
            # 加载图形要在旧正文消失前接手，新正文第一帧也要能看见。
            overlap = page.evaluate("""() => {
                const loader = document.querySelector('.gg-loading')
                const timing = loader.getAnimations()[0].effect.getTiming()
                const fadeOut = getComputedStyle(document.querySelector('article')).transitionDuration
                window.fadeStart = null
                document$.subscribe(() => {
                    const fade = document.querySelector('.md-content').getAnimations()
                        .find(a => a.animationName === 'gg-fade-in')
                    if (fade) window.fadeStart = Number(fade.effect.getKeyframes()[0].opacity)
                })
                return timing.delay + timing.duration <= parseFloat(fadeOut) * 1000
            }""")
            assert overlap, "加载图形晚于旧正文淡出"
            pending[0].continue_()
        expect(page.locator("article h1")).to_contain_text("Minecraft")
        if case == "slow":
            # 标题替换后，主题才通过 document$ 通知订阅者。等回调记录首帧。
            page.wait_for_function("window.fadeStart !== null", timeout=5000)
            assert 0 < page.evaluate("fadeStart") < 1, "新正文首帧透明或不透明"
        if case == "timeout":
            pending[0].abort()  # 释放测试拦住的旧请求
        expect(page.locator(".gg-loading, .gg-redacting, .gg-faded")).to_have_count(0)
        page.clock.fast_forward(16000)
        assert reloads == ([] if case == "slow" else [target]), (case, reloads)
        page.close()


def check_footnotes(page, base):
    """同一时间只能有一条预览，包括上一条还在淡出的几帧。"""
    from playwright.sync_api import expect

    page.goto(base + "company/Sony/index.html")
    refs = page.locator("article a.footnote-ref")
    first, second = refs.first, refs.nth(1)
    dialogs = page.locator(".md-tooltip2[role=dialog]")
    tip = page.locator(".md-tooltip2--active[role=dialog]")
    first.evaluate("ref => ref.scrollIntoView({block:'center', behavior:'instant'})")
    page.evaluate("""() => {
        window.peakDialogs = 0
        const watch = new MutationObserver(() => {
            const count = document.querySelectorAll('.md-tooltip2[role=dialog]').length
            window.peakDialogs = Math.max(window.peakDialogs, count)
        })
        watch.observe(document.body, {childList:true})
    }""")

    first.hover()
    expect(tip).to_be_visible()
    second.hover()
    expect(tip).to_be_visible()
    expect(second).to_have_attribute("aria-controls", tip.get_attribute("id"))
    page.mouse.move(0, 0)
    expect(tip).to_have_count(0)
    first.hover()
    expect(tip).to_be_visible()
    assert page.evaluate("window.peakDialogs") == 1
    page.keyboard.press("Escape")
    expect(dialogs).to_have_count(0)

    page.mouse.move(0, 0)
    first.hover()
    page.mouse.down()
    expect(first).to_be_focused()
    page.wait_for_timeout(500)  # 按住链接再拖出，松开时浏览器不会跳到脚注列表。
    page.mouse.move(40, 400, steps=10)
    page.mouse.up()
    expect(dialogs).to_have_count(0)
    assert "#" not in page.url
    second.hover()
    expect(tip).to_be_visible()
    page.mouse.click(40, 400)
    expect(dialogs).to_have_count(0)

    first.focus()
    expect(tip).to_be_visible()
    page.keyboard.press("Escape")
    expect(first).to_be_focused()
    expect(dialogs).to_have_count(0)
    second.focus()
    expect(tip).to_be_visible()
    page.evaluate("window.scrollTo({top:document.body.scrollHeight, behavior:'instant'})")
    expect(dialogs).to_have_count(0)
    # 《Sony》第 4 条脚注。先停在编号与卡片之间，再慢慢移进正文。
    fourth = page.get_by_role("link", name="脚注 4", exact=True).first
    fourth.evaluate("e => scrollBy({top:e.getBoundingClientRect().top - 150, behavior:'instant'})")
    fourth.hover()
    expect(tip).to_be_visible()
    box = fourth.bounding_box()
    x = box["x"] + box["width"] / 2
    bottom = box["y"] + box["height"]
    page.mouse.move(x, bottom + 8)
    page.wait_for_timeout(400)  # 超过主题的 250ms 关闭延迟。
    expect(tip).to_be_visible()
    page.mouse.move(x, bottom + 24)
    page.wait_for_timeout(400)
    expect(tip).to_be_visible()
    page.mouse.move(0, 0)
    expect(tip).to_have_count(0)
    page.mouse.move(x, bottom + 24)
    expect(dialogs).to_have_count(0)

    first.click()
    expect(page.locator("article .footnote li:target")).to_be_in_viewport()
    page.locator("article .footnote li:target .footnote-backref").first.click()
    expect(first).to_be_in_viewport()


def main():
    from playwright.sync_api import expect, sync_playwright

    server = Path(__file__).resolve().parents[2] / "scripts/serve-preview.py"
    base = subprocess.check_output([sys.executable, str(server), "--auto"], text=True).strip()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        errors = []
        page.on("pageerror", errors.append)

        # 等站点地图就绪，再从目录点进长表。整页重载会丢失原窗口上的标记。
        with page.expect_response("**/sitemap.xml") as sitemap:
            page.goto(base + "allowlist/游戏审批结果/index.html")
        sitemap.value.finished()
        page.evaluate("window.sameDocument = true")
        page.locator('article a[href*="2017-10~2017-12.html"]').first.click()
        expect(page.locator('article [id="2017年10月"]')).to_be_in_viewport()
        assert page.evaluate("window.sameDocument"), "长表链接触发了整页加载"
        page.go_back()
        expect(page.locator('article a[href*="2017-10~2017-12.html"]').first).to_be_visible()

        check_footnotes(page, base)
        page.goto(base + "activities/灰度色调日.html")
        tip = page.locator(".md-tooltip2--active[role=dialog]")
        refs = page.locator("article a.footnote-ref:visible")
        refs.first.hover()
        expect(tip).to_be_visible()
        tip.locator("a:visible").first.hover()
        expect(tip).to_be_visible()
        page.mouse.move(0, 0)
        expect(tip).to_have_count(0)
        refs.nth(1).focus()
        expect(tip).to_be_visible()
        refs.nth(1).blur()
        expect(tip).to_have_count(0)
        page.locator("article a.headerlink[title]").first.hover()
        expect(page.locator(".md-tooltip2--active[role=tooltip]")).to_be_visible()
        # 桌面 Chrome 不会自动弹出手机的长按菜单，直接检查菜单事件是否被取消。
        page.mouse.move(0, 0)
        ref = refs.first
        ref.scroll_into_view_if_needed()
        menu = """link => link.dispatchEvent(new MouseEvent('contextmenu', {bubbles:true, cancelable:true}))"""
        assert ref.evaluate(menu), "鼠标右键菜单被拦截"
        touch = """link => {
            const finger = new Touch({identifier:1, target:link})
            link.dispatchEvent(new TouchEvent('touchstart', {bubbles:true, touches:[finger]}))
        }"""
        ref.evaluate(touch)
        ref.dispatch_event("touchcancel")
        assert ref.evaluate(menu), "取消触摸后仍拦截菜单"
        ref.evaluate(touch)
        assert not ref.evaluate(menu), "首次触摸长按没有拦截菜单"
        ref.dispatch_event("touchend")
        expect(tip).to_be_visible()
        ref.evaluate(touch)
        assert ref.evaluate(menu), "预览打开后无法使用原生菜单"
        ref.dispatch_event("touchend")
        ref.blur()
        expect(tip).to_have_count(0)
        # 先滚正文，再单独移动左栏。重载并补全导航后，当前项不应被主题重新居中。
        page.evaluate("window.scrollTo(0, 3800)")
        header = page.locator(".md-header__title--active")
        expect(header).to_be_visible()
        active = page.locator(".md-sidebar--primary a.md-nav__link--active:visible").first
        expect(page.locator("ul[data-gg-lo]")).to_have_count(0)
        active.evaluate("""el => new Promise(resolve => {
            const wrap = el.closest('.md-sidebar__scrollwrap')
            wrap.addEventListener('scroll', () => resolve(), {once:true})
            wrap.scrollTop += 80
        })""")
        before = active.bounding_box()["y"]
        page.reload()
        expect(header).to_be_visible()
        expect(page.locator("ul[data-gg-lo]")).to_have_count(0)
        expect(page.locator(".md-top")).to_be_hidden()
        assert abs(active.bounding_box()["y"] - before) <= 1, "刷新后左侧导航跳动"
        assert abs(page.evaluate("scrollY") - 3800) <= 1, "刷新后正文跳动"
        assert not errors, errors
        check_drawer(browser, base)
        check_search_navigation(browser, base)
        browser.close()


if __name__ == "__main__":
    main()
