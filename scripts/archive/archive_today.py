"""在虚拟屏幕里存 archive.today：先看这个网站近期能不能存，再照方案存，被拦就换个写法重试。"""

from __future__ import annotations

import collections
import contextlib
import datetime as dt
import re
import time
import urllib.error
import urllib.parse
from html import unescape

import lxml.html

import box
import images
import sites
from box import SCREEN, BoxTab
from download import comparable_url, fetch, log
from footnote import TWEET_URL
from machine_lock import LOCK_FOLDER, machine_lock
from judge import BLOCK_MARKERS, blocked_title, coverage, normalize, too_early
from sites import SiteRefused

class ArchiveMismatch(RuntimeError):
    """archive.today 给出的快照不是请求的网址。"""


def check_at_original(url: str, long_link: str, saved_from: list[str]) -> None:
    """快照的原网址（写在完整地址里，或快照页顶部「Saved from」「Redirected from」）要和请求的一致，否则报错。"""
    match = re.match(r"https?://archive\.[a-z]+/[\d.\-]+/(.+)", long_link)
    originals = [o for o in [match.group(1) if match else "", *saved_from] if o]
    if comparable_url(url) not in {comparable_url(o) for o in originals}:
        raise ArchiveMismatch(f"快照对不上：请求的是 {url}，得到的是 {originals[0] if originals else long_link}，没有采用")

AT_HOME = box.HOME

AT_SNAPSHOT = re.compile(r"https?://archive\.[a-z]+/(?:[A-Za-z0-9]{4,6}|\d{4}[\d.\-]+/.+)")


def at_page(html: str) -> dict:
    """从 archive.today 的网页里取短地址、完整地址、原网址、正文和已有存档的链接。"""
    if not html.strip():
        return {}
    tree = lxml.html.document_fromstring(html)
    title = " ".join(tree.xpath("string(//title)").split())
    value = lambda name: next(iter(tree.xpath(f'//*[@id="{name}"]/@value')), "")  # noqa: E731
    for node in tree.xpath("//script | //style"):
        node.drop_tree()
    content = next(iter(tree.xpath('//*[@id="CONTENT"]')), None)
    return {
        "lost": images.missing(content) if content is not None else 0,
        "pictures": images.kept(content) if content is not None else 0,
        "title": title, "s": value("SHARE_SHORTLINK"), "l": value("SHARE_LONGLINK"),
        "from": [v for v in tree.xpath('//*[@id="HEADER"]//input/@value') if re.match("https?:", v)],
        "old": [h for h in tree.xpath("//a/@href") if re.fullmatch(r"https?://archive\.[a-z]+/[A-Za-z0-9]{4,6}", h)],
        "text": "\n".join(t.strip() for t in (content if content is not None else tree).itertext() if isinstance(t, str) and t.strip()),
    }


def check_at_content(original: str, saved: str, pictures: int = 0) -> str:
    """archive.today 存下的是验证页、出错页就报错；和原网页差得多，返回一句提醒。"""
    lowered = saved.lower()
    hits = [m for m in BLOCK_MARKERS if m in lowered and m not in original.lower()]
    if hits and len(normalize(saved)) < 2000:
        raise RuntimeError(f"存下的像是验证页或错误页（出现「{hits[0]}」），没有采用")
    words = normalize(re.sub(r"\d+%", "", saved))  # 末尾总有一串「0% 10% … 100%」
    if len(words) < 50 and not pictures and not (original and words in normalize(original)):
        raise RuntimeError("存下的只有网页外壳，没有正文，没有采用")  # 例如知乎只剩一句口号
    if len(words) < 50:
        return "archive.today 的快照几乎没有文字，打开看一下存全了没有"
    if original and (ratio := coverage(original, saved)) < 0.4:
        if len(normalize(original)) >= 500 and len(words) < 150:
            raise RuntimeError("存下的只有网页外壳，没有正文，没有采用")
        return f"archive.today 的快照只对上原网页正文的 {ratio:.0%}，打开看一下存全了没有"
    return ""


