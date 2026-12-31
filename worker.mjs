const hour = 3600000;

// 全站共用一个对象。按需更新，没人访问时不发请求。
export class RepoCounts {
  constructor(state) {
    this.storage = state.storage;
  }

  async read() {
    const saved = await this.storage.get("repo");
    const now = Date.now();
    if (saved?.next > now) return saved.counts;

    let counts = saved?.counts;
    let next = now + hour;
    try {
      const response = await fetch("https://api.github.com/repos/gledos/ggame", {
        headers: { "User-Agent": "ggame-wiki", Accept: "application/vnd.github+json" },
        signal: AbortSignal.timeout(5000)
      });
      if (!response.ok) throw new Error("GitHub HTTP " + response.status);
      const { stargazers_count: stars, forks_count: forks } = await response.json();
      if (![stars, forks].every(n => Number.isSafeInteger(n) && n >= 0)) {
        throw new Error("Invalid repository counts");
      }
      counts = { stars, forks };
      next = now + 24 * hour;
    } catch (error) {
      console.warn("GitHub 计数更新失败", error.message);
    }
    await this.storage.put("repo", { counts, next });
    return counts;
  }

  async fetch() {
    // 同一时间到达的请求共用一次更新。
    this.pending ??= this.read().finally(() => { this.pending = null; });
    const counts = await this.pending;
    return counts
      ? Response.json(counts, { headers: { "Cache-Control": "public, max-age=3600" } })
      : new Response(null, { status: 503, headers: { "Retry-After": "3600" } });
  }
}

const publicKey = "MCowBQYDK2VwAyEAPNMAURcs6nPdGywmXOoeGZu6uS1d/PpCPdx83Xr2+pU=";
const dayAt = time => new Date(time + 8 * hour).toISOString().slice(0, 10);
const bytes = text => Uint8Array.from(atob(text), c => c.charCodeAt(0));

const automation = /bot|spider|crawl|fetch|preview|headless|scrap|lighthouse|monitor|python|curl|wget|slurp|scanner|selenium|playwright|phantom|prerender|puppeteer|gpt|claude|perplexity|facebookexternalhit/i;

function blockCrawler(request, url, blocked) {
  let path;
  try { path = decodeURIComponent(url.pathname); }
  catch { return false; }
  if (!blocked.has(path)) return false;
  const ua = request.headers.get("user-agent");
  return request.cf?.verifiedBotCategory || request.cf?.botManagement?.verifiedBot ||
    !ua || automation.test(ua) || /agent|chatgpt|openai|anthropic|gemini|cohere|bytespider|diffbot|googleother|meta-external/i.test(ua);
}

function referral(request, url, response) {
  if (request.method !== "GET" || response.status !== 200 ||
      !/^text\/html\b/i.test(response.headers.get("content-type") || "") ||
      !(url.pathname === "/" || url.pathname.endsWith(".html"))) return;
  const h = request.headers;
  const ua = h.get("user-agent") || "";
  const bot = url.hostname === "localhost" ? undefined : request.cf?.botManagement;
  if (request.cf?.verifiedBotCategory || bot?.verifiedBot || (bot?.score > 0 && bot.score < 30) ||
      !/(Chrome|Firefox|Safari|CriOS|FxiOS|Edg)\//i.test(ua) ||
      automation.test(ua) ||
      h.get("sec-fetch-mode") !== "navigate" || h.get("sec-fetch-dest") !== "document" ||
      /prefetch|prerender/i.test([h.get("purpose"), h.get("sec-purpose")].join(" "))) return;
  const ref = new URL(h.get("referer"));
  const source = ref.hostname.replace(/\.$/, "");
  if (!/^https?:$/.test(ref.protocol) || source === url.hostname.replace(/\.$/, "") ||
      source.length > 253 || !/^[a-z0-9.-]+\.[a-z]{2,63}$/.test(source) ||
      /(?:^|[.-])\d{1,3}(?:[.-]\d{1,3}){3}(?:[.-]|$)/.test(source)) return;
  const path = decodeURIComponent(url.pathname);
  if (path.length > 512 || /[\x00-\x1f?#]|(?:\d{1,3}\.){3}\d{1,3}|(?:[0-9a-f]*:){2}/i.test(path)) return;
  return { source, path };
}

const store = env => env.REFERRALS.get(env.REFERRALS.idFromName("external"));
async function record(request, url, response, env) {
  if (!request.headers.has("referer")) return;
  const row = referral(request, url, response);
  if (row) await store(env).fetch("https://internal/count", {
    method: "POST", body: JSON.stringify(row)
  });
}

async function exportCounts(request, url, env) {
  const deny = () => new Response(null, { status: 403, headers: { "Cache-Control": "no-store" } });
  const stamp = request.headers.get("X-Time");
  const sig = request.headers.get("X-Signature");
  if (request.method !== "GET" || !/^\d{10}$/.test(stamp) ||
      Math.abs(Date.now() - Number(stamp) * 1000) > 60000 || sig?.length !== 88 ||
      !/^\?since=\d{4}-\d\d-\d\d&after=\d{1,15}$/.test(url.search)) return deny();
  try {
    const key = await crypto.subtle.importKey("spki", bytes(publicKey), "Ed25519", false, ["verify"]);
    const message = new TextEncoder().encode(stamp + "\n" + url.pathname + url.search);
    if (!await crypto.subtle.verify("Ed25519", key, bytes(sig), message)) return deny();
  } catch { return deny(); }
  return store(env).fetch("https://internal/read" + url.search);
}

export class Referrals {
  constructor(state) {
    this.sql = state.storage.sql;
    this.sql.exec("CREATE TABLE IF NOT EXISTS referrals (id INTEGER PRIMARY KEY, day TEXT, source TEXT, path TEXT, hits INTEGER, UNIQUE(day,source,path))");
  }

  async fetch(request) {
    const url = new URL(request.url);
    const today = dayAt(Date.now());
    if (this.cleaned !== today) {
      this.sql.exec("DELETE FROM referrals WHERE day < ?", dayAt(Date.now() - 30 * 24 * hour));
      this.cleaned = today;
    }
    if (request.method === "POST") {
      const { source, path } = await request.json();
      this.sql.exec("INSERT INTO referrals(day,source,path,hits) VALUES(?,?,?,1) ON CONFLICT(day,source,path) DO UPDATE SET hits=hits+1",
        today, source, path);
      return new Response(null, { status: 204 });
    }
    const rows = this.sql.exec("SELECT id,day,source,path,hits FROM referrals WHERE day>=? AND id>? ORDER BY id LIMIT 500",
      url.searchParams.get("since"), Number(url.searchParams.get("after"))).toArray();
    return Response.json(rows, { headers: { "Cache-Control": "private, no-store" } });
  }
}

export function createWorker(paths) {
  const blocked = new Set(paths);
  return { fetch };

  async function fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/api/referrals") return exportCounts(request, url, env);
    if (url.pathname !== "/api/repo") {
      if (blockCrawler(request, url, blocked)) {
        return new Response(null, { status: 403, headers: {
          "Cache-Control": "private, no-store", "X-Robots-Tag": "noindex, nofollow"
        } });
      }
      const response = await env.ASSETS.fetch(request);
      if (ctx && (url.hostname === "ggame.gledos.science" || url.hostname === "localhost")) {
        ctx.waitUntil(record(request, url, response, env).catch(() => {}));
      }
      return response;
    }
    if (request.method !== "GET") return new Response(null, { status: 405, headers: { Allow: "GET" } });
    const repo = env.REPO.get(env.REPO.idFromName("gledos/ggame"));
    return repo.fetch(url.origin + "/api/repo");
  }
}
