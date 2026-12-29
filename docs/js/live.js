// 存档和无脚本阅读时，保留仓库链接、推文原文和出处。
(() => {
  if (document.documentElement.hasAttribute("data-gg-archive")) return;

  const counts = fetch("/api/repo", { credentials: "omit", referrerPolicy: "no-referrer" })
    .then(response => response.status === 200 ? response.json() : null)
    .catch(() => null);

  function showCounts(data) {
    if (!data || ![data.stars, data.forks].every(n => Number.isSafeInteger(n) && n >= 0)) return;
    for (const repo of document.querySelectorAll(".md-source__repository:not(.md-source__repository--active)")) {
      const list = document.createElement("ul");
      list.className = "md-source__facts";
      for (const key of ["stars", "forks"]) {
        const item = document.createElement("li");
        item.className = "md-source__fact md-source__fact--" + key;
        item.textContent = data[key];
        item.setAttribute("aria-label", key + " " + data[key]);
        list.append(item);
      }
      repo.append(list);
      repo.classList.add("md-source__repository--active");
    }
  }

  let widgets;
  function loadWidgets() {
    if (!widgets) {
      widgets = new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = "https://platform.twitter.com/widgets.js";
        script.referrerPolicy = "no-referrer";
        script.onload = () => window.twttr?.widgets ? resolve(window.twttr.widgets) : reject();
        script.onerror = reject;
        document.head.append(script);
      }).catch(error => {
        widgets = null;
        throw error;
      });
    }
    return widgets;
  }

  function prepareTweet(quote) {
    const link = quote.querySelector('a[href*="/status/"]');
    const id = link?.pathname.match(/\/status\/(\d+)/)?.[1];
    if (!id || quote.querySelector("button")) return;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "gg-btn gg-btn--x";
    button.textContent = "加载帖子";
    button.setAttribute("aria-label", "从 X 加载帖子");
    quote.append(document.createElement("br"), button);
    button.onclick = async () => {
      button.removeAttribute("aria-label");
      button.disabled = true;
      button.textContent = "正在加载…";
      const box = document.createElement("div");
      quote.after(box);
      let timer;
      try {
        const tweet = await Promise.race([
          loadWidgets().then(api => api.createTweet(id, box, { dnt: true, lang: "zh-cn" })),
          new Promise((_, reject) => { timer = setTimeout(reject, 15000); })
        ]);
        if (!tweet) throw new Error();
        quote.hidden = true;
      } catch {
        box.remove();
        button.textContent = "加载失败，点击重试";
        button.disabled = false;
      } finally {
        clearTimeout(timer);
      }
    };
  }

  function mount() {
    counts.then(showCounts);
    for (const template of document.querySelectorAll("template[data-gg-live]")) {
      template.replaceWith(document.importNode(template.content, true));
    }
    document.querySelectorAll("blockquote.gg-tweet").forEach(prepareTweet);
  }
  if (window.document$) window.document$.subscribe(mount);
  else mount();
})();
