let linkToJump = "";

function showPopup(linkElement, event) {
    event.preventDefault();
    linkToJump = linkElement.href;
    const popup = document.querySelector('.popup');
    
    popup.style.display = "flex";
    popup.style.animation = "fadeIn 0.5s forwards";
}

function confirmJump() {
    setTimeout(() => {
        window.location.href = linkToJump;
    }, 500);
}

function hidePopup() {
    const popup = document.querySelector('.popup');
    
    popup.style.animation = "fadeOut 0.5s forwards";
    
    setTimeout(() => {
        popup.style.display = "none";
    }, 500);
}

/* ===== 独立公告弹窗 gg-popup，不影响原有 scripts.js ===== */
(function () {
    "use strict";

    const STORAGE_KEY = "gg_popup_last_closed";
    const ONE_DAY = 12 * 60 * 60 * 1000;

    let el = null;

    function isInCooldown() {
        const last = localStorage.getItem(STORAGE_KEY);
        if (!last) return false;
        return Date.now() - Number(last) < ONE_DAY;
    }

    function markClosed() {
        localStorage.setItem(STORAGE_KEY, String(Date.now()));
    }

    function show() {
        el = document.querySelector(".gg-popup");
        if (!el) return;
        if (isInCooldown()) return;

        el.style.display = "flex";
        el.style.animation = "none";
        void el.offsetWidth;
        el.style.animation = "ggFadeIn 0.5s forwards";

        const content = el.querySelector(".gg-popup-content");
        if (content) {
            content.style.animation = "none";
            void content.offsetWidth;
            content.style.animation = "ggSlideDown 0.5s forwards";
        }

        el.addEventListener("click", function (event) {
            if (event.target === el) {
                close();
            }
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && el.style.display === "flex") {
                close();
            }
        });
    }

    window.ggClosePopup = function () {
        if (!el) return;
        markClosed();
        el.style.animation = "ggFadeOut 0.5s forwards";
        setTimeout(function () {
            el.style.display = "none";
        }, 500);
    };

    window.ggConfirmJump = function () {
        const url = el && el.getAttribute("data-download");
        window.ggClosePopup();
        if (url) {
            setTimeout(function () {
                window.location.href = url;
            }, 500);
        }
    };

    function init() {
        el = document.querySelector(".gg-popup");
        if (!el) return;
        show();
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();