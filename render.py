"""Local Lemo-Opuscar renderer for Windows. No publishing, uploads or model APIs."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlencode
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent if (ROOT.parent/'docs'/'roadmap.md').is_file() else ROOT

def tool(name):
    found=shutil.which(name)
    if not found:
        raise FileNotFoundError('缺少 '+name+'，请确认 PATH')
    return found

def browser():
    for p in (os.getenv('PLAYWRIGHT_CHROME'),r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',shutil.which('chromium'),shutil.which('google-chrome')):
        if p and Path(p).is_file():
            return str(Path(p).resolve())
    raise FileNotFoundError('请用 PLAYWRIGHT_CHROME 指向电脑上的 Chrome 或 Edge')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene',nargs='?',default='queue',help='scenes 下的场景目录名')
    p.add_argument('--title',default='每日排单表')
    p.add_argument('--line',default='新订单，排在最后')
    p.add_argument('--seconds',type=int,choices=range(4,16),default=6)
    p.add_argument('--color',default='FF542D',help='六位 HEX 色值，无井号')
    p.add_argument('--size',choices=['1080x1920','720x1280','540x960'],default='1080x1920')
    p.add_argument('--stills',action='store_true',help='只输出三帧 JPG 供审核')
    p.add_argument('--list',action='store_true',help='列出上游风格索引')
    p.add_argument('--style',help='显示风格资料路径，不会自动改写场景')
    a=p.parse_args()
    meta=json.loads((ROOT/'styles.json').read_text(encoding='utf8'))
    if a.list:
        print('\n'.join(meta['styles']))
        return
    if a.style:
        if a.style not in meta['styles']:
            p.error('未知风格，请用 --list')
        loc=WORK/'cache'/('opuscar-upstream-'+meta['revision'][:7])/'styles'/a.style/'STYLE.md'
        if not loc.exists():
            loc=ROOT/'upstream'/'styles'/a.style/'STYLE.md'
        if loc.exists():
            print(loc)
        print(f"{meta['upstream']}/tree/{meta['revision']}/styles/{a.style}")
        return
    if not re.fullmatch('[a-z0-9_-]+',a.scene) or not (ROOT/'scenes'/a.scene/'index.html').is_file():
        p.error('场景不存在')
    if not re.fullmatch('[0-9a-fA-F]{6}',a.color) or not 1<=len(a.title.strip())<=12 or not 1<=len(a.line.strip())<=20:
        p.error('请检查色值、标题（1–12 字）、结尾（1–20 字）')
    if not (ROOT/'node_modules/playwright-core/package.json').is_file():
        raise RuntimeError('请先在动画目录执行 npm ci --ignore-scripts --no-audit --no-fund')
    node=tool('node')
    ff=tool('ffmpeg')
    probe=tool('ffprobe')
    exe=browser()
    key='MG_'+a.scene+datetime.now().strftime('_%Y%m%d_%H%M%S_')+uuid4().hex[:6]
    tmp=WORK/'cache'/key
    out=WORK/'outputs'/key
    tmp.mkdir(parents=True)
    out.mkdir(parents=True)
    env=dict(os.environ,PLAYWRIGHT_CHROME=exe,LEMO_FFMPEG=ff,TEMP=str(tmp),TMP=str(tmp),TMPDIR=str(tmp))
    def save(name,data):
        (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    save('request.json',dict(**vars(a),upstream=meta['revision'],fps=30))
    query=urlencode(dict(title=a.title.strip(),line=a.line.strip(),seconds=a.seconds,color=a.color))
    kind='still' if a.stills else 'video'
    command=[node,'core/render/'+kind+'.mjs','scenes/'+a.scene,'--size',a.size,'--q',query]
    print(out,flush=True)
    if a.stills:
        subprocess.run(command+['0.75',str(round(a.seconds*.55,3)),str(a.seconds-.2),'--out',str(out)],cwd=ROOT,env=env,check=True)
        return
    video=out/'animation.mp4'
    subprocess.run(command+['--fps','30','--workers','2','--out',str(tmp/'render.mp4')],cwd=ROOT,env=env,check=True)
    subprocess.run([ff,'-nostdin','-n','-v','error','-i',str(tmp/'render.mp4'),'-map','0:v:0','-c','copy','-movflags','+faststart',str(video)],check=True)
    data=json.loads(subprocess.check_output([probe,'-v','error','-show_entries','stream=codec_name,avg_frame_rate,width,height,nb_frames,duration,pix_fmt','-of','json',str(video)]))
    stream=data['streams'][0]
    subprocess.run([ff,'-nostdin','-xerror','-v','error','-i',str(video),'-f','null','-'],check=True)
    ok=(len(data['streams'])==1 and stream['codec_name']=='h264' and stream['avg_frame_rate']=='30/1' and stream['pix_fmt']=='yuv420p' and
        f"{stream['width']}x{stream['height']}"==a.size and int(stream['nb_frames'])==30*a.seconds and
        abs(float(stream['duration'])-a.seconds)<.034)
    save('verification.json',dict(decoded=True,passed=ok,**data))
    if not ok:
        raise RuntimeError('导出参数不符合请求')
    print(video)

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as error:
        print('渲染失败',error,file=sys.stderr)
        sys.exit(1)
