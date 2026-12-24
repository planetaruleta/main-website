(function () {
  function num(v) {
    var x = parseFloat(String(v).replace(",", "."));
    return x > 0 && x < 1e7 ? x : 0;
  }
  function fmt(x) {
    return String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  var calc = document.getElementById("home-rollover");
  if (calc) {
    var bono = document.getElementById("bono");
    var veces = document.getElementById("veces");
    var totalEl = document.getElementById("calc-total");
    var perdEl = document.getElementById("calc-perd");
    var dep = false;
    var buttons = calc.querySelectorAll("[data-base]");
    function paint() {
      var t = num(bono.value) * (dep ? 2 : 1) * num(veces.value);
      totalEl.textContent = fmt(t);
      perdEl.textContent = fmt(t * 0.04);
      buttons.forEach(function (btn) {
        var on = (btn.getAttribute("data-base") === "dep") === dep;
        btn.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }
    bono.addEventListener("input", paint);
    veces.addEventListener("input", paint);
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        dep = btn.getAttribute("data-base") === "dep";
        paint();
      });
    });
    calc.addEventListener("submit", function (e) { e.preventDefault(); });
    paint();
  }

  var table = document.getElementById("casinos-table");
  if (table) {
    var wrap = document.getElementById("casinos-compare");
    var tabBtns = document.querySelectorAll("[data-cas-tab]");
    function setTab(i) {
      wrap.className = wrap.className.replace(/\bt[0-4]\b/g, "").trim() + " t" + i;
      tabBtns.forEach(function (btn) {
        btn.setAttribute("aria-pressed", btn.getAttribute("data-cas-tab") === String(i) ? "true" : "false");
      });
    }
    tabBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setTab(btn.getAttribute("data-cas-tab"));
      });
    });
    setTab("0");
  }

  var grid = document.getElementById("slots-grid");
  if (grid) {
    var slotBtns = document.querySelectorAll("[data-slot-tab]");
    function setSlot(i) {
      grid.className = "gl f" + i;
      slotBtns.forEach(function (btn) {
        btn.setAttribute("aria-pressed", btn.getAttribute("data-slot-tab") === String(i) ? "true" : "false");
      });
    }
    slotBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setSlot(btn.getAttribute("data-slot-tab"));
      });
    });
    setSlot("0");
  }

  var triage = document.getElementById("txid-triage");
  if (triage) {
    var tBtns = triage.querySelectorAll("[data-txid]");
    var panels = triage.querySelectorAll("[data-txid-panel]");
    function setTx(i) {
      tBtns.forEach(function (btn) {
        btn.setAttribute("aria-pressed", btn.getAttribute("data-txid") === String(i) ? "true" : "false");
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.getAttribute("data-txid-panel") !== String(i);
      });
    }
    tBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setTx(btn.getAttribute("data-txid"));
      });
    });
    setTx("0");
  }
})();
