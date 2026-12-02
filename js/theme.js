/* Planeta Ruleta theme toggle. Load with defer on migrated pages only.
   Adds a button to the header, saves the choice in localStorage (key pr-theme) on click,
   and keeps theme-color in step. This file sets no cookie and sends nothing. */
(function () {
  var KEY = "pr-theme", root = document.documentElement;
  var COLORS = { navy: "#0b1520", paper: "#f4f0e7" };
  var LABEL = { navy: "Cambiar a tema claro", paper: "Cambiar a tema oscuro" };

  function saved() {
    try { var v = localStorage.getItem(KEY); return v === "paper" || v === "navy" ? v : null; } catch (e) { return null; }
  }
  function device() {
    if (root.getAttribute("data-pr-follow") === "off") return "navy";
    try { return matchMedia("(prefers-color-scheme: light)").matches ? "paper" : "navy"; } catch (e) { return "navy"; }
  }
  function apply(theme) {
    root.setAttribute("data-theme", theme);
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    for (var i = 0; i < metas.length; i++) {
      metas[i].setAttribute("content", COLORS[theme]);
      metas[i].removeAttribute("media");
    }
    if (button) {
      button.setAttribute("aria-label", LABEL[theme]);
      button.setAttribute("title", LABEL[theme]);
    }
  }

  var button = null;
  var host = document.querySelector("header .mast-end") || document.querySelector("header nav") || document.querySelector("header");
  if (host) {
    button = document.createElement("button");
    button.type = "button";
    button.className = "theme-toggle";
    button.appendChild(document.createElement("span")).setAttribute("aria-hidden", "true");
    button.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "paper" ? "navy" : "paper";
      try { localStorage.setItem(KEY, next); } catch (e) {}
      apply(next);
    });
    host.appendChild(button);
  }

  apply(root.getAttribute("data-theme") || saved() || device());

  try {
    var mq = matchMedia("(prefers-color-scheme: light)");
    var onChange = function () { if (!saved()) apply(device()); };
    if (mq.addEventListener) mq.addEventListener("change", onChange); else if (mq.addListener) mq.addListener(onChange);
  } catch (e) {}
  window.addEventListener("storage", function (ev) {
    if (ev.key === KEY || ev.key === null) apply(saved() || device());
  });
})();
