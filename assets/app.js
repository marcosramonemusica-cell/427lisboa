(function () {
  var LANGS = ["pt", "en"];
  var saved = null;
  try { saved = localStorage.getItem("lang"); } catch (e) {}
  var lang = LANGS.indexOf(saved) >= 0 ? saved
    : ((navigator.language || "pt").toLowerCase().indexOf("pt") === 0 ? "pt" : "en");

  function money(v) {
    var s = v.toFixed(2);
    return lang === "pt" ? s.replace(".", ",") + " €" : "€" + s;
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function renderMenu() {
    var grid = document.querySelector("[data-menu]");
    var nav = document.querySelector("[data-menu-nav]");
    if (!grid || !window.MENU) return;
    grid.innerHTML = "";
    if (nav) nav.innerHTML = "";

    window.MENU.forEach(function (cat, i) {
      var idx = String(i + 1).padStart(2, "0");
      var sec = el("div", "menu-cat");
      sec.id = "m-" + cat.id;
      var h = el("h3");
      h.appendChild(el("span", "idx", idx));
      h.appendChild(document.createTextNode(cat[lang]));
      sec.appendChild(h);

      cat.items.forEach(function (it) {
        var row = el("div", "item");
        var top = el("div", "item-row");
        top.appendChild(el("span", "item-name", it[lang]));
        if (it.price != null) {
          top.appendChild(el("span", "leader"));
          top.appendChild(el("span", "price", money(it.price)));
        }
        row.appendChild(top);
        var d = lang === "pt" ? it.dpt : it.den;
        if (d) row.appendChild(el("div", "item-desc", d));
        if (it.sizes) {
          var s = el("div", "sizes");
          it.sizes.forEach(function (sz) {
            var p = el("span", null, sz[0] + " ");
            p.appendChild(el("b", null, money(sz[1])));
            s.appendChild(p);
          });
          row.appendChild(s);
        }
        sec.appendChild(row);
      });
      grid.appendChild(sec);

      if (nav) {
        var a = el("a", null, cat[lang]);
        a.href = "#m-" + cat.id;
        a.dataset.target = sec.id;
        nav.appendChild(a);
      }
    });

    if (nav) {
      activeId = null;
      markActive();
    }
  }

  // Destaca a categoria mais acima que já passou do topo do ecrã.
  // Em duas colunas, categorias à mesma altura: vale a da esquerda.
  var activeId = null, clicked = null;
  document.addEventListener("click", function (e) {
    var a = e.target.closest("[data-menu-nav] a");
    if (a) { clicked = a.dataset.target; activeId = null; setTimeout(markActive, 50); }
  });
  // Quando a pessoa volta a rolar por conta própria, esquece o clique.
  ["wheel", "touchstart", "keydown"].forEach(function (ev) {
    window.addEventListener(ev, function () { clicked = null; }, { passive: true });
  });
  function markActive() {
    var nav = document.querySelector("[data-menu-nav]");
    if (!nav) return;
    var limit = nav.getBoundingClientRect().bottom + 40;
    var best = null, bestTop = -Infinity;
    document.querySelectorAll(".menu-cat").forEach(function (s) {
      var t = Math.round(s.getBoundingClientRect().top);
      if (t <= limit && (t > bestTop || (t === bestTop && s.id === clicked))) { best = s; bestTop = t; }
    });
    var id = best ? best.id : null;
    if (id === activeId) return;
    activeId = id;
    nav.querySelectorAll("a").forEach(function (l) {
      var on = l.dataset.target === id;
      l.classList.toggle("active", on);
      if (on) nav.scrollTo({ left: l.offsetLeft - nav.clientWidth / 2 + l.clientWidth / 2, behavior: "smooth" });
    });
  }
  window.addEventListener("scroll", markActive, { passive: true });

  function applyLang() {
    document.documentElement.lang = lang === "pt" ? "pt-PT" : "en";
    document.querySelectorAll("[data-pt]").forEach(function (n) {
      n.innerHTML = n.getAttribute("data-" + lang);
    });
    document.querySelectorAll(".lang button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.lang === lang));
    });
    renderMenu();
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest(".lang button");
    if (!b) return;
    lang = b.dataset.lang;
    try { localStorage.setItem("lang", lang); } catch (err) {}
    applyLang();
  });

  applyLang();
})();
