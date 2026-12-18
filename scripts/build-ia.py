#!/usr/bin/env python3
"""Genera les pàgines de la consultoria d'IA a partir de data/ia.json.

    python3 scripts/build-ia.py

Escriu consultoria-ia/index.html, tallers-ia/index.html i tallers-ia/admin/index.html.
Tot el contingut (serveis, preus, tallers, configuració del backend) viu a data/ia.json:
no editis els HTML generats a mà, perquè es tornen a escriure.
"""
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ariadnamartin.dev"


def esc(s):
    return html.escape(str(s), quote=True)


def js(obj):
    # JSON segur dins d'un <script>: sense </script> ni <!--
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def hours(minutes):
    h = minutes / 60
    return (f"{int(h)} h" if h == int(h) else f"{h:.1f}".replace(".", ",") + " h")


def load():
    with open(os.path.join(ROOT, "data", "ia.json"), encoding="utf-8") as f:
        d = json.load(f)
    b = d["backend"]
    if b.get("payments") not in ("off", "test"):
        sys.exit("backend.payments ha de ser 'off' o 'test'. El pagament real no s'activa des d'aquest fitxer.")
    return d


LOGO = '<svg viewBox="0 0 44 44" aria-hidden="true"><rect x="3" y="6" width="17" height="17" rx="2" fill="#9C8BCB" transform="rotate(-6 11 14)"/><rect x="23" y="4" width="17" height="17" rx="2" fill="#EDB63E" transform="rotate(5 31 12)"/><rect x="12" y="24" width="17" height="17" rx="2" fill="#8DBAAE" transform="rotate(-3 20 32)"/></svg>'
ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9.5M8.5 3.5 13 8l-4.5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHECK = '<svg viewBox="0 0 22 22" aria-hidden="true"><circle cx="11" cy="11" r="10" fill="#DCEBE7"/><path d="M6.5 11.5 9.5 14.5 15.5 8" fill="none" stroke="#24524A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
TINTS = ["a2", "a3", "a4", "a1", "a5"]

FONTS = "\n".join(
    f'@font-face {{ font-family: "Poppins"; font-style: normal; font-weight: {w}; font-display: swap; src: url("/assets/fonts/poppins-{w}.woff2") format("woff2"); }}'
    for w in (300, 400, 500, 600, 700)
)

