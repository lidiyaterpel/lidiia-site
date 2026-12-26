#!/usr/bin/env python3
"""Build the NYC list page from activities.json.

Usage:  python3 build.py [activities.json] [outdir]
Writes: <outdir>/nyc-with-lidiya.html  and  <outdir>/lidiia-site.zip
"""
import json, os, sys, shutil, zipfile

SRC = sys.argv[1] if len(sys.argv) > 1 else 'activities.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'

db = json.load(open(SRC))
items, CATS, MAIL = db['items'], db['cats'], db.get('mail', '')
items = [i for i in items if not i.get('hidden')]   # off season: kept in the data, not shown
PHONE = db.get('phone', '')          # E.164, e.g. +16506295399. Empty = friend picks the recipient.
WA = PHONE.lstrip('+')

for n, it in enumerate(items):
    if it.get('status') not in ('open', 'pending'):
        it['status'] = 'open'      # legacy 'done' folds back into the list
        it.pop('on', None)
    it.pop('id', None)
    items[n] = {'id': n, **it}     # id first, so diffs against the live page stay stable

data_json = json.dumps(items, ensure_ascii=False, separators=(',', ':'))
cats_json = json.dumps(CATS, ensure_ascii=False, separators=(',', ':'))
n_open = sum(1 for i in items if i.get('status', 'open') == 'open')
n_total = len(items)   # the lede counts everything, booked items stay in the one list

TPL = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NYC with Lidiya: the list</title>
<meta name="description" content="Things to do in and around New York. Pick what you want and tell me you want to go.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://lidiia.com/nyc/list/">
<meta property="og:title" content="NYC with Lidiya: the list">
<meta property="og:description" content="Things to do in and around New York. Pick yours and let's go.">
<meta property="og:image" content="https://lidiia.com/nyc/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{
  --bg:#faf7f2; --card:#fff; --ink:#1c1a17; --muted:#7b746a; --line:#e8e1d6;
  --accent:#c2410c; --accent-soft:#fdeee7; --ok:#15803d; --ok-soft:#eaf6ee;
  --shadow:0 1px 2px rgba(28,26,23,.05), 0 8px 24px rgba(28,26,23,.06);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased;padding-bottom:120px}
a{color:inherit}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}

