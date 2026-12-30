(() => {
  const curtain = document.querySelector(".gg-curtain");
  if (!curtain) return;
  const dialog = curtain.querySelector("dialog");
  const input = dialog.querySelector("input");
  const error = dialog.querySelector('[role="alert"]');
  const mask = curtain.nextElementSibling;
  const body = mask.firstElementChild;
  // 构建端依次写入盐、随机数和带认证标签的密文。
  async function unlock(password) {
    const bytes = Uint8Array.from(atob(curtain.dataset.sealed), c => c.charCodeAt(0));
    const raw = await crypto.subtle.importKey("raw", new TextEncoder().encode(password),
      "PBKDF2", false, ["deriveKey"]);
    const key = await crypto.subtle.deriveKey({
      name: "PBKDF2", salt: bytes.slice(0, 16), iterations: 600000, hash: "SHA-256"
    }, raw, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    const plain = await crypto.subtle.decrypt({
      name: "AES-GCM", iv: bytes.slice(16, 28)
    }, key, bytes.slice(28));
    return JSON.parse(new TextDecoder().decode(plain));
  }
  // 主题升级时核对 document$，让新正文像即时换页一样初始化。
  function mountContent() {
    window.document$?.next?.(document);
    window.ggAnnounce?.("正文已解锁");
  }
  const blocks = "h2, p, li, tr, summary, img";
  mask.onkeydown = event => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      mask.click();
    }
  };
  dialog.querySelector("button").onclick = () => dialog.close();
  const submit = dialog.querySelector('[type="submit"]');
  let attempt = 0;
  let anchor;
  mask.onclick = event => {
    attempt++;
    submit.disabled = false;
    anchor = null;
    if (event.detail) {
      anchor = Array.from(body.querySelectorAll(blocks)).find(el => {
        const rect = el.getBoundingClientRect();
        return rect.top <= event.clientY && rect.bottom >= event.clientY &&
          rect.left <= event.clientX && rect.right >= event.clientX;
      });
    }
    input.value = "";
    error.textContent = "";
    dialog.showModal();
  };
  dialog.onclose = () => {
    if (!dialog.open) input.value = "";
  };
  dialog.querySelector("form").onsubmit = async event => {
    event.preventDefault();
    if (submit.disabled) return;
    if (!window.crypto?.subtle) {
      error.textContent = "请使用支持网页加密的浏览器，通过 HTTPS 访问。";
      return;
    }
    const current = ++attempt;
    submit.disabled = true;
    error.textContent = "";
    let content;
    try {
      content = await unlock(input.value);
    } catch {
      if (current !== attempt || !dialog.open) return;
      submit.disabled = false;
      error.textContent = "密码不正确或内容已损坏，请重试。";
      input.focus();
      input.select();
      return;
    }
    if (current !== attempt || !dialog.open || !mask.isConnected) return;
    const index = Array.from(body.querySelectorAll(blocks)).indexOf(anchor);
    const top = anchor?.getBoundingClientRect().top;
    dialog.close();
    const template = document.createElement("template");
    template.innerHTML = content.body;
    const restored = template.content.querySelectorAll(blocks)[index];
    document.querySelectorAll("[data-reading-toc]").forEach((nav, i) => {
      nav.outerHTML = content.toc[i];
    });
    curtain.remove();
    mask.replaceWith(template.content);
    mountContent();
    if (restored) {
      window.scrollBy({ top: restored.getBoundingClientRect().top - top, behavior: "instant" });
    }
  };
})();
