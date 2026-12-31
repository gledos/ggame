(() => {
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
  const cells = glyphs.flatMap((rows, sign) => Array.from({length: 16}, (_, i) => {
    const x = i % 4, y = Math.floor(i / 4);
    const pair = row => rows[row].slice(x * 2, x * 2 + 2);
    const bits = parseInt(pair(y * 2) + pair(y * 2 + 1), 2);
    return {x, y, sign, bits, char: blocks[bits]};
  }));
  const sample = cells[1];
  const mix = (a, b, f) => a + (b - a) * f;
  const ease = t => t * t * (3 - 2 * t);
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

  // 自绘低分辨率场景。整张牌和远景只在切换配色时重画。
  const scene = document.createElement("canvas");
  scene.width = 160;
  scene.height = 90;
  function landscape() {
    const c = scene.getContext("2d");
    const night = document.body.dataset.mdColorScheme === "slate";
    const rect = (x,y,w,h,ink) => {
      c.fillStyle = ink;
      c.fillRect(x,y,w,h);
    };
    let seed = 41;
    const random = n => Math.floor((seed = seed * 16807 % 2147483647) / 2147483647 * n);
    const sky = c.createLinearGradient(0,0,0,70);
    sky.addColorStop(0, night ? "#20234c" : "#78bcee");
    sky.addColorStop(1, night ? "#927998" : "#ffe7bb");
    rect(0,0,160,90,sky);
    if (night) for (let i=0; i<45; i++) rect(random(160),random(42),1,1,"#ffefc6");
    rect(131,9,12,12,night ? "#fff3cf" : "#fff9cc");
    for (const [x,y] of [[-5,21],[17,9],[113,30],[139,26]]) {
      const cloud = night ? "#615e88" : "#fff9ec";
      rect(x,y,28,3,cloud);
      rect(x+7,y-3,13,3,cloud);
    }
    for (let i=0; i<3; i++) {
      const layer = (night ? ["#59577c","#344864","#213949"] : ["#91b5ba","#64968a","#447764"])[i];
      for (let x=0; x<160; x+=5) {
        const y = 43 + 10*i + Math.round(6*Math.sin(x/11+i)) + random(5);
        rect(x,y,5,90-y,layer);
      }
    }
    for (const [x,y] of [[5,56],[21,60],[145,54],[154,61]]) {
      rect(x-1,y,3,14,"#503831");
      for (let i=0;i<4;i++) rect(x-8+2*i,y-4*i,17-4*i,5,night ? "#162e39" : "#335e4c");
    }
    rect(0,70,160,20,night ? "#22413e" : "#78a847");
    for (let i=0;i<135;i++) rect(random(160),70+random(20),1+random(5),1,i%2 ? "#132c352e" : "#ffe97438");
    for (const x of [7,13,27,32,116,124,150]) {
      const y = 73 + random(12);
      rect(x,y-4,1,5,"#38562f");
      rect(x-1,y-5,3,2,x%2 ? "#fff1b7" : "#ff995f");
    }
    for (const center of [28,80,132]) {
      rect(center-7,76,22,2,"#20232655");
      rect(center-3,51,6,26,"#684125");
      rect(center-2,54,3,23,"#a36c3d");
      rect(center-2,56,1,20,"#c98b52");
      rect(center-25,30,50,26,"#51311f");
      rect(center-24,31,48,24,"#93582f");
      for (let y=31;y<55;y+=6) {
        rect(center-24,y,48,5,"#db9e5d");
        rect(center-24,y,48,1,"#ffd693");
        for (let i=0;i<16;i++) {
          const x=center-24+random(46);
          rect(x,y+1+random(4),Math.min(center+24-x,2+random(8)),1,i%2 ? "#ffd28b66" : "#9a562c40");
        }
      }
    }
  }

  // 把块元素按四个象限绘制，避免系统字体替换、字距和抗锯齿造成白缝。
  function tile(bits, x, y, size, gap, ink, paper) {
    const sx = canvas.width / 640, sy = canvas.height / 360;
    if (!gap) {
      ctx.save();
      ctx.resetTransform();
    }
    for (let k=0;k<4;k++) {
      const fill = bits & (8 >> k) ? ink : paper;
      if (!fill) continue;
      const left = x + k%2 * size/2, top = y + (k>>1) * size/2;
      if (gap) {
        box(left+gap/2, top+gap/2, size/2-gap, size/2-gap, fill, gap*.6);
      } else {
        const l = Math.round(left*sx), t = Math.round(top*sy);
        box(l, t, Math.round((left+size/2)*sx)-l, Math.round((top+size/2)*sy)-t, fill);
      }
    }
    if (!gap) ctx.restore();
  }

  function draw(ms) {
    const step = (a,b) => ease(clamp((ms-a)/(b-a)));
    ctx.setTransform(canvas.width/640,0,0,canvas.height/360,0,0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0,0,640,360);
    const ink = color("primary"), text = color("on-surface");
    const paper = color("primary-container"), accent = color("tertiary-container");
    const reveal = step(1240,2020), group = step(2450,3230);
    const zoom = step(3460,4160) - step(5400,6030);
    const finish = step(7220,8330);
    if (finish) {
      ctx.globalAlpha = finish;
      ctx.drawImage(scene,0,0,640,360);
      ctx.globalAlpha = 1;
    }
    if (reveal < 1) {
      ctx.globalAlpha = 1-reveal;
      box(150,96,340,116,paper,32);
      const typed = "草方块".slice(0, Math.max(0, Math.floor((ms-120)/200)));
      if (typed) label(typed,320,154,72,text);
      box(326+36*typed.length,118,4,72,ink);
    }
    const pitch = mix(mix(18,40,reveal)+group*5,22,finish)+zoom*20;
    const spacing = mix(72,208,reveal);
    const first = mix(320-spacing,176,zoom);
    for (const [i,cell] of cells.entries()) {
      const opacity = reveal * (cell.sign ? 1-zoom : 1);
      if (!opacity) continue;
      const delay = (cell.y*12+cell.sign*4+cell.x)*23;
      const merged = i===1 ? step(4370,4930) : step(5860+delay,6300+delay);
      const land = step(7260+cell.y*170,8200+cell.y*170);
      const x = first + cell.sign*spacing + (cell.x-1.5)*pitch + 5.5*finish;
      const y = 154 + (cell.y-1.5)*pitch + land*23.5 - Math.sin(land*Math.PI)*22;
      const size = pitch - group*(1-finish)*9;
      ctx.globalAlpha = opacity*(1-finish);
      if (group) box(x-size/2,y-size/2,size,size,i===1 && zoom ? accent : paper,6*group);
      ctx.globalAlpha = opacity*(1-land);
      tile(cell.bits,x-size/2,y-size/2,size,4*(1-merged),ink,group ? null : paper);
      if (land) {
        ctx.globalAlpha = land;
        tile(blocks.indexOf(cell.char),x-size/2,y-size/2,size,0,"#301d16");
      }
    }
    if (zoom) {
      ctx.globalAlpha = zoom;
      const join = step(4370,4930);
      const x = mix(first-pitch/2,470,zoom), y = mix(154-1.5*pitch,144,zoom), size = mix(pitch-9,144,zoom);
      box(x-size/2-10,y-size/2-10,size+20,size+20,accent,16);
      tile(sample.bits,x-size/2,y-size/2,size,8*(1-join),color("on-tertiary-container"));
      ctx.globalAlpha = zoom*join;
      label("U+"+sample.char.codePointAt(0).toString(16).toUpperCase(),470,254,25,text);
    }
    ctx.globalAlpha = 1-finish;
    const caption = ms<1250 ? "输入「草方块」" : ms<2600 ? "拆成 8 行像素" :
      ms<3720 ? "每 2 × 2 个像素分成一组" : ms<5650 ? "右上角留空，拼成「▙」" : "换成四行块元素";
    label(caption,320,316,25,text);
    ctx.globalAlpha = 1;
  }

  const control = document.createElement("button");
  control.type = "button";
  control.className = "gg-icon-btn";
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const duration = 9000;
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
  landscape();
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
    landscape();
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