header.hero{padding:48px 0 30px}
.whoami{display:flex;align-items:center;gap:11px;margin-bottom:14px;font:650 15px/1 inherit;font-family:inherit;color:var(--ink)}
.whoami img{width:48px;height:48px;border-radius:50%;object-fit:cover;border:2px solid #fff;box-shadow:0 0 0 2px var(--accent),0 4px 12px rgba(28,26,23,.18)}
.eyebrow{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:650}
h1{font-size:clamp(30px,5vw,46px);line-height:1.08;margin:12px 0 10px;letter-spacing:-.02em;font-weight:700}
.lede{max-width:62ch;color:var(--muted);font-size:16.5px;margin:0}
.lede b{color:var(--ink);font-weight:600}


.toolbar{position:sticky;top:0;z-index:20;background:rgba(250,247,242,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);padding:12px 0}
.toolrow{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.search{flex:1 1 240px;min-width:200px;position:relative}
.search input{width:100%;padding:11px 14px 11px 38px;border:1px solid var(--line);border-radius:999px;background:#fff;font-size:15px;outline:none}
.search input[type=text]{padding-left:40px}
.search input:focus{border-color:var(--accent)}
.search svg{position:absolute;left:13px;top:50%;transform:translateY(-50%);opacity:.4}
.chips{display:flex;gap:7px;flex-wrap:wrap}
.chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font-size:13.5px;cursor:pointer;white-space:nowrap;font-weight:550;color:var(--muted);transition:.12s}
.chip:hover{border-color:#cfc6b8}
.chip.on{background:var(--ink);border-color:var(--ink);color:#fff}
.chip .dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:6px;vertical-align:1px}
.chip.holiday{position:relative;margin-top:2px;padding:9px 16px;font-weight:700;color:#fff;border:2px solid #e9c46a;background:linear-gradient(135deg,#14532d,#1f7a43);box-shadow:0 3px 12px rgba(20,83,45,.35)}
.chip.holiday::before{content:"";position:absolute;left:12px;right:12px;top:-5px;height:8px;background:radial-gradient(circle,#ef4444 3px,transparent 3.6px) 0 0/27px 8px repeat-x,radial-gradient(circle,#facc15 3px,transparent 3.6px) 9px 0/27px 8px repeat-x,radial-gradient(circle,#60a5fa 3px,transparent 3.6px) 18px 0/27px 8px repeat-x;animation:twinkle 1.6s ease-in-out infinite alternate}
.chip.holiday:hover{border-color:#ffe29a;filter:brightness(1.08)}
.chip.holiday.on{background:linear-gradient(135deg,#991b1b,#dc2626);border-color:#ffe29a;box-shadow:0 0 0 3px rgba(233,196,106,.45),0 3px 12px rgba(153,27,27,.4)}
@keyframes twinkle{from{opacity:1}to{opacity:.55}}
@media(prefers-reduced-motion:reduce){.chip.holiday::before{animation:none}}
.chip.only-picked.on{background:var(--ok);border-color:var(--ok)}

.count{color:var(--muted);font-size:13.5px;padding:14px 0 4px}

.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;padding:8px 0 40px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 18px 14px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:10px;transition:.15s}
.newbadge{display:inline-block;margin-left:6px;padding:1px 7px;border-radius:99px;background:#e0245e;color:#fff;font-size:10.5px;font-weight:800;letter-spacing:.04em;vertical-align:1px}
.beenbadge{display:inline-block;margin:4px 0 0;padding:2px 9px;border-radius:99px;background:#dcfce7;color:#14532d;font-size:12px;font-weight:700}
.beenbadge[hidden]{display:none}
.chip.beenchip.on{background:#15803d;border-color:#15803d;color:#fff}
.card.picked{border-color:#e0245e;box-shadow:0 0 0 2px rgba(224,36,94,.14),var(--shadow)}
.card[hidden]{display:none}
.shot{display:block;height:420px;margin:-18px -18px 2px;overflow:hidden;border-radius:15px 15px 0 0;background:#f1ece4;border-bottom:1px solid var(--line)}
.shot.none{display:flex;align-items:center;justify-content:center;color:var(--muted);font-weight:600;font-size:14px;text-decoration:none}
.shot iframe{display:block;width:100%;height:760px;border:0}
.shot.yt{height:auto;aspect-ratio:16/9;background:#000}
.shot.yt iframe{height:100%}
.cat{display:inline-flex;align-items:center;gap:6px;font-size:11.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.cat i{width:8px;height:8px;border-radius:50%;display:block}
h3{margin:0;font-size:18.5px;line-height:1.25;letter-spacing:-.01em;font-weight:670}
.meta{font-size:13.5px;color:var(--muted);display:flex;flex-wrap:wrap;gap:4px 10px}
.meta span{display:inline-flex;gap:5px;align-items:center}
.note{font-size:14.5px;color:#413c35;margin:0}
.tagprice{align-self:flex-start;background:var(--accent-soft);color:var(--accent);border-radius:6px;padding:2px 8px;font-size:12.5px;font-weight:650}
.tagprice.free{background:var(--ok-soft);color:var(--ok)}
.tagprice.check{background:#f1ece4;color:var(--muted)}
.stat{align-self:flex-start;border-radius:6px;padding:3px 9px;font-size:12.5px;font-weight:650}
.stat.pending{background:var(--ok-soft);color:var(--ok)}
.src{font-size:13px;color:var(--muted);font-style:italic;margin:0}
.cardfoot{margin-top:auto;padding-top:12px;border-top:1px solid var(--line);display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.lnk{font-size:13px;text-decoration:none;color:var(--muted);border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-weight:550;transition:.12s}
.lnk:hover{border-color:var(--accent);color:var(--accent)}
.barin .n small[hidden]{display:none}
.how{margin:12px 0 0;padding-left:20px;font-size:15px;line-height:1.7}
.how b{color:var(--accent)}
.pickbtn{margin-left:auto;border:1px solid var(--line);background:#fff;border-radius:10px;padding:8px 13px;font-size:13.5px;font-weight:650;cursor:pointer;color:var(--ink);transition:.12s}
.pickbtn:hover{border-color:var(--ink)}
.card.picked .pickbtn{background:#fdecef;border-color:#e0245e;color:#c01750}

.bar{position:fixed;left:0;right:0;bottom:0;z-index:40;background:#fff;border-top:1px solid var(--line);box-shadow:0 -6px 24px rgba(28,26,23,.07);transform:translateY(110%);transition:transform .22s ease}
.bar.show{transform:none}
.barin{max-width:1180px;margin:0 auto;padding:14px 20px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.barin .n{font-weight:650}
.barin .n small{display:block;color:var(--muted);font-weight:400;font-size:12.5px}
.btn{border:0;border-radius:11px;padding:12px 18px;font-size:15px;font-weight:660;cursor:pointer;background:var(--accent);color:#fff}
.btn:hover{filter:brightness(1.06)}
.btn.ghost{background:#fff;color:var(--muted);border:1px solid var(--line)}
.barin .grow{flex:1}

.mask{position:fixed;inset:0;background:rgba(28,26,23,.45);z-index:50;display:none;align-items:center;justify-content:center;padding:20px;overflow:auto}
.mask.show{display:flex}
.modal{background:#fff;border-radius:18px;max-width:560px;width:100%;padding:26px;box-shadow:0 24px 70px rgba(0,0,0,.3);max-height:92vh;overflow:auto}
.modal h2{margin:0 0 6px;font-size:23px;letter-spacing:-.01em}
.modal p.sub{margin:0 0 18px;color:var(--muted);font-size:14.5px}
label{display:block;font-size:13px;font-weight:650;margin:14px 0 6px}
input[type=text],textarea{width:100%;border:1px solid var(--line);border-radius:10px;padding:11px 13px;font-size:15px;font-family:inherit;outline:none;background:#fff}
input[type=text]:focus,textarea:focus{border-color:var(--accent)}
textarea{min-height:78px;resize:vertical}
pre.msg{background:#f6f2ec;border:1px solid var(--line);border-radius:12px;padding:14px;font:13px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;max-height:210px;overflow:auto;margin:8px 0 0}
.sendrow{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.sendrow .btn{flex:1 1 auto}
.closex{float:right;border:0;background:none;font-size:26px;line-height:1;cursor:pointer;color:var(--muted);margin:-6px -6px 0 0}
.toast{position:fixed;bottom:96px;left:50%;transform:translateX(-50%) translateY(20px);background:var(--ink);color:#fff;padding:11px 18px;border-radius:999px;font-size:14px;opacity:0;transition:.2s;z-index:60;pointer-events:none}
.toast.show{opacity:1;transform:translateX(-50%)}
footer{color:var(--muted);font-size:13px;padding:20px 0 40px;border-top:1px solid var(--line);margin-top:20px}
.empty{padding:50px 0;text-align:center;color:var(--muted)}
@media(max-width:560px){header.hero{padding:32px 0 16px}.grid{grid-template-columns:1fr}}
header.hero .herotext{flex:1 1 440px}
header.hero{display:flex;gap:28px;align-items:center;flex-wrap:wrap}
.collage{flex:1 1 380px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;padding:14px 4px}
.pola{--r:-5deg;--y:0px;border:0;background:#fff;padding:7px 7px 6px;border-radius:6px;box-shadow:0 8px 22px rgba(28,26,23,.16);cursor:pointer;transform:translateY(var(--y)) rotate(var(--r));animation:float 5s ease-in-out infinite;transition:scale .2s}
.pola:hover,.pola:focus-visible{scale:1.1;z-index:2;animation-play-state:paused}
.pola svg{display:block;width:100%;aspect-ratio:1;border-radius:3px}
.pola span{display:block;margin-top:5px;font:italic 600 13px/1.2 ui-serif,'New York',Georgia,serif;color:var(--ink)}
.p1{--r:4deg;--y:12px;animation-delay:-1.2s;animation-duration:6s}
.p2{--r:-2deg;--y:-6px;animation-delay:-2.4s}
.p3{--r:5deg;animation-delay:-3.1s;animation-duration:5.6s}
.p4{--r:-6deg;--y:10px;animation-delay:-.7s;animation-duration:6.4s}
.p5{--r:3deg;--y:-4px;animation-delay:-4s}
@keyframes float{50%{transform:translateY(calc(var(--y) - 11px)) rotate(calc(var(--r) * -.4))}}
.ph{display:block;overflow:hidden;border-radius:3px;aspect-ratio:1;background:#e8e0d4}
.ph img{display:block;width:100%;height:100%;object-fit:cover;animation:zoom 9s ease-in-out infinite alternate}
.p1 img{animation-delay:-2s}.p2 img{animation-delay:-4s}.p3 img{animation-delay:-6s}.p4 img{animation-delay:-3s}.p5 img{animation-delay:-5s}
@keyframes zoom{to{transform:scale(1.16)}}
@media(max-width:560px){.collage{gap:10px}.pola span{font-size:11px}}
@media(prefers-reduced-motion:reduce){.pola,.ph img{animation:none}}

/* magazine tiles */
.collage{flex:1 1 460px;gap:12px;padding:16px 2px 24px}
.pola{position:relative;padding:0;border-radius:20px;overflow:hidden;background:#e8e0d4;box-shadow:0 16px 34px rgba(28,26,23,.24);--r:-2deg}
.pola .ph{aspect-ratio:4/5;border-radius:0;margin:0}
.pola>span:last-child{position:absolute;left:0;right:0;bottom:0;margin:0;padding:34px 10px 11px;text-align:left;color:#fff;font-size:16px;text-shadow:0 1px 8px rgba(0,0,0,.6);background:linear-gradient(transparent,rgba(12,10,8,.82))}
.p0{box-shadow:0 0 0 2px #e9c46a,0 16px 34px rgba(20,83,45,.35)}
.p1{--r:1.5deg;--y:18px}.p2{--r:-1deg;--y:-4px}.p3{--r:2deg;--y:4px}.p4{--r:-2deg;--y:22px}.p5{--r:1.5deg;--y:0px}
@media(max-width:560px){.collage{gap:9px}.pola{border-radius:14px}.pola>span:last-child{font-size:12.5px;padding:24px 7px 7px}}
h1,h3{font-family:ui-serif,'New York',Georgia,'Times New Roman',serif}
.note{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card.open .note{display:block}
.card:not(.open) .src{display:none}
.more{align-self:flex-start;border:0;background:none;padding:0;margin-top:-4px;font:650 13px inherit;font-family:inherit;color:var(--accent);cursor:pointer}
.more[hidden]{display:none}
.chip.free.on{background:var(--ok);border-color:var(--ok)}
.card{animation:rise .35s ease both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.pickbtn.pop{animation:pop .4s ease}
@keyframes pop{35%{transform:scale(1.22)}65%{transform:scale(.94)}}
@media(prefers-reduced-motion:reduce){.card,.pickbtn.pop{animation:none}}
@media(max-width:700px){
.toolbar{padding:8px 0}
.search{flex-basis:100%}
.chips{flex-wrap:nowrap;overflow-x:auto;width:100%;padding:7px 2px 3px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.chips::-webkit-scrollbar{display:none}
.chips .chip{flex:0 0 auto}
.barin{padding:10px 16px}
.barin .n{flex:1 1 100%}
#pl{display:none!important}
.barin .btn{flex:1 1 auto;padding:11px 14px}
}
.swbtn{position:fixed;left:50%;transform:translateX(-50%);bottom:18px;z-index:35;border:0;border-radius:999px;padding:14px 24px;font:700 16px inherit;font-family:inherit;background:linear-gradient(135deg,#e0245e,#c2410c);color:#fff;box-shadow:0 10px 26px rgba(194,65,12,.35);cursor:pointer;white-space:nowrap}
body:has(.bar.show) .swbtn{bottom:110px}
.sw{position:fixed;inset:0;z-index:45;background:var(--bg);display:none;flex-direction:column;padding:12px 16px 18px;overscroll-behavior:contain}
.sw.show{display:flex}
.swhead,.swbody,.swact{width:100%;max-width:420px;margin:0 auto}
.swhead{display:flex;justify-content:space-between;align-items:center;font-weight:700;padding-bottom:10px}
.swhead button{border:0;background:none;font:600 15px inherit;font-family:inherit;color:var(--accent);cursor:pointer;padding:6px 0}
.swbody{flex:1;min-height:0;position:relative}
.swcard{position:absolute;inset:0;background:var(--card);border:1px solid var(--line);border-radius:22px;box-shadow:var(--shadow);overflow:hidden;display:flex;flex-direction:column;touch-action:none;user-select:none;cursor:grab}
.swmedia{flex:1;min-height:0;position:relative;overflow:hidden;background:#f1ece4;display:flex;align-items:center;justify-content:center;font-size:84px}
.swmedia iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.swcatch{position:absolute;inset:0;z-index:2}
.swplay{position:absolute;right:12px;bottom:12px;z-index:3;border:0;border-radius:999px;padding:9px 14px;font:700 13px inherit;font-family:inherit;background:rgba(28,26,23,.8);color:#fff;cursor:pointer}
.swinfo{padding:14px 16px 16px}
.swinfo h3{font-size:21px;margin:0 0 4px}
.swinfo .meta{margin-bottom:8px}
.swinfo p{margin:8px 0 0;font-size:14px;line-height:1.45;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.swstamp{position:absolute;top:18px;z-index:4;border:4px solid;border-radius:12px;padding:4px 14px;font-weight:800;font-size:26px;background:rgba(255,255,255,.9);opacity:0}
.swstamp.yes{left:16px;color:#e0245e;transform:rotate(-12deg)}
.swstamp.no{right:16px;color:#57534e;transform:rotate(12deg)}
.swact{display:flex;justify-content:center;align-items:center;gap:22px;padding-top:14px}
.swact button{border:1px solid var(--line);background:#fff;border-radius:50%;width:64px;height:64px;font-size:26px;cursor:pointer;box-shadow:var(--shadow);color:var(--ink)}
.swact button.like{background:#e0245e;border-color:#e0245e;color:#fff}
.swact button.back{width:48px;height:48px;font-size:19px}
.swend{text-align:center;padding:60px 10px}
.swend .btn{margin-top:18px}
</style>
</head>
<body>

<div class="wrap">
  <header class="hero">
    <div class="herotext">
    <div class="whoami"><img src="/nyc/me.jpg" alt="Lidiya" width="48" height="48"><span>Lidiya's list</span></div>
    <div class="eyebrow">New York &amp; nearby</div>
    <h1>Where we're going</h1>
    <p class="lede">Hey dear friend! I'm Lidiya, and I've got <b>__N__ things to do</b> saved up here. I'd be happy if you joined me for a lot of fun and some new inspiration. Here's how it works:</p>
    <ol class="how">
      <li><b>Tap &#9825;</b> on everything you'd love to do.</li>
      <li><b>Keep scrolling</b> and collect as many as you like.</li>
      <li><b>When you're done,</b> send me your list from the bar at the bottom.</li>
    </ol>
    <a class="btn" href="/nyc/" style="display:inline-block;text-decoration:none;margin-top:14px">&#128506;&#65039; See it all on the 3D map</a>
    <button type="button" class="btn ghost" data-own style="margin-top:14px;margin-left:6px">&#10024; Want a page like this?</button>
    </div>
    <div class="collage" id="collage">
      <button type="button" class="pola p0" data-go="holiday"><span class="ph"><img src="https://images.unsplash.com/photo-1639373905033-f95899c870d3?w=400&h=400&fit=crop&q=75" alt="" width="400" height="400"></span><span>holiday magic</span></button>
      <button type="button" class="pola p1" data-go="food"><span class="ph"><img src="https://images.unsplash.com/photo-1650134973809-d8c3a2da59ba?w=400&h=400&fit=crop&q=75" alt="" width="400" height="400"></span><span>pancake mornings</span></button>
      <button type="button" class="pola p2" data-go="bars"><span class="ph"><img src="https://images.unsplash.com/photo-1573047330199-9a915400744f?w=400&h=400&fit=crop&q=75" alt="" width="400" height="400"></span><span>rooftop nights</span></button>
      <button type="button" class="pola p3" data-go="art"><span class="ph"><img src="https://images.unsplash.com/photo-1761563071832-e548e022a706?w=400&h=400&fit=crop&q=75" alt="" width="400" height="400"></span><span>museum days</span></button>
      <button type="button" class="pola p4" data-go="outdoors"><span class="ph"><img src="https://images.unsplash.com/photo-1702569111317-b740dd8c0ea4?w=400&h=400&fit=crop&q=75" alt="" width="400" height="400"></span><span>park walks</span></button>
      <button type="button" class="pola p5" data-go="trips"><span class="ph"><img src="https://images.unsplash.com/photo-1612210701697-9db3d8d6c5c5?w=400&h=400&fit=crop&q=75" alt="" width="400" height="400"></span><span>weekend escapes</span></button>
    </div>
  </header>
</div>

<div class="toolbar">
  <div class="wrap toolrow">
    <div class="search">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
      <input id="q" type="text" placeholder="Search: rooftop, coffee, hike, free&hellip;" autocomplete="off">
    </div>
    <div class="chips" id="chips"></div>
  </div>
</div>

<div class="wrap">
  <div class="count" id="count"></div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" style="display:none"></div>
  <footer>
    Addresses come from the original posts. Prices are a guide, and ones marked approx. are rough estimates per person, so check before you go. Where a post didn't give one, use the &ldquo;Map&rdquo; button.
    The list gets refreshed regularly, dead links removed and events that have already passed taken out.
    <br>Cover photos from Unsplash by <a href="https://unsplash.com/@notaphotographer" target="_blank" rel="noopener" style="color:inherit">@notaphotographer</a>, <a href="https://unsplash.com/@lindsaysworld" target="_blank" rel="noopener" style="color:inherit">@lindsaysworld</a>, <a href="https://unsplash.com/@jcs_chen" target="_blank" rel="noopener" style="color:inherit">@jcs_chen</a>, <a href="https://unsplash.com/@mathelot" target="_blank" rel="noopener" style="color:inherit">@mathelot</a>, <a href="https://unsplash.com/@lumin_osity" target="_blank" rel="noopener" style="color:inherit">@lumin_osity</a>, <a href="https://unsplash.com/@gillenha" target="_blank" rel="noopener" style="color:inherit">@gillenha</a>.
  </footer>
</div>

<div class="bar" id="bar"><div class="barin">
  <div class="n">&#9829; <span id="pn">0</span> saved<small>Keep picking. Send when you're done.</small><small id="pl" hidden></small></div>
  <div class="grow"></div>
  <button class="btn ghost" id="clearBtn">Clear</button>
  <button class="btn" id="bookBtn">I'm done, send to Lidiya &rarr;</button>
</div></div>

<div class="mask" id="mask"><div class="modal">
  <button class="closex" id="closeX">&times;</button>
  <h2>I want to go</h2>
  <p class="sub">Fill this in and I'll get your list. Nothing is sent automatically. You pick how it reaches me.</p>
  <label for="who">Your name</label>
  <input id="who" type="text" placeholder="Your name">
  <label for="when">When works for you (optional)</label>
  <input id="when" type="text" placeholder="e.g. next weekend, any Thursday evening">
  <label for="extra">Anything to add (optional)</label>
  <textarea id="extra" placeholder="Ideas, constraints, bringing someone along&hellip;"></textarea>
  <label>What I'll receive</label>
  <pre class="msg" id="msg"></pre>
  <div class="sendrow">
    <button class="btn" id="copyBtn">Copy text</button>
    <button class="btn ghost" id="waBtn">WhatsApp</button>
    <button class="btn ghost" id="smsBtn">iMessage</button>
    <button class="btn ghost" id="mailBtn">Email</button>
  </div>
</div></div>

<div class="toast" id="toast"></div>

<button type="button" class="swbtn" id="swOpen">&#128152; Swipe to pick</button>
<div class="sw" id="sw" role="dialog" aria-label="Swipe to pick">
  <div class="swhead"><button type="button" id="swClose">&larr; List</button><span id="swCount"></span></div>
  <div class="swbody" id="swBody"></div>
  <div class="swact" id="swAct"><button type="button" class="back" id="swUndo" aria-label="Undo">&#8630;</button><button type="button" id="swNo" aria-label="Skip">&#10005;</button><button type="button" class="like" id="swYes" aria-label="Save">&#9829;</button></div>
</div>
<script>
const DATA = __DATA__;
const NOEMBED = new Set(__NOEMBED__);  // authors who switched off embedding
const CATS = __CATS__;
const MAIL = "__MAIL__";
const WA   = "__WA__";     // digits only, empty means let the sender choose
const SMS  = "__PHONE__";  // E.164, empty means let the sender choose
const picked = new Set();
let activeCat = null, onlyPicked = false, onlyFree = false, onlyBeen = false, query = '';

const el = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const st = a => a.status || 'open';
const KEY = 'nyc-hearts';
try {
  const names = JSON.parse(localStorage.getItem(KEY) || '[]');
  DATA.forEach(a => { if (names.includes(a.t)) picked.add(a.id); });
} catch (e) {}
function remember() {
  try { localStorage.setItem(KEY, JSON.stringify(DATA.filter(a => picked.has(a.id)).map(a => a.t))); } catch (e) {}
}

const chips = el('chips');
const hb = document.createElement('button');
hb.className = 'chip holiday'; hb.dataset.cat = 'holiday';
hb.innerHTML = '🎄 Holiday Experiences ✨';
hb.onclick = () => { activeCat = (activeCat === 'holiday') ? null : 'holiday'; render(); };
chips.appendChild(hb);
const mine = document.createElement('button');
mine.className = 'chip only-picked'; mine.id = 'onlyPicked'; mine.textContent = '♥ My list';
chips.appendChild(mine);
const fr = document.createElement('button');
fr.className = 'chip free'; fr.id = 'onlyFree'; fr.textContent = 'Free';
fr.onclick = () => { onlyFree = !onlyFree; render(); };
chips.appendChild(fr);
const bn = document.createElement('button');
bn.className = 'chip beenchip'; bn.id = 'onlyBeen';
bn.onclick = () => { onlyBeen = !onlyBeen; render(); };
chips.appendChild(bn);
Object.entries(CATS).forEach(([k, v]) => {
  const b = document.createElement('button');
  b.className = 'chip'; b.dataset.cat = k;
  b.innerHTML = '<span class="dot" style="background:' + v.color + '"></span>' + v.label;
  b.onclick = () => { activeCat = (activeCat === k) ? null : k; render(); };
  chips.appendChild(b);
});

function mapsUrl(a) {
  const q = [a.t.replace(/:.*$/, '').trim(), a.addr, a.area].filter(Boolean).join(' ');
  return 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
}

function statusBadge(a) {
  const s = st(a);
  if (s === 'pending') {
    let t = a['with'] ? 'Booked with ' + a['with'] : 'Booked';
    if (a.when) t += ', ' + a.when;
    return '<div class="stat pending">' + esc(t) + '</div>';
  }
  return '';
}

function costBadge(a) {
  const word = {free: 'FREE', paid: 'PAID', check: 'CHECK PRICE'}[a.cost || 'check'];
  return '<div class="tagprice ' + (a.cost || 'check') + '">' + word + (a.price ? ' · ' + esc(a.price) : '') + '</div>';
}

const OWNER = (() => { const q = /[?&]owner\b/.test(location.search); try { if (q) localStorage.setItem('lt_owner', '1'); return localStorage.getItem('lt_owner') === '1'; } catch (e) { return q; } })();
async function saveFlags(a, patch) {
  let tok = ''; try { tok = localStorage.getItem('lt_gh') || ''; } catch (e) {}
  if (!tok) { tok = (prompt('Owner mode. Paste your GitHub token (it stays only in this browser):') || '').trim(); if (!tok) throw new Error('no token'); try { localStorage.setItem('lt_gh', tok); } catch (e) {} }
  const H = { Authorization: 'Bearer ' + tok, Accept: 'application/vnd.github+json' };
  const url = 'https://api.github.com/repos/lidiyaterpel/lidiia-site/contents/activities.json';
  const r = await fetch(url + '?ref=main', { headers: H, cache: 'no-store' });
  if (!r.ok) { if (r.status === 401 || r.status === 403 || r.status === 404) { try { localStorage.removeItem('lt_gh'); } catch (e) {} } throw new Error('GitHub ' + r.status + ', token rejected?'); }
  const j = await r.json();
  const txt = new TextDecoder().decode(Uint8Array.from(atob(j.content.replace(/\n/g, '')), c => c.charCodeAt(0)));
  const d = JSON.parse(txt), it = d.items.find(x => x.t === a.t);
  if (!it) throw new Error('place not found in data');
  Object.keys(patch).forEach(k => { if (patch[k]) it[k] = true; else delete it[k]; });
  const out = JSON.stringify(d, null, 1);
  const b64 = btoa(Array.from(new TextEncoder().encode(out), x => String.fromCharCode(x)).join(''));
  const p = await fetch(url, { method: 'PUT', headers: H, body: JSON.stringify({ message: 'Mark ' + a.t + ' (visited flags)', content: b64, sha: j.sha, branch: 'main' }) });
  if (!p.ok) throw new Error('GitHub ' + p.status + (p.status === 409 ? ', try again' : ''));
}
const isNew = a => a.added && (Date.now() - new Date(a.added + 'T00:00:00')) / 864e5 < 3;
function card(a) {
  const c = CATS[a.c];
  const s = st(a);
  const d = document.createElement('div');
  d.className = 'card' + (picked.has(a.id) ? ' picked' : '');
  const posts = (a.posts || []).map((p, i) =>
    '<a class="lnk" target="_blank" rel="noopener" href="https://www.instagram.com/p/' + p + '/?hl=en">' +
    (a.posts.length > 1 ? 'Post ' + (i + 1) : 'See post') + '</a>').join('');
  const first = (a.posts || []).find(p => !NOEMBED.has(p));
  d.innerHTML =
    (a.yt ? '<div class="shot yt" data-yt="' + esc(a.yt) + '"></div>' :
     first ? '<div class="shot" data-code="' + esc(first) + '"></div>' :
      (a.posts || []).length ? '<a class="shot none" target="_blank" rel="noopener" href="https://www.instagram.com/p/' + a.posts[0] + '/?hl=en">Watch on Instagram &rarr;</a>' : '') +
    '<div class="cat" style="color:' + c.color + '"><i style="background:' + c.color + '"></i>' + c.label + (isNew(a) ? ' <span class="newbadge">NEW</span>' : '') + '</div>' +
    '<h3>' + esc(a.t) + '</h3>' +
    '<div class="meta">' + (a.area ? '<span>📍 ' + esc(a.area) + '</span>' : '') +
      (a.addr ? '<span>' + esc(a.addr) + '</span>' : '') + '</div>' +
    statusBadge(a) +
    costBadge(a) +
    '<div class="beenbadge" hidden></div>' +
    '<p class="note">' + esc(a.note) + '</p>' +
    '<button class="more" hidden>More</button>' +
    (a.src ? '<p class="src">' + esc(a.src) + '</p>' : '') +
    '<div class="cardfoot">' + posts +
      '<a class="lnk" target="_blank" rel="noopener" href="' + mapsUrl(a) + '">Map</a>' +
      (OWNER ? '<button class="lnk beenbtn"></button>' : '') +
      '<button class="pickbtn" aria-pressed="' + picked.has(a.id) + '">' + (picked.has(a.id) ? '♥ Saved' : '♡ Save') + '</button>' +
    '</div>';
  const pb = d.querySelector('.pickbtn');
  if (pb) pb.onclick = () => {
    picked.has(a.id) ? picked.delete(a.id) : picked.add(a.id);
    pb.classList.remove('pop'); void pb.offsetWidth; if (picked.has(a.id)) pb.classList.add('pop');
    if (picked.has(a.id) && window.nycFx) nycFx(pb);
    render();
  };
  const ob = d.querySelector('.beenbtn');
  if (ob) ob.onclick = async () => {
    ob.disabled = true;
    try { const nv = !a.been; await saveFlags(a, nv ? { been: true } : { been: false, again: false }); if (nv) a.been = true; else { delete a.been; delete a.again; } render(); }
    catch (e) { alert('Could not save: ' + e.message); }
    ob.disabled = false;
  };
  const note = d.querySelector('.note'), more = d.querySelector('.more');
  more.onclick = () => { more.textContent = d.classList.toggle('open') ? 'Less' : 'More'; };
  new ResizeObserver(() => {
    if (!d.classList.contains('open') && note.clientHeight) more.hidden = !a.src && note.scrollHeight <= note.clientHeight + 1;
  }).observe(note);
  const shot = d.querySelector('.shot[data-code], .shot[data-yt]');
  if (shot) seen.observe(shot);
  return d;
}

// Instagram previews load only when a card gets close to the screen.
const seen = new IntersectionObserver(entries => entries.forEach(en => {
  if (!en.isIntersecting) return;
  seen.unobserve(en.target);
  const f = document.createElement('iframe');
  if (en.target.dataset.yt) {   // official film trailer
    f.src = 'https://www.youtube-nocookie.com/embed/' + en.target.dataset.yt + '?rel=0';
    f.title = 'Official trailer';
    f.allow = 'encrypted-media; picture-in-picture; fullscreen';
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    en.target.appendChild(f);
    return;
  }
  f.src = 'https://www.instagram.com/p/' + en.target.dataset.code + '/embed/?hl=en';
  f.title = 'Instagram post preview';
  f.setAttribute('scrolling', 'no');
  en.target.appendChild(f);
}), {rootMargin: '600px 0px'});

// Cards are built once, so previews do not reload on search or pick.
const cardEls = new Map();

function matches(a) {
  if (activeCat && (activeCat === 'holiday' ? !a.holiday : a.c !== activeCat)) return false;
  if (onlyPicked && !picked.has(a.id)) return false;
  if (onlyFree && a.cost !== 'free') return false;
  if (onlyBeen) { if (!a.been) return false; } else if (a.been && !a.again) return false;
  if (!query) return true;
  const hay = (a.t + ' ' + a.area + ' ' + a.addr + ' ' + a.note + ' ' + a.price + ' ' + (a.cost || '') + ' ' + (a.src || '') + ' ' + (a['with'] || '') + ' ' + (a.kw || '') + ' ' + CATS[a.c].label).toLowerCase();
  return query.toLowerCase().split(/\s+/).filter(Boolean).every(w => hay.includes(w));
}

function render() {
  const list = DATA.filter(matches);
  const g = el('grid');
  if (!cardEls.size) [...DATA].sort((x, y) => (isNew(y) ? y.added : '').localeCompare(isNew(x) ? x.added : '')).forEach(a => { const d = card(a); cardEls.set(a.id, d); g.appendChild(d); });
  const shown = new Set(list.map(a => a.id));
  cardEls.forEach((d, id) => {
    d.hidden = !shown.has(id);
    d.classList.toggle('picked', picked.has(id));
    const pbtn = d.querySelector('.pickbtn');
    pbtn.textContent = picked.has(id) ? '♥ Saved' : '♡ Save';
    pbtn.setAttribute('aria-pressed', picked.has(id));
    const A = DATA.find(x => x.id === id);
    const bb = d.querySelector('.beenbadge'); bb.hidden = !A.been; bb.textContent = '\u2713 Been here' + (A.again ? ', would go again' : '');
    const ob = d.querySelector('.beenbtn'); if (ob) ob.textContent = A.been ? '\u2713 Been (undo)' : 'Mark as been';
  });
  el('empty').style.display = list.length ? 'none' : '';
  el('empty').textContent = 'Nothing matches. Try another search.';
  el('count').textContent = list.length + ' of ' + DATA.length + ' things to do';
  document.querySelectorAll('#chips .chip').forEach(b => b.classList.toggle('on', b.dataset.cat === activeCat));
  el('onlyPicked').classList.toggle('on', onlyPicked);
  el('onlyFree').classList.toggle('on', onlyFree);
  el('onlyBeen').classList.toggle('on', onlyBeen);
  el('onlyBeen').textContent = '\u2713 Been there (' + DATA.filter(x => x.been).length + ')';
  remember();
  el('pn').textContent = picked.size;
  el('onlyPicked').textContent = '♥ My list' + (picked.size ? ' (' + picked.size + ')' : '');
  el('pl').textContent = picked.size ? [...picked].slice(0, 2).map(i => (DATA.find(a => a.id === i) || {t:''}).t.replace(/:.*$/, '')).join(', ') + (picked.size > 2 ? ' +' + (picked.size - 2) : '') : '';
  el('bar').classList.toggle('show', picked.size > 0);
  buildMsg();
}

function buildMsg() {
  const who = el('who').value.trim();
  const when = el('when').value.trim();
  const extra = el('extra').value.trim();
  const lines = [];
  lines.push('Hi Lidiya! ' + (who ? 'It’s ' + who + '. ' : '') + 'I’d love to go with you to:');
  lines.push('');
  [...picked].forEach(i => {
    const a = DATA.find(x => x.id === i);
    if (a) lines.push('• ' + a.t + (a.area ? ' (' + a.area + ')' : ''));
  });
  if (when) { lines.push(''); lines.push('When works for me: ' + when); }
  if (extra) { lines.push(''); lines.push(extra); }
  el('msg').textContent = lines.join('\n');
  return lines.join('\n');
}

['who', 'when', 'extra'].forEach(id => el(id).addEventListener('input', buildMsg));
document.querySelectorAll('.pola').forEach(b => b.onclick = () => {
  activeCat = b.dataset.go; onlyPicked = onlyFree = false; query = el('q').value = ''; render();
  el('count').scrollIntoView({behavior: 'smooth', block: 'center'});
});
el('q').addEventListener('input', e => { query = e.target.value; render(); });
el('onlyPicked').onclick = () => { onlyPicked = !onlyPicked; render(); };
el('clearBtn').onclick = () => { picked.clear(); onlyPicked = false; render(); };
el('bookBtn').onclick = () => { buildMsg(); el('mask').classList.add('show'); el('who').focus(); };
if (location.hash === '#send' && picked.size) el('bookBtn').click();
el('closeX').onclick = () => el('mask').classList.remove('show');
el('mask').onclick = e => { if (e.target === el('mask')) el('mask').classList.remove('show'); };

function toast(t) { const x = el('toast'); x.textContent = t; x.classList.add('show'); setTimeout(() => x.classList.remove('show'), 2200); }

el('copyBtn').onclick = async () => {
  const t = buildMsg();
  try { await navigator.clipboard.writeText(t); toast('Copied, paste it anywhere'); }
  catch (e) {
    const ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta);
    ta.select(); document.execCommand('copy'); ta.remove(); toast('Copied');
  }
};
el('mailBtn').onclick = () => {
  const s = 'I want to go with you: ' + picked.size + (picked.size === 1 ? ' thing' : ' things');
  window.open('mailto:' + MAIL + '?subject=' + encodeURIComponent(s) + '&body=' + encodeURIComponent(buildMsg()), '_blank');
};
el('waBtn').onclick = () => window.open('https://wa.me/' + WA + '?text=' + encodeURIComponent(buildMsg()), '_blank');
el('smsBtn').onclick = () => { window.location.href = 'sms:' + SMS + '?&body=' + encodeURIComponent(buildMsg()); };

// Swipe mode: one idea at a time, right saves, left skips. Follows the current filter.
const EMOJI = {food:'☕', bars:'🍸', events:'🎟️', film:'🎬', art:'🎨', outdoors:'🌳', trips:'🚗'};
let deck = [], at = 0, history = [];
function swOpen() {
  deck = DATA.filter(a => matches(a) && !picked.has(a.id));
  for (let i = deck.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [deck[i], deck[j]] = [deck[j], deck[i]]; }
  at = 0; history = [];
  el('sw').classList.add('show'); document.body.style.overflow = 'hidden'; swShow();
}
function swClose() { el('sw').classList.remove('show'); el('swBody').innerHTML = ''; document.body.style.overflow = ''; }
function swShow() {
  const body = el('swBody'), a = deck[at];
  el('swCount').textContent = '♥ ' + picked.size + ' saved';
  el('swUndo').disabled = !history.length;
  el('swYes').hidden = el('swNo').hidden = !a;
  if (!a) {
    body.innerHTML = '<div class="swend"><h3>That is everything here</h3><p>' + (picked.size ? 'You saved ' + picked.size + '.' : 'Nothing saved yet.') + '</p>' +
      (picked.size ? '<button type="button" class="btn" id="swSend">Send to Lidiya &rarr;</button>' : '') + '</div>';
    const b = el('swSend'); if (b) b.onclick = () => { swClose(); el('bookBtn').click(); };
    return;
  }
  const code = (a.posts || []).find(p => !NOEMBED.has(p));
  const src = a.yt ? 'https://www.youtube-nocookie.com/embed/' + a.yt + '?rel=0' : code ? 'https://www.instagram.com/p/' + code + '/embed/?hl=en' : '';
  const d = document.createElement('div');
  d.className = 'swcard';
  d.innerHTML = '<span class="swstamp yes">SAVE</span><span class="swstamp no">SKIP</span><div class="swmedia">' +
    (src ? '<iframe src="' + esc(src) + '" scrolling="no" title="Preview" allow="encrypted-media; fullscreen" referrerpolicy="strict-origin-when-cross-origin"></iframe><div class="swcatch"></div><button type="button" class="swplay">&#9654; Watch</button>' : (EMOJI[a.c] || '✨')) +
    '</div><div class="swinfo"><h3>' + esc(a.t) + '</h3><div class="meta">' + (a.area ? '<span>📍 ' + esc(a.area) + '</span>' : '') + '</div>' + costBadge(a) + '<p>' + esc(a.note) + '</p></div>';
  body.innerHTML = ''; body.appendChild(d);
  const play = d.querySelector('.swplay');
  if (play) { play.onpointerdown = e => e.stopPropagation(); play.onclick = () => { d.querySelector('.swcatch').remove(); play.remove(); }; }
  let x0 = null, dx = 0;
  const stamp = v => { d.querySelector('.swstamp.yes').style.opacity = Math.max(0, v / 90); d.querySelector('.swstamp.no').style.opacity = Math.max(0, -v / 90); };
  d.onpointerdown = e => { x0 = e.clientX; dx = 0; d.style.transition = ''; d.setPointerCapture(e.pointerId); };
  d.onpointermove = e => { if (x0 === null) return; dx = e.clientX - x0; d.style.transform = 'translateX(' + dx + 'px) rotate(' + dx / 22 + 'deg)'; stamp(dx); };
  d.onpointerup = d.onpointercancel = e => {
    if (x0 === null) return; x0 = null;
    if (e.type === 'pointerup' && Math.abs(dx) > 90) return swDecide(dx > 0);
    d.style.transition = 'transform .2s'; d.style.transform = ''; stamp(0);
  };
}
let swBusy = false;
function swDecide(yes) {
  const a = deck[at], d = el('swBody').querySelector('.swcard');
  if (!a || !d || swBusy) return;
  swBusy = true;
  d.querySelector('.swstamp.' + (yes ? 'yes' : 'no')).style.opacity = 1;
  d.style.transition = 'transform .25s, opacity .25s';
  d.style.transform = 'translateX(' + (yes ? 120 : -120) + '%) rotate(' + (yes ? 14 : -14) + 'deg)';
  d.style.opacity = 0;
  if (yes) { picked.add(a.id); render(); if (window.nycFx) nycFx(); }
  history.push({yes, id: a.id}); at++;
  setTimeout(() => { swBusy = false; if (el('sw').classList.contains('show')) swShow(); }, 250);
}
el('swOpen').onclick = swOpen;
el('swClose').onclick = swClose;
el('swYes').onclick = () => swDecide(true);
el('swNo').onclick = () => swDecide(false);
el('swUndo').onclick = () => {
  const h = history.pop(); if (!h || swBusy) return;
  if (h.yes) { picked.delete(h.id); render(); }
  at--; swShow();
};
addEventListener('keydown', e => {
  if (!el('sw').classList.contains('show')) return;
  if (e.key === 'Escape') swClose();
  if (e.key === 'ArrowRight') swDecide(true);
  if (e.key === 'ArrowLeft') swDecide(false);
});

render();
</script>
</body>
</html>
"""

LANDING = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lidiya Terpel</title>
<style>
:root{--bg:#faf7f2;--ink:#1c1a17;--muted:#7b746a;--accent:#c2410c;--line:#e8e1d6}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:var(--bg);color:var(--ink);
font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased;padding:24px}
main{max-width:34rem}
.eyebrow{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:650}
h1{font-size:clamp(30px,6vw,44px);line-height:1.1;letter-spacing:-.02em;margin:12px 0 14px;font-weight:700}
p{color:var(--muted);margin:0 0 26px}
a.cta{display:inline-block;text-decoration:none;background:var(--accent);color:#fff;font-weight:650;
padding:13px 20px;border-radius:11px;transition:.12s}
a.cta:hover{filter:brightness(1.06)}
footer{margin-top:34px;padding-top:18px;border-top:1px solid var(--line);font-size:13px;color:var(--muted)}
</style>
</head>
<body>
<main>
  <div class="eyebrow">lidiia.com</div>
  <h1>Lidiya Terpel</h1>
  <p>New York, and a running list of places worth going to.</p>
  <a class="cta" href="/nyc">Where we're going &rarr;</a>
  <footer>More here soon.</footer>
</main>
</body>
</html>
"""


OWN = """
<style>
dialog.own{border:0;border-radius:18px;padding:24px 22px 20px;max-width:400px;width:calc(100% - 32px);box-shadow:0 20px 60px rgba(0,0,0,.3);color:#1c1a17;font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif}
dialog.own::backdrop{background:rgba(28,26,23,.55)}
dialog.own h3{margin:0 0 8px;font:700 22px/1.2 ui-serif,'New York',Georgia,serif}
dialog.own p{margin:0 0 16px;color:#5f584e}
dialog.own .ownacts{display:flex;flex-direction:column;gap:8px}
dialog.own a,dialog.own button{display:block;text-align:center;text-decoration:none;border-radius:11px;padding:12px 16px;font:650 15px inherit;font-family:inherit;cursor:pointer;border:1px solid #e8e1d6;background:#fff;color:#1c1a17}
dialog.own a.pri{background:#c2410c;border-color:#c2410c;color:#fff}
</style>
<dialog class="own" id="ownDlg">
  <h3>Want a page like this?</h3>
  <p>All the places and plans you save, from Instagram and beyond, collected into one page you can share with friends. Tell me you're interested and I'll get back to you.</p>
  <div class="ownacts">
    <a class="pri" id="ownWa" target="_blank" rel="noopener">Message me on WhatsApp</a>
    <a id="ownMail">Email me</a>
    <button type="button" id="ownX">Not now</button>
  </div>
</dialog>
<script>
(function () {
  var t = "Hi Lidiya! I saw your NYC page and I'd love one of my own: all the places and plans I save, collected in one page I can share with friends.";
  document.getElementById('ownWa').href = 'https://wa.me/__WA__?text=' + encodeURIComponent(t);
  document.getElementById('ownMail').href = 'mailto:__MAIL__?subject=' + encodeURIComponent('I want a page like yours') + '&body=' + encodeURIComponent(t);
  var d = document.getElementById('ownDlg');
  document.addEventListener('click', function (e) { if (e.target.closest('[data-own]')) { if (d.showModal) d.showModal(); else d.setAttribute('open', ''); } });
  document.getElementById('ownX').onclick = function () { d.close(); };
  d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
})();
</script>
"""


FX = """
<script>
(function () {
  var RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var st = document.createElement('style');
  st.textContent = '.fxdino{position:fixed;top:-70px;z-index:2147483000;pointer-events:none;will-change:transform;filter:drop-shadow(0 4px 6px rgba(0,0,0,.25))}@keyframes fxfall{to{transform:translateY(calc(100vh + 140px)) rotate(var(--r))}}.fxc{position:fixed;left:0;top:0;z-index:2147483001;pointer-events:none}';
  document.head.appendChild(st);
  window.nycFx = function (src) {
    if (RM) return;
    var W = innerWidth, H = innerHeight, x = W / 2, y = H / 3;
    if (src && src.getBoundingClientRect && src !== document.body) { var r = src.getBoundingClientRect(); if (r.width && r.width < 400) { x = r.left + r.width / 2; y = r.top + r.height / 2; } }
    var E = ['\\uD83E\\uDD96', '\\uD83E\\uDD95', '\\uD83E\\uDD96', '\\uD83E\\uDD95', '\\uD83E\\uDDF8'];
    for (var i = 0; i < 16; i++) {
      var s = document.createElement('span'); s.className = 'fxdino'; s.textContent = E[i % E.length];
      s.style.left = (Math.random() * (W - 40)) + 'px'; s.style.fontSize = (26 + Math.random() * 22) + 'px';
      s.style.setProperty('--r', (Math.random() * 720 - 360) + 'deg');
      s.style.animation = 'fxfall ' + (1.1 + Math.random() * 0.9) + 's cubic-bezier(.3,.1,.6,1) ' + (Math.random() * 0.35) + 's forwards';
      document.body.appendChild(s); (function (n) { setTimeout(function () { n.remove(); }, 2700); })(s);
    }
    var c = document.createElement('canvas'); c.className = 'fxc'; c.width = W; c.height = H; document.body.appendChild(c);
    var g = c.getContext('2d'), P = [], cols = ['#ff4d6d', '#ffd166', '#06d6a0', '#4cc9f0', '#b388ff', '#ff9f1c'];
    function burst(bx, by, n) { var col = cols[Math.random() * cols.length | 0]; for (var k = 0; k < n; k++) { var a = Math.random() * 6.283, v = 2 + Math.random() * 5; P.push({ x: bx, y: by, vx: Math.cos(a) * v, vy: Math.sin(a) * v, l: 1, c: col }); } }
    burst(x, y, 38);
    setTimeout(function () { burst(W * 0.25 + Math.random() * W * 0.5, H * 0.2 + Math.random() * H * 0.2, 42); }, 180);
    setTimeout(function () { burst(W * 0.2 + Math.random() * W * 0.6, H * 0.15 + Math.random() * H * 0.25, 42); }, 380);
    var t0 = performance.now();
    (function f(now) {
      g.clearRect(0, 0, W, H);
      P.forEach(function (p) { p.x += p.vx; p.y += p.vy; p.vy += 0.12; p.vx *= 0.985; p.l -= 0.016; if (p.l > 0) { g.globalAlpha = p.l; g.fillStyle = p.c; g.beginPath(); g.arc(p.x, p.y, 2.4, 0, 6.283); g.fill(); } });
      g.globalAlpha = 1;
      if (now - t0 < 1700) requestAnimationFrame(f); else c.remove();
    })(t0);
  };
})();
</script>
"""
OWN = OWN + FX

page = (TPL.replace("__DATA__", data_json)
           .replace("__CATS__", cats_json)
           .replace("__NOEMBED__", json.dumps(db.get('noembed', [])))
           .replace("__N__", str(n_total))
           .replace("__MAIL__", MAIL)
           .replace("__WA__", WA)
           .replace("__PHONE__", PHONE))
page = page.replace('</body>', OWN.replace('__WA__', WA).replace('__MAIL__', MAIL) + '</body>', 1)

assert '—' not in page, "em dash found in output"
assert '–' not in page, "en dash found in output, use 'to' for ranges"
os.makedirs(OUT, exist_ok=True)
html_path = os.path.join(OUT, 'nyc-with-lidiya.html')
open(html_path, 'w').write(page)

site = os.path.join(OUT, '_site')
shutil.rmtree(site, ignore_errors=True)
os.makedirs(os.path.join(site, 'nyc'))
os.makedirs(os.path.join(site, 'nyc', 'list'))
open(os.path.join(site, 'nyc', 'list', 'index.html'), 'w').write(page)
# ---- 3D map page (/nyc/map/), same data, MapLibre vendored so the site needs no CDN ----
HERE = os.path.dirname(os.path.abspath(__file__))
MAPTPL = open(os.path.join(HERE, 'map.html')).read()
def map_page(js, css):
    out = MAPTPL.replace('__DATA__', data_json).replace('__CATS__', cats_json).replace('__NOEMBED__', json.dumps(db.get('noembed', []))).replace('__MLJS__', js).replace('__MLCSS__', css)
    out = out.replace('</body>', OWN.replace('__WA__', WA).replace('__MAIL__', MAIL) + '</body>', 1)
    assert '\u2014' not in out and '\u2013' not in out, "long dash in map page"
    return out
shutil.copy(os.path.join(HERE, 'assets', 'me.jpg'), os.path.join(site, 'nyc', 'me.jpg'))
open(os.path.join(site, 'nyc', 'index.html'), 'w').write(map_page('maplibre-gl.js', 'maplibre-gl.css'))
for f in ('maplibre-gl.js', 'maplibre-gl.css', 'LICENSE.txt'):
    shutil.copy(os.path.join(HERE, 'vendor', 'maplibre', f), os.path.join(site, 'nyc', f))
CDN = 'https://cdn.jsdelivr.net/npm/maplibre-gl@5.24.2/dist/'
open(os.path.join(OUT, 'map-preview.html'), 'w').write(map_page(CDN + 'maplibre-gl.js', CDN + 'maplibre-gl.css'))
open(os.path.join(site, 'index.html'), 'w').write(LANDING)
open(os.path.join(site, '_redirects'), 'w').write('/nyc   /nyc/   301\n/nyc/map   /nyc/   301\n/nyc/map/   /nyc/   301\n')
zip_path = os.path.join(OUT, 'lidiia-site.zip')
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(site):
        for f in files:
            p = os.path.join(root, f)
            z.write(p, os.path.relpath(p, site))

from collections import Counter
print('items:', len(items), dict(Counter(i.get('status', 'open') for i in items)))
print('categories:', dict(Counter(i['c'] for i in items)))
print('post links:', sum(len(i.get('posts') or []) for i in items))
print('wrote:', html_path, 'and', zip_path)
