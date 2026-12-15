// 游戏和谐 Wiki 的 Open Graph 封面：240×126，×5 = 1200×630
// 左：档案架；中：CRT 里的游戏画面被马赛克「和谐」；右：被涂黑的文件、红章、放大镜。
pal({
  k: "#14121f", x: "#0b0a12",
  n: "#1d2140", N: "#283058", m: "#36406e", M: "#4a5690",
  d: "#3e271f", D: "#5c3b2d", e: "#80553f", E: "#a06e50",
  b: "#b8915a", B: "#8a6a3e", c: "#dcc08a",
  v: "#5d7fa8", V: "#3f5a80", t: "#7a9a6a", T: "#55704a",
  g: "#77758a", G: "#4d4b5e", h: "#b4b1c2", H: "#dcdae4",
  s: "#6fb3dc", S: "#4a86b8", l: "#86cf6f", L: "#4c9a52", o: "#2f6b3e",
  p: "#f0e8d4", P: "#cbbfa3",
  r: "#d9434f", R: "#8f2639", y: "#f2c94c", Y: "#c99a2e",
  a: "#a8dcf0", A: "#6fa6c4",
  u: "#e7a07a", U: "#b0704f",
})
ramps("xknNmM", "dDeE", "BbcP", "VvA", "TtlL", "GghH", "SsA", "RryY")

// ---------- parts ----------
// 档案盒：正面 + 标签 + 拉手孔
function makeBox(name, base, dark, light) {
  sprite(name, { w: 14, h: 18 },
    rect(0, 0, 14, 18, base), vline(0, 0, 18, light), vline(13, 0, 18, dark), hline(0, 17, 14, dark),
    rect(3, 3, 8, 5, "p"), hline(4, 5, 6, "P"), hline(4, 6, 4, "P"),
    rect(5, 12, 4, 2, dark))
}
makeBox("_box_tan", "b", "B", "c")
makeBox("_box_blue", "v", "V", "A")
makeBox("_box_green", "t", "T", "l")
group("_boxes", ["_box_tan", "_box_tan", "_box_blue", "_box_green"])

// 竖放的文件夹脊
sprite("_spine_a", { w: 4, h: 16 }, rect(0, 0, 4, 16, "c"), vline(3, 0, 16, "B"), hline(0, 3, 4, "r"))
sprite("_spine_b", { w: 3, h: 15 }, rect(0, 0, 3, 15, "v"), vline(2, 0, 15, "V"), hline(0, 4, 3, "p"))
sprite("_spine_c", { w: 4, h: 17 }, rect(0, 0, 4, 17, "R"), vline(0, 0, 17, "r"), hline(0, 12, 4, "y"))

// 屏幕里的小勇者（朝右，举剑）
sprite("_hero", { outline: "k" }, `
  ..rrrr.....
  .rrrrrr..h.
  .rRuuuk..h.
  ..uuuuu..h.
  ..vvvvv.YYY
  .uvvvvvvu..
  ..vvvvv....
  ..VV.VV....
  ..kk.kk....`)

// 屏幕里的怪物（会被马赛克盖住）
sprite("_monster", { mx: true, outline: "k" }, `
  r..r..
  rrrrrr
  rRyRrr
  rrrrrr
  RrrrrR
  r.R..r`)