# Mateix sistema visual que /teams/: Poppins, petroli, mostassa, pruna, paper, notes adhesives i fitxes de color pastel.
CSS = FONTS + """
:root {
  --white: #FFFFFF; --ink: #23262B; --soft-ink: #4B5058; --lilac: #9C8BCB; --sage: #8DBAAE; --mist: #D3DEE1;
  --plum: #2C2130; --petrol: #2E5D6E; --petrol-deep: #234A58; --thread: #C93D2E; --mustard: #EDB63E; --paper: #F6F4F1;
  --line: #E4E1DC; --font: "Poppins", "Avenir Next", "Segoe UI", sans-serif; color-scheme: light;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--white); color: var(--ink); font-family: var(--font); font-size: 1.02rem; line-height: 1.65; }
::selection { background: var(--mustard); color: var(--ink); }
a { color: inherit; }
:focus-visible { outline: 3px solid var(--mustard); outline-offset: 3px; border-radius: 4px; }
h1, h2, h3, p { margin: 0; }
h1, h2, h3 { text-wrap: balance; }
.in { max-width: 1160px; margin: 0 auto; padding-inline: 24px; }
.skip { position: absolute; left: 16px; top: -60px; background: var(--plum); color: var(--white); padding: 10px 16px; border-radius: 8px; z-index: 10; text-decoration: none; }
.skip:focus { top: 12px; }
[hidden] { display: none !important; }
.vh { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }

.top .in { display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 104px; }
.logo { display: inline-flex; align-items: center; gap: 14px; text-decoration: none; line-height: 1.2; }
.logo .lt { display: flex; flex-direction: column; }
.logo .lt span { font-weight: 400; letter-spacing: 0.28em; font-size: 1.05rem; color: var(--plum); text-transform: uppercase; }
.logo svg { width: 40px; height: 40px; flex: none; }
.nav { display: flex; align-items: center; gap: 30px; font-weight: 500; font-size: 0.98rem; }
.nav a { text-decoration: none; color: var(--petrol); }
.nav a:hover { color: var(--thread); }
.nav a[aria-current="page"] { text-decoration: underline; text-underline-offset: 6px; text-decoration-thickness: 2px; }
.nav .cta { background: var(--thread); color: var(--white); padding: 10px 18px; border-radius: 8px; }
.nav .cta:hover { background: var(--plum); color: var(--white); }

.hello { background: var(--petrol); color: var(--white); }
.hello .in { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 0.9fr); gap: 64px; align-items: center; padding-block: 72px; }
.blob { position: relative; width: 100%; max-width: 380px; aspect-ratio: 4 / 5; justify-self: center; margin: 0 18px 18px 0; }
.blob::before { content: ""; position: absolute; inset: 0; transform: translate(18px, 18px); background: var(--mustard); border-radius: 14px; }
.blob img { position: relative; width: 100%; height: 100%; object-fit: cover; object-position: 50% 30%; display: block; border-radius: 14px; transition: transform .35s ease; }
.blob:hover img { transform: translate(6px, 6px); }
.hi { display: block; width: fit-content; background: var(--mustard); color: var(--plum); font-weight: 600; font-size: 0.95rem; line-height: 1.3; padding: 6px 12px 5px; border-radius: 2px; transform: rotate(-3deg); transform-origin: left center; margin-bottom: 20px; }
.hello h1 { font-weight: 300; font-size: clamp(2.1rem, 4.4vw, 3.3rem); line-height: 1.1; margin-bottom: 22px; max-width: 18ch; }
.hello h1 b { font-weight: 600; }
.hello .claim { font-weight: 600; font-size: clamp(1.1rem, 1.6vw, 1.3rem); line-height: 1.4; margin-bottom: 18px; max-width: 40ch; }
.hello .body { max-width: 56ch; color: rgba(255, 255, 255, 0.9); }
.hello .actions { margin-top: 32px; display: flex; flex-wrap: wrap; align-items: center; gap: 14px; }
.hello .note { margin-top: 18px; font-size: 0.92rem; color: rgba(255, 255, 255, 0.8); }
.chips { list-style: none; padding: 0; margin: 26px 0 0; display: flex; flex-wrap: wrap; gap: 10px; }
.chips li { background: rgba(255, 255, 255, 0.12); border: 1px solid rgba(255, 255, 255, 0.28); border-radius: 999px; padding: 6px 14px; font-size: 0.92rem; font-weight: 500; }

.btn { display: inline-flex; align-items: center; gap: 10px; background: var(--mustard); color: var(--plum); text-decoration: none; font: inherit; font-weight: 600; padding: 14px 24px; border-radius: 8px; border: 0; cursor: pointer; transition: transform .15s ease, background .2s ease; }
.btn:hover { background: #F4C55E; transform: translateY(-1px); }
.btn svg { width: 16px; height: 16px; }
.btn.ghost { background: transparent; color: var(--white); box-shadow: inset 0 0 0 2px rgba(255, 255, 255, 0.7); }
.btn.ghost:hover { background: rgba(255, 255, 255, 0.1); }
.btn.dark { background: var(--plum); color: var(--white); }
.btn.dark:hover { background: var(--petrol); }
.btn.line { background: transparent; color: var(--petrol-deep); box-shadow: inset 0 0 0 2px var(--petrol); }
.btn[disabled] { opacity: .6; cursor: wait; transform: none; }

.sec { padding-block: 96px; }
.sec.paper { background: var(--paper); }
.sec-title { font-size: clamp(1.9rem, 3.6vw, 2.6rem); font-weight: 600; line-height: 1.15; color: var(--plum); margin-bottom: 16px; }
.sec-lead { max-width: 62ch; color: var(--soft-ink); font-size: 1.08rem; }

.areas { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 16px; margin-top: 44px; list-style: none; padding: 0; }
.area { border-radius: 14px; padding: 24px 20px 26px; min-width: 0; }
.area h3 { font-size: 1.02rem; font-weight: 600; line-height: 1.3; margin-bottom: 8px; }
.area p { font-size: 0.93rem; line-height: 1.55; }
.areas.four { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.a1 { background: #F7DCD7; color: #6E2219; }
.a2 { background: #DCEBE7; color: #24524A; }
.a3 { background: #FBEBC6; color: #6A4A06; }
.a4 { background: #E5DFF3; color: #43357A; }
.a5 { background: #DCE6EA; color: #234A58; }
.where { margin-top: 28px; color: var(--soft-ink); max-width: 70ch; }
.where b { color: var(--plum); font-weight: 600; }

.steps { list-style: none; padding: 0; margin: 44px 0 0; counter-reset: s; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 24px; }
.steps li { counter-increment: s; display: grid; gap: 14px; align-content: start; }
.steps li::before { content: counter(s); width: 48px; height: 48px; border-radius: 50%; background: var(--petrol); color: var(--white); display: grid; place-items: center; font-weight: 600; font-size: 1.1rem; }
.steps b { display: block; font-weight: 600; color: var(--plum); font-size: 1.08rem; }
.steps span { color: var(--soft-ink); font-size: 0.97rem; }

.offers { list-style: none; padding: 0; margin: 44px 0 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
.offer { background: var(--white); border-radius: 14px; padding: 26px 24px 28px; display: flex; flex-direction: column; gap: 12px; min-width: 0; border: 2px solid transparent; }
.offer.featured { border-color: var(--petrol); }
.offer .tag { align-self: flex-start; font-size: 0.82rem; font-weight: 600; padding: 4px 10px; border-radius: 6px; }
.offer h3 { font-size: 1.25rem; font-weight: 600; line-height: 1.3; color: var(--plum); }
.offer .price { font-size: 1.5rem; font-weight: 600; color: var(--petrol-deep); line-height: 1.2; }
.offer .price small { display: block; font-size: 0.82rem; font-weight: 500; color: var(--soft-ink); }
.offer p { font-size: 0.97rem; line-height: 1.55; color: var(--soft-ink); }
.offer ul { margin: 0; padding: 0; list-style: none; display: grid; gap: 8px; font-size: 0.95rem; }
.offer ul li { display: flex; gap: 10px; align-items: flex-start; }
.offer ul svg { width: 20px; height: 20px; flex: none; margin-top: 2px; }
.offer .tools { font-size: 0.9rem; color: var(--soft-ink); }
.offer .go { margin-top: auto; padding-top: 8px; font-weight: 600; color: var(--petrol); text-underline-offset: 4px; }
.offer .go:hover { color: var(--thread); }
.after { margin-top: 28px; max-width: 70ch; color: var(--soft-ink); }

.band { background: var(--mustard); }
.band .in { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 24px; padding-block: 56px; }
.band h2 { font-size: clamp(1.6rem, 3vw, 2.2rem); font-weight: 600; color: var(--plum); max-width: 26ch; line-height: 1.2; }
.band p { color: var(--plum); margin-top: 8px; max-width: 56ch; }

.me { display: grid; grid-template-columns: minmax(0, 0.6fr) minmax(0, 1.4fr); gap: 56px; align-items: center; }
.me .blob { max-width: 280px; }
.me p { color: var(--soft-ink); max-width: 62ch; }
.me p + p { margin-top: 14px; }

.qa { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 32px 56px; margin-top: 36px; }
.qa h3 { font-size: 1.08rem; font-weight: 600; color: var(--petrol); margin-bottom: 6px; }
.qa p { color: var(--soft-ink); }

.contact { background: var(--plum); color: var(--white); }
.contact .in { display: grid; grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr); gap: 56px; padding-block: 88px; align-items: start; }
.contact h2 { font-size: clamp(1.9rem, 3.6vw, 2.6rem); font-weight: 600; line-height: 1.15; margin-bottom: 18px; }
.contact .lead { color: rgba(255, 255, 255, 0.86); max-width: 48ch; }
.contact .alt { margin-top: 18px; color: rgba(255, 255, 255, 0.86); }
.contact .alt a { color: var(--white); font-weight: 500; user-select: all; }
.panel { background: var(--white); color: var(--ink); border-radius: 14px; padding: 32px; }
.form { display: grid; gap: 16px; }
.form .row2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }
.form label, .form legend { display: flex; flex-direction: column; gap: 6px; font-size: 0.93rem; font-weight: 600; color: var(--plum); }
.form .opt { font-weight: 400; color: var(--soft-ink); }
.form input, .form select, .form textarea { font: inherit; font-weight: 400; font-size: 1rem; min-height: 48px; padding: 10px 14px; border: 1.5px solid #CFC8BF; border-radius: 8px; background: var(--paper); color: var(--ink); width: 100%; }
.form textarea { min-height: 110px; resize: vertical; }
.form input:focus, .form select:focus, .form textarea:focus { border-color: var(--petrol); outline: none; box-shadow: 0 0 0 3px rgba(46, 93, 110, 0.25); }
.form fieldset { border: 0; padding: 0; margin: 0; }
.form .radios { display: flex; flex-wrap: wrap; gap: 8px 18px; margin-top: 6px; }
.form .radios label, .form .consent { flex-direction: row; align-items: center; gap: 8px; font-weight: 500; color: var(--ink); }
.form .consent { align-items: flex-start; font-size: 0.92rem; }
.form legend { display: block; }
.form legend .opt { font-weight: 400; }
.form .radios input, .form .consent input { width: 20px; height: 20px; min-height: 0; margin: 0; flex: none; accent-color: var(--petrol); }
.form .consent input { margin-top: 3px; }
.form .consent a { color: var(--petrol-deep); }
.form .hp { position: absolute; left: -9999px; }
.err { color: #A3271B; font-size: 0.93rem; font-weight: 500; margin: 0; }
.done { display: grid; gap: 14px; }
.done h3 { color: var(--plum); font-size: 1.3rem; }
.done p { color: var(--soft-ink); }
.done pre { white-space: pre-wrap; font: inherit; font-size: 0.93rem; margin: 0; background: var(--paper); padding: 14px; border-radius: 8px; }
.done .acts { display: flex; flex-wrap: wrap; gap: 10px; }
.small { font-size: 0.88rem; color: var(--soft-ink); }

.ws { list-style: none; padding: 0; margin: 44px 0 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }
.w { background: var(--white); border-radius: 14px; padding: 28px; display: flex; flex-direction: column; gap: 12px; }
.w .meta { display: flex; flex-wrap: wrap; gap: 8px; }
.w .meta span { font-size: 0.85rem; font-weight: 600; padding: 4px 10px; border-radius: 6px; }
.w h3 { font-size: 1.35rem; font-weight: 600; color: var(--plum); line-height: 1.25; }
.w p { color: var(--soft-ink); }
.w ul { margin: 0; padding-left: 20px; color: var(--soft-ink); font-size: 0.96rem; display: grid; gap: 4px; }
.w .foot { margin-top: auto; padding-top: 10px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
.w .price { font-size: 1.4rem; font-weight: 600; color: var(--petrol-deep); }
.w .price small { font-size: 0.82rem; font-weight: 500; color: var(--soft-ink); }

.dates { list-style: none; padding: 0; margin: 32px 0 0; display: grid; gap: 12px; }
.date { background: var(--paper); border-radius: 12px; padding: 18px 22px; display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr) auto; gap: 16px; align-items: center; }
.date b { color: var(--plum); display: block; }
.date span { color: var(--soft-ink); font-size: 0.95rem; }
.date .left { font-weight: 600; color: var(--petrol-deep); }
.date .left.low { color: #A3271B; }
.empty { margin-top: 28px; background: var(--paper); border-radius: 12px; padding: 24px; color: var(--soft-ink); max-width: 70ch; }
.testmode { background: #FFF4D6; color: #6A4A06; border-radius: 8px; padding: 10px 14px; font-size: 0.9rem; font-weight: 500; }

footer { background: var(--petrol-deep); color: rgba(255, 255, 255, 0.86); font-size: 0.95rem; }
footer .cols { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr) minmax(0, 1fr); gap: 40px; padding-block: 64px 44px; }
footer .brand { font-weight: 400; letter-spacing: 0.28em; text-transform: uppercase; color: var(--white); font-size: 1rem; line-height: 1.3; margin-bottom: 14px; }
footer .tagline { max-width: 38ch; }
footer .mail { margin-top: 14px; font-weight: 500; color: var(--white); user-select: all; }
footer h2.fh { margin: 0 0 14px; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: var(--mustard); }
footer ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
footer a { text-decoration: none; }
footer a:hover { color: var(--mustard); }
footer .legal { border-top: 1px solid rgba(255, 255, 255, 0.16); padding-block: 20px 28px; font-size: 0.86rem; color: rgba(255, 255, 255, 0.7); }
footer .legal a { text-decoration: underline; text-underline-offset: 3px; }

@media (max-width: 1000px) {
  .areas, .areas.four { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .offers { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 860px) {
  .top .in { flex-wrap: wrap; min-height: 0; padding-block: 22px; }
  .nav { gap: 18px; flex-wrap: wrap; }
  .hello .in, .me, .contact .in { grid-template-columns: minmax(0, 1fr); gap: 40px; }
  .hello .blob { max-width: 260px; order: -1; justify-self: start; }
  .qa, .ws { grid-template-columns: minmax(0, 1fr); }
  .date { grid-template-columns: minmax(0, 1fr); gap: 8px; }
  footer .cols { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
  footer .cols > div:first-child { grid-column: span 2; }
}
@media (max-width: 560px) {
  .in { padding-inline: 16px; }
  .nav a:not(.cta) { display: none; }
  .areas, .areas.four, .steps, .offers { grid-template-columns: minmax(0, 1fr); }
  .form .row2 { grid-template-columns: minmax(0, 1fr); }
  .panel { padding: 22px; }
  .sec { padding-block: 72px; }
  footer .cols { grid-template-columns: minmax(0, 1fr); }
  footer .cols > div:first-child { grid-column: auto; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } .btn, .blob img { transition: none; } }
"""

