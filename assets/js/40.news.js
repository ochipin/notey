/* Notey news — "NEW" is decided when the page is read, not when it is built.
   layouts/_partials/news/meta.html writes the label hidden, with the date it
   counts from and the number of days it stays. */
(function () {
  "use strict";
  var now = Date.now();
  document.querySelectorAll("[data-news-new]").forEach(function (el) {
    var since = new Date(el.getAttribute("data-news-new")).getTime();
    var days = Number(el.getAttribute("data-news-days"));
    if (isNaN(since) || !(days > 0)) return;
    if (now - since < days * 86400000) el.hidden = false;
  });
})();
