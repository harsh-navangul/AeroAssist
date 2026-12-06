/* Low-workload cockpit helpers: night mode, text size, "how this is safe" panel, offline hint. */
(function () {
  const KEY = "aeroassist.ui";
  let s = { night: false, zoom: 1 };
  try { s = Object.assign(s, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} };

  const css = document.createElement("style");
  css.textContent = `
  html.aa-night{filter:invert(1) hue-rotate(180deg) brightness(.72) contrast(.92)}
  html.aa-night img,html.aa-night video,html.aa-night canvas{filter:invert(1) hue-rotate(180deg)}
  #aa-bar{position:fixed;right:12px;bottom:12px;z-index:99999;display:flex;gap:8px;font:600 16px system-ui,sans-serif}
  #aa-bar button{min-width:52px;min-height:52px;border-radius:14px;border:2px solid #4a5568;background:#fff;color:#111;cursor:pointer;font:inherit;padding:0 12px}
  #aa-panel{position:fixed;inset:0;z-index:100000;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;padding:16px}
  #aa-panel.on{display:flex}
  #aa-card{background:#fff;color:#111;max-width:640px;max-height:90vh;overflow:auto;border-radius:16px;padding:22px;font:17px/1.5 system-ui,sans-serif}
  #aa-card h2{margin:0 0 10px;font-size:22px}#aa-card li{margin:8px 0}#aa-card a{color:#0b5cad}
  #aa-off{position:fixed;left:0;right:0;top:0;z-index:99998;background:#fbbf24;color:#111;text-align:center;padding:10px;font:700 18px system-ui,sans-serif;display:none}
  button.sm.go{min-height:68px;font-size:26px}`;
  document.head.appendChild(css);

  function apply() {
    document.documentElement.classList.toggle("aa-night", !!s.night);
    document.body.style.zoom = s.zoom;
  }
  function el(tag, props, kids) {
    const e = Object.assign(document.createElement(tag), props || {});
    (kids || []).forEach(k => e.append(k));
    return e;
  }
  function build() {
    const bar = el("div", { id: "aa-bar" });
    const btn = (t, label, fn) => { const b = el("button", { type: "button", textContent: t, title: label }); b.setAttribute("aria-label", label); b.onclick = fn; bar.append(b); };
    btn("Night", "Toggle night mode", () => { s.night = !s.night; save(); apply(); });
    btn("A−", "Smaller text", () => { s.zoom = Math.max(0.8, +(s.zoom - 0.1).toFixed(2)); save(); apply(); });
    btn("A+", "Larger text", () => { s.zoom = Math.min(1.6, +(s.zoom + 0.1).toFixed(2)); save(); apply(); });
    btn("Safe?", "How this is safe", () => panel.classList.add("on"));

    const card = el("div", { id: "aa-card" }, [
      el("h2", { textContent: "How this is safe" }),
      el("ol", {}, [
        el("li", { textContent: "The AI cannot send alerts. It has no alert tool. Alerts go out only through fixed code that checks the spoken crew passphrase and alert code word, or the PIN backup." }),
        el("li", { textContent: "Answers come only from the approved manual, with the source and page shown. If the manual does not cover a question, or the question is unclear, the assistant asks or declines instead of guessing." }),
        el("li", { textContent: "Crew logins and failures, alerts sent, acknowledgements, escalations and flight changes are all written to an audit log." }),
        el("li", { textContent: "Demo only: fictional data and phrases. A real system needs airline-approved phrases stored hashed and real speaker verification." })
      ]),
      el("p", {}, [el("a", { href: "/api/audit.csv", textContent: "Download audit log (CSV)" }), " · ",
                   el("a", { href: "/offline", textContent: "Offline checklists" })]),
      el("button", { type: "button", textContent: "Close", onclick: () => panel.classList.remove("on") })
    ]);
    const panel = el("div", { id: "aa-panel" }, [card]);
    panel.onclick = e => { if (e.target === panel) panel.classList.remove("on"); };
    const off = el("div", { id: "aa-off" }, ["Network down. ", el("a", { href: "/offline", textContent: "Open offline checklists" })]);
    const sync = () => { off.style.display = navigator.onLine ? "none" : "block"; };
    window.addEventListener("online", sync); window.addEventListener("offline", sync); sync();
    document.body.append(bar, panel, off);
    apply();
  }

  function offlinePrep() {                       // keep a browser copy of the verification sheets
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
    fetch("/api/sheets").then(r => r.ok ? r.text() : Promise.reject()).then(t => {
      try { localStorage.setItem("aeroassist.sheets", t); } catch (e) {}
    }).catch(() => {});
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => { build(); offlinePrep(); });
  else { build(); offlinePrep(); }
})();
