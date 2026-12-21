// Copy buttons, the outline highlight and the search box of the docs.
// Search loads /search.json the first time you use the box.
(() => {
  "use strict";

  // Copy buttons. In a console block, copy the commands only.
  for (const block of document.querySelectorAll(".code")) {
    const button = document.createElement("button");
    button.className = "copy";
    button.type = "button";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      const cmds = block.querySelectorAll(".line.cmd");
      let text;
      if (cmds.length) {
        text = [...cmds].map((l) => l.textContent.replace(/^\$ /, "")).join("\n");
      } else {
        text = block.querySelector("pre").textContent;
      }
      try {
        await navigator.clipboard.writeText(text);
        button.textContent = "Copied";
      } catch {
        button.textContent = "Failed";
      }
      setTimeout(() => (button.textContent = "Copy"), 1500);
    });
    block.append(button);
  }

  // Outline: mark the section at the top of the screen.
  const links = [...document.querySelectorAll(".toc a")];
  if (links.length && "IntersectionObserver" in window) {
    const byId = new Map(links.map((a) => [a.hash.slice(1), a]));
    const seen = new Set();
    const observer = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (e.isIntersecting) seen.add(e.target.id);
        else seen.delete(e.target.id);
      }
      const first = links.find((a) => seen.has(a.hash.slice(1)));
      if (first) {
        links.forEach((a) => a.classList.toggle("active", a === first));
      }
    }, { rootMargin: "-56px 0px -60% 0px" });
    for (const id of byId.keys()) {
      const h = document.getElementById(id);
      if (h) observer.observe(h);
    }
  }

  // Search.
  const input = document.getElementById("search");
  const box = document.getElementById("search-results");
  if (!input || !box) return;
  let index = null;
  let selected = -1;

  const load = () => {
    if (!index) {
      index = fetch("/search.json").then((r) => r.json()).catch(() => []);
    }
    return index;
  };

  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  const score = (entry, terms, query) => {
    const page = entry.p.toLowerCase();
    const head = entry.h.toLowerCase();
    const text = entry.t.toLowerCase();
    let s = 0;
    for (const t of terms) {
      if (page.includes(t)) s += head ? 4 : 10;
      else if (head.includes(t)) s += 6;
      else if (text.includes(t)) s += 1;
      else return 0;
    }
    if (page === query || head === query) s += 20;
    return s;
  };

  const show = async () => {
    const query = input.value.trim().toLowerCase();
    if (!query) {
      box.hidden = true;
      return;
    }
    const entries = await load();
    const terms = query.split(/\s+/);
    const hits = entries
      .map((e) => [score(e, terms, query), e])
      .filter(([s]) => s > 0)
      .sort((a, b) => b[0] - a[0])
      .slice(0, 12);
    selected = -1;
    if (!hits.length) {
      box.innerHTML = '<p class="empty">No results</p>';
    } else {
      box.innerHTML = hits
        .map(([, e]) => {
          const title = e.h ? `${esc(e.p)} › ${esc(e.h)}` : esc(e.p);
          return `<a href="${esc(e.u)}"><span class="r-title">${title}</span><span class="r-text">${esc(e.t)}</span></a>`;
        })
        .join("");
    }
    box.hidden = false;
  };

  const move = (step) => {
    const items = [...box.querySelectorAll("a")];
    if (!items.length) return;
    selected = (selected + step + items.length) % items.length;
    items.forEach((a, i) => a.setAttribute("aria-selected", i === selected ? "true" : "false"));
    items[selected].scrollIntoView({ block: "nearest" });
  };

  input.addEventListener("focus", load);
  input.addEventListener("input", show);
  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      move(1);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      move(-1);
    } else if (e.key === "Enter") {
      const items = box.querySelectorAll("a");
      const target = items[selected >= 0 ? selected : 0];
      if (target) location.href = target.href;
    } else if (e.key === "Escape") {
      input.value = "";
      box.hidden = true;
      input.blur();
    }
  });
  document.addEventListener("keydown", (e) => {
    const t = e.target;
    if (e.key === "/" && !(t instanceof HTMLInputElement) && !(t instanceof HTMLTextAreaElement)) {
      e.preventDefault();
      input.focus();
    }
  });
  document.addEventListener("click", (e) => {
    if (!box.contains(e.target) && e.target !== input) box.hidden = true;
  });
})();
