/* Hierarchical header: desktop dropdowns and the mobile Menú panel.
   Parent labels are real links. A separate caret opens the children. */
(function () {
  var MOBILE = "(max-width: 900px)";

  function isMobile() {
    return window.matchMedia(MOBILE).matches;
  }

  function qsa(root, sel) {
    return Array.prototype.slice.call(root.querySelectorAll(sel));
  }

  function closeAll(except) {
    qsa(document, ".pr-nav-item.is-open").forEach(function (item) {
      if (item === except) return;
      item.classList.remove("is-open");
      var caret = item.querySelector(".pr-nav-caret");
      if (caret) caret.setAttribute("aria-expanded", "false");
    });
  }

  function setOpen(item, open) {
    var caret = item.querySelector(".pr-nav-caret");
    if (!caret) return;
    if (open) closeAll(item);
    item.classList.toggle("is-open", open);
    caret.setAttribute("aria-expanded", open ? "true" : "false");
  }

  function menuLinks(item) {
    return qsa(item, ".pr-sub a");
  }

  function focusLink(links, index) {
    if (!links.length) return;
    var i = (index + links.length) % links.length;
    links[i].focus();
  }

  function initNav(nav) {
    var menuBtn = document.querySelector(".pr-menu-btn");
    var items = qsa(nav, ".pr-nav-item.has-sub");

    if (menuBtn) {
      menuBtn.addEventListener("click", function () {
        var open = menuBtn.getAttribute("aria-expanded") !== "true";
        menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
        document.documentElement.classList.toggle("pr-menu-open", open);
        if (!open) closeAll();
      });
    }

    items.forEach(function (item) {
      var caret = item.querySelector(".pr-nav-caret");
      var parent = item.querySelector(".pr-nav-parent > a");
      if (!caret) return;

      caret.addEventListener("click", function (ev) {
        ev.preventDefault();
        ev.stopPropagation();
        setOpen(item, caret.getAttribute("aria-expanded") !== "true");
      });

      caret.addEventListener("keydown", function (ev) {
        if (ev.key === "ArrowDown" || ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          setOpen(item, true);
          focusLink(menuLinks(item), 0);
        } else if (ev.key === "ArrowUp") {
          ev.preventDefault();
          setOpen(item, true);
          var links = menuLinks(item);
          focusLink(links, links.length - 1);
        } else if (ev.key === "Escape") {
          setOpen(item, false);
          caret.focus();
        }
      });

      if (parent) {
        parent.addEventListener("keydown", function (ev) {
          if (ev.key === "ArrowDown") {
            ev.preventDefault();
            setOpen(item, true);
            focusLink(menuLinks(item), 0);
          }
        });
      }

      item.addEventListener("keydown", function (ev) {
        var links = menuLinks(item);
        var idx = links.indexOf(document.activeElement);
        if (ev.key === "Escape") {
          ev.preventDefault();
          setOpen(item, false);
          caret.focus();
        } else if (ev.key === "ArrowDown" && idx !== -1) {
          ev.preventDefault();
          focusLink(links, idx + 1);
        } else if (ev.key === "ArrowUp" && idx !== -1) {
          ev.preventDefault();
          focusLink(links, idx - 1);
        } else if (ev.key === "Home" && idx !== -1) {
          ev.preventDefault();
          focusLink(links, 0);
        } else if (ev.key === "End" && idx !== -1) {
          ev.preventDefault();
          focusLink(links, links.length - 1);
        }
      });
    });

    document.addEventListener("click", function (ev) {
      if (!nav.contains(ev.target) && !(menuBtn && menuBtn.contains(ev.target))) {
        closeAll();
        if (menuBtn && isMobile()) {
          menuBtn.setAttribute("aria-expanded", "false");
          document.documentElement.classList.remove("pr-menu-open");
        }
      }
    });

    document.addEventListener("keydown", function (ev) {
      if (ev.key !== "Escape") return;
      closeAll();
      if (menuBtn && menuBtn.getAttribute("aria-expanded") === "true") {
        menuBtn.setAttribute("aria-expanded", "false");
        document.documentElement.classList.remove("pr-menu-open");
        menuBtn.focus();
      }
    });

    window.matchMedia(MOBILE).addEventListener("change", function () {
      closeAll();
      if (menuBtn) {
        menuBtn.setAttribute("aria-expanded", "false");
        document.documentElement.classList.remove("pr-menu-open");
      }
    });
  }

  var nav = document.querySelector("nav.pr-nav");
  if (nav) initNav(nav);
})();
