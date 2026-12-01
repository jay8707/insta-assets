"""블로그 복사용 페이지 생성기 (예약 작업용).
사용: python3 blog_copy_page.py page.json
page.json = {"title","body"(본문 HTML 파일 — 그림 자리는 <p style="text-align:center"><img src="FIG1" ...></p>),
 "body_out"(사용 안 함, 아무 경로), "out"(출력 HTML), "figs":[{"path","alt","pos"}],
 "tags":[...], "meta":"카테고리: … · 네이버 주제: … · 권장 발행: …", "card_note":"…",
 "cards":[{"path"(로컬 jpg),"url"(raw 주소),"hint"}]}
결과: 본문 복사 버튼은 그림 없이 글만 복사(그림 자리에 📷 [그림 N] 줄), 그림마다 '이미지 복사' 버튼(PNG로 클립보드 복사).
"""
PAGE_CSS = """  :root {
    --bg: #f6f7f5; --paper: #ffffff; --fg: #1d2420; --muted: #5d6862; --line: #dfe4e0;
    --accent: #03a94f; --accent-ink: #ffffff; --soft: #eaf6ef;
    --body: 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
  }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
    --bg: #141816; --paper: #1c211e; --fg: #e7ece9; --muted: #9aa6a0; --line: #2e3631;
    --accent: #2fc56f; --accent-ink: #0d1a12; --soft: #1f2d25; color-scheme: dark } }
  :root[data-theme="dark"] {
    --bg: #141816; --paper: #1c211e; --fg: #e7ece9; --muted: #9aa6a0; --line: #2e3631;
    --accent: #2fc56f; --accent-ink: #0d1a12; --soft: #1f2d25; color-scheme: dark }
  body { background: var(--bg); color: var(--fg); font-family: var(--body); font-size: 16px; line-height: 1.8;
    padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 24px 64px; }
  .wrap { max-width: 720px; margin: 0 auto; display: grid; gap: 16px; }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .bar p { margin: 0; color: var(--muted); font-size: 13px; flex: 1 1 240px; min-width: 0; }
  button { font: inherit; font-size: 14px; font-weight: 700; border: 1px solid var(--line); background: var(--paper); color: var(--fg);
    padding: 8px 14px; border-radius: 8px; cursor: pointer; }
  button.primary { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
  button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .sheet { background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 28px clamp(18px, 5vw, 44px); min-width: 0; }
  .title { font-size: clamp(22px, 4.6vw, 28px); line-height: 1.4; font-weight: 700; margin: 0 0 4px; text-wrap: balance; }
  #post p { margin: 0 0 14px; }
  #post h3 { font-size: 18px; margin: 30px 0 10px; }
  #post ul { margin: 0 0 14px; padding-left: 1.3em; }
  #post li { margin-bottom: 4px; }
  #post a { color: var(--accent); font-weight: 500; overflow-wrap: anywhere; }
  #post table { width: 100%; border-collapse: collapse; margin: 0 0 14px; font-size: 14px; }
  #post th, #post td { border: 1px solid var(--line); padding: 8px; text-align: left; vertical-align: top; }
  #post blockquote { margin: 0 0 14px; padding: 12px 16px; border-left: 4px solid var(--accent); background: var(--soft); border-radius: 6px; }
  .tags { display: flex; flex-wrap: wrap; gap: 6px; }
  .tags span { background: var(--soft); color: var(--fg); font-size: 13px; padding: 3px 10px; border-radius: 99px; }
  .meta { font-size: 13px; color: var(--muted); }
  .toast { font-size: 13px; color: var(--accent); min-height: 1.4em; }
  .imgs { display: grid; gap: 14px; }
  .sec { font-size: 18px; margin: 0; }
  .imgs figure { margin: 0; }
  .imgs img { width: 100%; border-radius: 8px; border: 1px solid var(--line); display: block; }
  .imgs figcaption { font-size: 13px; color: var(--muted); margin-top: 6px; }
  .imgs figcaption a { color: var(--accent); }
"""
import sys,json,base64,re
cfg=json.load(open(sys.argv[1]))
def uri(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
body=open(cfg['body']).read().replace('<h2>','<h3>').replace('</h2>','</h3>')
body=re.sub(r'<a href="(https?://[^"]+)">',r'<a href="\1" target="_blank" rel="noopener">',body)
figs=cfg['figs']
def slot(m):
    n=int(m.group(1)); f=figs[n-1]
    return (f'<div class="slot"><p class="ph"><b>📷 [그림 {n}] 이 줄을 지우고 그림 {n}을 붙여넣으세요</b></p>'
            f'<figure class="pv"><img src="{uri(f["path"])}" alt="{f["alt"]}"><figcaption><button class="imgcp" data-label="그림 {n}">그림 {n} 이미지 복사</button></figcaption></figure></div>')
body=re.sub(r'<p style="text-align:center"><img src="FIG(\d)"[^>]*></p>',slot,body)
assert 'FIG' not in body
tags=''.join(f'<span>{t}</span>' for t in cfg['tags'])
figsec=''.join(f'<figure><img src="{uri(f["path"])}" alt="{f["alt"]}"><figcaption>그림 {i} · 넣을 위치: {f["pos"]} · <button class="imgcp" data-label="그림 {i}">이미지 복사</button></figcaption></figure>' for i,f in enumerate(figs,1))
cards=''.join(f'<figure><img src="{uri(c["path"])}" alt="카드뉴스 {i:02d}"><figcaption>카드 {i:02d}{(" · "+c["hint"]) if c.get("hint") else ""} · <button class="imgcp" data-label="카드 {i:02d}">이미지 복사</button> · <a href="{c["url"]}" target="_blank" rel="noopener">원본 열기</a></figcaption></figure>' for i,c in enumerate(cfg['cards'],1))
css=PAGE_CSS+'''
  .slot { margin: 0 0 14px; }
  .slot .ph { margin: 0 0 6px !important; padding: 8px 12px; background: var(--soft); border: 1px dashed var(--accent); border-radius: 8px; font-size: 14px; }
  .slot .pv { margin: 0; }
  .slot .pv img { width: 100%; border-radius: 8px; border: 1px solid var(--line); display: block; }
  .slot figcaption, .imgs figcaption { margin-top: 6px; font-size: 13px; color: var(--muted); }
  button.imgcp { font-size: 13px; padding: 4px 10px; }
  .how { font-size: 13px; color: var(--muted); background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 12px 16px; }
  .how ol { margin: 4px 0 0; padding-left: 1.2em; }
'''
html=f'''<title>{cfg["title"]}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>{css}</style>
<div class="wrap">
  <div class="bar">
    <p>제목·본문·태그를 각각 복사해 네이버 블로그에 붙여넣으세요.</p>
    <button id="copyTitle">제목 복사</button>
    <button id="copyBody" class="primary">본문 복사(글)</button>
    <button id="copyTags">태그 복사</button>
  </div>
  <div class="how"><b>그림 넣는 법</b><ol><li>'본문 복사(글)'로 글을 붙여넣으면 그림 자리에 <b>📷 [그림 N]</b> 줄이 들어갑니다.</li><li>아래 본문에서 그림 N의 <b>이미지 복사</b>를 누르고, 네이버 편집기에서 그 줄을 지운 자리에 붙여넣기(Ctrl+V / ⌘+V).</li><li>이미지 복사가 안 되는 브라우저(일부 휴대폰)에서는 그림을 길게 눌러 저장한 뒤 올려 주세요.</li></ol></div>
  <div class="toast" id="toast" aria-live="polite"></div>
  <article class="sheet">
    <h1 class="title" id="title">{cfg["title"]}</h1>
    <div id="post">
{body}
    </div>
  </article>
  <div class="sheet" style="display:grid; gap:10px">
    <div class="tags" id="tags">{tags}</div>
    <div class="meta">{cfg["meta"]}</div>
  </div>
  <div class="sheet imgs">
    <h2 class="sec">설명 그림 (본문용)</h2>
    {figsec}
  </div>
  <div class="sheet imgs">
    <h2 class="sec">블로그용 이미지 (카드뉴스)</h2>
    <p class="meta">{cfg["card_note"]}</p>
    {cards}
  </div>
</div>
<script>
  const toast = (m) => {{ const t = document.getElementById('toast'); t.textContent = m; clearTimeout(window._tt); window._tt = setTimeout(() => t.textContent = '', 3000); }};
  const selectEl = (el) => {{ const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }};
  function cleanPost() {{
    const c = document.getElementById('post').cloneNode(true);
    c.querySelectorAll('.pv, button').forEach(e => e.remove());
    c.querySelectorAll('img').forEach(e => e.remove());
    return c;
  }}
  async function copyRich(el, label) {{
    try {{
      if (window.ClipboardItem && navigator.clipboard && navigator.clipboard.write) {{
        await navigator.clipboard.write([new ClipboardItem({{
          'text/html': new Blob([el.innerHTML], {{ type: 'text/html' }}),
          'text/plain': new Blob([el.innerText], {{ type: 'text/plain' }}) }})]);
      }} else {{ await navigator.clipboard.writeText(el.innerText.trim()); }}
      toast(label + ' 복사됨');
    }} catch (e) {{
      const tmp = el; tmp.style.position='fixed'; tmp.style.left='-9999px'; document.body.appendChild(tmp); selectEl(tmp);
      toast('선택했어요. Ctrl+C(⌘+C)로 복사하세요'); setTimeout(()=>tmp.remove(), 8000);
    }}
  }}
  function pngBlob(img) {{
    return new Promise((res, rej) => {{
      const c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = img.naturalHeight;
      c.getContext('2d').drawImage(img, 0, 0); c.toBlob(b => b ? res(b) : rej(new Error('blob')), 'image/png');
    }});
  }}
  document.querySelectorAll('button.imgcp').forEach(btn => btn.onclick = async () => {{
    const img = btn.closest('figure').querySelector('img');
    try {{
      await navigator.clipboard.write([new ClipboardItem({{ 'image/png': pngBlob(img) }})]);
      toast(btn.dataset.label + ' 이미지 복사됨 — 네이버 편집기에서 붙여넣으세요');
    }} catch (e) {{ toast('이 브라우저는 이미지 복사를 지원하지 않아요. 그림을 우클릭(길게 눌러) 저장해 주세요'); }}
  }});
  document.getElementById('copyTitle').onclick = async () => {{
    const t = document.getElementById('title').innerText.trim();
    try {{ await navigator.clipboard.writeText(t); toast('제목 복사됨'); }} catch(e) {{ selectEl(document.getElementById('title')); toast('선택했어요. Ctrl+C(⌘+C)로 복사하세요'); }}
  }};
  document.getElementById('copyBody').onclick = () => copyRich(cleanPost(), '본문(글)');
  document.getElementById('copyTags').onclick = () => {{
    const el = document.getElementById('tags');
    const text = [...el.children].map(s => s.textContent).join(' ');
    navigator.clipboard.writeText(text).then(() => toast('태그 복사됨')).catch(() => {{ selectEl(el); toast('선택했어요. Ctrl+C(⌘+C)로 복사하세요'); }});
  }};
</script>
'''
open(cfg['out'],'w').write(html)
print(len(html), body.count('class="slot"'))