class CaptchaNeeded(RuntimeError):
    """要 Lia 做人机验证。不弹通知，由会话在对话里告诉 Lia；这一条先不写脚注，免得漏掉 archive.today。"""

    def __str__(self) -> str:
        return (f"archive.today 要人机验证，这一条还没有存完。请在对话里告诉 Lia 打开 {SCREEN} 点一次，"
                "同时在后台用原来的命令加 --wait 重跑，通过后会自动接着存")


TIMEMAP_STOP = LOCK_FOLDER / "timemap-stop"  # 被限流后到什么时候再查，几个会话共用
TIMEMAP_RETRY, TIMEMAP_PAUSE = 20, 600  # 先隔这么久重试一次，还不行就都停这么久（秒）


def at_mementos(url: str) -> list[str]:
    """archive.today 已有的快照，从旧到新。用它的 TimeMap 查，不开浏览器，也不用人机验证。
    几个会话排队查。被限流时停一阵，报错说明没查到，不能当成没有，也不要换客户端去绕。"""
    limited = "archive.today 的 TimeMap 查得太频繁，暂时不给查"
    with machine_lock("timemap"):
        until = 0.0
        with contextlib.suppress(OSError, ValueError):
            until = float(TIMEMAP_STOP.read_text())
        if time.time() < until:
            raise OSError(f"{limited}，{dt.datetime.fromtimestamp(until):%H:%M} 以后再查")
        for last in (False, True):
            try:
                body, _ = fetch(f"https://archive.today/timemap/{url}", tries=2, timeout=25)
            except urllib.error.HTTPError as error:
                if error.code == 404:
                    return []
                raise
            if b"Too Many Requests" not in body[:200]:  # 状态码却是 200
                break
            if last:
                TIMEMAP_STOP.write_text(str(time.time() + TIMEMAP_PAUSE))
                raise OSError(limited)
            time.sleep(TIMEMAP_RETRY)
    return [re.sub(r"^http:", "https:", link) for link in
            re.findall(r'<([^>]+)>;\s*rel="[^"]*\bmemento\b[^"]*"', body.decode("utf-8", "replace"))]


def at_refused(progress: str, url: str) -> int:
    """进度页（/wip/）列着每个请求的状态码。原网址最后一次得到 401、403、412、451 之类时返回状态码，否则返回 0。"""
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", progress)))
    codes = [int(m[1]) for m in re.finditer(r"\b([1-5]\d\d) \S+/\S+ \d+ GET (\S+)", text) if comparable_url(m[2]) == comparable_url(url)]
    return codes[-1] if codes and 400 <= codes[-1] < 500 and codes[-1] not in (404, 408, 410, 429) else 0

AT_EMPTY_WAITS = (10, 20, 30, 60)  # 刚存的有时先显示「Not Found (yet?)」，隔这么久重开（秒）
AT_REFUSED_WAIT = 90  # 有的验证页过一会儿自己放行，被拒绝后再等这么久（秒）


