/* FLIGHT badge: flight name and ID are fetched automatically (crew roster / active flight). The pilot never types them. */
(function () {
  if (window.__aaFlight) return; window.__aaFlight = true;
  var st = document.createElement("style");
  st.textContent =
    "#aa-flight{position:fixed;left:14px;bottom:14px;z-index:60;display:flex;gap:16px;align-items:center;flex-wrap:wrap;" +
    "padding:12px 20px;border-radius:16px;border:2px solid rgba(61,220,240,.7);background:rgba(8,22,36,.94);color:#edf6ff;" +
    "font:600 18px/1.25 Inter,system-ui,'Segoe UI',sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.45)}" +
    "#aa-flight .lab{font-size:13px;letter-spacing:2px;color:#a4bbcd;display:block;font-weight:700}" +
    "#aa-flight b{display:block;font-size:26px;font-weight:800;letter-spacing:1px;color:#fff}" +
    "#aa-flight .icon{font-size:28px;color:#3ddcf0}" +
    "@media(max-width:640px){#aa-flight{left:8px;right:8px;bottom:8px;gap:12px;padding:10px 14px}#aa-flight b{font-size:22px}}";
  document.head.appendChild(st);

  var box = document.createElement("div"); box.id = "aa-flight";
  box.setAttribute("role", "status"); box.setAttribute("aria-label", "Current flight");
  function cell(label) {
    var d = document.createElement("div"), l = document.createElement("span"), v = document.createElement("b");
    l.className = "lab"; l.textContent = label; v.textContent = "-"; d.append(l, v); return { d: d, v: v };
  }
  var icon = document.createElement("span"); icon.className = "icon"; icon.textContent = "\u2708";
  var name = cell("FLIGHT"), id = cell("FLIGHT ID");
  box.append(icon, name.d, id.d); document.body.append(box);

  async function load() {
    try {
      var f = await (await fetch("/api/flight", { cache: "no-store" })).json();
      name.v.textContent = f.name || "-"; id.v.textContent = f.id || "-";
    } catch (e) { /* keep the last values; try again on the next poll */ }
  }
  load(); setInterval(load, 30000);
})();
