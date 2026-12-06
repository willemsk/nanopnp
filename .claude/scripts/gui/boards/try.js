// The page to try: the frame with no server (`render_workbench.py --try`). Each read is answered from the
// answers frozen beside the page, each write with nothing; no event arrives. A frozen answer is named by
// its path under `api/` and its query, every character outside `[A-Za-z0-9._-]` made `_` (REV-8.01-1).
(() => {
  const name = (address) => {
    const url = new URL(address, document.baseURI);
    const tail = url.pathname.split("/api/")[1];
    const kept = [...url.searchParams].filter(([key]) => key !== "token");
    const query = new URLSearchParams(kept).toString();
    return `${(tail + (query ? `_${query}` : "")).replace(/[^A-Za-z0-9._-]/g, "_")}.json`;
  };
  const json = (body, status = 200) =>
    new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });
  const fetched = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const address = typeof input === "string" ? input : input.url;
    if (!new URL(address, document.baseURI).pathname.includes("/api/")) return fetched(input, init);
    if ((init?.method ?? "GET") !== "GET") return json({ value: null });
    const answer = await fetched(`frozen/${name(address)}`);
    if (answer.ok) return answer;
    if (address.includes("/api/read/frame/log")) return json({ value: { lines: [], next: 0 } });
    return json({ refusal: "The page to try has no server: this read was not frozen." }, 422);
  };
  window.EventSource = class {
    addEventListener() {}
    close() {}
  };
})();
