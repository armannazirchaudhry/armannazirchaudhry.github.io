#!/usr/bin/env python3
"""Build The Brief from editions/*.json.

Usage: python3 news/build.py   (run from the site root or anywhere)
Writes news/index.html (latest edition), news/<date>.html for every edition,
news/satire.html, news/archive.html and news/rss.xml.
"""
import json, os, html, datetime, glob

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://armannazirchaudhry.github.io"
NAME = "The Brief"
E = lambda s: html.escape(str(s), quote=True)

MOODS = {"serious": "Serious", "hopeful": "Good news", "action": "On the move",
         "sad": "Hard news", "satire": "Satire"}

def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return dt.strftime("%A %-d %B %Y")

def fmt(n):
    return f"{n:,}"

# ---------- animated scenes (stylised, no real faces) ----------
PERSON = '<g class="pp"><circle cx="0" cy="-15" r="5"/><rect x="-6" y="-9" width="12" height="15" rx="6"/></g>'

def scene_svg(s):
    t = s["type"]
    if t == "compare":
        b, a = s["before"], s["after"]
        hb, ha = 200, 200 * a["value"] / b["value"]
        return f'''<svg viewBox="0 0 640 300" role="img" aria-label="{E(s['title'])}">
<line x1="60" y1="250" x2="600" y2="250" class="ax"/>
<rect class="bar grow" x="150" y="{250-hb}" width="120" height="{hb}" style="--d:.2s"/>
<rect class="bar acc grow" x="370" y="{250-ha}" width="120" height="{ha:.1f}" style="--d:1.6s"/>
<text x="210" y="{240-hb}" class="num fade" style="--d:.9s">{b['value']}</text>
<text x="430" y="{240-ha:.1f}" class="num acc fade" style="--d:2.4s">{a['value']}</text>
<text x="210" y="278" class="lab">{E(b['label'])}</text><text x="430" y="278" class="lab">{E(a['label'])}</text>
<path class="draw acc-s" d="M270 {250-hb+20} C 320 {250-hb+20}, 330 {250-ha-20:.1f}, 366 {250-ha-14:.1f}" style="--d:3s"/>
</svg>'''
    if t == "route":
        stops = s["stops"]; n = len(stops); xs = [70 + i * (500 / (n - 1)) for i in range(n)]
        dots = "".join(f'<circle cx="{x:.0f}" cy="150" r="9" class="stop fade" style="--d:{.3+i*.5}s"/><text x="{x:.0f}" y="{190 if i%2==0 else 122}" class="lab fade" style="--d:{.3+i*.5}s">{E(st)}</text>' for i, (x, st) in enumerate(zip(xs, stops)))
        return f'''<svg viewBox="0 0 640 300" role="img" aria-label="{E(s['title'])}">
<line x1="70" y1="150" x2="570" y2="150" class="track"/>
<line x1="70" y1="150" x2="570" y2="150" class="track-new draw" style="--d:.2s;--len:500"/>
{dots}
<g class="train"><rect x="-34" y="-11" width="68" height="22" rx="8"/><rect x="-26" y="-6" width="12" height="8" rx="2" class="win"/><rect x="-8" y="-6" width="12" height="8" rx="2" class="win"/><rect x="10" y="-6" width="12" height="8" rx="2" class="win"/></g>
<text x="320" y="255" class="big speed" data-to="{int(s.get('speed',0))}">0</text><text x="320" y="282" class="lab">km/h</text>
</svg>'''
    if t == "courts":
        st = s["steps"]; n = len(st); xs = [80 + i * (480 / (n - 1)) for i in range(n)]
        bld = "".join(f'''<g class="fade bld" style="--d:{.2+i*.9}s" transform="translate({x:.0f},150)"><path d="M-34 -8 L0 -30 L34 -8 Z" class="roof"/><rect x="-30" y="-8" width="60" height="6"/><rect x="-26" y="0" width="7" height="30"/><rect x="-10" y="0" width="7" height="30"/><rect x="3" y="0" width="7" height="30"/><rect x="19" y="0" width="7" height="30"/><rect x="-32" y="30" width="64" height="6"/></g><text x="{x:.0f}" y="215" class="lab fade" style="--d:{.2+i*.9}s">{E(w)}</text>''' for i, (x, w) in enumerate(zip(xs, st)))
        pts = " ".join(f"{x:.0f},100" for x in xs)
        return f'''<svg viewBox="0 0 640 300" role="img" aria-label="{E(s['title'])}">{bld}
<polyline points="{pts}" class="draw acc-s" style="--d:.4s;--len:520"/>
<g class="file"><rect x="-14" y="-18" width="28" height="22" rx="3"/><path d="M-14 -12 H14" class="fl"/></g></svg>'''
    if t == "flow":
        nodes, edges = s["nodes"], s["edges"]
        xs = [110, 320, 530]
        nd = "".join(f'<g class="fade" style="--d:{.2+i*1.1}s"><rect x="{x-92}" y="120" width="184" height="62" rx="14" class="node"/><text x="{x}" y="157" class="lab n">{E(w)}</text></g>' for i, (x, w) in enumerate(zip(xs, nodes)))
        ed = "".join(f'<path d="M{xs[i]+95} 151 H{xs[i+1]-98}" class="draw acc-s arrow" style="--d:{.8+i*1.1}s;--len:120"/><text x="{(xs[i]+xs[i+1])/2}" y="110" class="lab sm fade" style="--d:{.9+i*1.1}s">{E(e)}</text>' for i, e in enumerate(edges))
        return f'''<svg viewBox="0 0 640 300" role="img" aria-label="{E(s['title'])}"><defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10z" class="ahp"/></marker></defs>{nd}{ed}
<g class="stamp" transform="translate(320,245) rotate(-6)"><rect x="-120" y="-24" width="240" height="48" rx="6"/><text y="9">{E(s.get('stamp',''))}</text></g></svg>'''
    if t == "bars":
        items, cap = s["items"], s["cap"]; mx = max([i["value"] for i in items] + [cap["value"]]) * 1.08
        W = 480; y0 = 70
        rows = ""
        for i, it in enumerate(items):
            w = W * it["value"] / mx; y = y0 + i * 80
            crowd = "".join(f'<g transform="translate({120+k*26},{y+34})">{PERSON}</g>' for k in range(int(w // 26)))
            rows += f'<text x="120" y="{y-8}" class="lab l fade" style="--d:{.4+i*1.4}s">{E(it["label"])} · {fmt(it["value"])}</text><g class="crowd" style="--d:{.6+i*1.4}s">{crowd}</g><rect x="120" y="{y+42}" width="{w:.0f}" height="6" rx="3" class="bar acc grow-x" style="--d:{.6+i*1.4}s"/>'
        cx = 120 + W * cap["value"] / mx
        return f'''<svg viewBox="0 0 640 300" role="img" aria-label="{E(s['title'])}">{rows}
<line x1="{cx:.0f}" y1="40" x2="{cx:.0f}" y2="250" class="capl fade" style="--d:.1s"/><text x="{cx:.0f}" y="272" class="lab sm fade" style="--d:.1s">{E(cap['label'])}</text></svg>'''
    if t == "timeline":
        ev = s["events"]; n = len(ev); xs = [60 + i * (520 / (n - 1)) for i in range(n)]
        pins = "".join(f'<g class="fade" style="--d:{.3+i*.8}s"><circle cx="{x:.0f}" cy="150" r="8" class="stop"/><text x="{x:.0f}" y="{118 if i%2==0 else 194}" class="lab sm b">{E(e["when"])}</text><text x="{x:.0f}" y="{98 if i%2==0 else 214}" class="lab sm">{E(e["what"])}</text></g>' for i, (x, e) in enumerate(zip(xs, ev)))
        return f'''<svg viewBox="0 0 640 300" role="img" aria-label="{E(s['title'])}"><line x1="40" y1="150" x2="600" y2="150" class="track-new draw" style="--d:.1s;--len:560"/>{pins}</svg>'''
    return ""

def scene_block(s, slug):
    caps = "".join(f"<span>{E(c)}</span>" for c in s.get("captions", []))
    note = f'<p class="snote">{E(s["note"])}</p>' if s.get("note") else ""
    return f'''<figure class="scene" id="sc-{slug}" data-caps="{len(s.get('captions',[]))}" data-type="{E(s['type'])}">
<div class="stage">{scene_svg(s)}<div class="cap" aria-live="polite">{caps}</div>
<button class="replay" type="button" aria-label="Replay the animation">↻ Replay</button><div class="prog"><i></i></div></div>
<figcaption>{E(s['title'])} · animated explainer</figcaption>{note}</figure>'''

CSS = r'''
:root{color-scheme:light dark;--paper:light-dark(#f6f1e7,#0d0d0f);--card:light-dark(#fffdf8,#17171a);--ink:light-dark(#141414,#f1ede4);--sub:light-dark(#5c574d,#a8a398);--rule:light-dark(#d8cfbd,#2c2b2e);--red:light-dark(#b3261e,#ff5a4e);--hope:light-dark(#1f7a4d,#46d38a);--act:light-dark(#b85c00,#ffa53b);--sad:light-dark(#3f5c8c,#8fb2ff);--sat:light-dark(#a1286a,#ff79c6);--stage:light-dark(#111216,#111216)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 "Source Serif 4",Georgia,"Times New Roman",serif;-webkit-font-smoothing:antialiased}
a{color:inherit}a:focus-visible,button:focus-visible{outline:2px solid var(--red);outline-offset:3px}
.skip{position:absolute;left:-999px}.skip:focus{left:10px;top:10px;background:var(--red);color:#fff;padding:8px 14px;z-index:9}
.site{font:500 13px/1 Inter,-apple-system,sans-serif;display:flex;gap:18px;align-items:center;max-width:1180px;margin:0 auto;padding:12px 20px;color:var(--sub)}
.site a{text-decoration:none}.site a:hover{color:var(--ink)}.site .me{margin-right:auto;color:var(--ink);font-weight:600}
.mast{max-width:1180px;margin:0 auto;padding:18px 20px 0;text-align:center;border-bottom:3px double var(--rule)}
.mast .top{display:flex;justify-content:space-between;font:600 12px/1.4 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--sub);border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:8px 0}
.mast h1{font:900 clamp(56px,11vw,128px)/.9 "Playfair Display",Georgia,serif;letter-spacing:-.03em;margin:22px 0 8px}
.mast h1 i{color:var(--red);font-style:normal}
.mast .tag{font-style:italic;color:var(--sub);margin:0 0 16px}
.sec{max-width:1180px;margin:0 auto;padding:10px 20px;display:flex;gap:6px;flex-wrap:wrap;justify-content:center;font:600 13px Inter,sans-serif;border-bottom:1px solid var(--rule)}
.sec a{text-decoration:none;padding:8px 12px;border-radius:99px}.sec a:hover,.sec a[aria-current]{background:var(--ink);color:var(--paper)}
main{max-width:1180px;margin:0 auto;padding:26px 20px 60px}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:28px}
.story>a[id]{position:absolute}.story{position:relative;grid-column:span 6;background:var(--card);border:1px solid var(--rule);border-radius:4px;padding:22px 24px 20px;opacity:0;transform:translateY(18px);transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.2,1)}
.story.in{opacity:1;transform:none}
.story.lead{grid-column:1/-1;display:grid;grid-template-columns:1.05fr 1fr;gap:30px;align-items:start;padding:28px}
.kick{display:flex;gap:10px;align-items:center;font:700 11.5px Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;margin-bottom:10px}
.kick .s{color:var(--red)}.mood{padding:3px 8px;border-radius:99px;border:1px solid currentColor;font-size:10.5px}
.m-hopeful{color:var(--hope)}.m-action{color:var(--act)}.m-sad{color:var(--sad)}.m-serious{color:var(--sub)}.m-satire{color:var(--sat)}
.story h2{font:800 clamp(25px,3vw,34px)/1.12 "Playfair Display",Georgia,serif;letter-spacing:-.01em;margin:0 0 10px}
.lead h2{font-size:clamp(32px,4.6vw,52px)}
.dek{font-size:19px;line-height:1.45;color:var(--sub);margin:0 0 16px;font-style:italic}
.story p{margin:0 0 12px}
.box{border-top:1px solid var(--rule);margin-top:14px;padding-top:12px;font-size:15.5px}
.box b{font:700 11.5px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--red);display:block;margin-bottom:2px}
.src{font:13px/1.5 Inter,sans-serif;color:var(--sub);margin-top:12px}.src a{color:var(--sub)}
.scene{margin:0 0 16px}
.stage{position:relative;background:var(--stage);border-radius:10px;overflow:hidden;color:#f1ede4;padding-top:34px}
.stage svg{display:block;width:100%;height:auto}
.cap{position:relative;height:62px;text-align:center;font:600 clamp(13px,1.6vw,16px)/1.3 Inter,sans-serif}
.cap span{position:absolute;top:6px;opacity:0;transition:opacity .4s}.cap span.on{opacity:1}
.cap span{background:rgba(0,0,0,.55);border-radius:6px;padding:5px 10px;display:inline-block;left:50%;right:auto;transform:translateX(-50%);max-width:92%}
.replay{position:absolute;top:10px;right:10px;background:rgba(255,255,255,.12);color:#fff;border:0;border-radius:99px;padding:6px 12px;font:600 12px Inter,sans-serif;cursor:pointer;min-height:32px}
.prog{position:absolute;left:0;right:0;bottom:0;height:3px;background:rgba(255,255,255,.12)}.prog i{display:block;height:100%;width:0;background:#ff5a4e}
.scene figcaption,.snote{font:12.5px/1.4 Inter,sans-serif;color:var(--sub);margin-top:6px}
svg text{fill:#f1ede4;font-family:Inter,sans-serif;text-anchor:middle}
svg .lab{font-size:15px;font-weight:500;fill:#d9d4c8}svg .lab.sm{font-size:12.5px}svg .lab.b{font-weight:700;fill:#fff}svg .lab.l{text-anchor:start}svg .lab.n{font-weight:600;font-size:14.5px;fill:#fff}
svg .num{font-size:30px;font-weight:700}svg .big{font-size:46px;font-weight:800;fill:#fff}
.ax{stroke:#555;stroke-width:2}.capl{stroke:#ff5a4e;stroke-dasharray:6 6;stroke-width:2.5}
.bar{fill:#6f6a60}.bar.acc,.acc{fill:#ff5a4e}.acc-s{stroke:#ff5a4e;stroke-width:3;fill:none;stroke-linecap:round}
.arrow{marker-end:url(#ah)}.ahp{fill:#ff5a4e}
.track{stroke:#3b3b40;stroke-width:10;stroke-linecap:round}.track-new{stroke:#ff5a4e;stroke-width:4;fill:none;stroke-linecap:round}
.stop{fill:#111216;stroke:#fff;stroke-width:3}
.train rect{fill:#f1ede4}.train .win{fill:#111216}
.roof,.bld rect{fill:#cfc9bc}.file rect{fill:#ff5a4e}.file .fl{stroke:#111216;stroke-width:2}
.node{fill:#1e1f25;stroke:#4a4a52;stroke-width:1.5}
.stamp rect{fill:none;stroke:#ff5a4e;stroke-width:3}.stamp text{fill:#ff5a4e;font-weight:800;font-size:22px;letter-spacing:.06em;text-transform:uppercase}
.pp circle,.pp rect{fill:#d9d4c8}
/* animation states: nothing moves until .play */
.grow{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0)}.grow-x{transform-box:fill-box;transform-origin:left;transform:scaleX(0)}
.fade,.crowd{opacity:0}.draw{stroke-dasharray:var(--len,300);stroke-dashoffset:var(--len,300)}.stamp{opacity:0}
.play .grow{animation:gy 1.1s cubic-bezier(.2,.8,.2,1) var(--d,0s) forwards}.play .grow-x{animation:gx 1.3s cubic-bezier(.2,.8,.2,1) var(--d,0s) forwards}
.play .fade{animation:fd .6s ease var(--d,0s) forwards}.play .crowd{animation:fd .9s ease var(--d,0s) forwards}.play .draw{animation:dr 1.6s ease var(--d,0s) forwards}
.play .stamp{animation:st .5s cubic-bezier(.2,1.6,.4,1) 3.2s forwards}
.play .crowd .pp{animation:bob 1.6s ease-in-out infinite alternate}
@keyframes gy{to{transform:scaleY(1)}}@keyframes gx{to{transform:scaleX(1)}}@keyframes fd{to{opacity:1}}@keyframes dr{to{stroke-dashoffset:0}}
@keyframes st{from{opacity:0;transform:translate(320px,245px) rotate(-6deg) scale(1.8)}to{opacity:1;transform:translate(320px,245px) rotate(-6deg) scale(1)}}
@keyframes bob{to{transform:translateY(-2px)}}
.sat-strip{grid-column:1/-1;border:2px solid var(--sat);border-radius:4px;padding:20px 24px;background:var(--card)}
.sat-strip h3{font:800 13px Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--sat);margin:0 0 12px}
.sat-strip .row{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.sat-strip h4{font:700 20px/1.2 "Playfair Display",Georgia,serif;margin:0 0 6px}.sat-strip p{margin:0;font-size:15.5px;color:var(--sub)}
.side{grid-column:1/-1;display:flex;gap:16px;flex-wrap:wrap;font:14px Inter,sans-serif;color:var(--sub);border-top:1px solid var(--rule);padding-top:16px}
.side a{font-weight:600;color:var(--ink)}
.std{font:13px/1.55 Inter,sans-serif;color:var(--sub);max-width:760px;margin:30px auto 0;text-align:center}
footer{border-top:3px double var(--rule);max-width:1180px;margin:0 auto;padding:20px;font:13px/1.6 Inter,sans-serif;color:var(--sub);text-align:center}
.arch li{margin:6px 0}
@media (max-width:860px){.cap{height:74px}.story,.story.lead{grid-column:1/-1}.story.lead{grid-template-columns:1fr;padding:20px}.sat-strip .row{grid-template-columns:1fr}.mast .top span:nth-child(2){display:none}.site a.hm{display:none}}
@media (prefers-reduced-motion:reduce){.story{opacity:1;transform:none;transition:none}.grow,.grow-x{transform:none}.fade,.crowd,.stamp{opacity:1}.draw{stroke-dashoffset:0}.play *{animation:none!important}.cap span{position:static;display:block;opacity:1;transform:none;margin:2px auto}}
'''

JS = r'''
(function(){
var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.08});
document.querySelectorAll('.story').forEach(function(s){io.observe(s)});
function run(f){if(rm)return;var st=f.querySelector('.stage'),caps=f.querySelectorAll('.cap span'),bar=f.querySelector('.prog i'),n=caps.length||1,per=2600,T=n*per;
 st.classList.remove('play');void st.offsetWidth;st.classList.add('play');
 var t0=performance.now(),tr=f.querySelector('.train'),sp=f.querySelector('.speed'),fl=f.querySelector('.file'),line=f.querySelector('polyline');
 (function tick(now){var k=Math.min(1,(now-t0)/T);bar.style.width=(k*100)+'%';
  var ci=Math.min(n-1,Math.floor((now-t0)/per));caps.forEach(function(c,i){c.classList.toggle('on',i===ci)});
  if(tr){var x=70+500*Math.min(1,k*1.15);tr.setAttribute('transform','translate('+x+',150)')}
  if(sp){sp.textContent=Math.round(+sp.dataset.to*Math.min(1,k*1.2))}
  if(fl&&line){var p=line.points,m=p.numberOfItems-1,q=Math.min(m-0.0001,k*1.1*m),i=Math.floor(q),r=q-i;fl.setAttribute('transform','translate('+(p.getItem(i).x+(p.getItem(i+1).x-p.getItem(i).x)*r)+',84)')}
  if(k<1)f._raf=requestAnimationFrame(tick)})(t0);}
var so=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!e.target._done){e.target._done=1;run(e.target)}})},{threshold:.5});
document.querySelectorAll('.scene').forEach(function(f){so.observe(f);f.querySelector('.replay').addEventListener('click',function(){cancelAnimationFrame(f._raf);run(f)})});
if(rm)document.querySelectorAll('.scene .stage').forEach(function(s){s.classList.add('play')});
})();
'''

HEAD = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">
<link rel="icon" type="image/png" href="../favicon.png"><link rel="alternate" type="application/rss+xml" title="The Brief" href="rss.xml">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{site}/news/brief-og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d0d0f">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800;900&family=Source+Serif+4:ital,wght@0,400;0,600;1,400&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{css}</style></head><body><a class="skip" href="#main">Skip to the news</a>
<nav class="site" aria-label="Site"><a class="me" href="../">Arman Nazir Chaudhry</a><a class="hm" href="../#play">Obiter</a><a class="hm" href="../ppp-risk-matrix.html">Risk matrix</a><a href="archive.html">Archive</a><a href="rss.xml">RSS</a></nav>
<header class="mast"><div class="top"><span>{date}</span><span>Lahore · Pakistan · World</span><span>Edition No. {num}</span></div>
<h1>The <i>Brief</i></h1><p class="tag">Serious news, explained in motion.</p></header>
<nav class="sec" aria-label="Sections">{secs}</nav>'''

FOOT = '''<footer>The Brief is written and edited by Arman Nazir Chaudhry, Advocate, Lahore. Every figure links to its source. Explainers are original; animations are illustrations, not footage, and never show real people's faces. Satire is labelled and kept apart from the news. Corrections: <a href="../#contact">get in touch</a>.</footer>
<script>{js}</script><script data-goatcounter="https://armannazirchaudhry.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script></body></html>'''

def sections(active=""):
    items = [("index.html#top", "Today"), ("index.html#s-Courts", "Courts"), ("index.html#s-Economy", "Economy"), ("index.html#s-Infrastructure", "Infrastructure"), ("index.html#s-Justice", "Justice"), ("index.html#s-World", "World"), ("satire.html", "Satire"), ("archive.html", "Archive")]
    return "".join(f'<a href="{h}"{" aria-current=page" if l==active else ""}>{l}</a>' for h, l in items)

def story_html(st, anchor=True):
    mood = st.get("mood", "serious")
    body = "".join(f"<p>{E(p)}</p>" for p in st["body"])
    src = " · ".join(f'<a href="{E(s["url"])}" rel="noopener">{E(s["name"])}</a>' for s in st.get("sources", []))
    text = f'''<div><div class="kick"><span class="s">{E(st["section"])}</span><span class="mood m-{mood}">{MOODS.get(mood, mood)}</span></div>
<h2>{E(st["headline"])}</h2><p class="dek">{E(st["dek"])}</p>{body}
<div class="box"><b>Why it matters</b>{E(st["why"])}</div><div class="box"><b>What to watch</b>{E(st["watch"])}</div>
<div class="src">Sources: {src}</div></div>'''
    sc = scene_block(st["scene"], st["slug"]) if st.get("scene") else ""
    cls = "story lead" if st.get("lead") else "story"
    inner = f"<div>{sc}</div>{text}" if st.get("lead") else f"{sc}{text}"
    return f'<article class="{cls}" id="{E(st["slug"])}">{('<a id="s-'+E(st["section"])+'"></a>') if anchor else ""}{inner}</article>'

def satire_html(items, full=False):
    rows = "".join(f'<div><h4>{E(s["headline"])}</h4><p>{E(s["body"])}</p></div>' for s in items)
    return f'<section class="sat-strip" aria-label="Satire"><h3>Satire · not real news{" · the whole page is jokes" if full else ""}</h3><div class="row">{rows}</div></section>'

def page(ed, canon, title=None):
    seen, arts = set(), []
    for st in ed["stories"]:
        arts.append(story_html(st, st["section"] not in seen)); seen.add(st["section"])
    side = '<div class="side">Also on this site: <a href="../#play">today\'s Obiter puzzle</a><a href="../ppp-risk-matrix.html">PPP risk matrix</a><a href="../ppp-glossary.html">PPP glossary</a><a href="../punjab-ppp-act-2025.html">Punjab PPP Act guide</a></div>'
    std = '<p class="std">How stories are picked: the biggest story of the day for Pakistan, a court ruling that changes the law, an economy or infrastructure story, and one from the world. Facts only from named sources; no opinion on politicians.</p>'
    head = HEAD.format(title=E(title or f"The Brief · {nice_date(ed['date'])}"), desc=E(ed["stories"][0]["dek"]), canon=canon, site=SITE, css=CSS, date=nice_date(ed["date"]), num=ed["number"], secs=sections("Today"))
    return head + f'<main id="main"><a id="top"></a><div class="grid">{"".join(arts)}{satire_html(ed.get("satire", []))}{side}</div>{std}</main>' + FOOT.format(js=JS)

def main():
    eds = sorted((json.load(open(f)) for f in glob.glob(os.path.join(HERE, "editions", "*.json"))), key=lambda e: e["date"])
    if not eds:
        raise SystemExit("no editions")
    latest = eds[-1]
    for ed in eds:
        open(os.path.join(HERE, f"{ed['date']}.html"), "w").write(page(ed, f"{SITE}/news/{ed['date']}.html"))
    open(os.path.join(HERE, "index.html"), "w").write(page(latest, f"{SITE}/news/", "The Brief · Serious news, explained in motion"))
    # satire page: every satire item, newest first
    allsat = [s for ed in reversed(eds) for s in ed.get("satire", [])]
    head = HEAD.format(title="Satire · The Brief", desc="Labelled jokes about the news. Not real news.", canon=f"{SITE}/news/satire.html", site=SITE, css=CSS, date=nice_date(latest["date"]), num=latest["number"], secs=sections("Satire"))
    open(os.path.join(HERE, "satire.html"), "w").write(head + f'<main id="main"><div class="grid">{satire_html(allsat, True)}</div></main>' + FOOT.format(js=JS))
    # archive
    lis = "".join(f'<li><a href="{e["date"]}.html">No. {e["number"]} · {nice_date(e["date"])}</a>: {E(e["stories"][0]["headline"])}</li>' for e in reversed(eds))
    head = HEAD.format(title="Archive · The Brief", desc="Every edition of The Brief.", canon=f"{SITE}/news/archive.html", site=SITE, css=CSS, date=nice_date(latest["date"]), num=latest["number"], secs=sections("Archive"))
    open(os.path.join(HERE, "archive.html"), "w").write(head + f'<main id="main"><h2 style="font-family:Playfair Display,Georgia,serif">Every edition</h2><ul class="arch">{lis}</ul></main>' + FOOT.format(js=JS))
    # rss
    items = "".join(f'<item><title>{E(st["headline"])}</title><link>{SITE}/news/{e["date"]}.html#{st["slug"]}</link><guid>{SITE}/news/{e["date"]}.html#{st["slug"]}</guid><pubDate>{datetime.date.fromisoformat(e["date"]).strftime("%a, %d %b %Y")} 06:00:00 +0500</pubDate><description>{E(st["dek"])}</description></item>' for e in reversed(eds[-14:]) for st in e["stories"])
    open(os.path.join(HERE, "rss.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>The Brief</title><link>{SITE}/news/</link><description>Serious news, explained in motion. By Arman Nazir Chaudhry.</description>{items}</channel></rss>')
    print("built", len(eds), "edition(s); latest", latest["date"])

if __name__ == "__main__":
    main()
