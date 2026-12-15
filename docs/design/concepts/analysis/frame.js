/* The drawn boards' shared frame (WP8.12, D3): the title bar, the suites' bar and the bottom panel, written into
   each board's `[data-frame]` around its own suite area, so that only what a board asks about differs. */
(function () {
  "use strict";
  const SUITES = ["Molecular", "Meso", "Continuum", "Physics", "Study", "Analysis"];
  document.addEventListener("DOMContentLoaded", () => {
    for (const screen of document.querySelectorAll("[data-frame]")) {
      const area = screen.querySelector(".suite-area");
      const title = document.createElement("div");
      title.className = "titlebar";
      title.innerHTML = '<b>nanopnp</b><span class="menus"><span>File</span><span>Edit</span><span>View</span><span>Go</span><span>Help</span></span><b>2wcd</b><span class="muted">› Analysis</span><span class="palette">Commands  Ctrl K</span>';
      const body = document.createElement("div");
      body.className = "body";
      const activity = document.createElement("div");
      activity.className = "activity";
      activity.innerHTML = SUITES.map((s) => `<span class="suite${s === "Analysis" ? " on" : ""}"><b></b>${s}</span>`).join("");
      body.append(activity, area);
      const bottom = document.createElement("div");
      bottom.className = "bottom";
      bottom.innerHTML = '<div class="tabs"><span>Queue</span><span>Log</span><span>Problems</span><span>Probes</span><span>Quantities</span><span>Cut values</span><span class="status">✓ Nothing running</span></div>';
      screen.prepend(title, body);
      screen.append(bottom);
    }
  });
})();
