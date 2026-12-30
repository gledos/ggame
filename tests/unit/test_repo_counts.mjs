import assert from "node:assert/strict";
import test from "node:test";
import { createWorker, RepoCounts } from "../../worker.mjs";

const worker = createWorker(["/people/示例.html", "/game/另一篇.html"]);

test("各地共用一天的计数，刷新失败时保留旧值，一小时后再试", async t => {
  const storage = new Map();
  storage.put = storage.set;
  let now = 0;
  t.mock.method(Date, "now", () => now);
  t.mock.method(console, "warn", () => {});
  const github = t.mock.method(globalThis, "fetch", async () =>
    Response.json({ stargazers_count: 10, forks_count: 0 }));
  const read = async repo => (await repo.fetch()).json();
  const first = new RepoCounts({ storage });
  const expected = { stars: 10, forks: 0 };
  assert.deepEqual(await Promise.all([read(first), read(first)]), [expected, expected]);
  const repo = new RepoCounts({ storage });
  const hour = 3600000;
  now = 24 * hour - 1;
  assert.deepEqual(await read(repo), expected);
  assert.equal(github.mock.callCount(), 1);
  now++;
  github.mock.mockImplementationOnce(async () => new Response(null, { status: 403 }));
  assert.deepEqual(await read(repo), expected);
  assert.deepEqual(await read(repo), expected);
  assert.equal(github.mock.callCount(), 2);
  now += hour;
  github.mock.mockImplementationOnce(async () => Response.json({ stargazers_count: 12, forks_count: 1 }));
  assert.deepEqual(await read(repo), { stars: 12, forks: 1 });
  assert.equal(github.mock.callCount(), 3);
});

test("首次取不到有效数字时不显示假数据", async t => {
  t.mock.method(console, "warn", () => {});
  t.mock.method(globalThis, "fetch", async () => Response.json({}));
  const repo = new RepoCounts({ storage: { get() {}, put() {} } });
  assert.equal((await repo.fetch()).status, 503);
});

test("仓库计数不转发访客信息，其他地址交给静态站点", async () => {
  const env = {
    REPO: { idFromName: name => name, get: () => ({ fetch: (...args) => args }) },
    ASSETS: { fetch: () => "static" }
  };
  const request = new Request("https://example.org/api/repo?x=1", { headers: { Cookie: "x=y" } });
  assert.deepEqual(await worker.fetch(request, env), ["https://example.org/api/repo"]);
  assert.equal(await worker.fetch(new Request("https://example.org/ads.txt"), env), "static");
});

test("来源统计只交给独立对象域名和入口路径，忽略站内、预览和爬虫", async () => {
  const writes = [];
  const pending = [];
  const ctx = { waitUntil: promise => pending.push(promise) };
  const send = async (headers = {}, cf = {}, status = 200) => {
    const request = new Request("https://ggame.gledos.science/game/%E6%B5%8B%E8%AF%95.html?secret=x", {
      headers: { Referer: "https://example.org/private?key=x", "CF-Connecting-IP": "192.0.2.1",
        Cookie: "secret=x", "User-Agent": "Mozilla/5.0 Chrome/123", "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Dest": "document", ...headers }
    });
    request.cf = cf;
    const response = new Response(null, { status, headers: { "Content-Type": "text/html; charset=utf-8" } });
    const env = {
      ASSETS: { fetch: () => response },
      REFERRALS: { idFromName: n => n, get: () => ({ fetch: (...args) => writes.push(args) }) }
    };
    assert.equal(await worker.fetch(request, env, ctx), response);
  };
  await send();
  for (const Referer of ["", "bad", "https://ggame.gledos.science./", "http://192.0.2.1/",
    "http://[2001:db8::1]/", "https://192-0-2-1.example.org/", "ftp://example.org"]) await send({ Referer });
  await send({ "User-Agent": "Mozilla/5.0 Chrome/125 Googlebot" });
  await send({ "Sec-Fetch-Dest": "iframe" });
  await send({ "Sec-Purpose": "prefetch" });
  await send({}, { verifiedBotCategory: "Page Preview" });
  await send({}, { botManagement: { score: 1 } });
  await send({}, {}, 404);
  await Promise.all(pending);
  assert.deepEqual(writes, [["https://internal/count", {
    method: "POST", body: JSON.stringify({ source: "example.org", path: "/game/测试.html" })
  }]]);
});

test("匿名、过期或伪造的导出请求均不访问存储", async () => {
  for (const time of ["", "1000000000", String(Math.floor(Date.now()/1000))]) {
    const req = new Request("https://ggame.gledos.science/api/referrals?since=2026-12-28&after=0",
      { headers: { "X-Time": time, "X-Signature": btoa("x".repeat(64)) } });
    const response = await worker.fetch(req, {});
    assert.equal(response.status, 403);
    assert.equal(response.headers.get("cache-control"), "no-store");
  }
});

test("禁抓清单中的页面拒绝声明身份的爬虫，不影响普通阅读和其他条目", async () => {
  const env = { ASSETS: { fetch: () => new Response("ok") } };
  const get = (ua, path = "/people/示例.html?x=1", cf = {}) => {
    const req = new Request("https://example.org" + path, { headers: { "User-Agent": ua } });
    req.cf = cf;
    return worker.fetch(req, env);
  };
  for (const ua of ["Googlebot", "GPTBot", "ChatGPT-User", "Claude-User", "ExampleAgent", ""]) {
    const response = await get(ua);
    assert.equal(response.status, 403);
    assert.equal(response.body, null);
    assert.equal(response.headers.get("Cache-Control"), "private, no-store");
  }
  assert.equal((await get("Mozilla/5.0", undefined, { verifiedBotCategory: "Search Engine Crawler" })).status, 403);
  assert.equal((await get("Mozilla/5.0 Chrome/125")).status, 200);
  assert.equal((await get("Googlebot", "/game/另一篇.html")).status, 403);
  assert.equal((await get("Googlebot", "/people/index.html")).status, 200);
});
