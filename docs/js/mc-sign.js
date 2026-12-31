(async () => {
  const root = document.querySelector("#sign-demo");
  if (!root || document.documentElement.hasAttribute("data-gg-archive")) return;
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (!ctx || !ctx.roundRect || !window.IntersectionObserver || !window.ResizeObserver) return;
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", root.textContent.trim());

  // 寒蝉点阵体 7px「草方块」，按原工具的 8 行画布采样。四位从左上读到右下。
  const glyphs = [
    ["00101000", "11111110", "01000100", "01111100", "00010000", "11111110", "00010000", "00000000"],
    ["00010000", "11111110", "00100000", "00111100", "00100100", "01000100", "10001100", "00000000"],
    ["01001000", "01011110", "11101010", "01001010", "01111110", "11001000", "00010110", "00000000"]
  ];
  const blocks = " ▗▖▄▝▐▞▟▘▚▌▙▀▜▛█";
  const cells = glyphs.flatMap((rows, glyph) => Array.from({length: 16}, (_, i) => {
    const x = i % 4, y = Math.floor(i / 4);
    const pair = row => rows[row].slice(x * 2, x * 2 + 2);
    const bits = parseInt(pair(y * 2) + pair(y * 2 + 1), 2);
    return {x, y, glyph, bits, char: blocks[bits]};
  }));
  const sample = cells[1];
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

  const centers = [178,462];
  function drawSigns(progress) {
    centers.forEach((center, i) => {
      const rise = progress(8660+i*135, 760, spatial);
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

  function draw(ms) {
    const progress = (start, duration, curve = effects) => curve(clamp((ms-start)/duration));
    ctx.setTransform(canvas.width/640,0,0,canvas.height/360,0,0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0,0,640,360);
    const ink = color("primary"), text = color("on-surface");
    const paper = color("primary-container"), accent = color("tertiary-container");
    const reveal = progress(1240,400);
    const zoom = progress(4960,710,spatial) - progress(6910,650,spatial);
    const focus = clamp(zoom);
    drawSigns(progress);
    if (reveal < 1) {
      ctx.globalAlpha = 1-reveal;
      const count = Math.min(3, Math.max(0, Math.floor((ms-60)/210)));
      const pulse = progress(270+(count-1)*210,330,spatial);
      const width = 118+72*(count ? count-1+pulse : 0);
      box(320-width/2,96,width,116,paper,58-count*8);
      for (let n=0; n<count; n++) {
        const pop = progress(270+n*210,350,spatial);
        if (pop) label("草方块"[n],320+72*n-(width-118)/2,154+18*(1-pop),72*pop,text);
      }
      box(325+(width-118)/2,118,4,72,ink);
    }
    for (const [i,cell] of cells.entries()) {
      const {glyph, x:col, y:row} = cell;
      const offset = glyph*62 + (col+row)*23;
      const fontScale = progress(1240+glyph*60,610,spatial);
      const spread = progress(2740+offset,680,spatial);
      const split = progress(2740+offset,480);
      const group = progress(3850+offset,550,spatial);
      const opacity = progress(1240+glyph*60,300) * (glyph ? (1-focus)**2 : 1);
      if (!opacity) continue;
      const delay = (row*12+glyph*4+col)*22;
      const merged = i===1 ? progress(5870,460) : progress(7360+delay,380);
      const arrival = 8980+glyph*185+row*22;
      const land = progress(arrival,830,spatial);
      const settle = progress(arrival,520);
      const pitch = 18+14*fontScale+8*spread+group*5+(glyph ? 0 : zoom*20);
      const origin = 320+(glyph-1)*(72+80*fontScale+56*spread) + (glyph ? 190 : 64)*zoom;
      // 普通牌宽 20 点。每字 8 点，第三个字从下一块牌的左端起排。
      const target = centers[Math.floor(glyph/2)] + (glyph%2*8-6)*12;
      const x = mix(origin+(col-1.5)*pitch,target+(col-1.5)*24,land);
      const y = mix(154+(row-1.5)*pitch,114+(row-1.5)*24,land)
        - Math.sin(Math.PI*clamp(land))*32;
      const size = mix(pitch-group*9,24,land);
      ctx.globalAlpha = opacity*(1-settle);
      if (group) box(x-size/2,y-size/2,size,size,i===1 && zoom ? accent : paper,6*group);
      // 先连成完整字形。拆分时才显示空白格，包括字形下方的第八行。
      const gap = 4*split*(1-merged);
      if (split && !group) {
        ctx.globalAlpha = opacity*split;
        tile(15,x-size/2,y-size/2,size,gap,paper);
        ctx.globalAlpha = opacity;
      }
      tile(cell.bits,x-size/2,y-size/2,size,gap,ink);
      if (settle) {
        ctx.globalAlpha = settle;
        tile(blocks.indexOf(cell.char),x-size/2,y-size/2,size,0,"#1d1d21");
      }
    }
    if (focus) {
      ctx.globalAlpha = focus;
      const join = progress(5870,460);
      const x = mix(89.5,470,zoom), y = mix(86.5,144,zoom)-52*Math.sin(focus*Math.PI);
      const size = mix(36,144,zoom);
      box(x-size/2-10,y-size/2-10,size+20,size+20,accent,35-19*join);
      tile(sample.bits,x-size/2,y-size/2,size,8*(1-join),color("on-tertiary-container"));
      ctx.globalAlpha = focus*join;
      label("U+"+sample.char.codePointAt(0).toString(16).toUpperCase(),470,254,25,text);
    }
    for (const [start,end,caption] of captions) {
      if (ms<start || ms>end) continue;
      const enter = progress(start,360,spatial);
      const exit = progress(end-170,170);
      ctx.globalAlpha = clamp(enter)*(1-exit);
      label(caption,320,316+18*(1-enter)-10*exit,25,text);
    }
    ctx.globalAlpha = 1;
  }

  const captions = [
    [0,1290,"输入「草方块」"],
    [1260,2790,"换成 7 px 的寒蝉点阵体"],
    [2760,3980,"拆成 8 行像素"],
    [3950,5150,"每 2 × 2 个像素分成一组"],
    [5120,7130,"右上角留空，拼成「▙」"],
    [7100,8780,"换成四行块元素"]
  ];
  const control = document.createElement("button");
  control.type = "button";
  control.className = "gg-icon-btn";
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const duration = 10500;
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
    draw(elapsed);
    if (elapsed < duration) frame = requestAnimationFrame(tick);
    else icon();
  }
  function sync() {
    cancelAnimationFrame(frame);
    previous = null;
    if (visible && !paused && !document.hidden && elapsed < duration) frame = requestAnimationFrame(tick);
  }
  control.onclick = () => {
    if (elapsed === duration) elapsed = 0;
    else paused = !paused;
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
  const theme = new MutationObserver(() => draw(elapsed));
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