def at_wait(tab: BoxTab, deadline: float, url: str = "") -> tuple[str, dict, bool]:
    """等到出现存档页，返回 (网址, 网页内容, 是不是新存的)。没有存档页时内容是空的。
    原网址一直拒绝 archive.today 时抛出 SiteRefused，不用等到超时。"""
    made, polls, refused_at = False, 0, 0.0
    last, steady, misread, empty = None, 0, 0, 0
    while time.time() < deadline:
        time.sleep(1)
        now = loading, current, title = tab.state()
        steady = steady + 1 if now == last else 0
        last = now
        if "/wip/" in current:
            made = True
            polls += 1
            if url and polls % 15 == 0:
                code = at_refused(tab.html(), url)
                refused_at = (refused_at or time.time()) if code else 0.0
                if code and time.time() - refused_at >= AT_REFUSED_WAIT:
                    raise SiteRefused(f"原网站拒绝了 archive.today（HTTP {code}）")
            continue
        if loading or current == "about:blank" or not steady:
            continue
        if box.is_captcha(current, title):
            tab.keep()
            raise CaptchaNeeded()
        if not AT_SNAPSHOT.fullmatch(current):
            if steady < 8:  # 可能还要跳转
                continue
            page = at_page(tab.html()) if "/submit" in current else {}
            if page.get("text") == "Loading":
                if steady < 30:
                    continue
                raise RuntimeError(sites.remember_stall())
            return current, page, made
        page = at_page(tab.html())
        if page.get("text", "").startswith("Not Found (yet?)"):  # 给了短地址，却没有快照：可能还没就绪，也可能没存成
            if empty == len(AT_EMPTY_WAITS):
                raise RuntimeError(f"等了两分钟还是空页，可能没存成，过一会儿再打开看看：{current}")
            log(f"archive.today 的快照还没出来，{AT_EMPTY_WAITS[empty]} 秒后重开：{current}")
            time.sleep(AT_EMPTY_WAITS[empty])
            empty += 1
            tab.open(current)
            last, steady = None, 0
            continue
        # 刚跳转时可能读到上一页，所以网页里写的地址要和标签页的网址一致
        # 日期有 2023.09.22-061933 和 20230922061933 两种写法
        path = lambda u: re.sub(r"^/[\d.\-]{14,}(?=/)", lambda m: re.sub(r"[.\-]", "", m[0]),  # noqa: E731
                                urllib.parse.unquote(urllib.parse.urlsplit(u).path).rstrip("/"))
        if path(current) in {path(page.get("s", "")), path(page.get("l", "").partition("?")[0])}:
            return current, page, made
        misread += 1
        if misread >= 4:
            raise RuntimeError(f"读到的网页和标签页的网址对不上：{current}")
    raise RuntimeError("archive.today 存档超时。")


NO_OLD = "archive.today 没有旧快照"
TWEET_UNKNOWN = "archive.today 的旧快照暂时查不到，不用等，也不要另外去查，先发频道，过后重跑一次"


def at_old_note(url: str) -> str:
    try:
        old = at_mementos(url)
    except OSError as error:
        if TWEET_URL.match(url):  # 新推文多半没有，不值得等
            return f"{TWEET_UNKNOWN}（{error}）"
        return f"archive.today 的旧快照暂时查不到（{error}）"
    return f"archive.today 有旧快照，没有核对，能用就引用：{old[-1]}" if old else NO_OLD


# ---------------------------------------------------------------- 同域名近期的情况


# 列表里缩图下面的字，如「28 Dec 2026 07:13」；存下的是出错页时前面还有「code 403」
WHEN = re.compile(r"(?:code (\d{3})\s*|(?<!\d))(\d{1,2} [A-Z][a-z]{2} \d{4})\b")


def read_list(tab: BoxTab, address: str) -> str:
    """打开 archive.today 的列表页，等它加载完。"""
    tab.open(address)
    last, deadline = None, time.time() + 30
    while time.time() < deadline:
        time.sleep(1)
        now = loading, current, title = tab.state()
        if not loading and current != "about:blank" and now == last:
            break
        last = now
    if box.is_captcha(current, title):
        tab.keep()
        raise CaptchaNeeded()
    return tab.html()


def copies(html: str) -> list[str]:
    """archive.today/网址 列出的快照，从旧到新，去掉标着出错的。"""
    found = {}
    for link in lxml.html.document_fromstring(html).xpath("//a[@href]"):
        when = WHEN.match(" ".join(link.text_content().split()))
        if when and re.search(r"//archive\.[a-z]+/\w{4,6}$", link.get("href")) and (when[1] or "200") < "400":
            found[link.get("href")] = None
    return list(found)