# JS compartit pels formularis públics. CFG ve de data/ia.json.
COMMON_JS = r"""
var LIVE = !!(CFG.supabaseUrl && CFG.supabaseAnonKey);
function $(id) { return document.getElementById(id); }
function api(path, body) {
  return fetch(CFG.supabaseUrl + path, {
    method: 'POST',
    headers: { apikey: CFG.supabaseAnonKey, Authorization: 'Bearer ' + CFG.supabaseAnonKey, 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  }).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(j.message || j.error || 'error'); e.data = j; throw e; } return j; }); });
}
function val(id) { var el = $(id); return el ? el.value.trim() : ''; }
function okEmail(s) { return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s); }
function fail(errEl, msg, focusId) { errEl.textContent = msg; errEl.hidden = false; if (focusId) $(focusId).focus(); }
// Mode correu: preparem el missatge perquè la persona l'enviï des del seu correu.
function mailBox(box, subject, text, intro) {
  box.innerHTML = '';
  var h = document.createElement('h3'); h.textContent = intro; box.appendChild(h);
  var p = document.createElement('p'); p.textContent = 'Envia’m aquest missatge des del teu correu i et respondré en dos dies laborables.'; box.appendChild(p);
  var pre = document.createElement('pre'); pre.textContent = text; box.appendChild(pre);
  var acts = document.createElement('div'); acts.className = 'acts';
  var a = document.createElement('a'); a.className = 'btn dark'; a.textContent = 'Obre el correu';
  a.href = 'mailto:' + CFG.email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text);
  var c = document.createElement('button'); c.type = 'button'; c.className = 'btn line'; c.textContent = 'Copia el missatge';
  c.addEventListener('click', function () {
    function sel() { var r = document.createRange(); r.selectNodeContents(pre); var s = window.getSelection(); s.removeAllRanges(); s.addRange(r); c.textContent = 'Seleccionat: copia’l'; }
    try { navigator.clipboard.writeText(text).then(function () { c.textContent = 'Copiat'; }, sel); } catch (e) { sel(); }
  });
  acts.appendChild(a); acts.appendChild(c); box.appendChild(acts);
  var s = document.createElement('p'); s.className = 'small'; s.textContent = 'Si no s’obre, escriu a ' + CFG.email + '.'; box.appendChild(s);
}
function doneBox(box, title, lines) {
  box.innerHTML = '';
  var h = document.createElement('h3'); h.textContent = title; box.appendChild(h);
  lines.forEach(function (l) { var p = document.createElement('p'); p.textContent = l; box.appendChild(p); });
}
function show(formEl, box) { formEl.hidden = true; box.hidden = false; box.setAttribute('tabindex', '-1'); box.focus(); }
"""


def head(title, desc, path, jsonld, extra=""):
    url = SITE + path
    return f"""<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<!-- Generat per scripts/build-ia.py a partir de data/ia.json. No l'editis a mà. -->
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/poppins-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/poppins-600.woff2" as="font" type="font/woff2" crossorigin>
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:locale" content="ca_ES">
<meta property="og:image" content="{SITE}/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2E5D6E">{extra}
<script type="application/ld+json">
{js(jsonld)}
</script>
<style>
{CSS}
</style>
</head>
<body>
<a class="skip" href="#top">Salta al contingut</a>
"""


def header(current, cta=("#contacte", "Contacte")):
    links = [("/consultoria-ia/", "Consultoria IA"), ("/consultoria-ia/#serveis", "Serveis"), ("/tallers-ia/", "Tallers"), ("/consultoria-ia/#qui-soc", "Qui soc")]
    cur = ' aria-current="page"'
    items = "".join(f'<a href="{h}"{cur if h == current else ""}>{t}</a>' for h, t in links)
    return f"""<header class="top">
  <div class="in">
    <a class="logo" href="/" aria-label="Ariadna Martín, inici">
      {LOGO}
      <span class="lt"><span>Ariadna</span><span>Martín</span></span>
    </a>
    <nav class="nav" aria-label="Consultoria IA">
      {items}
      <a class="cta" href="{cta[0]}">{cta[1]}</a>
    </nav>
  </div>
</header>
"""


def footer(d):
    svc = "".join(f'<li><a href="/consultoria-ia/#servei-{esc(s["id"])}">{esc(s["name"])}</a></li>' for s in d["services"])
    return f"""<footer>
  <div class="in cols">
    <div>
      <p class="brand">Ariadna<br>Martín</p>
      <p class="tagline">Tecnologia, IA i excel·lència operativa. Consultoria i formació en intel·ligència artificial per a autònoms i petites empreses de l'Alt Empordà, presencial o en línia.</p>
      <p class="mail"><a href="mailto:{esc(d["contactEmail"])}">{esc(d["contactEmail"])}</a></p>
    </div>
    <div>
      <h2 class="fh">Serveis</h2>
      <ul>{svc}<li><a href="/tallers-ia/">Tallers presencials</a></li></ul>
    </div>
    <div>
      <h2 class="fh">Més</h2>
      <ul>
        <li><a href="/">Inici</a></li>
        <li><a href="/teams/" hreflang="en">Delivery &amp; engineering leadership</a></li>
        <li><a href="/nota-de-tast/">Nota de Tast (per a cellers)</a></li>
        <li><a href="/avis-legal/">Avís legal</a></li>
        <li><a href="/avis-legal/#privacitat">Política de privacitat</a></li>
        <li><a href="/avis-legal/#cookies">Política de cookies</a></li>
        <li><a href="/condicions-contractacio/">Condicions de contractació</a></li>
      </ul>
    </div>
  </div>
  <div class="in legal">© 2026 Ariadna Martín Sánchez · Des de l'Alt Empordà · <a href="/avis-legal/#privacitat">Privacitat</a></div>
</footer>
"""


