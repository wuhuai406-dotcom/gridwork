/* 意見回報：手機直接開 LINE 並預填頁面名稱；電腦（LINE 預填連結無效）改成小選單：LINE 加好友（顯示 QR）或寄 Email */
(function () {
  var LINE_ID = "@005kxrdv";
  var EMAIL = "wuhuai406@gmail.com";
  var isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent) ||
    (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

  var css = ".gw-fb-pop{position:fixed;z-index:60;background:#fff;color:#0F1B2D;border:1px solid #DDE3EA;border-radius:14px;" +
    "box-shadow:0 12px 32px rgba(15,27,45,.22);padding:14px;width:260px;font:14px/1.6 'Noto Sans TC',system-ui,sans-serif}" +
    ".gw-fb-pop p{margin:0 0 10px;color:#334155}" +
    ".gw-fb-pop a{display:block;text-align:center;text-decoration:none;font-weight:700;border-radius:10px;padding:9px 12px;margin-top:8px}" +
    ".gw-fb-pop .l{background:#06C755;color:#fff}.gw-fb-pop .l:hover{background:#05A847}" +
    ".gw-fb-pop .m{background:#EEF2F6;color:#0F1B2D}.gw-fb-pop .m:hover{background:#DDE3EA}" +
    ".gw-fb-pop:focus{outline:none}";
  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  var pop = null;
  function close() { if (pop) { pop.remove(); pop = null; } }

  function open(btn, page) {
    close();
    var lang = document.documentElement.lang || "zh-Hant";
    var t = lang.indexOf("en") === 0
      ? { p: "LINE message links only work on phones. On a computer, add us on LINE (QR code) or send an email.", l: "Add on LINE (QR code)", m: "Send an email" }
      : lang.indexOf("ja") === 0
      ? { p: "LINEのメッセージリンクはスマホのみ対応です。パソコンからはLINE友だち追加（QRコード）またはメールでどうぞ。", l: "LINEで友だち追加（QRコード）", m: "メールを送る" }
      : { p: "電腦無法直接開 LINE 對話，請用 LINE 加好友（會顯示 QR 碼，手機掃描）或寄 Email。", l: "LINE 加好友（QR 碼）", m: "寄 Email" };
    var subject = encodeURIComponent("【網站意見】" + page);
    var body = encodeURIComponent("頁面：" + page + "\n網址：" + location.href + "\n想說的：\n");
    pop = document.createElement("div");
    pop.className = "gw-fb-pop";
    pop.setAttribute("role", "dialog");
    pop.setAttribute("aria-label", btn.textContent.trim());
    pop.tabIndex = -1;
    pop.innerHTML = "<p></p><a class='l' target='_blank' rel='noopener'></a><a class='m'></a>";
    pop.querySelector("p").textContent = t.p;
    var a1 = pop.querySelector(".l"), a2 = pop.querySelector(".m");
    a1.textContent = t.l; a1.href = "https://line.me/R/ti/p/" + LINE_ID;
    a2.textContent = t.m; a2.href = "mailto:" + EMAIL + "?subject=" + subject + "&body=" + body;
    document.body.appendChild(pop);
    var r = btn.getBoundingClientRect();
    var top = r.bottom + 8;
    if (top + pop.offsetHeight > innerHeight - 8) top = r.top - pop.offsetHeight - 8;
    var left = Math.min(Math.max(8, r.right - pop.offsetWidth), innerWidth - pop.offsetWidth - 8);
    pop.style.top = Math.max(8, top) + "px";
    pop.style.left = left + "px";
    pop.focus();
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-feedback]");
    if (btn) {
      if (isMobile) return; // 手機用原本 href（LINE 預填訊息）
      e.preventDefault();
      if (pop) { close(); return; }
      open(btn, btn.getAttribute("data-feedback"));
      return;
    }
    if (pop && !pop.contains(e.target)) close();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  addEventListener("scroll", close, { passive: true });
})();