def listed(html: str) -> list[tuple[str, str, str]]:
    """archive.today/域名 列出的快照：(标题, 存下的网址, 日期)，新的在前。"""
    rows = []
    for row in lxml.html.document_fromstring(html).xpath('//*[starts-with(@id, "row")]'):
        links = [(a.get("href") or "", " ".join(a.text_content().split())) for a in row.xpath(".//a[@href]")]
        # 指向快照的链接有两个：缩图（文字是日期）和标题
        title = next((text for link, text in links if re.search(r"//archive\.[a-z]+/\w{4,6}$", link)
                      and text and not WHEN.match(text)), "")
        page = next((text for _, text in links if re.match("https?://", text)), "")
        day = WHEN.search(" ".join(row.text_content().split()))
        if day and day[1] and day[1] >= "400":
            title = f"code {day[1]}"
        rows.append((title, page,
                     dt.datetime.strptime(day[2], "%d %b %Y").date().isoformat() if day else ""))
    return rows


def tally(rows: list[tuple[str, str, str]], today: dt.date | None = None) -> dict[str, int]:
    """近 90 天的快照里，好的、被拦的、拿不准的各几份。
    拿不准：几个不同网页的标题一样，可能是没见过的验证页，也可能网站的标题本来就不变。没有标题、又看不出被拦的不算。"""
    since = ((today or dt.date.today()) - dt.timedelta(days=90)).isoformat()
    rows = [row for row in rows if row[2] >= since]
    same = collections.Counter(title for title, _, _ in rows)
    count = {"good": 0, "bad": 0, "unsure": 0}
    for title, page, _ in rows:
        bad = blocked_title(title) or re.match(r"code \d{3}$", title) or re.search(r"captcha|/verify|passport", page)
        if bad or title:
            count["bad" if bad else "unsure" if same[title] >= 3 else "good"] += 1
    return count


def survey(tab: BoxTab, url: str) -> None:
    """看一眼同域名近期的快照，记进本地，7 天内不用再查。"""
    host = urllib.parse.urlsplit(url).hostname or ""
    html = read_list(tab, AT_HOME + host)
    rows = listed(html)
    if rows and not any(title for title, _, _ in rows) or not rows and "No results" not in html:
        log(f"读不懂 archive.today 上 {host} 的列表，先按只存一次处理")  # 不记，免得错的结论用上好几天
        return
    count = tally(rows)
    sites.remember_survey(url, count)
    log(f"archive.today 上 {host} 近期的快照：{count['good']} 份好的，{count['bad']} 份被拦，{count['unsure']} 份拿不准")


# ---------------------------------------------------------------- 存


def variant(url: str, number: int) -> str:
    """同一网址短时间内不能重存，只会给回刚才那份，所以加一个网站不认识的参数。"""
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(parts._replace(query=f"{parts.query}{'&' if parts.query else ''}_r={number}", fragment=""))


def judge_at(url: str, original: str, page: dict) -> tuple[str, RuntimeError | None]:
    """(提醒, 不能采用的原因)。被拦的看标题和跳转后的网址就知道，这时网址也对不上，所以先看这个。"""
    try:
        if blocked_title(page["title"]) or re.search("captcha", page["l"]) and "captcha" not in url:
            raise RuntimeError(f"存下的是验证页或错误页（{page['title'][:40]}），没有采用")
        reminder = check_at_content(original, page["text"], page["pictures"])
    except RuntimeError as error:
        return str(error), error
    check_at_original(url, page["l"], page["from"])
    return reminder, None


