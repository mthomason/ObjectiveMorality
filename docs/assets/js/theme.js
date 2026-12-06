/* Theme toggle: light is the default, and an explicit choice is remembered. */
(function () {
  "use strict";

  var root = document.documentElement;
  var toggle = document.querySelector("[data-theme-toggle]");
  if (!toggle) {
    return;
  }

  function currentTheme() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function syncToggle() {
    var isDark = currentTheme() === "dark";
    var label = isDark
      ? toggle.getAttribute("data-label-light") || "Switch to light theme"
      : toggle.getAttribute("data-label-dark") || "Switch to dark theme";
    toggle.setAttribute("aria-pressed", String(isDark));
    toggle.setAttribute("aria-label", label);
    toggle.setAttribute("title", label);

    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) {
      meta.setAttribute("content", isDark ? "#0d1117" : "#ffffff");
    }
  }

  toggle.addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try {
      window.localStorage.setItem("theme", next);
    } catch (error) {
      /* A blocked storage API should not break the switch. */
    }
    syncToggle();
  });

  syncToggle();
})();
