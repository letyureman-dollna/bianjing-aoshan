<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>檐灯精修对照 · 上元灯录</title>
<style>
:root{color-scheme:dark;--gold:#f5cc8e;--ink:#071019;--muted:#bcc3c5;--hair:#daa46050;--split:40%;--sans:"PingFang SC","Microsoft YaHei",sans-serif}
*{box-sizing:border-box}
html{background:var(--ink);color:#f6ecd7;font:17px/1.65 "Songti SC",STSong,"Noto Serif CJK SC",serif}
body{margin:0 auto;width:min(1940px,94vw,max(708px,calc((100svh - 228px) * 16 / 9)));padding:0 0 32px}
button,a,input{color:inherit;font:inherit;background:none;padding:0;border:0;text-decoration:none;cursor:pointer}
button:focus-visible,a:focus-visible,input:focus-visible{outline:2px solid var(--gold);outline-offset:4px}
button:hover,a:hover{color:var(--gold)}
header,header>a,.meta,.controls,.tools,.tools>div,.thumbBar,footer{display:flex;align-items:center}
header,.tools,.meta,footer{justify-content:space-between}
header{height:68px;border-bottom:1px solid var(--hair);letter-spacing:.16em}
header>a{gap:12px;font-size:19px}
header svg{color:var(--gold);width:30px}
header .info,footer,#counter,#city,.tools,#intro{font:14px/1.6 var(--sans);color:var(--muted);letter-spacing:.04em}
.meta{margin:19px 0;gap:20px}
h1,p{margin:0}h1{letter-spacing:.119em;font-size:clamp(22px,1.9vw,32px);font-weight:400}
h1 span{white-space:nowrap}
#counter,#city{font-variant-numeric:tabular-nums;color:var(--gold);margin-left:18px}
.controls{gap:18px}
.controls button{height:35px;width:42px;border:1px solid var(--hair);font:20px/1 var(--sans)}
#stage{position:relative;touch-action:none;user-select:none;cursor:col-resize;--optics:translate(0,0) scale(1);aspect-ratio:16/9;overflow:hidden;isolation:isolate;background:#000}
#stage img{display:block;pointer-events:none;transform:var(--optics);transform-origin:0 0;position:absolute;inset:0;width:100%;height:100%;object-fit:contain;user-select:none}
#mask{position:absolute;inset:0;overflow:hidden;pointer-events:none;clip-path:inset(0 calc(100% - var(--split)) 0 0)}
#stem{position:absolute;inset:0 auto 0 var(--split);width:1.5px;background:#f4d9a7;box-shadow:0 0 9px #000;pointer-events:none}
#stem span{display:block;width:44px;height:44px;border-radius:50%;position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);border:1px solid var(--gold);background:#10131acf;text-align:center;line-height:40px;font-size:21px}
#slide{appearance:none;position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:col-resize;pointer-events:none;touch-action:none}
#slide::-webkit-slider-thumb{appearance:none;width:0;height:100%}
#slide::-moz-range-thumb{width:0;height:100%;border:0}
#stage:has(#slide:focus-visible){outline:1px solid var(--gold);outline-offset:3px}
.mark{position:absolute;top:4%;padding:6px 13px;background:#07101acc;color:#fdf1d8;font:14px/1.45 var(--sans);letter-spacing:.14em;pointer-events:none}
#previous{left:2.25%}#current{right:2.25%}
[hidden]{display:none!important}
.tools{margin:14px 0;gap:15px;flex-wrap:wrap}
.tools>div{gap:20px}
.tools button,.tools a{padding:.35em 0;white-space:nowrap}
.tools button[aria-pressed=true],.tools a,.tools button:hover{color:var(--gold)}
.tools button[aria-pressed=true]{box-shadow:inset 0 -1px var(--gold)}
.tools .lens{gap:10px;flex-wrap:nowrap;font-variant-numeric:tabular-nums}
.tools .lens button{padding:0 4px;min-width:34px;height:34px;line-height:1}
.tools .lens .turn{font-size:20px;border:1px solid var(--hair)}
.tools .lens button:disabled{opacity:.45;cursor:default;color:inherit}
#ratio{min-width:4.1em;text-align:center;color:var(--gold)}
#pixels{color:var(--gold);font-size:13px}
#resolution{min-width:4.7em;text-align:left;white-space:nowrap;color:var(--muted);font-size:13px}
#intro{color:#efe3cd;margin:18px 0;line-height:1.9;letter-spacing:.05em}
.thumbBar{padding:12px 2px 17px;gap:14px;overflow-x:auto;scrollbar-color:#b89867 #15202a;scrollbar-width:thin;scroll-snap-type:x proximity}
.thumbBar button{width:clamp(145px,13vw,211px);flex:none;scroll-snap-align:start;text-align:left}
.thumbBar img{width:100%;height:auto;display:block;opacity:.74}
.thumbBar [aria-pressed=true] img,.thumbBar button:hover img{opacity:1}
.thumbBar [aria-pressed=true] img{outline:2px solid var(--gold);outline-offset:-2px}
.thumbBar [aria-pressed=true]{color:var(--gold)}
.thumbBar span{font-size:14px;display:block;margin-top:7px;text-overflow:ellipsis;white-space:nowrap;overflow:hidden}
footer{font-size:13px;margin-top:22px;gap:14px;flex-wrap:wrap}
footer p{max-width:56em}
@media(max-width:770px){header{height:58px;font-size:15px;letter-spacing:.09em}header svg{width:24px}header>a{font-size:16px;gap:6px}.info{display:none}.controls,.meta{gap:9px}.meta{margin:15px 0}h1 span{display:block}h1 #city{margin-left:0;font-size:12px}.mark{font-size:11px;padding:3px 6px}.tools{font-size:13px;gap:10px}.tools>div{gap:15px}.controls button{width:33px;height:32px}#counter{font-size:12px;margin:0}#stem span{width:32px;height:32px;line-height:29px}#intro{font-size:14px;margin:12px 0}.thumbBar{gap:10px}.thumbBar button{width:133px}}
@media(max-width:440px){h1{font-size:18px;letter-spacing:.04em;max-width:59%}h1 span{white-space:normal}.tools{font-size:12px}.tools>div{gap:11px}.controls{gap:6px}.controls button{width:28px}.thumbBar button{width:122px}footer{font-size:12px}}
@media(max-width:740px){.tools .lens{order:3;flex:1 0 100%;gap:13px}.tools .lens button{min-width:36px;height:36px}#resolution{margin-left:auto}.tools{margin:9px 0}}
@media(max-width:350px){.tools .lens{gap:5px}.tools .modes{gap:7px}#visit{font-size:11px}}
@media(min-width:741px) and (max-height:720px){header{height:50px}.meta{margin:10px 0}.tools{margin:10px 0}.tools .lens{gap:8px}body{width:min(94vw,max(710px,calc((100svh - 184px) * 16 / 9)))}h1{font-size:22px}}
@media(max-height:590px) and (orientation:landscape){header{display:none}.meta{margin:6px 0;min-height:32px}h1{font-size:17px}h1 span{display:inline}h1 #city{margin-left:14px}body{width:94vw}#stage{margin:auto;width:min(94vw,calc((100svh - 103px) * 16 / 9))}.tools{margin:6px 0;gap:8px;font-size:13px}.tools>div{gap:12px}.tools .lens{order:0;flex:0 1 auto;gap:7px}.tools .lens button{min-width:30px;height:32px}#resolution{font-size:12px;min-width:4.6em}.controls{gap:8px}.controls button{width:34px;height:30px}}
@media(max-width:675px) and (max-height:590px) and (orientation:landscape){#stage{width:min(94vw,calc((100svh - 138px) * 16 / 9))}.tools .lens{order:3;flex:1 0 100%;justify-content:center}.tools{gap:4px}#resolution{margin-left:8px}}
</style>
</head>
<body>
<header><a href="../../../../../delivery/上元灯录.html">$CREST上元灯录</a><span>檐灯精修对照</span><span class="info">8 组　·　同机位实绘</span></header>
<main>
<div class="meta">
<h1 aria-live="polite"><span id="title"></span><span id="city"></span></h1>
<div class="controls"><span id="counter"></span><button aria-label="上一组" id="prev">←</button><button aria-label="下一组" id="next">→</button></div>
</div>
<div id="stage" role="group" aria-label="同机位图像对照" aria-describedby="usage" aria-busy="true">
  <img id="fresh" alt="精修后" width="1920" height="1080"><div id="mask"><img id="prior" alt="精修前" width="1920" height="1080"></div>
  <span class="mark" id="previous">精修前</span><span class="mark" id="current">精修后</span>
  <div id="stem" aria-hidden="true"><span>‹ ›</span></div>
  <input id="slide" type="range" min="0" max="100" value="40" step=".1" aria-label="拖动分界线查看精修前后">
</div>
<div class="tools">
  <div class="modes"><button data-part="100">精修前</button><button data-part="50">左右对照</button><button data-part="0">精修后</button></div>
  <div class="lens" role="group" aria-label="两侧同步缩放">
    <button id="smaller" class="turn" aria-label="缩小" title="缩小（−）">−</button>
    <output id="ratio" aria-label="当前倍率">100%</output>
    <button id="bigger" class="turn" aria-label="放大" title="放大（＋）">＋</button>
    <button id="home" title="恢复完整构图（0）">复位</button>
    <button id="pixels" title="按屏幕像素查看原图">原像素</button>
    <span id="resolution" role="status"></span>
  </div>
  <a id="visit">转动三维镜头　↗</a>
</div>
<p id="intro"></p>
<div class="thumbBar" role="group" aria-label="选择对照机位">$CELLS</div>
</main>
<footer><p id="usage">拖动竖线比较同一处。用滚轮、双击或双指放大，拖动两侧平移。左右方向键换图，按住 Shift 并按方向键移动画面。</p><p>两侧均用 Three.js 实绘，机位、曝光和时刻相同。纹样和构件为艺术推演。随页内置 1080p 无损图，放大时读取同名目录内的 4K 原图。</p></footer>
$BLOCKS
<script>
$SCRIPT
</script></body></html>
