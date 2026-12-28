// Progress of a running job, print, and links that open outside the RigReady window.
(function () {
  "use strict";
  var body = document.body;

  function poll() {
    fetch("/job.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (job) {
      if (!job.busy) { location.replace(location.pathname + location.search); return; }
      var text = document.querySelector("[data-progress]"), bar = document.querySelector("[data-bar]");
      if (text && job.text) text.textContent = job.text;
      var found = document.querySelector("[data-found]");
      if (found && job.found) {
        found.querySelector("[data-found-text]").textContent = job.found;
        found.hidden = false;
      }
      if (bar) {
        bar.parentNode.classList.toggle("measured", job.part > 0);
        if (job.part > 0) bar.style.width = Math.round(job.part * 100) + "%";
      }
      setTimeout(poll, 400);
    }).catch(function () { setTimeout(poll, 1500); });
  }
  if (body.dataset.busy) setTimeout(poll, 300);
  else { setTimeout(ping, 6000); setInterval(ping, 20000); }

  // A sign of life for the server; its answer tells if a new version was found while this page was open
  function ping() {
    fetch("/ping.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (answer) {
      if (!answer.update || document.querySelector("[data-update]")) return;
      document.querySelector("nav").insertAdjacentHTML("beforebegin", answer.update);
      ask();
    }).catch(function () {});
  }
  function ask() {
    var dialog = document.querySelector("dialog");
    if (!dialog || location.pathname !== "/") return;                      // not while someone is typing a message
    if (!dialog.open) dialog.showModal();
    dialog.addEventListener("cancel", function (ev) {                      // Esc is the same as Later or Not now
      ev.preventDefault();
      dialog.querySelector(".second").click();
    });
    (dialog.querySelector("summary") || dialog.querySelector(".primary")).focus();      // Enter must not share anything
  }
  ask();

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
