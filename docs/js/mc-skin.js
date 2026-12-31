(() => {
  const root = document.querySelector("#skin-demo");
  if (!root || document.documentElement.hasAttribute("data-gg-archive")) return;
  const get = s => root.querySelector(s);
  const base = document.currentScript.src;
  const cases = {base:"autumnscarf", neck:"bleu", legs:"illaria", waist:"bleu", layers:"autumnscarf"};
  const skins = {
    bleu: ["Bleu", "#dbe7fa"],
    autumnscarf: ["Autumn Scarf", "#f5e1cd"],
    illaria: ["Illaria", "#eadff1"]
  };
  const images = {};
  const stage = get(".mc-model");
  const canvas = get(".mc-webgl");
  const closeup = get(".mc-zoom svg");
  const outlines = root.querySelectorAll(".mc-model polygon");
  const flat = get(".mc-fallback");
  let topic = "base", skin = cases.base, alternative = false, angle = -24;
  let viewer, resize, loaded, regions;

  function explain() {
    const blue = skin === "bleu";
    const scarf = skin === "autumnscarf";
    const inner = topic === "layers" && alternative;
    const name = skins[skin][0];
    flat.setAttribute("aria-label", name+" 正面");
    // x、y 从正面中心八列的左上角起算，y=12 是腿部第一行。
    let date, title, note, action, crop, mark, caption;
    if (topic === "base" || topic === "neck") {
      date = "2021年5月初 · 领口";
      title = blue ? "第二格仍有肤色" : "只露出一格";
      note = blue ? "从头部下方向下数，第二行中间还有 4 个肤色像素。按当时创作者的说法，领口需要再提高一格。" :
        (scarf ? "红围巾从第二行开始，" : "白色衣领从第二行开始，") + "只有第一行中央露出肤色，符合当时创作者描述的领口要求。";
      action = blue ? "对照一格领口" : "对照两格领口";
      crop = [0,5]; mark = blue ? [2,0,4,2] : [3,0,2,1]; caption = "从脖子下方开始数";
    } else if (topic === "legs") {
      date = alternative ? "2021年5月中旬 · 膝盖" : "2025年7月 · 腿部";
      title = alternative ? "膝盖在哪里？" : blue ? "第 2 至 5 行有肤色" : skin === "illaria" ? "裙摆下方露出两行" : "袜口上方露出两行";
      note = alternative ? "当时有创作者说肤色不能高于膝盖，但没说膝盖对应哪一格。图中保留行号，方便与后来的五格要求对照。" :
        "从腿顶往下数，前 5 行不能出现肤色。" + (blue ? "短裤只盖住第一行。" : skin === "illaria" ? "第 1 行两侧和第 2、3 行都有肤色，第 4 行才到白袜。" : "第 2、3 行在这个范围内，白袜从第 4 行开始。");
      action = alternative ? "看五格要求" : "对照早期说法";
      crop = [12,6]; mark = [0,12,8,alternative ? 0 : 5]; caption = "从腿部顶端开始数";
    } else if (topic === "waist") {
      const rows = alternative ? 3 : 4;
      date = "时间不明 · 腹部与后背";
      title = alternative ? "三格正好到边界" : "四格会超过限制";
      note = "这件衣服盖住了腰部。虚线框假设衣摆与裤腰之间露出 " + rows + " 格。上文记录的是超过 3 格会被退回。";
      action = alternative ? "试看四格" : "试看三格";
      crop = [6,6]; mark = [0,12-rows,8,rows]; caption = "高度示意 · 未改动原图";
    } else {
      date = "双层皮肤 · " + (inner ? "仅内层" : "完整");
      title = scarf ? (inner ? "两侧各露出一格" : "外层盖住了两格") : "哪些像素在外层？";
      note = scarf ? "看腿顶第一行的左右两端。切换外层，深灰色衣摆和内层肤色会互相替换。这个例子只演示遮盖关系。" :
        (blue ? "看白色上衣下方的高光和蓝色外套。" : "看发梢和衣服下摆的深色细节。") + "切换外层，观察哪些像素来自另一张贴图层。";
      action = inner ? "恢复外层" : "隐藏外层";
      crop = scarf ? [12,5] : [7,6]; mark = scarf ? [0,12,8,1] : [0,7,8,6]; caption = scarf ? "比较第一行两端" : "比较衣服下摆";
    }
    regions = topic === "layers" && scarf ? [[0,12,1,1],[7,12,1,1]] : [mark];
    get(".mc-text span").textContent = date;
    get(".mc-text strong").textContent = title;
    get(".mc-text div").textContent = note;
    get(".mc-compare").textContent = action;
    get(".mc-caption").textContent = caption;
    get(".mc-stage").style.setProperty("--tint",skins[skin][1]);
    canvas.setAttribute("aria-label", name + "，可拖动或按左右方向键旋转");
    for (const b of root.querySelectorAll("[data-case],[data-skin]")) {
      b.setAttribute("aria-pressed",b.dataset.case === topic || b.dataset.skin === skin);
    }
    const image = images[skin];
    const ctx = flat.getContext("2d");
    ctx.clearRect(0,0,16,32);
    // 细手臂模型正面。内外层按各自的 UV 坐标合成，放大图与无 WebGL 时的正面图共用。
    for (const [x,y,w,h,u,v,a,b] of [
      [4,0,8,8,8,8,40,8],[4,8,8,12,20,20,20,36],
      [1,8,3,12,44,20,44,36],[12,8,3,12,36,52,52,52],
      [4,20,4,12,4,20,4,36],[8,20,4,12,20,52,4,52]
    ]) {
      ctx.drawImage(image,u,v,w,h,x,y,w,h);
      if (!inner) ctx.drawImage(image,a,b,w,h,x,y,w,h);
    }
    zoom(ctx,...crop);
    if (viewer) {
      if (loaded !== skin) viewer.loadSkin(image,{model:"slim"});
      loaded = skin;
      viewer.playerObject.skin.setOuterLayerVisible(!inner);
      turn(angle);
    }
  }

  function zoom(ctx,start,count) {
    const pixels = ctx.getImageData(4,8+start,8,count).data;
    let svg = "";
    const offset = (118-count*18)/2;
    for (let row=0; row<count; row++) {
      const top = offset+row*18;
      svg += `<text x="24" y="${top+13}" text-anchor="end">${(start+row)%12+1}</text>`;
      for (let col=0; col<8; col++) {
        const i = (row*8+col)*4;
        svg += `<rect x="${37+18*col}" y="${top}" width="18" height="18" fill="rgb(${pixels.slice(i,i+3).join(",")})" stroke="#80808066" stroke-width=".7"/>`;
      }
    }
    for (const [x,y,w,h] of regions) {
      if (!h) continue;
      const top = offset+(y-start)*18;
      const box = `x="${37+x*18}" y="${top}" width="${w*18}" height="${h*18}" fill="none"`;
      const dash = topic === "waist" ? 'stroke-dasharray="5 3"' : "";
      svg += `<rect ${box} ${dash} stroke="white" stroke-width="4"/><rect ${box} ${dash} stroke="#cc3654" stroke-width="2"/>`;
      if (regions.length === 1) svg += `<path d="M187 ${top}h5v${18*h}h-5" fill="none" stroke="currentColor"/>
        <text x="199" y="${top+9*h+4}">${h}</text>`;
    }
    closeup.innerHTML = svg;
    closeup.setAttribute("aria-label",skins[skin][0]+" 正面，"+get(".mc-text strong").textContent);
  }

  function turn(degrees) {
    angle = degrees;
    if (!viewer) return;
    const camera = viewer.camera;
    const a = angle*Math.PI/180, d = camera.position.length();
    const tilt = angle === 0 || angle === 180 ? 0 : .085;
    camera.position.set(-d*Math.sin(a)*Math.cos(tilt),d*Math.sin(tilt),d*Math.cos(a)*Math.cos(tilt));
    viewer.controls.update();
    viewer.render();
    // 将正面框投影到模型上。转到背面时隐藏，避免把正面规则套到背面。
    const point = (i,j) => {
      const p = camera.position.clone().set(i-4,8-j,2.32).project(camera);
      return [50+50*p.x,50-50*p.y].join(",");
    };
    outlines.forEach((outline,index) => {
      const [x,y,w,h] = regions[index] || [];
      outline.setAttribute("stroke-dasharray",topic === "waist" ? "4 3" : "none");
      outline.setAttribute("points",h && Math.cos(a) > .62 ?
        [point(x,y),point(x+w,y),point(x+w,y+h),point(x,y+h)].join(" ") : "");
    });
  }

  function bind() {
    root.onclick = e => {
      const button = e.target.closest("button");
      if (!button) return;
      const data = button.dataset;
      if (data.turn) {
        const n = Number(data.turn);
        return turn(Math.abs(n) === 45 ? angle+n : n);
      }
      if (data.case) {
        topic = data.case;
        skin = cases[topic];
        alternative = false;
      } else if (data.skin) {
        skin = data.skin;
        if (topic === "base" || topic === "neck") topic = skin === "bleu" ? "neck" : "base";
      } else if (topic === "base" || topic === "neck") {
        topic = topic === "base" ? "neck" : "base";
        skin = cases[topic];
      } else alternative = !alternative;
      if (data.case || Math.cos(angle*Math.PI/180) <= .62) angle = -24;
      explain();
    };
    canvas.onkeydown = e => {
      if (!["ArrowLeft","ArrowRight","Home"].includes(e.key)) return;
      e.preventDefault();
      turn(e.key === "Home" ? 0 : angle+(e.key === "ArrowLeft" ? -15 : 15));
    };
    let drag;
    canvas.onpointerdown = e => {
      canvas.setPointerCapture(e.pointerId);
      drag = [e.clientX,angle];
    };
    canvas.onpointermove = e => {
      if (drag) turn(drag[1]+(e.clientX-drag[0])*190/stage.clientWidth);
    };
    canvas.onlostpointercapture = () => drag = null;
  }

  async function load() {
    try {
      await Promise.all(Object.keys(skins).map(async id => {
        const image = new Image();
        image.src = new URL("../css/mc-skin/"+id+".png",base);
        await image.decode();
        images[id] = image;
        const head = get(`[data-skin="${id}"] canvas`).getContext("2d");
        head.drawImage(image,8,8,8,8,0,0,8,8);
        head.drawImage(image,40,8,8,8,0,0,8,8);
      }));
    } catch {
      get(".mc-text div").textContent = "皮肤贴图加载失败，请刷新重试。";
      return;
    }
    if (!root.isConnected) return;
    bind();
    explain();
    flat.hidden = false;
    try {
      await import(new URL("skinview3d-3.4.1.js",base).href);
      if (!root.isConnected) return;
      viewer = new window.skinview3d.SkinViewer({
        canvas, width:stage.clientWidth, height:stage.clientHeight, renderPaused:true,
        zoom:.94, fov:26, pixelRatio:Math.min(devicePixelRatio || 1,2)
      });
      viewer.controls.enabled = false;
      canvas.style.touchAction = "pan-y";
      flat.hidden = true;
      explain();
      resize = new ResizeObserver(() => {
        if (!stage.clientWidth || !stage.clientHeight) return;
        viewer.setSize(stage.clientWidth,stage.clientHeight);
        turn(angle);
      });
      resize.observe(stage);
    } catch {
      viewer?.dispose();
      viewer = null;
      canvas.hidden = true;
      flat.hidden = false;
      get(".mc-angles").textContent = "正面预览";
      get(".mc-hint").textContent = "当前浏览器仅显示平面图。";
    }
  }

  const nearby = new IntersectionObserver(entries => {
    if (entries.some(entry => entry.isIntersecting)) {
      nearby.disconnect();
      load();
    }
  },{rootMargin:"700px"});
  nearby.observe(root);
  const leave = new MutationObserver(() => {
    if (root.isConnected) return;
    leave.disconnect();
    nearby.disconnect();
    resize?.disconnect();
    viewer?.dispose();
  });
  leave.observe(document.body,{childList:true,subtree:true});
})();
