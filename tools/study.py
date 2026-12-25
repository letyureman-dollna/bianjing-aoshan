"""生成同帧机关对照。视频与本地网页放在一起即可浏览，不使用文件协议下的跨文件脚本请求。"""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup
import json,sys
from catalog import ROOT,CREST,CHAPTERS,TOPICS,QA

def workbench():
    return '''<section class="workbench" id="lifting" aria-labelledby="workTitle">
      <h2 id="workTitle">灯山缩到一半大，提水功率还剩多少？</h2>
      <p class="premise">把模型的一个长度单位暂按 1 米算。木桶和提升高度一起等比缩放，每轮仍取一桶水。拖动下面的两个滑杆，试算只把水提到高处，平均需要多大功率。</p>
      <div class="work-grid">
        <div class="adjust">
          <div class="work-head"><label for="scale">长度比例</label><output id="scaleText" for="scale">100%</output></div>
          <input id="scale" type="range" min="10" max="100" step="1" value="100">
          <div class="presets" role="group" aria-label="选用长度比例">
          <button data-factor="30">三成</button><button data-factor="50">一半</button><button data-factor="100">模型原大</button>
          </div>
          <div class="work-head"><label for="period">每轮取水用时</label><output id="periodText" for="period">16 秒</output></div>
          <input id="period" type="range" min="16" max="160" step="1" value="16">
          <div class="ticks"><span>16 秒</span><button id="restore">恢复初值 ↺</button><span>160 秒</span></div>
        </div>
        <div class="plot">
          <div class="work-head"><span>周期平均功率</span><span><b class="digits" id="watts"></b> 瓦</span></div>
          <div class="plot-frame" aria-hidden="true">
            <svg viewBox="0 0 420 114" preserveAspectRatio="none">
              <path d="M0 57H420M210 0V114" class="grid"/>
              <path id="workLine"/><path id="workArea"/>
            </svg>
            <span id="topWatts"></span><span class="powerPointer"></span>
          </div>
          <div class="ticks"><span>0</span><span>长度比例</span><span>100%</span></div>
        </div>
      </div>
      <dl class="facts">
        <div><dt>单桶水的质量</dt><dd><b id="kg" class="digits"></b> 千克</dd></div>
        <div><dt>净提升高度</dt><dd><b id="metres" class="digits"></b> 米</dd></div>
        <div><dt>单桶增加的势能</dt><dd><b id="joules" class="digits"></b> 焦耳</dd></div>
      </dl>
      <p class="finding" aria-live="polite" aria-atomic="true" id="finding"></p>
      <p class="limits">取水的体积随长度的三次方变化，加上提升高度，单桶做功随长度的四次方变化。曲线按当前周期绘制。平均功率等于水的质量乘以重力加速度（9.81 米／秒²）和净提升高度，再除以整轮用时。水的密度按每立方米 1,000 千克计。</p>
      <p class="limits">这项试算只改变读数，影片保持原速。未计桶重、摩擦、加减速和回水。数值不能用来推断宋代的实物尺度、操作人数或瞬时出力。</p>
    </section>'''

