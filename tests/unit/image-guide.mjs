// 仅用 Node 和合成像素，验证内核边界和公共坐标。无需媒体库或 npm。
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { join } from "node:path";
import { runInThisContext, runInNewContext } from "node:vm";

const dir = fileURLToPath(new URL(".", import.meta.url));
const output = join(dir, "../../docs/js/compare");
const api = runInThisContext(
  "(()=>{" + readFileSync(join(output, "engine.js"), "utf8") + ";return {checkSize,regions,colorFor}})()",
);
for (const name of ["scalar", "simd"]) {
  const { instance } = await WebAssembly.instantiate(readFileSync(join(output, name + ".wasm")), {
    env: { sqrt: Math.sqrt },
  });
  const w = instance.exports;
  test(name + " 尺寸上限、越界与同图", () => {
    for (const align of [true, false]) {
      const size = align ? w.align_limit() : w.diff_limit();
      api.checkSize(w, size, size, align);
      assert.throws(() => api.checkSize(w, size + 1, size, align), RangeError);
      assert.throws(() => api.checkSize(w, 0, size, align), RangeError);
      const ptr = w.reserve(size * size, +align);
      assert.ok(ptr);
      if (align) {
        w.edge(size, size, 0);
        w.scaled_edge(size, size, 1);
      } else {
        new Uint8Array(w.memory.buffer, ptr, 8 * size * size).fill(80);
        const d = new Float32Array(w.memory.buffer, w.diff(size, size), size * size);
        assert.equal(d.some(Boolean), false);
        const pixels = new Uint8Array(size * size * 4);
        assert.deepEqual(api.regions(d, pixels, pixels, size, size), []);
      }
    }
  });
  test(name + " 已知水平位移", () => {
    const size = 72,
      ptr = w.reserve(size * size, 1);
    const bytes = new Uint8Array(w.memory.buffer, ptr, size * size * 4);
    for (const slot of [0, 1]) {
      bytes.fill(0);
      for (let y = 12; y < 50; y++) for (let x = 15; x < 45; x++) bytes[(y * size + x + slot * 4) * 4] = 255;
      w.edge(size, size, slot);
    }
    const score = (dx) => w.dot(size, size, 3, 1, 1, dx, 0);
    assert.ok(score(-4) > 0.999 && score(-4) > score(0));
  });
}
test("浅色和深色底图的描边不同", () => {
  const region = { points: [0] };
  const ink = (v) => api.colorFor([v, v, v, 255], region).ink;
  assert.notEqual(ink(0), ink(255));
});

test("站内 Worker 仍提供对齐和检测入口", () => {
  const context = { self: {} };
  runInNewContext(readFileSync(join(dir, "../../docs/js/image-align.js"), "utf8"), context);
  for (const name of ["ggAlign", "ggDiff"]) assert.equal(typeof context.self[name], "function", name);
});
