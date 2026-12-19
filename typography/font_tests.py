"""Check selected fonts using the installed FFmpeg/libass and project Chrome."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,shutil,tempfile,re,json
from font_library import CACHE,ROOT,INDEX,HERE,read,write,SAMPLE

def check(item):
    key,r=item
    family=r['english']
    if not re.fullmatch(r'[\w .-]+',family):return key,False
    with tempfile.TemporaryDirectory(dir=CACHE) as d:
        tmp=Path(d)
        font=ROOT/r['file']
        (tmp/'fonts').mkdir()
        shutil.copyfile(font,tmp/'fonts'/font.name)
        text=''.join(c for c in SAMPLE if c not in r['missing'])
        if not text:return key,False
        (tmp/'s.srt').write_text('1\n00:00:00,000 --> 00:00:01,000\n'+text+'\n',encoding='utf8')
        result=subprocess.run([shutil.which('ffmpeg'),'-hide_banner','-nostdin','-f','lavfi','-i','color=black:s=540x960:d=0.12',
            '-vf',f"subtitles=s.srt:fontsdir=fonts:force_style='FontName={family},FontSize=14'",'-frames:v','1','-pix_fmt','gray','-f','rawvideo','-'],
            capture_output=True,cwd=d,timeout=30)
        logs=result.stderr.decode('utf8','replace')
        hits=[line.split(' -> ')[-1] for line in logs.splitlines() if 'fontselect:' in line]
        return key,bool(result.returncode==0 and hits and r['ps'] and all(r['ps'] in h for h in hits) and max(result.stdout,default=0)>40)

def publish():
    db=read(INDEX)
    browser=read(CACHE/'font-browser.json')
    ff=read(CACHE/'font-ffmpeg.json')
    rows=[]
    for k,r in db.items():
        r['browser']=not r['restricted'] and browser.get(k) is True
        r['ffmpeg']=not r['restricted'] and ff.get(k) is True
        if r['browser']:
            rows.append(dict(id=k,search=' '.join([k,r['name'],r['source'],r['member'],r['ps'],r['english']]).lower(),
                             **{field:r[field] for field in ('name','ps','file','source','missing')}))
    rows.sort(key=lambda r:('CN' not in r['ps'] and not re.search('庞门|杨任东|站酷|锐字',r['name']),'Bold' not in r['ps'],r['name']))
    data=json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')
    (CACHE/'字体预览.html').write_text((HERE/'font_browser.html').read_text(encoding='utf8').replace('__FONTS__',data),encoding='utf8')
    write(INDEX,db)
    print('字体记录',len(db),'动效可载入',len(rows),'常用字齐全',sum(not r['missing'] for r in rows),'普通字幕',sum(r['ffmpeg'] for r in db.values()))
    print('两种渲染均未通过',[(k,r['name']) for k,r in db.items() if not (r['restricted'] or r['browser'] or r['ffmpeg'])])
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reuse-browser',action='store_true',help='使用本次已生成的动效测试结果')
    opt=p.parse_args()
    if not opt.reuse_browser:subprocess.run([shutil.which('node'),HERE/'font_check.cjs'],check=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=dict(pool.map(check,[(k,r) for k,r in read(INDEX).items() if not r['restricted']]))
    write(CACHE/'font-ffmpeg.json',results)
    publish()