def make(home=ROOT/'delivery',compact=False,preview=False):
    files=home/'附录/机关对照'
    index=home/'附录/机关实验.html'
    data=json.loads((ROOT/'data/assets/studies.json').read_text())
    assert data['fps']==24
    if not preview:
        proof=json.loads((QA/'studies/results.json').read_text())['movies']
        assert set(proof)==set(g['key'] for g in data['groups'])
        for g in data['groups']:
            key=g['key']
            assert (files/(key+'.mp4')).stat().st_size==proof[key]['compact' if compact else 'primary']['bytes']
            assert (files/(key+'.jpg')).is_file()
    css=(ROOT/'tools/study.css').read_text()
    script=(ROOT/'tools/study.js').read_text()
    nav=[];articles=[]
    for i,g in enumerate(data['groups'],1):
        key=g['key']
        g['labels']=[{str(v):CHAPTERS[scene]['views'][v]['label'] for v in sorted({row[j] for row in g['ticks']})} for j,scene in enumerate(g['scenes'])]
        g['poster']='机关对照/'+key+'.jpg'
        g['video']='机关对照/'+key+'.mp4'
        nav.append(f'<button id="{key}" data-group="{key}" aria-pressed="{"true" if i==1 else "false"}"><i>0{i}</i>{g["short"]}</button>')
        topics=''.join(f'<a href="../上元灯山史料核查.html#t{n}" target="_blank" rel="noopener"><i>{n:02d}</i>{TOPICS[n-1]["title"]}　↗</a>' for n in g['topics'])
        draws=[]
        if key in ['water','tip']:
            labels=[('辘轳','一　辘轳提水'),('拨叉','二　拨叉转桶'),('桶口','三　水过桶沿'),('木柜','四　落入木柜')]
            for name,desc in labels:
                if name in ('拨叉','木柜'):
                    link='机关对照/'+name+('.jpg' if compact else '.png')
                else:link='图版/song-'+name+'.jpg' if compact else '../stills/song-'+name+'.png'
                if not preview:assert (index.parent/link).is_file(),link
                thumb='机关对照/'+name+'-预览.webp' if name in ('拨叉','木柜') else '图版预览/song-'+name+'.webp'
                if not preview:assert (index.parent/thumb).is_file(),thumb
                draws.append(f'<a href="{link}" target="_blank" rel="noopener"><img loading="lazy" src="{thumb}" alt="{desc}" width="704" height="396"><span>{desc}　↗</span></a>')
        articles.append(f'''<article data-copy="{key}"{'' if i==1 else ' hidden'}>
            <section class="notes">
              <div><h2>看哪一刻</h2><p>{g["explain"]}</p><h2>怎样读数</h2><p>{g["how"]}</p></div>
              <div><h2>史料写到哪里</h2><p>{g["source"]}</p><div class="books">{topics}</div></div>
            </section>
            {f'<section class="details"><h2>循水而上　·　四幅近景</h2><div>{"".join(draws)}</div></section>' if draws else ''}
            {workbench() if key=='water' else ''}
            <div class="meta"><span>双机位　·　{g["frames"]} 帧　·　{'1,920 × 540' if compact else '3,840 × 1,080'}　·　无声</span><a href="{g["video"]}" target="_blank" rel="noopener">单独打开这段影片　↗</a></div>
        </article>''')
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    page=f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="dark">
<title>汴京水戏 · 上元灯录</title>
<meta name="description" content="对照同一时刻的山前飞泉与山后辘轳，逐帧查看木桶倾转和水流落点。">
<style>{css}</style></head><body>
<a class="skip" href="#player">跳到画面</a>
<header><a href="../上元灯录.html" class="brand">{CREST}<span>上元灯录</span></a><span>机关实验</span>
<nav><a href="../上元灯山史料核查.html#t4">水戏原文</a><a href="../上元灯录.html?view=5">转动辘轳　↗</a></nav></header>
<main>
  <div class="groups" role="group" aria-label="切换实验">{''.join(nav)}</div>
  <div class="headline">
    <div aria-live="polite"><div class="label" id="era"></div><h1 id="title"></h1><p id="question"></p></div>
    <div class="modes" role="group" aria-label="画面大小">
     <button data-mode="both" aria-pressed="true">双景</button><button data-mode="left" aria-pressed="false">只看左景</button><button data-mode="right" aria-pressed="false">只看右景</button>
    </div>
  </div>
  <section id="player" data-mode-name="both" aria-label="对照影片与逐帧读数">
    <div id="stage">
      <div id="screen"><video id="movie" muted playsinline preload="auto" disablepictureinpicture>请在下文中打开本段影片。</video>
      <button id="toggleScreen" aria-label="播放或暂停"><span id="bigPlay" aria-hidden="true"></span></button><div id="mid" aria-hidden="true"></div></div>
      <div id="cameraNames"><span id="leftName"></span><span id="rightName"></span></div>
    </div>
    <div id="err" role="status" hidden></div>
    <div class="controls">
      <div class="transport">
       <button id="prev" aria-label="上一帧" title="上一帧（左方向键）"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4v16M19 5 9 12l10 7Z"/></svg></button>
       <button id="play" aria-label="播放" title="播放或暂停（空格）"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3 21 12 6 21Z" class="playIcon"/><path d="M8 4v16M16 4v16" class="pauseIcon"/></svg></button>
       <button id="next" aria-label="下一帧" title="下一帧（右方向键）"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 4v16M5 5l10 7-10 7Z"/></svg></button>
      </div>
      <div class="rail"><div class="track" aria-hidden="true"><b></b><div id="ticks"></div></div><input type="range" id="seek" aria-label="按帧查阅" min="0" max="383" step="1" value="0"></div>
      <span id="clock" class="digits">00.00</span>
      <div class="rate"><button id="rate" title="循环切换播放速度" aria-label="播放速度">1 ×</button>
      <button id="loop" aria-pressed="false" aria-label="循环播放" title="循环播放"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18 2.5 21 6l-3 3.5M6 14.5 3 18l3 3.5M21 6H8a5 5 0 0 0-5 5v1M3 18h13a5 5 0 0 0 5-5v-1"/></svg></button>
      <button id="full" aria-label="全屏" title="全屏" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4H4v5M15 4h5v5M20 15v5h-5M4 15v5h5"/></svg></button></div>
    </div>
    <div id="marks" role="group" aria-label="停在关键时刻"></div>
    <div class="metricsHead"><span>模型读数 <small>· 仅供对照</small></span><span class="digits" id="count"></span></div>
    <div class="metrics">{''.join(metric(i) for i in range(3))}</div>
  </section>
  <div class="return"><p>停在感兴趣的一帧，进入三维后可绕到另一面。按空格续演。</p>
    <div><a id="openLeft" target="_blank" rel="noopener">从这帧看左景　↗</a><a id="openRight" target="_blank" rel="noopener">从这帧看右景　↗</a></div>
  </div>
  <div id="notes">{''.join(articles)}</div>
  <aside>两边画面合在同一条影片里，每秒 24 帧。单击画面播放或暂停，按 ←、→ 进退一帧，按住 Shift 一次移动 1 秒。时间为播放位置，各条曲线分别采用本段读数的最小值和最大值。三维页接续同一动作状态，画幅与光影会随设备变化。</aside>
  <footer><a href="../上元灯录.html">←　回到汴京鳌山</a><button id="advance">下一组　→</button></footer>
</main>
<script type="application/json" id="experiment">{payload}</script><script>{script}</script>
</body></html>'''
    soup=BeautifulSoup(page,'html.parser')
    assert len(soup.select('article'))==len(soup.select('[data-group]'))==2
    ids=[v['id'] for v in soup.select('[id]')]
    assert len(ids)==len(set(ids))
    index.parent.mkdir(exist_ok=True,parents=True)
    index.write_text(page)
    print(index.name,'共',len(nav),'组',index.stat().st_size,'bytes')
def metric(i):
    return f'''<div class="metric" id="metric{i}">
      <div class="read"><span class="metricTitle"></span><div class="value"><strong class="digits"></strong><small></small></div></div>
      <div class="graph" aria-hidden="true"><svg viewBox="0 0 384 48" preserveAspectRatio="none"><path class="area"/><path class="curve"/></svg><em></em><b></b></div>
      <div class="bounds digits"><span></span><span></span></div>
    </div>'''
if __name__=='__main__':
    if 'preview' in sys.argv:make(QA/'study-preview',preview=True)
    else:make()

