// Progress of a running job, copy buttons, print, and links that open outside the RigReady window.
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

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).catch(function () { old(text); });
    old(text);
    return Promise.resolve();
  }
  function old(text) {
    var field = document.createElement("textarea");
    field.value = text;
    body.appendChild(field);
    field.select();
    document.execCommand("copy");
    field.remove();
  }

  document.addEventListener("click", function (ev) {
    var c = ev.target.closest("[data-copy]");
    if (c) {
      var was = c.textContent;
      copy(c.dataset.copy).then(function () {
        c.textContent = body.dataset.copied;
        c.classList.add("done");
        setTimeout(function () { c.textContent = was; c.classList.remove("done"); }, 1400);
      });
    }
    if (ev.target.closest("[data-print]")) window.print();
    var link = ev.target.closest("a[data-extern]");
    if (link && window.pywebview && window.pywebview.api) {
      ev.preventDefault();
      window.pywebview.api.extern(link.href);
    }
  });
})();
