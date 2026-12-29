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

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/repo") return env.ASSETS.fetch(request);
    if (request.method !== "GET") return new Response(null, { status: 405, headers: { Allow: "GET" } });
    const repo = env.REPO.get(env.REPO.idFromName("gledos/ggame"));
    return repo.fetch(url.origin + "/api/repo");
  }
};
