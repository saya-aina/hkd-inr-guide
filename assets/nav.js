// Collapses the main navigation behind a menu button on phones and tablets (<= 940px).
// Runs straight after the <nav> markup so there is no flash of the full nav row.
(function () {
  var nav = document.querySelector("nav.main");
  if (!nav) return;
  var items = nav.querySelector(".nav-items");
  if (!items) return;
  var root = document.documentElement;
  root.classList.add("nav-js");
  items.id = items.id || "site-menu";
  var btn = document.createElement("button");
  btn.type = "button";
  btn.className = "nav-toggle";
  btn.setAttribute("aria-label", "Menu");
  btn.setAttribute("aria-expanded", "false");
  btn.setAttribute("aria-controls", items.id);
  btn.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><g class="nt-bars"><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/></g><g class="nt-x"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></g></svg>';
  nav.appendChild(btn);
  function set(open) {
    nav.classList.toggle("nav-open", open);
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  }
  btn.addEventListener("click", function (e) { e.stopPropagation(); set(!nav.classList.contains("nav-open")); });
  document.addEventListener("click", function (e) { if (nav.classList.contains("nav-open") && !items.contains(e.target)) set(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") set(false); });
  items.addEventListener("click", function (e) { if (e.target.closest("a")) set(false); });
})();
