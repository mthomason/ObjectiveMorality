/* Language menu: a native details/summary control, closed on an outside click. */
(function () {
  "use strict";

  var menus = document.querySelectorAll(".lang-menu");
  if (!menus.length) {
    return;
  }

  document.addEventListener("click", function (event) {
    Array.prototype.forEach.call(menus, function (menu) {
      if (!menu.contains(event.target)) {
        menu.removeAttribute("open");
      }
    });
  });
})();
