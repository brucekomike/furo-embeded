/* Open all <details> dropdowns before browser print-to-PDF and restore after */
(function () {
  var openedByPrint = [];

  window.addEventListener("beforeprint", function () {
    openedByPrint = [];
    document.querySelectorAll("details:not([open])").forEach(function (el) {
      el.setAttribute("open", "");
      openedByPrint.push(el);
    });
  });

  window.addEventListener("afterprint", function () {
    openedByPrint.forEach(function (el) {
      el.removeAttribute("open");
    });
    openedByPrint = [];
  });
})();
