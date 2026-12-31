(async () => {
  const root = document.querySelector("#sign-demo");
  if (!root || document.documentElement.hasAttribute("data-gg-archive")) return;
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (!ctx || !ctx.roundRect || !window.IntersectionObserver || !window.ResizeObserver) return;
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", root.textContent.trim());

  // 固定示例的字形数据。每行八位，最高位在左，末行留空。
  const example = [..."草方块"];
  const font = {
    草: [0x28, 0xfe, 0x44, 0x7c, 0x10, 0xfe, 0x10, 0x00],
    方: [0x10, 0xfe, 0x20, 0x3c, 0x24, 0x44, 0x8c, 0x00],
    块: [0x48, 0x5e, 0xea, 0x4a, 0x7e, 0xc8, 0x16, 0x00]
  };
  if (example.some(char => !font[char])) return;
  const blocks = " ▗▖▄▝▐▞▟▘▚▌▙▀▜▛█";
  const glyphWidth = 8, capacity = 20, dot = 12;
  const perSign = Math.floor(capacity / glyphWidth);
  const signCount = Math.ceil(example.length / perSign);
  const centers = Array.from({length: signCount}, (_, i) => 320+(i-(signCount-1)/2)*284);

  // 每段只写时长。字幕相对本段起点入场，相邻两句交叠 30 毫秒。
  const stages = [
    ["input", 1240, 0, "输入「"+example.join("")+"」"],
    ["font", 1500, 20, "换成 7 px 的寒蝉点阵体"],
    ["pixels", 1110, 20, "拆成 8 行像素"],
    ["groups", 1110, 100, "每 2 × 2 个像素分成一组"],
    ["detail", 1950, 160, "右上角留空，拼成「▙」"],
    ["merge", 1750, 190, "换成四行块元素"],
    ["signs", 1840, 90, ""]
  ];
  const start = {};
  const captions = [];
  let duration = 0;
  for (const [name, length, delay, text] of stages) {
    start[name] = duration;
    const enter = duration + delay;
    if (captions.length && !captions.at(-1).end) captions.at(-1).end = enter + 30;
    if (text) captions.push({enter, text});
    duration += length;
  }
  if (!captions.at(-1).end) captions.at(-1).end = duration;
  const stagger = {key:210, font:60, glyph:62, diagonal:23, merge:22, sign:135, land:185, row:22};
  const joinStart = start.detail + 910;

  // 每个 2 × 2 小格按左上、右上、左下、右下取四位。落点和错时只算一次。
  function prepareGlyph(char, glyph) {
    const rows = font[char];
    const center = centers[Math.floor(glyph/perSign)];
    const left = center + (glyph%perSign*glyphWidth-capacity/2)*dot;
    return Array.from({length: 16}, (_, i) => {
      const col = i%4, row = Math.floor(i/4);
      const shift = 6-2*col;
      const bits = ((rows[row*2] >> shift & 3) << 2) | (rows[row*2+1] >> shift & 3);
      return {
        glyph, bits, dx:col-1.5, dy:row-1.5,
        targetX:left+(col*2+1)*dot,
        offset:glyph*stagger.glyph+(col+row)*stagger.diagonal,
        merge:start.merge+450+((row*example.length+glyph)*4+col)*stagger.merge,
        arrival:start.signs+320+glyph*stagger.land+row*stagger.row
      };
    });
  }
  const cells = example.flatMap(prepareGlyph);
  const sample = cells.find(cell => cell.glyph === 0 && blocks[cell.bits] === "▙");
  if (!sample) return;
  const code = "U+" + blocks[sample.bits].codePointAt(0).toString(16).toUpperCase();
  const mix = (a, b, f) => a + (b - a) * f;
  // 位移带一次轻微回弹，透明度和像素间距只在 0～1 之间变化。
  const spatial = t => 1 - (1-t)**3 * (1-3.6*t);
  const effects = t => 1 - (1-t)**3;
  const clamp = t => Math.max(0, Math.min(1, t));
  const css = getComputedStyle(root);
  const color = name => css.getPropertyValue("--gg-" + name).trim();
  function box(x, y, w, h, fill, r = 0) {
    ctx.fillStyle = fill;
    if (r) {
      ctx.beginPath();
      ctx.roundRect(x, y, w, h, r);
      ctx.fill();
    } else {
      ctx.fillRect(x, y, w, h);
    }
  }
  function label(text, x, y, size, fill) {
    ctx.font = '600 ' + size + 'px system-ui, sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = fill;
    ctx.fillText(text, x, y);
  }

  const texture = new Image();
  texture.src = new URL("../css/mc-sign/sign.png", document.currentScript.src);
  try {
    await texture.decode();
  } catch {
    return;
  }
  if (!root.isConnected) return;

  function drawSigns(progress) {
    centers.forEach((center, i) => {
      const rise = progress(start.signs+i*stagger.sign, 760, spatial);
      if (!rise) return;
      ctx.save();
      ctx.translate(center, 328 + (1-rise)*100);
      ctx.scale(.88+.12*rise, rise);
      ctx.globalAlpha = clamp(rise);
      ctx.drawImage(texture, 2,16,2,14, -11,-154,22,154);
      ctx.drawImage(texture, 2,2,24,12, -132,-286,264,132);
      ctx.restore();
    });
  }

  // 把块元素按四个象限绘制，避免系统字体替换、字距和抗锯齿造成白缝。
  function tile(bits, x, y, size, gap, ink) {
    const sx = canvas.width / 640, sy = canvas.height / 360;
    if (!gap) {
      ctx.save();
      ctx.resetTransform();
    }
    for (let k=0;k<4;k++) {
      if (!(bits & (8 >> k))) continue;
      const left = x + k%2 * size/2, top = y + (k>>1) * size/2;
      if (gap) {
        box(left+gap/2, top+gap/2, size/2-gap, size/2-gap, ink, gap*.6);
      } else {
        const l = Math.round(left*sx), t = Math.round(top*sy);
        box(l, t, Math.round((left+size/2)*sx)-l, Math.round((top+size/2)*sy)-t, ink);
      }
    }
    if (!gap) ctx.restore();
  }

  function drawInput(ms, progress, {paper, text, ink}) {
    const reveal = progress(start.font,400);
    if (reveal === 1) return;
    ctx.globalAlpha = 1-reveal;
    const firstKey = start.input+270;
    const count = Math.min(example.length, Math.max(0, 1+Math.floor((ms-firstKey)/stagger.key)));
    if (count < example.length) nextDraw = Math.min(nextDraw, firstKey+count*stagger.key);
    const pulse = progress(firstKey+(count-1)*stagger.key,330,spatial);
    const width = 118+72*(count ? count-1+pulse : 0);
    box(320-width/2,96,width,116,paper,58-count*8);
    for (let n=0; n<count; n++) {
      const pop = progress(firstKey+n*stagger.key,350,spatial);
      if (pop) label(example[n],320+72*n-(width-118)/2,154+18*(1-pop),72*pop,text);
    }
    box(325+(width-118)/2,118,4,72,ink);
  }

  function drawCells(progress, zoom, {ink, paper, accent}) {
    const focus = clamp(zoom);
    const glyphs = example.map((_, i) => {
      const at = start.font+i*stagger.font;
      return {
        scale:progress(at,610,spatial),
        opacity:progress(at,300) * (i ? (1-focus)**2 : 1)
      };
    });
    for (const cell of cells) {
      const {glyph, dx, dy, offset, arrival, bits} = cell;
      const {scale, opacity} = glyphs[glyph];
      if (!opacity) continue;
      const settle = progress(arrival,520);
      if (!bits && settle === 1) continue;
      const spread = progress(start.pixels+offset,680,spatial);
      const split = progress(start.pixels+offset,480);
      const group = progress(start.groups+offset,550,spatial);
      const merged = cell === sample ? progress(joinStart,460) : progress(cell.merge,380);
      const land = progress(arrival,830,spatial);
      const pitch = 18+14*scale+8*spread+group*5+(glyph ? 0 : zoom*20);
      const origin = 320+(glyph-(example.length-1)/2)*(72+80*scale+56*spread) + (glyph ? 190 : 64)*zoom;
      const x = mix(origin+dx*pitch,cell.targetX,land);
      const y = mix(154+dy*pitch,114+dy*2*dot,land) - Math.sin(Math.PI*clamp(land))*32;
      const size = mix(pitch-group*9,2*dot,land);
      const left = x-size/2, top = y-size/2;
      if (settle < 1) {
        ctx.globalAlpha = opacity*(1-settle);
        if (group) box(left,top,size,size,cell === sample && zoom ? accent : paper,6*group);
        const gap = 4*split*(1-merged);
        if (split && !group) {
          ctx.globalAlpha = opacity*split;
          tile(15,left,top,size,gap,paper);
          ctx.globalAlpha = opacity;
        }
        if (bits) tile(bits,left,top,size,gap,ink);
      }
      if (settle && bits) {
        ctx.globalAlpha = settle;
        tile(bits,left,top,size,0,"#1d1d21");
      }
    }
  }

  function drawDetail(progress, zoom, {accent, onAccent, text}) {
    const focus = clamp(zoom);
    if (!focus) return;
    ctx.globalAlpha = focus;
    const join = progress(joinStart,460);
    const sourceX = 320-(example.length-1)*104+sample.dx*45;
    const x = mix(sourceX,470,zoom);
    const y = mix(154+sample.dy*45,144,zoom)-52*Math.sin(focus*Math.PI);
    const size = mix(36,144,zoom);
    box(x-size/2-10,y-size/2-10,size+20,size+20,accent,35-19*join);
    tile(sample.bits,x-size/2,y-size/2,size,8*(1-join),onAccent);
    ctx.globalAlpha = focus*join;
    label(code,470,254,25,text);
  }

  function palette() {
    return {
      ink:color("primary"), text:color("on-surface"), paper:color("primary-container"),
      accent:color("tertiary-container"), onAccent:color("on-tertiary-container")
    };
  }
  let colors = palette();
  let nextDraw = 0;
  function draw(ms) {
    // 记录下一次可能改变画面的时间。静止时保留画布，缩放和配色变化仍可直接重画。
    nextDraw = duration;
    function progress(at, length, curve = effects) {
      if (ms < at) nextDraw = Math.min(nextDraw, at);
      else if (ms < at+length) nextDraw = ms;
      return curve(clamp((ms-at)/length));
    }
    ctx.setTransform(canvas.width/640,0,0,canvas.height/360,0,0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0,0,640,360);
    const zoom = progress(start.detail,710,spatial) - progress(start.merge,650,spatial);
    drawSigns(progress);
    drawInput(ms, progress, colors);
    drawCells(progress, zoom, colors);
    drawDetail(progress, zoom, colors);
    for (const {enter, end, text} of captions) {
      if (ms>end) continue;
      const rise = progress(enter,360,spatial);
      if (ms<enter) continue;
      const exit = progress(end-170,170);
      ctx.globalAlpha = clamp(rise)*(1-exit);
      label(text,320,316+18*(1-rise)-10*exit,25,colors.text);
    }
    ctx.globalAlpha = 1;
  }

  const control = document.createElement("button");
  control.type = "button";
  control.className = "gg-icon-btn";
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let elapsed = motion.matches ? duration : 0;
  let paused = false, visible = false, frame = 0, previous = null;
  function icon() {
    const end = elapsed === duration;
    const action = end ? "重播" : paused ? "继续播放" : "暂停";
    const path = end ? "M12 5V1L7 6l5 5V7a6 6 0 0 1 6 6 6 6 0 0 1-6 6 6 6 0 0 1-6-6H4a8 8 0 0 0 8 8 8 8 0 0 0 8-8 8 8 0 0 0-8-8" :
      paused ? "M8 5v14l11-7z" : "M6 19h4V5H6zm8-14v14h4V5z";
    control.toggleAttribute("data-end",end);
    control.setAttribute("aria-label",action+"告示牌演示");
    control.title = action;
    control.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+path+'"/></svg>';
  }
  function tick(now) {
    elapsed = Math.min(duration, elapsed + now - (previous ?? now));
    previous = now;
    if (elapsed >= nextDraw) draw(elapsed);
    if (elapsed < duration) frame = requestAnimationFrame(tick);
    else icon();
  }
  function sync() {
    cancelAnimationFrame(frame);
    previous = null;
    if (visible && !paused && !document.hidden && elapsed < duration) frame = requestAnimationFrame(tick);
  }
  control.onclick = () => {
    if (elapsed === duration) {
      elapsed = 0;
      nextDraw = 0;
    } else paused = !paused;
    icon();
    sync();
  };
  function reduce() {
    if (!motion.matches) return;
    elapsed = duration;
    paused = false;
    sync();
    icon();
    draw(elapsed);
  }
  icon();
  root.replaceChildren(canvas,control);
  const resize = new ResizeObserver(() => {
    canvas.width = Math.round(root.clientWidth * devicePixelRatio);
    canvas.height = Math.round(canvas.width * 9/16);
    draw(elapsed);
  });
  resize.observe(root);
  const view = new IntersectionObserver(([entry]) => {
    visible = entry.intersectionRatio >= .5;
    sync();
  },{threshold:.5});
  view.observe(root);
  const theme = new MutationObserver(() => {
    colors = palette();
    draw(elapsed);
  });
  theme.observe(document.body,{attributes:true,attributeFilter:["data-md-color-scheme"]});
  motion.addEventListener("change",reduce);
  document.addEventListener("visibilitychange",sync);
  const leave = new MutationObserver(() => {
    if (root.isConnected) return;
    cancelAnimationFrame(frame);
    view.disconnect();
    resize.disconnect();
    theme.disconnect();
    leave.disconnect();
    motion.removeEventListener("change",reduce);
    document.removeEventListener("visibilitychange",sync);
  });
  leave.observe(document.body,{childList:true,subtree:true});
})();
