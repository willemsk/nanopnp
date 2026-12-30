/* The parts that several of the assistant round's boards share: the project's tree, a study's properties, its case, and
   the conversation, so that the three places differ in the place alone. Each `[data-part]` is replaced by its part before
   the library round's frame.js draws the frame and the icons. The numbers are those of solved runs of the small charged
   tube, as `read_run`, `compare_runs` and the workbench's forecast give them. */
(function () {
  "use strict";

  const node = (depth, icon, label, more = "", twist = "chevron") =>
    `<div class="node"${depth ? ` style="--d:${depth}"` : ""}><span class="tw"><i data-i="${twist}"></i></span>` +
    `<span class="ic"><i data-i="${icon}"></i></span><span class="lab">${label}</span>${more}</div>`;
  const tool = (icon, label, meta = "") =>
    `<div class="node tool" style="--d:1"><span class="tw"></span><span class="suite-ic"><i data-i="${icon}"></i></span>` +
    `<span class="lab">${label}</span>${meta && `<span class="meta">${meta}</span>`}</div>`;
  const shared = '<span class="sh"><i data-i="shared"></i>3</span>';

  const linked = (text) => `<span class="nb linked">${text}</span>`;
  const marked = (text) => `<span class="nb marked" title="Not from a run or a setting">${text}</span>`;
  const button = (label, more = "") => `<span class="btn${more}">${label}</span>`;
  const quiet = (icon, title) => `<span class="btn quiet" title="${title}"><i data-i="${icon}"></i></span>`;

  // What an assistant's solve builds, and what is left of the budget, in the words of the built requests (WB-164).
  const FORECAST =
    "It builds case, solve, qoi and report, and reuses protonation, region, mesh, charge and materials. " +
    "Time by earlier runs: under 1 s. It counts as 1 solve.";
  const LEFT = "Left: 1 h 58 min of 2 h, and 7 of 10 solves.";

  const PARTS = {
    tree:
      '<aside class="pane" data-region="tree"><div class="phead">tubes<span class="tools">' +
      '<span class="btn quiet" title="New study"><i data-i="add" class="s"></i></span></span></div><div class="pbody tree">' +
      node(0, "study", "<b>charged-tube</b>", "", "open").replace('class="node"', 'class="node sel"') +
      node(1, "molecular", "charged-tube", shared) +
      node(1, "continuum", "charged-tube", shared) +
      node(1, "physics", "charged-tube", shared) +
      tool("study", "Study setup") + tool("sweep", "Sweep") + tool("run", "Runs", "1") +
      node(0, "study", "<b>tube-100mV</b>") +
      node(0, "study", "<b>tube-iv</b>", '<span class="st changed">◆</span>') +
      "</div></aside>",

    properties:
      '<section class="pane" data-region="properties"><div class="phead"><i data-i="study" class="s"></i>charged-tube ' +
      '<span class="crumb">› Overview</span></div><div class="pbody"><div class="sec">Models</div>' +
      '<dl class="kv"><dt>Molecular</dt><dd>charged-tube</dd><dt>Continuum</dt><dd>charged-tube</dd><dt>Physics</dt><dd>charged-tube</dd></dl>' +
      '<div class="sec">Physics</div><dl class="kv"><dt>Model</dt><dd>pnp-ns</dd><dt>Salt</dt><dd>1 M</dd><dt>Bias</dt><dd>50 mV</dd></dl>' +
      '</div><div class="pfoot"><span class="btn primary" style="margin-left:0">Run study</span></div></section>',

    case:
      '<table class="t case"><thead><tr><th>Value</th><th>Set to</th><th>Set by</th></tr></thead><tbody>' +
      '<tr class="group"><td colspan="3">electrolyte</td></tr>' +
      "<tr><td>species.0.name</td><td>Na+</td><td>physics charged-tube</td></tr>" +
      "<tr><td>species.1.name</td><td>Cl-</td><td>physics charged-tube</td></tr>" +
      "<tr><td>concentration_M</td><td>1 M</td><td>physics charged-tube</td></tr>" +
      '<tr class="group"><td colspan="3">boundary_conditions</td></tr>' +
      "<tr><td>bias_V</td><td>50 mV</td><td>physics charged-tube</td></tr>" +
      "<tr><td>ground</td><td>cis</td><td>physics charged-tube</td></tr>" +
      '<tr class="group"><td colspan="3">physics</td></tr>' +
      "<tr><td>model</td><td>pnp-ns</td><td>physics charged-tube</td></tr></tbody></table>",

    // The footer names the host that the words go to, so the head names the model alone.
    head:
      '<div class="talkhead"><i data-i="assistant"></i><b>Assistant</b><span class="model">large-chat</span>' +
      `<span class="tools">${quiet("add", "New conversation")}${quiet("settings", "Service and conversations")}` +
      `${quiet("chevron", "Fold the assistant")}</span></div>`,

    // In the bottom panel and in a view the tab already names the assistant, and closes or folds it.
    bare:
      '<div class="talkhead"><span class="model">large-chat</span>' +
      `<span class="tools">${quiet("add", "New conversation")}${quiet("settings", "Service and conversations")}</span></div>`,

    // A solve that waits for the user.
    run:
      '<div class="waits"><div class="top"><i data-i="run"></i><b>Run of tube-iv</b><span class="state">Waits for you</span></div>' +
      `<p>${FORECAST}</p><p>${LEFT}</p>` +
      `<div class="acts">${button("Details…")}${button("Decline")}${button("Approve", " primary")}</div></div>`,

    // The same with no budget, whose Approve is held.
    held:
      '<div class="waits"><div class="top"><i data-i="run"></i><b>Run of tube-iv</b><span class="state">Waits for you</span></div>' +
      `<p>${FORECAST}</p>` +
      '<p class="why"><i data-i="warning" class="s"></i><span>No budget is set. Set a time and a number of solves first. <a>Set budget</a></span></p>' +
      `<div class="acts">${button("Details…")}${button("Decline")}<span class="btn" aria-disabled="true">Approve</span></div></div>`,

    talk:
      '<div class="talk"><div class="you">Compare charged-tube with tube-100mV. Then set tube-iv to 75 mV and run it.</div>' +
      '<div class="step"><i data-i="check" class="s ok"></i><span>Read the project and 2 runs</span></div>' +
      '<div class="step"><i data-i="check" class="s ok"></i><span>Compared the runs of charged-tube and tube-100mV</span></div>' +
      `<p>The current is ${linked("1.712 nA")} at ${linked("50 mV")} and ${linked("3.433 nA")} at ${linked("100 mV")}. ` +
      `The conductance hardly changes: ${linked("34.23 nS")} and ${linked("34.33 nS")}, which is about ${marked("0.3 %")} more.</p>` +
      '<div class="count-line"><i data-i="warning" class="s"></i><span>1 number is not from a run or a setting. Check it before you use it.</span></div>' +
      '<div class="did"><div class="top"><i data-i="study"></i><b>Bias of study tube-iv</b><span class="state ok"><i data-i="check" class="s"></i>Changed</span></div>' +
      `<div class="low"><span class="nb"><span class="from">10 mV</span> → 75 mV</span><span class="acts">${button("Show value")}` +
      `${button('<i data-i="undo" class="s"></i>Undo')}</span></div></div><div data-part="run"></div></div>`,

    say:
      '<div class="say"><div class="in"><span>Ask about this project</span><span class="btn primary" title="Send"><i data-i="send"></i></span></div>' +
      '<div class="to"><span>Goes to models.example.org</span><a>Sent data (5)</a></div></div>',

    // While the assistant works, the next question can be written and not sent.
    working:
      '<div class="say"><div class="in"><span>Write your next question</span><span class="btn"><i data-i="stop" class="s full"></i>Stop</span></div>' +
      '<div class="to"><span>Goes to models.example.org</span><a>Sent data (2)</a></div></div>',
  };

  document.addEventListener("DOMContentLoaded", () => {
    // A part can hold another one.
    for (let each; (each = document.querySelector("[data-part]")); ) each.outerHTML = PARTS[each.dataset.part];
    for (const each of document.querySelectorAll("n-l")) each.outerHTML = linked(each.innerHTML);
    // A conversation opens at its end.
    for (const each of document.querySelectorAll(".talk")) setTimeout(() => (each.scrollTop = each.scrollHeight), 50);
    for (const each of document.querySelectorAll("n-m")) each.outerHTML = marked(each.innerHTML);
    // frame.js draws the title bar and the status line after this: the assistant's button and what waits join them.
    setTimeout(() => {
      for (const screen of document.querySelectorAll(".screen[data-suite]")) {
        screen.querySelector(".titlebar .right").insertAdjacentHTML("afterbegin", `<span class="pill opener">${window.icon("assistant", "s")} Assistant</span>`);
        const queue = [...screen.querySelectorAll(".bottom > span")].find((each) => each.textContent.startsWith("Queue"));
        queue.insertAdjacentHTML("afterend", "<span>1 request</span>");
      }
      // A number stands on one line with its unit (WB-21), and a study's name is not broken.
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const text = walker.currentNode;
        const held = text.data.replace(/(\d) (?=(mV|nA|nS|nm|M|s|h|min|%|kB)\b|%)/g, "$1\u202f").replace(/\btube-(?=\w)/g, "tube-\u2060");
        if (held !== text.data && text.parentElement.closest("pre, script, style") === null) text.data = held;
      }
    }, 0);
  });
})();
