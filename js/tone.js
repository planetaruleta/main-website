/* Mint / eucalyptus switch.
   Default is mint (claro). A saved choice is read only from pr-tono-v5,
   which this file writes when the visitor uses the switch.
   Older keys (pr-theme, pr-tono-v3) are ignored, so a previous darker
   choice does not override mint for someone who never used this switch.
   The device color scheme is ignored. Nothing is sent. No cookie. */
(function () {
  var KEY = "pr-tono-v5";
  var root = document.documentElement;
  var COLORS = { claro: "#D5E9DE", oscuro: "#1F4A43" };

  function saved() {
    try {
      var v = localStorage.getItem(KEY);
      return v === "claro" || v === "oscuro" ? v : null;
    } catch (e) {
      return null;
    }
  }

  function current() {
    var t = root.getAttribute("data-tone");
    return t === "oscuro" ? "oscuro" : "claro";
  }

  function paint() {
    var t = current();
    var button = document.querySelector(".tone");
    if (button) {
      button.setAttribute("aria-pressed", t === "claro" ? "true" : "false");
      var opts = button.querySelectorAll(".o");
      for (var i = 0; i < opts.length; i++) {
        opts[i].classList.toggle("cur", opts[i].getAttribute("data-t") === t);
      }
    }
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    for (var j = 0; j < metas.length; j++) {
      metas[j].setAttribute("content", COLORS[t]);
      metas[j].removeAttribute("media");
    }
  }

  var button = document.querySelector(".tone");
  if (button) {
    button.addEventListener("click", function () {
      var next = current() === "oscuro" ? "claro" : "oscuro";
      try { localStorage.setItem(KEY, next); } catch (e) {}
      root.setAttribute("data-tone", next);
      paint();
    });
  }

  paint();

  window.addEventListener("storage", function (ev) {
    if (ev.key !== KEY && ev.key !== null) return;
    var v = saved();
    root.setAttribute("data-tone", v || "claro");
    paint();
  });
})();