// ---------- 场景 ----------
scene("og_cover", { w: 240, h: 126, bg: "n" },
  // 墙：上暗下亮，带一条踢脚线；墙面竖向护墙板缝
  layer("wall",
    grad(0, 0, 240, 92, "nNm", "v", 0.6),
    (c) => { for (let x = 6; x < 240; x += 24) c.vline(x, 54, 38, "n") },
    hline(0, 53, 240, "M"),
  ),

  // 左侧档案架
  layer("shelf",
    rect(4, 6, 70, 88, "d"), box(4, 6, 70, 88, "k"),
    rect(6, 8, 66, 84, "x"),
    (c) => {
      for (const y of [8, 36, 64]) {
        c.rect(6, y + 22, 66, 4, "D"); c.hline(6, y + 22, 66, "E"); c.hline(6, y + 25, 66, "d")
      }
    },
    // 一层档案盒、一层文件夹脊、一层混放
    tile("_boxes", 8, 12, 4, 1, { reseed: true }),
    stamp("_spine_c", 64, 13), stamp("_spine_b", 68, 15),
    (c) => {
      const names = ["_spine_a", "_spine_b", "_spine_c", "_spine_a", "_spine_b"]
      let x = 8
      for (let i = 0; i < 15; i++) {
        const n = names[(i * 7 + 3) % names.length]
        const h = n === "_spine_b" ? 15 : n === "_spine_a" ? 16 : 17
        c.stamp(n, x, 58 - h)
        x += n === "_spine_b" ? 3 : 4
      }
    },
    // 倒下靠着的两本
    poly([70, 58, 72, 58, 66, 42, 64, 42], "c"), poly([67, 58, 69, 58, 63, 44, 61, 44], "v"),
    stamp("_box_tan", 8, 68), stamp("_box_green", 24, 68),
    // 一叠横放的纸
    rect(42, 80, 26, 6, "p"), hline(42, 82, 26, "P"), hline(42, 84, 26, "P"), hline(42, 85, 26, "B"),
    rect(44, 76, 22, 4, "c"), hline(44, 79, 22, "B"),
    shade([6, 8, 66, 6], 1, 0.5),
  ),

  // 桌面
  layer("desk",
    rect(0, 94, 240, 32, "D"), hline(0, 94, 240, "E"), hline(0, 95, 240, "e"),
    rect(0, 104, 240, 22, "d"),
    (c) => { for (let x = 0; x < 240; x += 40) c.hline(x + 6, 100, 18, "e") },
  ),

  // CRT 显示器
  layer("crt",
    // 机身
    rect(84, 18, 82, 70, "g"), box(84, 18, 82, 70, "k"),
    hline(85, 19, 80, "H"), vline(85, 19, 68, "h"),
    rect(85, 82, 80, 5, "G"),
    // 底座
    poly([104, 88, 146, 88, 152, 95, 98, 95], "G"), hline(98, 94, 54, "k"),
    // 屏幕外框
    rect(91, 24, 68, 52, "k"),
    // 屏幕内容
    clip([93, 26, 64, 48],
      grad(93, 26, 64, 34, "SsA", "v", 0.5),
      // 远山
      poly([93, 60, 106, 46, 118, 56, 132, 42, 148, 58, 157, 52, 157, 60], "o"),
      rect(93, 60, 64, 14, "L"), hline(93, 60, 64, "l"),
      (c) => { for (let x = 93; x < 157; x += 8) c.hline(x + 2, 66, 3, "o") },
      // 云
      ellipse(106, 32, 6, 2, "H"), ellipse(140, 35, 5, 2, "H"),
      stamp("_hero", 104, 50),
      stamp("_monster", 134, 52),
    ),
    // 马赛克：盖住怪物（「和谐」）
    (c) => {
      const cols = ["r", "R", "y", "L", "r", "R", "S", "r", "Y"]
      let i = 0
      for (let y = 49; y < 62; y += 3) for (let x = 132; x < 148; x += 3) {
        c.rect(x, y, 3, 3, cols[(i * 5 + (y >> 1)) % cols.length]); i++
      }
    },
    box(131, 48, 18, 15, "x"),
    // 屏幕扫描线 + 玻璃高光
    (c) => { for (let y = 27; y < 74; y += 2) c.recolor({ A: "s", s: "S", l: "L", L: "o", H: "h" }, [93, y, 64, 1], 0.35) },
    line(96, 29, 104, 29, "H"), line(96, 30, 99, 30, "H"),
    // 按钮与电源灯
    rect(144, 79, 3, 2, "k"), rect(149, 79, 3, 2, "k"), px(155, 80, "r"), px(156, 80, "r"),
    rect(92, 79, 30, 2, "G"),
  ),

  // 右侧：摊开的文件（被涂黑），红章，放大镜
  layer("papers",
    // 底下一张歪的
    poly([178, 98, 226, 92, 232, 120, 184, 126], "P"),
    (c) => { for (let i = 0; i < 4; i++) c.line(186 + i, 104 + i * 5, 222 + i, 99 + i * 5, "B") },
    line(187, 109, 205, 106.5, "x", 2),
    // 主文件
    rect(182, 30, 44, 62, "p"), box(182, 30, 44, 62, "k"),
    rect(226, 31, 2, 62, "x"), hline(183, 92, 44, "x"),
    // 文字行与涂黑条
    (c) => {
      const rows = [[4, 30, 0], [4, 22, 1], [4, 34, 0], [4, 14, 1], [4, 28, 0], [4, 32, 1], [4, 18, 0], [4, 26, 1], [4, 33, 0], [4, 20, 1]]
      let y = 38
      for (const [x, w, red] of rows) {
        if (red) c.rect(182 + x, y - 1, w, 3, "x")
        else c.hline(182 + x, y, w, "P")
        y += 5
      }
    },
    text(186, 33, "FILE 014", "G"),
    // 回形针
    vline(219, 27, 9, "h"), vline(222, 27, 7, "h"), hline(220, 26, 2, "h"), hline(220, 35, 2, "h"),
    // 放大镜
    line(168, 96, 177, 84, "D", 3), line(168, 96, 176, 85, "E", 1),
    ring(184, 76, 10, "k"), ring(184, 76, 9, "h"), ring(184, 76, 8, "G"),
    clip([184, 76, 7], recolor({ p: "a", P: "A", x: "V", k: "V", d: "a", D: "A", e: "a", E: "a", g: "a", G: "A", h: "a" })),
    px(180, 71, "H"), px(181, 70, "H"), px(179, 72, "H"),
  ),

  // 台灯光：从右上打下来的暖色
  layer("lamp_glow", { light: true }, poly([170, 0, 240, 0, 240, 94, 160, 94], "k")),

  // 红章放在灯光之后，保持红色
  layer("stamp",
    ring(212, 76, 8, "r"), ring(212, 76, 7, "R"),
    text(207, 74, "ARC", "r"),
  ),

  // 标题
  layer("title",
    text(186, 8, "GGAME", "y", { scale: 2, shadow: "R" }),
    text(186, 22, "WIKI ARCHIVE", "c"),
  ),

  // 显示器在墙上的投影
  layer("shadow", { shade: true },
    poly([166, 22, 172, 26, 172, 94, 166, 94], "k"),
    poly([4, 94, 76, 94, 80, 98, 8, 98], "k"),
  ),
)
