import assert from "node:assert/strict";
import test from "node:test";
import worker, { RepoCounts } from "../worker.mjs";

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
