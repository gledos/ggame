(() => {
  const root = document.querySelector("#skin-demo");
  if (!root || document.documentElement.hasAttribute("data-gg-archive")) return;
  const get = selector => root.querySelector(selector);
  const flat = get(".mc-flat svg"), solid = get(".mc-solid svg");
  const check = get("input[type=checkbox]");
  const controls = [...root.querySelectorAll("input[type=range]")];
  const vectors = new URL("three-vector.js", document.currentScript.src).href;
  const rules = {
    neck: "领口从脖子往下数，创作者称只能露出 1 格。",
    knee: "创作者提到膝盖以上不能出现肤色。图中用腿的上半段示意，原帖没有给出格数。",
    leg: "腿部前 5 格不能有肤色。",
    waist: "上文记载，腹部或后背露出超过 3 格会被退回。"
  };
  let rule = "leg", layer = "both", angle = 330, Vector3;
  let inner, outer;
  // 64×32 旧版贴图的左右肢体共用同一块纹理。
  async function texture(file) {
    const image = new Image();
    image.src = new URL("../css/mc-skin/" + file, vectors).href;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = 64;
    canvas.height = 32;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(image,0,0);
    const rgba = ctx.getImageData(0,0,64,32).data;
    return (u,v) => {
      const i = 4*(64*v+u);
      return rgba[i+3] ? "rgb("+rgba.slice(i,i+3).join(",")+")" : "";
    };
  }
  function uv(face,x,y) {
    const side = face === "side", back = face === "back";
    if (y < 8) return [side ? 7-x : (back ? 24 : 8)+x, 8+y];
    const arm = y < 20 && (side || x < 4 || x >= 12);
    if (y < 20 && !arm) return [(back ? 32 : 20)+x-4,12+y];
    const mirror = back ? x < 4 : x >= (arm ? 12 : 4);
    const col = mirror ? 3-x%4 : x%4;
    return [(arm ? 40 : 0)+(side ? 3-x : (back ? 12 : 4)+col),20+y-(arm ? 8 : 20)];
  }

  function pixel(face,x,y,neck,shirt,legs) {
    const [u,v] = uv(face,x,y);
    if (y < 8) return [inner(u,v), ""];
    const torso = face !== "side" && x >= 4 && x < 12;
    const cut = face === "front" && x >= 5 && x < 11 && y < 8+neck;
    const covered = y >= 20 ? y < 20+legs : torso ? !cut && y < 8+shirt : y < 13;
    return [inner(u,v), covered ? outer(u,v) : ""];
  }

  function rect(x,y,w,h,fill,attrs="") {
    return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" ${attrs}/>`;
  }
  function draw() {
    if (!inner) return;
    const [neck,shirt,legs,opacity] = controls.map(c => c.valueAsNumber);
    const alpha = layer === "inner" ? 0 : opacity/100;
    controls.forEach(c => c.disabled = layer === "inner");
    for (const button of root.querySelectorAll("[data-layer],[data-rule]")) {
      button.setAttribute("aria-pressed", button.dataset.layer === layer || button.dataset.rule === rule);
    }
    let hit = false;
    function face(name, start, width, height) {
      const side = name === "side";
      const paths = new Map();
      let marks = "";
      for (let j=0; j<height; j++) for (let x=0; x<width; x++) {
        const y = start+j;
        const [base,coat] = pixel(name,x,y,neck,shirt,legs);
        const add = key => paths.set(key, (paths.get(key) || "") + `M${x} ${j}h1v1h-1z`);
        if (layer !== "outer") add(base);
        if (coat && alpha) add("+"+coat);
        const skin = layer !== "outer" && (!coat || alpha < 1) &&
          (y >= 20 ? y >= 24 : y >= 13 || y === 9 && x >= 6 && x < 10 || y === 10 && x >= 7 && x < 9);
        const waist = y >= 13 && y < 18 && x >= 4 && x < 12 && !side;
        const zone = rule === "neck" ? name === "front" && x >= 6 && x < 10 && y >= 9 && y < 12 :
          rule === "waist" ? waist : y >= 20 && y < (rule === "leg" ? 25 : 26);
        if (!zone) continue;
        const warning = skin && (rule !== "waist" || shirt < 7 || alpha < 1);
        hit ||= warning;
        if (check.checked) marks += rect(x,j,1,1,warning ? "#ff4058" : "#ffcb46",
          `fill-opacity="${warning ? .88 : .32}" stroke="${warning ? "#aa143d" : "#ffc03c"}" stroke-width=".082"`);
      }
      const colors = [...paths].sort(([a],[b]) => Number(a.startsWith("+")) - Number(b.startsWith("+"))).map(([key,path]) =>
        `<path fill="${key.replace("+","")}" opacity="${key.startsWith("+") ? alpha : 1}" d="${path}"/>`).join("");
      return `<g id="skin-${name}-${start}">${colors}${marks}</g>`;
    }
    let defs = "", views = "";
    for (const [name,center] of [["front",9],["back",27],["side",40]]) {
      for (const [y,width,height] of [[0,8,8],[8,16,12],[20,8,12]]) {
        const w = name === "side" && y ? 4 : width;
        defs += face(name,y,w,height);
        views += `<g transform="translate(${center-w/2} ${y+2})"><use href="#skin-${name}-${y}"/>` +
          rect(0,0,w,height,"url(#skin-grid)",'stroke="#503155" stroke-opacity=".24" stroke-width=".08"');
        if (y === 20) views += rect(0,0,w,12,"transparent",'data-zone="leg"');
        if (y === 8 && name !== "side") {
          if (name === "front") views += rect(4,0,8,5,"transparent",'data-zone="neck"');
          views += rect(4,5,8,7,"transparent",'data-zone="waist"');
        }
        views += "</g>";
      }
    }
    flat.innerHTML = `<defs><pattern id="skin-grid" width="1" height="1" patternUnits="userSpaceOnUse"><path d="M1 0H0V1" fill="none" stroke="#362848" stroke-opacity=".38" stroke-width=".09"/></pattern>${defs}</defs>${views}`;
    get(".mc-info").toggleAttribute("data-hit",hit);
    get(".mc-info b").textContent = layer === "outer" ? (alpha ? "仅显示衣物" : "外层完全透明") :
      alpha > 0 && alpha < 1 ? "半透明对照" : hit ? "可能被退回" : "未触及这条限制";
    get(".mc-info span").textContent = rules[rule];
    rotate();
  }

  // 正交投影。只显示朝向读者的面，从下到上画，头部遮住肩膀。
  function rotate() {
    if (!Vector3) return;
    const yaw = angle*Math.PI/180;
    const axis = new Vector3(0,1,0);
    const project = (x,y,z) => new Vector3(x,y,z).applyAxisAngle(axis,yaw)
      .applyAxisAngle(new Vector3(1,0,0),-.22);
    const X = project(1,0,0), Y = project(0,1,0), Z = project(0,0,1);
    const sign = Z.z >= 0 ? 1 : -1, side = X.z >= 0 ? 1 : -1;
    let html = '<ellipse cy="16" rx="6.8" ry="1.15" fill="#23463f" opacity=".15"/>';
    function plane(origin,u,v,content) {
      html += `<g transform="matrix(${u.x} ${u.y} ${v.x} ${v.y} ${origin.x} ${origin.y})">${content}</g>`;
    }
    for (const [y,w,d,h] of [[20,8,4,12],[8,16,4,12],[0,8,8,8]]) {
      const left = -sign*w/2, top = y-16;
      plane(project(left,top,sign*d/2),X.clone().multiplyScalar(sign),Y,
        `<use href="#skin-${sign > 0 ? "front" : "back"}-${y}"/>`);
      plane(project(side*w/2,top,side*d/2),Z.clone().multiplyScalar(-side),Y,
        `<use href="#skin-side-${y}" style="filter:brightness(.78)"/>`);
      if (layer !== "outer" && y !== 20) {
        let cap = "";
        for (let j=0; j<d; j++) for (let i=0; i<w; i++) {
          const u = y ? (i<4 ? 44+i : i>11 ? 59-i : 16+i) : 8+i;
          const v = y ? 16+j : j;
          cap += rect(i,j,1.04,1.04,inner(u,v));
          if (y && layer === "both") cap += rect(i,j,1.04,1.04,outer(u,v),`opacity="${controls[3].valueAsNumber/100}"`);
        }
        plane(project(-w/2,top,-d/2),X,Z,cap);
      }
    }
    solid.innerHTML = html;
    solid.setAttribute("aria-valuenow",angle);
  }

  function turn(delta) {
    angle = ((angle+delta)%360+360)%360;
    rotate();
  }
  let drag;
  solid.onpointerdown = e => {
    solid.setPointerCapture(e.pointerId);
    drag = {x:e.clientX,angle};
  };
  solid.onlostpointercapture = () => drag = null;
  solid.onpointermove = e => {
    if (drag) turn(drag.angle-angle+Math.round((e.clientX-drag.x)*180/solid.clientWidth));
  };
  solid.onkeydown = e => {
    if (!["ArrowRight","ArrowLeft","Home","End"].includes(e.key)) return;
    e.preventDefault();
    turn(({ArrowRight:15,ArrowLeft:-15,Home:-angle,End:359-angle})[e.key]);
  };
  root.addEventListener("input",draw);
  root.onclick = e => {
    const data = e.target.dataset;
    if (data.turn) return turn(Number(data.turn));
    if (data.rule || data.zone) rule = data.rule || (data.zone === "leg" && rule === "knee" ? "knee" : data.zone);
    else if (data.layer) layer = data.layer;
    else if ("reset" in data) {
      angle = 330;
      rule = "leg";
      layer = "both";
      check.checked = true;
      for (const input of controls) {
        input.value = input.defaultValue;
        input.dispatchEvent(new Event("input"));
      }
    } else return;
    draw();
  };
  Promise.all([texture("chica-azul.png"),texture("casual-matt.png")]).then(images => {
    [inner,outer] = images;
    draw();
    observer.observe(root);
  }).catch(() => {
    root.textContent = "皮肤贴图加载失败，请刷新重试。";
  });
  const observer = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting)) return;
    observer.disconnect();
    import(vectors).then(module => {
      Vector3 = module.Vector3;
      if (inner) rotate();
    }).catch(() => get(".mc-solid").hidden = true);
  },{rootMargin:"800px"});

})();
