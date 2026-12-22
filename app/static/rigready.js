// Progress of a running job, print, and links that open outside the RigReady window.
(function () {
  "use strict";
  var body = document.body;

  function poll() {
    fetch("/job.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (job) {
      if (!job.busy) { location.replace(location.pathname + location.search); return; }
      var text = document.querySelector("[data-progress]"), bar = document.querySelector("[data-bar]");
      if (text && job.text) text.textContent = job.text;
      if (bar) {
        bar.parentNode.classList.toggle("measured", job.part > 0);
        if (job.part > 0) bar.style.width = Math.round(job.part * 100) + "%";
      }
      setTimeout(poll, 400);
    }).catch(function () { setTimeout(poll, 1500); });
  }
  if (body.dataset.busy) setTimeout(poll, 300);
  else setInterval(function () { fetch("/ping.json", { cache: "no-store" }).catch(function () {}); }, 20000);

  // Two clicks on a button must not start something twice
  document.addEventListener("submit", function (ev) {
    if (ev.submitter && ev.submitter.name === "save") return;
    setTimeout(function () {
      ev.target.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
    }, 0);
  });

  document.addEventListener("click", function (ev) {
    if (ev.target.closest("[data-print]")) window.print();
    var link = ev.target.closest("a[data-extern]");
    if (link && window.pywebview && window.pywebview.api) {
      ev.preventDefault();
      window.pywebview.api.extern(link.href);
    }
  });
})();
