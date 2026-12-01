"""카드뉴스 렌더러.
사용: python3 template/render.py <cards.html> <출력폴더>
cards.html 안의 각 class="s" 요소(section)(1080x1350)를 순서대로 01.jpg, 02.jpg ... 로 저장하고,
같은 폴더에 릴스용 세로 영상 reel.mp4(1080x1920, 장당 2.8초, slideleft 0.4초)를 만든다.
"""
import sys, os, re, subprocess
from playwright.sync_api import sync_playwright
src, out = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1350}, device_scale_factor=1)
    pg.goto('file://' + src); pg.wait_for_timeout(800)
    els = pg.query_selector_all('.s')
    for i, el in enumerate(els, 1):
        el.screenshot(path=os.path.join(out, f'{i:02d}.png'))
    b.close()
from PIL import Image
for f in sorted(os.listdir(out)):
    if f.endswith('.png'):
        Image.open(os.path.join(out, f)).convert('RGB').save(os.path.join(out, f[:-4] + '.jpg'), quality=92)
        os.remove(os.path.join(out, f))
jpgs = sorted(f for f in os.listdir(out) if re.fullmatch(r'\d\d\.jpg', f))
print('rendered', len(jpgs))

# ---- 릴스 MP4 ----
try:
    BG = {'blue':'#f3f6fa','night':'#0b1220','paper':'#f7f1e7','mint':'#eef7f1','pop':'#ffe14d'}
    m = re.search(r'themes/(\w+)\.css', open(src, encoding='utf-8').read())
    bg = BG.get(m.group(1) if m else 'blue', '#f3f6fa')
    try:
        import imageio_ffmpeg
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg'], check=True)
        import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    args, filt = [ff, '-y', '-loglevel', 'error'], ''
    for i, f in enumerate(jpgs):
        args += ['-loop', '1', '-t', '3.2', '-i', os.path.join(out, f)]
        filt += f'[{i}:v]scale=1080:1350,pad=1080:1920:0:285:color={bg},setsar=1,fps=30,format=yuv420p[v{i}];'
    prev, off = 'v0', 2.8
    for i in range(1, len(jpgs)):
        filt += f'[{prev}][v{i}]xfade=transition=slideleft:duration=0.4:offset={off:.1f}[x{i}];'
        prev, off = f'x{i}', off + 2.8
    args += ['-filter_complex', filt.rstrip(';'), '-map', f'[{prev}]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
             '-r', '30', '-b:v', '3M', '-maxrate', '4M', '-bufsize', '8M', '-movflags', '+faststart', os.path.join(out, 'reel.mp4')]
    subprocess.run(args, check=True)
    print('reel.mp4', os.path.getsize(os.path.join(out, 'reel.mp4')))
except Exception as e:
    print('reel 생성 실패:', e)
