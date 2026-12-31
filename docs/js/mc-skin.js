(() => {
  const root = document.querySelector("#skin-demo");
  if (!root || document.documentElement.hasAttribute("data-gg-archive")) return;
  const get = s => root.querySelector(s);
  const base = document.currentScript.src;
  const skins = {
    bleu: {
      name: "Bleu", author: "tallymarks", tint: "#dbe7fa",
      collar: "neck",
      collarNote: "从头部下方向下数，第二行中间还有 4 个肤色像素。按当时创作者的说法，领口需要再提高一格。",
      legTitle: "第 2 至 5 行有肤色",
      legNote: "短裤只盖住第一行。"
    },
    autumnscarf: {
      name: "Autumn Scarf", author: "ebb", tint: "#f5e1cd",
      collar: "base",
      collarNote: "红围巾从第二行开始，只有第一行中央露出肤色，符合当时创作者描述的领口要求。",
      legTitle: "袜口上方露出两行",
      legNote: "第 2、3 行在这个范围内，白袜从第 4 行开始。"
    },
    illaria: {
      name: "Illaria", author: "Mwahaha", tint: "#eadff1",
      collar: "base",
      collarNote: "白色衣领从第二行开始，只有第一行中央露出肤色，符合当时创作者描述的领口要求。",
      legTitle: "裙摆下方露出两行",
      legNote: "第 1 行两侧和第 2、3 行都有肤色，第 4 行才到白袜。"
    }
  };

  // crop 是起始行和行数。框选坐标从躯干正面左上角算起，腿部从第 12 行开始（从零计）。
  const cases = {
    base: { skin: "autumnscarf", title: "只露出一格", region: [3,0,2,1], compare: "neck", action: "对照两格领口" },
    neck: { skin: "bleu", title: "第二格仍有肤色", region: [2,0,4,2], compare: "base", action: "对照一格领口" },
    legs: { skin: "illaria", region: [0,12,8,5] }
  };

  function describe(topic, skin, early) {
    const example = cases[topic];
    if (topic !== "legs") {
      return {
        date: "2021年5月初 · 领口", caption: "从脖子下方开始数",
        title: example.title, note: skin.collarNote, action: example.action,
        crop: [0,5], region: example.region
      };
    }
    return {
      date: early ? "2021年5月中旬 · 膝盖" : "2025年7月 · 腿部",
      title: early ? "膝盖在哪里？" : skin.legTitle,
      note: early ? "当时有创作者说肤色不能高于膝盖，但没说膝盖对应哪一格。图中保留行号，方便与后来的五格要求对照。" :
        "从腿顶往下数，前 5 行不能出现肤色。" + skin.legNote,
      action: early ? "看五格要求" : "对照早期说法",
      caption: "从腿部顶端开始数", crop: [12,6], region: early ? null : example.region
    };
  }

  const images = {};
  const stage = get(".mc-model");
  const canvas = get(".mc-webgl");
  const closeup = get(".mc-zoom svg");
  const outline = get(".mc-model polygon");
  const flat = get(".mc-fallback");
  let topic = "base", skin = cases.base.skin, early = false, angle = -24;
  let viewer, resize, loaded, region;

  function render() {
    const sample = skins[skin];
    const { name, tint, author } = sample;
    const detail = describe(topic, sample, early);
    region = detail.region;
    const source = get(".mc-source");
    source.href = "https://www.minecraftskins.net/" + skin;
    source.textContent = name + "（" + author + "）";
    flat.setAttribute("aria-label", name + " 正面");
    get(".mc-text span").textContent = detail.date;
    get(".mc-text strong").textContent = detail.title;
    get(".mc-text div").textContent = detail.note;
    get(".mc-compare").textContent = detail.action;
    get(".mc-caption").textContent = detail.caption;
    get(".mc-stage").style.setProperty("--tint",tint);
    canvas.setAttribute("aria-label", name + "，可拖动或按左右方向键旋转");
    for (const b of root.querySelectorAll("[data-case],[data-skin]")) {
      b.setAttribute("aria-pressed",b.dataset.case === topic || b.dataset.skin === skin);
    }
    if (loaded !== skin) {
      drawFront(images[skin]);
      viewer?.loadSkin(images[skin], {model: "slim"});
      loaded = skin;
    }
    zoom(...detail.crop);
    closeup.setAttribute("aria-label", name + " 正面，" + detail.title);
    turn(angle);
  }

  function drawFront(image) {
    const ctx = flat.getContext("2d");
    ctx.clearRect(0,0,16,32);
    // 细手臂模型正面。内外层按各自的 UV 坐标合成，放大图与无 WebGL 时的正面图共用。
    for (const [x,y,w,h,u,v,a,b] of [
      [4,0,8,8,8,8,40,8],[4,8,8,12,20,20,20,36],
      [1,8,3,12,44,20,44,36],[12,8,3,12,36,52,52,52],
      [4,20,4,12,4,20,4,36],[8,20,4,12,20,52,4,52]
    ]) {
      ctx.drawImage(image,u,v,w,h,x,y,w,h);
      ctx.drawImage(image,a,b,w,h,x,y,w,h);
    }
  }

  function zoom(start,count) {
    const ctx = flat.getContext("2d");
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
    if (region) {
      const [x,y,w,h] = region;
      const top = offset+(y-start)*18;
      const box = `x="${37+x*18}" y="${top}" width="${w*18}" height="${h*18}" fill="none"`;
      svg += `<rect ${box} stroke="white" stroke-width="4"/><rect ${box} stroke="#cc3654" stroke-width="2"/>`;
      svg += `<path d="M187 ${top}h5v${18*h}h-5" fill="none" stroke="currentColor"/>
        <text x="199" y="${top+9*h+4}">${h}</text>`;
    }
    closeup.innerHTML = svg;
  }

  function turn(degrees) {
    angle = (degrees%360+360)%360;
    for (const b of root.querySelectorAll(".mc-angles .gg-button-group button")) {
      b.setAttribute("aria-pressed", Number(b.dataset.turn) === angle);
    }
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
    if (!region || Math.cos(a) <= .62) {
      outline.setAttribute("points", "");
      return;
    }
    const [x,y,w,h] = region;
    outline.setAttribute("points", [point(x,y),point(x+w,y),point(x+w,y+h),point(x,y+h)].join(" "));
  }

  function select(data) {
    if (data.skin) {
      skin = data.skin;
      if (topic !== "legs") topic = skins[skin].collar;
    } else if (data.case || cases[topic].compare) {
      topic = data.case || cases[topic].compare;
      skin = cases[topic].skin;
      early = false;
    } else {
      early = !early;
    }
    if (data.case || Math.cos(angle*Math.PI/180) <= .62) angle = -24;
    render();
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
      select(data);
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
    render();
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
      viewer.loadSkin(images[skin], {model: "slim"});
      flat.hidden = true;
      turn(angle);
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