def consent(idp):
    return f'<label class="consent" for="{idp}-ok"><input type="checkbox" id="{idp}-ok" required><span>He llegit i accepto la <a href="/avis-legal/#privacitat" target="_blank">política de privacitat</a>. Faré servir les teves dades només per respondre’t.</span></label>'


def page_consulting(d):
    cfg = {**d["backend"], "email": d["contactEmail"]}
    services = d["services"]
    title = "Consultoria d'IA a l'Alt Empordà · Ariadna Martín"
    desc = "Consultoria d'intel·ligència artificial per a autònoms, professionals i petites empreses de l'Alt Empordà i Figueres: diagnosi, assistents d'IA, automatització de processos i formació pràctica. Presencial o en línia."
    places = [{"@type": "AdministrativeArea" if a in ("Alt Empordà", "Catalunya") else "City", "name": a} for a in d["areaServed"]]
    offers = []
    for s in services:
        o = {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "description": s["description"]}, "priceCurrency": "EUR"}
        if s["id"] == "diagnosi":
            o["price"] = "95"
        offers.append(o)
    jsonld = {
        "@context": "https://schema.org", "@type": "ProfessionalService",
        "name": "Ariadna Martín · Consultoria d'intel·ligència artificial",
        "url": SITE + "/consultoria-ia/", "image": SITE + "/assets/portrait.jpg", "email": d["contactEmail"],
        "description": desc, "inLanguage": "ca", "areaServed": places,
        "knowsAbout": ["Intel·ligència artificial", "Automatització de processos", "Formació en IA", "Productivitat"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Serveis de consultoria d'IA", "itemListElement": offers},
        "provider": {"@type": "Person", "name": "Ariadna Martín Sánchez", "url": SITE + "/", "sameAs": ["https://www.linkedin.com/in/ariadnamartinsanchez/"]},
    }
    aud = "".join(
        f'<li class="area {TINTS[i % 5]}"><h3>{esc(a)}</h3></li>' for i, a in enumerate(d["audiences"])
    )
    steps = "".join(f'<li><div><b>{esc(p["t"])}</b><span>{esc(p["d"])}</span></div></li>' for p in d["process"])
    cards = []
    for i, s in enumerate(services):
        inc = "".join(f"<li>{CHECK}<span>{esc(x)}</span></li>" for x in s["includes"])
        tools = f'<p class="tools">Eines habituals: {esc(", ".join(s["tools"]))}.</p>' if s.get("tools") else ""
        dur = f' · {esc(s["duration"])}' if s.get("duration") else ""
        href = s.get("href") or "#contacte"
        data = "" if s.get("href") else f' data-service="{esc(s["id"])}"'
        cards.append(
            f'<li class="offer{" featured" if s.get("featured") else ""}" id="servei-{esc(s["id"])}">'
            f'<span class="tag {TINTS[i % 5]}">{"Per començar" if s.get("featured") else "Servei"}{dur}</span>'
            f'<h3>{esc(s["name"])}</h3><p class="price">{esc(s["price"])}<small>{esc(s["priceNote"])}</small></p>'
            f'<p>{esc(s["description"])}</p><ul>{inc}</ul>{tools}'
            f'<a class="go" href="{href}"{data}>{esc(s["cta"])}</a></li>'
        )
    svc_opts = "".join(f'<option value="{esc(s["id"])}">{esc(s["name"])}</option>' for s in services)
    towns = ", ".join(d["areaServed"][1:6])
    return head(title, desc, "/consultoria-ia/", jsonld) + header("/consultoria-ia/") + f"""
<main id="top">
  <section class="hello">
    <div class="in">
      <div>
        <p class="hi">Consultoria d'intel·ligència artificial</p>
        <h1>Fes que la IA <b>treballi per a tu.</b></h1>
        <p class="claim">Menys tasques repetitives. Més temps per fer créixer el teu negoci.</p>
        <div class="body">
          <p>Descobreix com la intel·ligència artificial pot ajudar-te a gestionar millor el teu negoci. T'acompanyo des de la identificació d'oportunitats fins a la implementació de solucions pràctiques.</p>
        </div>
        <div class="actions">
          <a class="btn" href="#contacte" data-service="diagnosi">Reserva una sessió de diagnosi {ARROW}</a>
          <a class="btn ghost" href="#serveis">Descobreix els serveis</a>
        </div>
        <p class="note">Presencial a l'Alt Empordà o en línia · En català, castellà o anglès</p>
      </div>
      <div class="blob"><img src="/assets/portrait.jpg" loading="eager" decoding="async" alt="Ariadna Martín" width="640" height="800"></div>
    </div>
  </section>

  <section class="sec" id="per-a-qui" aria-labelledby="pq-t">
    <div class="in">
      <h2 class="sec-title" id="pq-t">No es tracta d'aprendre a fer servir ChatGPT.</h2>
      <p class="sec-lead">Es tracta de trobar les tasques que et prenen temps cada setmana i posar-hi una solució que funcioni al teu negoci. Ajudo autònoms, professionals i petites empreses a estalviar temps, simplificar processos i aprofitar la IA amb solucions pràctiques adaptades a la seva feina.</p>
      <ul class="areas">{aud}</ul>
      <p class="where"><b>Presencial a l'Alt Empordà</b> ({esc(towns)} i rodalia) <b>o en línia</b>, on siguis.</p>
    </div>
  </section>

  <section class="sec" id="com-treballo" aria-labelledby="ct-t">
    <div class="in">
      <h2 class="sec-title" id="ct-t">Com treballem</h2>
      <p class="sec-lead">Cinc passos, al teu ritme. Pots aturar-te després de qualsevol d'ells.</p>
      <ol class="steps">{steps}</ol>
    </div>
  </section>

  <section class="sec paper" id="serveis" aria-labelledby="sv-t">
    <div class="in">
      <h2 class="sec-title" id="sv-t">Serveis</h2>
      <p class="sec-lead">Comença per la diagnosi: en una hora sabràs on et pot ajudar la IA i per on començar. Després, tu decideixes si vols anar més enllà.</p>
      <ul class="offers">{"".join(cards)}</ul>
      <p class="after">Els preus són orientatius. Abans de començar qualsevol projecte rebràs una proposta per escrit amb l'abast i el preu tancat; els projectes complexos sempre es pressuposten a mida. Dubtes? Escriu a <a href="mailto:{esc(d["contactEmail"])}">{esc(d["contactEmail"])}</a>.</p>
    </div>
  </section>

  <section class="band" aria-labelledby="tl-t">
    <div class="in">
      <div>
        <h2 id="tl-t">Prefereixes aprendre en grup?</h2>
        <p>Tallers d'IA en grups de 4 a 6 persones, presencials a {esc(d["workshopDefaults"]["town"])} (Alt Empordà) o en línia, en català, castellà o anglès.</p>
      </div>
      <a class="btn dark" href="/tallers-ia/">Mira els tallers {ARROW}</a>
    </div>
  </section>

  <section class="sec" id="qui-soc" aria-labelledby="qs-t">
    <div class="in me">
      <div class="blob"><img src="/assets/portrait.jpg" loading="lazy" decoding="async" alt="Ariadna Martín" width="640" height="800"></div>
      <div>
        <h2 class="sec-title" id="qs-t">Soc l'Ariadna.</h2>
        <p>Fa més de 16 anys que treballo en tecnologia, liderant equips d'enginyeria i ajudant-los a treballar millor. Visc a l'Alt Empordà i ara poso aquesta experiència al servei dels negocis del meu entorn.</p>
        <p>La meva manera de treballar és la mateixa en una empresa tecnològica que en una consulta o una botiga: mirar com funcionen les coses de debò, trobar on s'encallen i arreglar aquella part. La IA és una eina per fer-ho, no un objectiu.</p>
        <p>No et prometré miracles. T'explicaré, en paraules clares, què pot fer la IA per a tu, què no, i quant et costarà.</p>
      </div>
    </div>
  </section>

  <section class="sec paper" id="preguntes" aria-labelledby="fq-t">
    <div class="in">
      <h2 class="sec-title" id="fq-t">Preguntes</h2>
      <div class="qa">
        <div><h3>He de saber de tecnologia?</h3><p>No. Parlem del teu negoci, no d'informàtica. T'explico cada eina amb exemples de la teva feina.</p></div>
        <div><h3>És presencial o en línia?</h3><p>Com prefereixis. Em desplaço per l'Alt Empordà i també treballo per videotrucada.</p></div>
        <div><h3>Quines eines fas servir?</h3><p>Les que millor encaixin amb el que ja utilitzes: assistents com ChatGPT, Google Workspace, Make o n8n, entre d'altres. No et faré canviar de sistema si no cal.</p></div>
        <div><h3>I les dades dels meus clients?</h3><p>Ho tenim en compte des del primer dia: triem eines i configuracions adequades i decidim junts quina informació es pot fer servir i quina no.</p></div>
        <div><h3>Quant costa?</h3><p>La diagnosi té un preu orientatiu de 95 €. La resta de serveis depenen de l'abast: sempre rebràs una proposta per escrit abans de començar.</p></div>
        <div><h3>Garanteixes resultats?</h3><p>Garanteixo feina ben feta i honestedat. Si en la diagnosi veig que la IA no t'aportarà prou, t'ho diré.</p></div>
      </div>
    </div>
  </section>

  <section class="contact" id="contacte" aria-labelledby="co-t">
    <div class="in">
      <div>
        <h2 id="co-t">Parlem de com la IA pot ajudar-te.</h2>
        <p class="lead">Explica'm què fas i quines tasques t'agradaria simplificar. Buscarem junts les oportunitats per incorporar la IA al teu negoci.</p>
        <p class="alt">També pots escriure'm a <a href="mailto:{esc(d["contactEmail"])}">{esc(d["contactEmail"])}</a>.</p>
      </div>
      <div class="panel">
        <form class="form" id="lead" novalidate>
          <div class="row2">
            <label for="l-name">Nom<input id="l-name" autocomplete="name" required></label>
            <label for="l-email">Correu electrònic<input id="l-email" type="email" autocomplete="email" required></label>
          </div>
          <label for="l-activity">Activitat professional<input id="l-activity" placeholder="Ex.: fisioterapeuta, agent immobiliari, botiga" required></label>
          <label for="l-service"><span>Servei que t'interessa <span class="opt">(opcional)</span></span><select id="l-service"><option value="">Encara no ho sé</option>{svc_opts}<option value="tallers">Tallers presencials</option></select></label>
          <label for="l-improve">Què t'agradaria millorar?<textarea id="l-improve" required placeholder="Les tasques que et prenen més temps, el que t'agradaria automatitzar…"></textarea></label>
          <fieldset>
            <legend>Com prefereixes que et contacti?</legend>
            <div class="radios">
              <label><input type="radio" name="l-how" value="correu" checked> Correu</label>
              <label><input type="radio" name="l-how" value="telefon"> Telèfon</label>
              <label><input type="radio" name="l-how" value="videotrucada"> Videotrucada</label>
              <label><input type="radio" name="l-how" value="presencial"> En persona</label>
            </div>
          </fieldset>
          <label for="l-phone" id="l-phone-wrap" hidden>Telèfon<input id="l-phone" type="tel" autocomplete="tel"></label>
          <label class="hp" aria-hidden="true">Web<input id="l-web" tabindex="-1" autocomplete="off"></label>
          {consent("l")}
          <p class="err" id="l-err" role="alert" hidden></p>
          <button type="submit" class="btn dark" style="justify-self: start">Envia la consulta {ARROW}</button>
        </form>
        <div class="done" id="l-done" hidden aria-live="polite"></div>
      </div>
    </div>
  </section>
</main>
""" + footer(d) + f"""
<script>
var CFG = {js(cfg)};
{COMMON_JS}
var SERVICES = {js({s["id"]: s["name"] for s in services})};
document.querySelectorAll('[data-service]').forEach(function (a) {{
  a.addEventListener('click', function () {{ $('l-service').value = a.dataset.service; }});
}});
var HOW = {{ correu: 'correu', telefon: 'telèfon', videotrucada: 'videotrucada', presencial: 'en persona' }};
function how() {{ return document.querySelector('input[name="l-how"]:checked').value; }}
document.querySelectorAll('input[name="l-how"]').forEach(function (r) {{
  r.addEventListener('change', function () {{ $('l-phone-wrap').hidden = how() !== 'telefon'; }});
}});
$('lead').addEventListener('submit', function (e) {{
  e.preventDefault();
  var err = $('l-err'); err.hidden = true;
  var f = {{ name: val('l-name'), email: val('l-email'), activity: val('l-activity'), improve: val('l-improve'), how: how(), phone: val('l-phone'), service: val('l-service') }};
  if (!f.name) return fail(err, 'Necessito el teu nom.', 'l-name');
  if (!okEmail(f.email)) return fail(err, 'Revisa el correu electrònic.', 'l-email');
  if (!f.activity) return fail(err, 'Explica’m a què et dediques.', 'l-activity');
  if (!f.improve) return fail(err, 'Explica’m breument què t’agradaria millorar.', 'l-improve');
  if (f.how === 'telefon' && !f.phone) return fail(err, 'Deixa’m un telèfon per trucar-te.', 'l-phone');
  if (!$('l-ok').checked) return fail(err, 'Cal que acceptis la política de privacitat.', 'l-ok');
  var box = $('l-done');
  if (val('l-web')) {{ doneBox(box, 'Gràcies!', ['He rebut la teva consulta.']); return show($('lead'), box); }}
  var svc = f.service === 'tallers' ? 'Tallers presencials' : (SERVICES[f.service] || '');
  if (!LIVE) {{
    var text = 'Hola Ariadna,\\n\\nSoc ' + f.name + ' i em dedico a: ' + f.activity + '.\\n\\nM’agradaria millorar: ' + f.improve +
      (svc ? '\\n\\nM’interessa: ' + svc : '') + '\\n\\nPrefereixo que em contactis per ' + HOW[f.how] + (f.phone ? ' (' + f.phone + ')' : '') + '.\\n\\n' + f.name;
    mailBox(box, 'Consulta IA: ' + f.activity, text, 'Gairebé fet.');
    return show($('lead'), box);
  }}
  var btn = e.submitter || $('lead').querySelector('button'); btn.disabled = true;
  api('/rest/v1/rpc/ia_lead', {{ p_name: f.name, p_email: f.email, p_activity: f.activity, p_improve: f.improve, p_contact_method: f.how, p_phone: f.phone || null, p_service: f.service || null, p_privacy: true }})
    .then(function () {{
      doneBox(box, 'Gràcies, ' + f.name + '!', ['He rebut la teva consulta. Et respondré en dos dies laborables per ' + (f.how === 'telefon' ? 'telèfon' : f.how === 'correu' ? 'correu' : 'correu per concretar la ' + (f.how === 'presencial' ? 'trobada' : 'videotrucada')) + '.']);
      show($('lead'), box);
    }})
    .catch(function () {{ btn.disabled = false; fail(err, 'No s’ha pogut enviar. Torna-ho a provar o escriu a ' + CFG.email + '.'); }});
}});
</script>
</body>
</html>
"""


def page_workshops(d):
    cfg = {**d["backend"], "email": d["contactEmail"]}
    wd = d["workshopDefaults"]
    ws = d["workshops"]
    title = f"Tallers d'IA a {wd['town']} (Alt Empordà) i en línia · Ariadna Martín"
    desc = f"Tallers pràctics d'intel·ligència artificial i ChatGPT per a autònoms a {wd['town']}, Alt Empordà (Girona): grups de {wd['minParticipants']} a {wd['capacity']} persones, presencials o en línia, en català, castellà o anglès i amb exercicis reals."
    jsonld = {
        "@context": "https://schema.org", "@type": "ItemList", "name": "Tallers d'IA presencials a l'Alt Empordà",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "Course", "name": w["name"], "description": w["summary"], "inLanguage": "ca",
                "url": f"{SITE}/tallers-ia/#taller-{w['slug']}",
                "provider": {"@type": "Person", "name": "Ariadna Martín Sánchez", "url": SITE + "/"},
                "location": {"@type": "Place", "name": f"Espai a {wd['town']}", "address": {"@type": "PostalAddress", "addressLocality": wd["town"], "addressRegion": "Girona", "addressCountry": "ES"}},
                "offers": {"@type": "Offer", "category": "Paid", "price": str(w["priceEur"]), "priceCurrency": "EUR"}}}
            for i, w in enumerate(ws)
        ],
    }
    cards = []
    for i, w in enumerate(ws):
        cont = "".join(f"<li>{esc(c)}</li>" for c in w["content"])
        cards.append(
            f'<li class="w" id="taller-{esc(w["slug"])}"><div class="meta"><span class="{TINTS[i % 5]}">{hours(w["durationMin"])}</span>'
            f'<span class="{TINTS[(i + 1) % 5]}">{wd["minParticipants"]}–{wd["capacity"]} persones</span><span class="a5">{esc(wd["town"])} · en línia · a la teva empresa</span></div>'
            f'<h3>{esc(w["name"])}</h3><p>{esc(w["summary"])}</p><ul>{cont}</ul>'
            f'<div class="foot"><span class="price">{w["priceEur"]} € <small>per persona · preu inicial</small></span>'
            f'<a class="btn dark" href="#reserva" data-ws="{esc(w["slug"])}">Reserva plaça</a></div></li>'
        )
    ws_opts = "".join(f'<option value="{esc(w["slug"])}">{esc(w["name"])} · {hours(w["durationMin"])} · {w["priceEur"]} €</option>' for w in ws)
    benefits = [
        ("Més atenció personalitzada", "Amb 4 a 6 persones, t'acompanyo a tu, no a una sala."),
        ("Temps per als teus dubtes", "Resolem les preguntes concretes de cada participant."),
        ("Exercicis amb el teu negoci", "Practiquem amb casos reals de la teva feina."),
        ("Pràctica, no teoria", "Surts amb coses fetes i que pots fer servir l'endemà."),
    ]
    ben = "".join(f'<li class="area {TINTS[i]}"><h3>{esc(t)}</h3><p>{esc(p)}</p></li>' for i, (t, p) in enumerate(benefits))
    lang_radios = "".join(f'<label><input type="radio" name="b-lang" value="{k}"{" checked" if k == "ca" else ""}> {esc(v)}</label>' for k, v in wd["languages"].items())
    pay_note = {"off": "", "test": '<p class="testmode" role="note">Pagament en línia en mode de prova: no es fa cap càrrec real.</p>'}[cfg["payments"]]
    return head(title, desc, "/tallers-ia/", jsonld) + header("/tallers-ia/", ("#reserva", "Reserva plaça")) + f"""
<main id="top">
  <section class="hello">
    <div class="in">
      <div>
        <p class="hi">Tallers d'IA · {esc(wd["town"])} i en línia</p>
        <h1>Aprèn IA en grups reduïts, <b>amb exemples reals i atenció personalitzada.</b></h1>
        <div class="body"><p>Tallers pràctics de 2 a 3 hores, presencials en un espai a {esc(wd["town"])} (Alt Empordà), en línia per videotrucada o a la teva empresa. Vens amb el teu portàtil, treballem amb casos del teu negoci i marxes amb eines que ja funcionen.</p></div>
        <ul class="chips"><li>Grups de {wd["minParticipants"]} a {wd["capacity"]} persones</li><li>A {esc(wd["town"])}, en línia o a la teva empresa</li><li>En català, castellà o anglès</li><li>Exercicis pràctics</li><li>Porta el teu portàtil</li></ul>
        <div class="actions">
          <a class="btn" href="#tallers">Mira els tallers {ARROW}</a>
          <a class="btn ghost" href="#dates">Properes dates</a>
        </div>
      </div>
      <div class="blob"><img src="/assets/portrait.jpg" loading="eager" decoding="async" alt="Ariadna Martín" width="640" height="800"></div>
    </div>
  </section>

  <section class="sec" id="grups-reduits" aria-labelledby="gr-t">
    <div class="in">
      <h2 class="sec-title" id="gr-t">Per què en grups reduïts?</h2>
      <p class="sec-lead">Un ambient proper i professional, on tothom té temps per preguntar i practicar.</p>
      <ul class="areas four">{ben}</ul>
    </div>
  </section>

  <section class="sec paper" id="tallers" aria-labelledby="ws-t">
    <div class="in">
      <h2 class="sec-title" id="ws-t">Els tallers</h2>
      <p class="sec-lead">Pots començar per qualsevol. Si és la primera vegada que fas servir la IA, et recomano «ChatGPT per a autònoms».</p>
      <ul class="ws">{"".join(cards)}</ul>
      <p class="after">Preus inicials per persona. Per a formacions privades per al teu equip o empresa, <a href="/consultoria-ia/#contacte">escriu-me</a> i et faré una proposta.</p>
    </div>
  </section>

  <section class="sec" id="dates" aria-labelledby="dt-t">
    <div class="in">
      <h2 class="sec-title" id="dt-t">Properes dates</h2>
      <p class="sec-lead">Màxim {wd["capacity"]} places per taller. El grup es confirma quan arriba a {wd["minParticipants"]} persones; si no hi arriba, t'avisaré amb antelació per canviar de data o anul·lar la reserva sense cost.</p>
      <ul class="dates" id="dates-list" hidden></ul>
      <div class="empty" id="dates-empty">Encara no hi ha dates publicades. Fes la teva sol·licitud a sota triant «Avisa’m quan hi hagi data» i t'escriuré quan s'obri un grup.</div>
    </div>
  </section>

  <section class="contact" id="reserva" aria-labelledby="rs-t">
    <div class="in">
      <div>
        <h2 id="rs-t">Reserva la teva plaça.</h2>
        <p class="lead">Omple el formulari i et confirmaré la plaça per correu, amb tot el que cal portar.</p>
        <p class="alt"><b>On:</b> espai a {esc(wd["town"])} (Alt Empordà) o en línia. L'adreça s'envia amb la confirmació.</p>
        <p class="alt">Dubtes? Escriu a <a href="mailto:{esc(d["contactEmail"])}">{esc(d["contactEmail"])}</a>.</p>
      </div>
      <div class="panel">
        <form class="form" id="book" novalidate>
          {pay_note}
          <label for="b-ws">Taller seleccionat<select id="b-ws" required><option value="">Tria un taller</option>{ws_opts}</select></label>
          <fieldset>
            <legend>Modalitat</legend>
            <div class="radios">
              <label><input type="radio" name="b-mode" value="presencial" checked> Presencial a {esc(wd["town"])}</label>
              <label><input type="radio" name="b-mode" value="online"> En línia</label>
              <label><input type="radio" name="b-mode" value="empresa"> A la teva empresa</label>
            </div>
          </fieldset>
          <fieldset>
            <legend>Idioma preferit</legend>
            <div class="radios">{lang_radios}</div>
          </fieldset>
          <div class="row2" id="b-company-wrap" hidden>
            <label for="b-company">Empresa i població<input id="b-company" autocomplete="organization"></label>
            <label for="b-people"><span>Persones <span class="opt">(aprox.)</span></span><input id="b-people" type="number" min="1" max="100" inputmode="numeric"></label>
          </div>
          <label for="b-date" id="b-date-wrap">Data seleccionada<select id="b-date" required><option value="">Avisa’m quan hi hagi data</option></select></label>
          <div class="row2">
            <label for="b-name">Nom i cognoms<input id="b-name" autocomplete="name" required></label>
            <label for="b-email">Correu electrònic<input id="b-email" type="email" autocomplete="email" required></label>
          </div>
          <div class="row2">
            <label for="b-phone"><span>Telèfon <span class="opt">(opcional)</span></span><input id="b-phone" type="tel" autocomplete="tel"></label>
            <label for="b-activity">Activitat professional<input id="b-activity" required></label>
          </div>
          <fieldset>
            <legend>Quan et va millor? <span class="opt">(pots triar-ne més d'un)</span></legend>
            <div class="radios">
              <label><input type="checkbox" name="b-when" value="matins"> Matins entre setmana</label>
              <label><input type="checkbox" name="b-when" value="tardes"> Tardes entre setmana</label>
              <label><input type="checkbox" name="b-when" value="caps_de_setmana"> Caps de setmana</label>
            </div>
          </fieldset>
          <label for="b-comments"><span>Comentaris <span class="opt">(opcional)</span></span><textarea id="b-comments" placeholder="Què t'agradaria aprendre, el teu nivell amb la IA…"></textarea></label>
          <label class="hp" aria-hidden="true">Web<input id="b-web" tabindex="-1" autocomplete="off"></label>
          {consent("b")}
          <p class="err" id="b-err" role="alert" hidden></p>
          <button type="submit" class="btn dark" id="b-go" style="justify-self: start">Envia la reserva {ARROW}</button>
        </form>
        <div class="done" id="b-done" hidden aria-live="polite"></div>
      </div>
    </div>
  </section>

  <section class="sec paper" id="preguntes" aria-labelledby="fq-t">
    <div class="in">
      <h2 class="sec-title" id="fq-t">Preguntes</h2>
      <div class="qa">
        <div><h3>Què he de portar?</h3><p>El teu portàtil carregat. Amb la confirmació t'explico si cal crear algun compte gratuït abans del taller.</p></div>
        <div><h3>Cal tenir experiència?</h3><p>No. Els tallers parteixen de zero i adapto els exercicis al nivell del grup.</p></div>
        <div><h3>On es fan?</h3><p>En un espai a {esc(wd["town"])} (Alt Empordà), o en línia. L'adreça exacta o l'enllaç t'arriben amb la confirmació.</p></div>
        <div><h3>I si no es forma el grup?</h3><p>Si no arribem a {wd["minParticipants"]} persones, t'avisaré amb antelació i podràs canviar de data o anul·lar la reserva sense cost.</p></div>
        <div><h3>Ho podeu fer per al meu equip?</h3><p>Sí. Tria «A la teva empresa» al formulari: vinc a les vostres instal·lacions o ho fem en línia, amb exemples de la vostra feina. Et faré una proposta amb data i preu per al grup.</p></div>
        <div><h3>En quin idioma?</h3><p>En català, castellà o anglès. Indica el que prefereixis al formulari; cada grup es fa en un sol idioma.</p></div>
        <div><h3>Es poden fer en línia?</h3><p>Sí. Els mateixos tallers, amb el mateix preu i en grups de {wd["minParticipants"]} a {wd["capacity"]} persones, per videotrucada. Amb la confirmació rebràs l'enllaç.</p></div>
      </div>
    </div>
  </section>
</main>
""" + footer(d) + f"""
<script>
var CFG = {js(cfg)};
var WORKSHOPS = {js({w["slug"]: {"name": w["name"], "price": w["priceEur"], "min": w["durationMin"]} for w in ws})};
var STATIC_SESSIONS = {js(d["sessions"])};
{COMMON_JS}
var SESSIONS = [];
var MODE = {{ presencial: 'Presencial a {esc(wd["town"])}', online: 'En línia', empresa: 'A la teva empresa' }};
var LANG = {js(wd["languages"])};
function radio(n) {{ var r = document.querySelector('input[name="' + n + '"]:checked'); return r ? r.value : ''; }}
function setRadio(n, v) {{ var r = document.querySelector('input[name="' + n + '"][value="' + v + '"]'); if (r) r.checked = true; }}
var fmt = new Intl.DateTimeFormat('ca-ES', {{ weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' }});
function hrs(m) {{ var h = m / 60; return (h % 1 ? String(h).replace('.', ',') : h) + ' h'; }}
function renderDates() {{
  var list = $('dates-list'); list.innerHTML = '';
  var open = SESSIONS.filter(function (s) {{ return WORKSHOPS[s.workshop_slug]; }});
  $('dates-empty').hidden = open.length > 0; list.hidden = open.length === 0;
  open.forEach(function (s) {{
    var li = document.createElement('li'); li.className = 'date';
    var a = document.createElement('div'); var b = document.createElement('b'); b.textContent = WORKSHOPS[s.workshop_slug].name;
    var sp = document.createElement('span'); sp.textContent = fmt.format(new Date(s.starts_at)) + ' · ' + hrs(s.duration_min) + ' · ' + Math.round(s.price_cents / 100) + ' € · ' + (MODE[s.mode] || MODE.presencial) + ' · ' + (LANG[s.language] || LANG.ca);
    a.appendChild(b); a.appendChild(sp);
    var left = document.createElement('span'); left.className = 'left';
    if (s.places_left == null) left.textContent = 'Màxim ' + s.capacity + ' places';
    else if (s.places_left <= 0) left.textContent = 'Complet';
    else {{ left.textContent = s.places_left === 1 ? 'Queda 1 plaça' : 'Queden ' + s.places_left + ' places'; if (s.places_left <= 2) left.className += ' low'; }}
    var go = document.createElement('a'); go.className = 'btn line'; go.href = '#reserva'; go.textContent = 'Reserva';
    if (s.places_left != null && s.places_left <= 0) go.hidden = true;
    go.addEventListener('click', function () {{ $('b-ws').value = s.workshop_slug; setRadio('b-mode', s.mode || 'presencial'); setRadio('b-lang', s.language || 'ca'); fillDates(); $('b-date').value = s.id; }});
    li.appendChild(a); li.appendChild(left); li.appendChild(go); list.appendChild(li);
  }});
  fillDates();
}}
function fillDates() {{
  var sel = $('b-date'), ws = $('b-ws').value, keep = sel.value;
  while (sel.options.length > 1) sel.remove(1);
  SESSIONS.forEach(function (s) {{
    if (s.workshop_slug !== ws || (s.mode || 'presencial') !== radio('b-mode') || (s.places_left != null && s.places_left <= 0)) return;
    var o = document.createElement('option'); o.value = s.id; o.textContent = fmt.format(new Date(s.starts_at)) + ' · ' + (LANG[s.language] || LANG.ca);
    sel.appendChild(o);
  }});
  sel.value = keep; if (sel.value !== keep) sel.value = '';
}}
$('b-ws').addEventListener('change', fillDates);
function modeUI() {{ var e = radio('b-mode') === 'empresa'; $('b-company-wrap').hidden = !e; $('b-date-wrap').hidden = e; if (e) $('b-date').value = ''; }}
document.querySelectorAll('input[name="b-mode"]').forEach(function (r) {{ r.addEventListener('change', function () {{ modeUI(); fillDates(); }}); }});
$('b-date').addEventListener('change', function () {{ var s = SESSIONS.filter(function (x) {{ return x.id === $('b-date').value; }})[0]; if (s) setRadio('b-lang', s.language || 'ca'); }});
document.querySelectorAll('[data-ws]').forEach(function (a) {{
  a.addEventListener('click', function () {{ $('b-ws').value = a.dataset.ws; fillDates(); }});
}});
if (LIVE) {{
  api('/rest/v1/rpc/ia_public_sessions', {{}}).then(function (rows) {{ SESSIONS = rows || []; renderDates(); }}).catch(function () {{ renderDates(); }});
}} else {{
  SESSIONS = STATIC_SESSIONS.map(function (s, i) {{ var w = WORKSHOPS[s.workshop] || {{}}; return {{ id: 'static-' + i, workshop_slug: s.workshop, mode: s.mode || 'presencial', language: s.language || 'ca', starts_at: s.startsAt, duration_min: w.min, price_cents: (s.priceEur || w.price) * 100, capacity: {wd["capacity"]}, places_left: null }}; }})
    .filter(function (s) {{ return new Date(s.starts_at) > new Date(); }});
  renderDates();
}}
if (CFG.payments === 'test' && LIVE) $('b-go').firstChild.textContent = 'Continua al pagament ';

// Tornada de Stripe: només informem; la confirmació real la fa el servidor amb el webhook.
var q = new URLSearchParams(location.search).get('reserva');
if (q) {{
  var box0 = $('b-done');
  if (q === 'ok') doneBox(box0, 'Gràcies! Estem confirmant el pagament.', ['Rebràs un correu quan la plaça quedi confirmada. Si no t’arriba en uns minuts, escriu a ' + CFG.email + '.']);
  else doneBox(box0, 'El pagament no s’ha completat.', ['No s’ha fet cap càrrec. La plaça queda reservada uns minuts: pots tornar-ho a provar o escriure a ' + CFG.email + '.']);
  show($('book'), box0);
}}

$('book').addEventListener('submit', function (e) {{
  e.preventDefault();
  var err = $('b-err'); err.hidden = true;
  var WHEN = {{ matins: 'matins entre setmana', tardes: 'tardes entre setmana', caps_de_setmana: 'caps de setmana' }};
  var when_ = Array.prototype.map.call(document.querySelectorAll('input[name="b-when"]:checked'), function (c) {{ return c.value; }});
  var f = {{ mode: radio('b-mode'), lang: radio('b-lang'), ws: val('b-ws'), date: val('b-date'), name: val('b-name'), email: val('b-email'), phone: val('b-phone'), activity: val('b-activity'), comments: val('b-comments'), company: val('b-company'), people: val('b-people') }};
  if (f.mode === 'empresa') {{ f.date = ''; if (!f.company) return fail(err, 'Indica l’empresa i la població.', 'b-company'); f.comments = 'Empresa: ' + f.company + (f.people ? ' · Persones: ' + f.people : '') + (f.comments ? '\\n' + f.comments : ''); }}
  if (!f.ws) return fail(err, 'Tria un taller.', 'b-ws');
  if (f.name.length < 2) return fail(err, 'Necessito el teu nom i cognoms.', 'b-name');
  if (!okEmail(f.email)) return fail(err, 'Revisa el correu electrònic.', 'b-email');
  if (!f.activity) return fail(err, 'Explica’m a què et dediques.', 'b-activity');
  if (!$('b-ok').checked) return fail(err, 'Cal que acceptis la política de privacitat.', 'b-ok');
  var box = $('b-done'), w = WORKSHOPS[f.ws];
  if (val('b-web')) {{ doneBox(box, 'Gràcies!', ['He rebut la teva sol·licitud.']); return show($('book'), box); }}
  var s = SESSIONS.filter(function (x) {{ return x.id === f.date; }})[0];
  var when = s ? fmt.format(new Date(s.starts_at)) : 'quan hi hagi data';
  if (!LIVE) {{
    var text = 'Hola Ariadna,\\n\\nVull reservar plaça al taller «' + w.name + '» (' + when + ').\\n\\nNom: ' + f.name + '\\nCorreu: ' + f.email +
      (f.phone ? '\\nTelèfon: ' + f.phone : '') + '\\nActivitat: ' + f.activity + '\\nModalitat: ' + MODE[f.mode] + (f.mode === 'empresa' ? '\\nEmpresa: ' + f.company + (f.people ? ' (' + f.people + ' persones aprox.)' : '') : '') + '\\nIdioma preferit: ' + LANG[f.lang] + (when_.length ? '\\nHorari preferit: ' + when_.map(function (w) {{ return WHEN[w]; }}).join(', ') : '') + (val('b-comments') ? '\\n\\nComentaris: ' + val('b-comments') : '') +
      '\\n\\nHe llegit i accepto la política de privacitat.';
    mailBox(box, 'Reserva taller: ' + w.name, text, 'Gairebé fet.');
    return show($('book'), box);
  }}
  var btn = $('b-go'); btn.disabled = true;
  api('/rest/v1/rpc/ia_book', {{ p_session: s ? s.id : null, p_workshop: f.ws, p_name: f.name, p_email: f.email, p_phone: f.phone || null, p_activity: f.activity, p_comments: f.comments || null, p_schedule: when_, p_mode: f.mode, p_language: f.lang, p_privacy: true }})
    .then(function (r) {{
      if (r.status === 'pending_payment') {{
        return api('/functions/v1/ia-checkout', {{ booking_id: r.id, token: r.token }}).then(function (c) {{ location.href = c.url; }});
      }}
      api('/functions/v1/ia-booking-email', {{ booking_id: r.id, token: r.token }}).catch(function () {{}});
      if (f.mode === 'empresa') doneBox(box, 'Sol·licitud rebuda!', ['T’escriuré a ' + f.email + ' per preparar una proposta de «' + w.name + '» per a ' + f.company + '.']);
      else if (r.status === 'waitlist') doneBox(box, 'Apuntat a la llista!', ['T’escriuré a ' + f.email + ' quan hi hagi una data per a «' + w.name + '».']);
      else doneBox(box, 'Sol·licitud rebuda!', ['T’he guardat una plaça al taller «' + w.name + '» (' + when + ').', 'Et confirmaré la plaça per correu a ' + f.email + ' i t’explicaré com fer el pagament. No pagaràs res fins que el grup estigui confirmat.']);
      show($('book'), box);
    }})
    .catch(function (x) {{
      btn.disabled = false;
      var m = (x && x.message) || '';
      if (m.indexOf('full') > -1) fail(err, 'Aquesta data s’acaba d’omplir. Tria’n una altra o «Avisa’m quan hi hagi data».', 'b-date');
      else if (m.indexOf('duplicate') > -1) fail(err, 'Ja tens una reserva per a aquesta data amb aquest correu. Si vols canviar-la, escriu a ' + CFG.email + '.');
      else if (m.indexOf('closed') > -1) fail(err, 'Aquesta data ja no admet reserves. Tria’n una altra.', 'b-date');
      else fail(err, 'No s’ha pogut enviar. Torna-ho a provar o escriu a ' + CFG.email + '.');
    }});
}});
</script>
</body>
</html>
"""


def main():
    d = load()
    out = {
        "consultoria-ia/index.html": page_consulting(d),
        "tallers-ia/index.html": page_workshops(d),
    }
    # L'admin és HTML fet a mà; només hi injectem la configuració.
    tpl_path = os.path.join(ROOT, "scripts", "ia-admin.template.html")
    with open(tpl_path, encoding="utf-8") as f:
        tpl = f.read()
    admin_cfg = {"supabaseUrl": d["backend"]["supabaseUrl"], "supabaseAnonKey": d["backend"]["supabaseAnonKey"],
                 "workshops": {w["slug"]: {"name": w["name"], "price": w["priceEur"], "min": w["durationMin"]} for w in d["workshops"]},
                 "capacity": d["workshopDefaults"]["capacity"], "languages": d["workshopDefaults"]["languages"], "location": d["workshopDefaults"]["address"] + ", " + d["workshopDefaults"]["town"], "minParticipants": d["workshopDefaults"]["minParticipants"]}
    out["tallers-ia/admin/index.html"] = tpl.replace("/*CONFIG*/null", js(admin_cfg))
    for rel, content in out.items():
        p = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        print("escrit", rel)


if __name__ == "__main__":
    main()