def at_visit(tab: BoxTab, address: str, url: str, deadline: float, listed_too: bool = False) -> tuple[dict, bool]:
    """打开 archive.today 的网址，等到快照页，返回 (网页内容, 是不是新存的)。没有快照时内容是空的。"""
    tab.open(address)
    current, page, made = at_wait(tab, deadline, url)
    if listed_too and not page.get("s") and page.get("old"):
        tab.open(page["old"][0])  # 列出了已有的存档：打开最新的那份
        current, page, _ = at_wait(tab, deadline)
    if not page.get("s") or not page.get("l"):
        said = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "（IP）", " ".join(page.get("text", "").split()))[:200]
        log(f"archive.today 没有给出快照，停在 {current}" + (f"，页面写着：{said}" if said else ""))
        return {}, made
    return page, made


def at_save(url: str, original: str = "", notes: list[str] | None = None, fresh: bool = False,
            existing_only: bool = False, lost: list[int] | None = None, since: str = "") -> tuple[str, str]:
    """返回 (完整地址, 短地址)。original 是原网页正文，用来核对。采用的快照漏了图时，把张数放进 lost。

    顺序：
    1. 先看旧快照（TimeMap 列出来，不开浏览器），最新的先看，最多三份。和 original 对得上就用，不用管这个网站能不能存。
    2. 没有、对不上，或 fresh，要存新的（一天内刚存过又没被拦的，不重复提交），这时才定方案：本地有这个网站近期的记录就用，没有就看一眼同域名的快照。
       几乎都被拦的不提交。
    3. 存新的。被拦时换个写法再存，最多存方案给的次数。
    4. 都没存成，但有一份没被拦的旧快照，就沿用它并提醒。
    existing_only 只做第 1 步，用于原网页已经打不开时。
    早于 since 的旧快照不沿用；existing_only 时没有别的可用，照样沿用，提醒要人工看。
    """
    notes = [] if notes is None else notes
    lost = [] if lost is None else lost
    fix = lambda u: re.sub(r"^https?://archive\.[a-z]+/", "https://archive.today/", u)  # noqa: E731
    submit = lambda u: f"{AT_HOME}submit/?url={urllib.parse.quote(u, safe='')}"  # noqa: E731
    stalled = "" if existing_only else sites.stalled()
    if stalled and fresh:
        raise RuntimeError(stalled)
    plan = (0, "没有找到旧快照") if existing_only else (0, stalled) if stalled else sites.at_plan(url)

    def decide() -> tuple[int, str]:
        if plan is None:
            survey(tab, url)
        chosen = plan or sites.at_plan(url) or (1, "")
        return (1, "") if fresh and not chosen[0] and not existing_only else chosen  # 明确要求存新的，再没把握也试一次

    def usable(links: list[str]) -> list[str]:
        return [link for link in links if existing_only or not too_early(link, since)]

    listed = []
    try:
        olds = usable(listed := at_mementos(url))
    except OSError as error:
        log(f"  {error}，改看 archive.today 的网页列表")
        olds = None
    if olds == [] and plan and not plan[0] and (existing_only or not fresh):
        raise RuntimeError(plan[1])
    with BoxTab() as tab:
        deadline = time.time() + 900
        page, reminder, problem, spare, saves, seen = {}, "", RuntimeError("没有找到旧快照"), None, 0, set()
        tried = False
        if olds is None:
            olds = usable(listed := copies(read_list(tab, AT_HOME + url)))
            if not olds and plan and not plan[0] and (existing_only or not fresh):
                raise RuntimeError(plan[1])

        seen.update(set(listed) - set(olds))  # 提交时要说明旧的看过了，否则只会给回那份

        def look(address: str, asked: str = url, listed_too: bool = False) -> bool:
            """打开一份，判断能不能用，结果放进 page、reminder、problem。返回是不是新存的。"""
            nonlocal page, reminder, problem
            page, reminder, problem = {}, "", None
            try:
                page, made = at_visit(tab, address, asked, min(deadline, time.time() + 300), listed_too)
            except CaptchaNeeded:
                raise
            except SiteRefused as error:
                sites.remember("at", url, False, str(error))
                problem, made = error, False
            except RuntimeError as error:  # 没存成或超时；手上有旧快照就沿用
                problem, made = error, False
            if page:
                reminder, problem = judge_at(asked, original, page)
                if not problem and not existing_only and too_early(page["l"], since):
                    problem = RuntimeError(f"没有存成新快照，只有早于 {since} 的")
            elif not problem:
                problem = RuntimeError("没有找到旧快照" if existing_only else "没有得到存档页")
            return made

        def good() -> bool:
            return not problem and not reminder

        def keep_old() -> None:
            nonlocal spare
            seen.add(fix(page["l"]))
            if not problem and not spare:
                spare = page, reminder

        # 最新的、中间的、最老的。只要最新一份就够的（fresh 只拿它垫底）不多看
        for link in list(dict.fromkeys([*olds[-1:], *olds[len(olds) // 2:][:1], *olds[:1]]))[:1 if fresh else 3]:
            look(re.sub(r"^https?://archive\.[a-z]+/", AT_HOME, link))
            if page:
                keep_old()
            if good() and not fresh:
                break
        recent = spare and re.search(r"/(\d{4})\.(\d\d)\.(\d\d)-", spare[0]["l"])
        recent = bool(recent) and (dt.datetime.now(dt.UTC).date() - dt.date(*map(int, recent.groups()))).days < 1
        if fresh or not (good() or existing_only or recent):
            plan = decide()
            asked = variant(url, 1) if olds and not spare and page else url
            if spare:
                deadline = min(deadline, time.time() + 150)  # 有旧的垫底，不用等满
                log(f"archive.today 的旧快照{'按要求不用' if fresh else '对不上'}，存新的")
            elif not plan[0] and not page:
                raise RuntimeError(plan[1])
            while saves < plan[0]:
                tried = True
                made = look(submit(asked) + ("&anyway=1" if seen else ""), asked, listed_too=not seen)
                if not page:
                    break
                if not made and not seen and not good():  # TimeMap 没列出、提交页却给出的旧快照
                    keep_old()
                    asked = url if not problem else variant(url, 1)
                    continue
                if fix(page["l"]) in seen:
                    problem = RuntimeError("没有存成新快照")
                    break
                if not made and not seen:  # 提交页给出的旧快照正好能用
                    break
                saves += 1
                sites.STALL.unlink(missing_ok=True)  # 又收新的了
                seen.add(fix(page["l"]))
                if not problem:
                    break
                asked = variant(url, saves + 1)
                if saves < plan[0]:
                    log(f"archive.today 的第 {saves} 份是验证页，换个写法存第 {saves + 1} 份")

        if page and saves and "没有存成" not in str(problem):
            full = "只对上原网页" in reminder and len(normalize(page["text"])) > 1000  # 多半是手上的原文不对
            if problem or original and not full:
                sites.remember("at", url, not reminder, reminder)
        if spare and (problem or not tried) and not good() and not fresh:
            notes.append(f"archive.today 新存的不能用（{problem}），沿用旧快照；它和现在的网页对不上，请打开看有没有所引的内容"
                         if tried else spare[1])
            lost += [spare[0]["lost"]] if spare[0]["lost"] else []
            return fix(spare[0]["l"]), fix(spare[0]["s"])
        if spare and tried and not problem:
            notes.append(f"archive.today 另有旧快照，引用旧内容时请改用：{fix(spare[0]['l'])}")
        if problem:
            raise problem
        if reminder:
            notes.append(reminder)
        if too_early(page["l"], since):
            notes.append(f"archive.today 的快照早于 {since}，需要人工看一下有没有所引的内容")
        if not original:
            day = re.search(r"/(\d{4}\.\d\d\.\d\d)-", page["l"])
            notes.append("archive.today 存了新的，没有原文可以核对，请打开看一下" if saves else
                         f"沿用 archive.today {day[1] if day else ''} 的旧快照，没有原文可以核对，请打开看一下")
        lost += [page["lost"]] if page["lost"] else []
        return fix(page["l"]), fix(page["s"])
