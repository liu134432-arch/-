"""Local SFX index for AI-Video-Workspace. No network unless fetch/install is requested."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO.parent
MEDIA = ROOT/'音效库'
CACHE = ROOT/'cache'
INDEX = CACHE/'sound-index.json'
KIT = REPO/'tools'/'sfx-kit'
EXP = REPO/'tools'/'free-sfx-library'
REV = '813cc8a0956de622a273504a2d173e1462894e3b'
LOCAL = CACHE/('free-sfx-'+REV[:7])
CAT_SHA = 'b39ab98015d64499ccc9613046a777b3982ac59dc7806dd4986078732f24b710'
SLIP = CACHE/'slip-sound'/'Slip.Sound-Windows-Portable-2.3.1.exe'
SLIP_SHA = '1a3b6902b9551d030c074b19ee03ef5b591277e3d033bb366ebc1acf808a6a5a'
PROFILE = SLIP.parent/'profile'
GROUPS = [
    ('开场冲击','impacts hit impact slam'),
    ('转场划动','whooshes swipes reverse-whooshes swishes-and-zips whoosh swipe transition'),
    ('字幕强调','pops tones writing-and-drawing pop typing click'),
    ('疑问悬念','time clock suspense timer'),
    ('正确错误','notifications alert success error'),
    ('数字变化','data money countup'),
    ('机械工业','mechanical mechanic metal metallic machine'),
    ('动画演示','interface keyboard digital ui shape-changes appear-and-vanish phone'),
    ('情绪反转','celebration bounce-spin-zoom laugh'),
    ('环境氛围','foley everyday-props world nature ambience ambient vehicle vehicles'),
    ('电影质感','cinematic-hits booms-and-bass risers-and-fallers boom cinematic'),
    ('品牌收尾','logo-stings shimmers jingle logo'),
    ('自定义收藏','custom')
]
LABELS = [f'SFX{i:02d}_{g[0]}' for i,g in enumerate(GROUPS,1)]
EXTRA = '扩展待选'
EXT = {'.wav','.ogg','.flac','.mp3','.m4a','.aiff','.aif'}
ALIASES = {'金属':'metal','滑动':'whoosh','划线':'writing','打字':'keyboard','点击':'click',
           '轻柔':'soft','弹出':'pop','提示':'notification','倒计时':'countdown','排单':'whoosh',
           '价格':'data','厚度':'data','撞击':'impact','标注':'writing','打勾':'tick','时钟':'clock'}


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def inside(base, rel):
    path = (base/rel).resolve()
    if not path.is_relative_to(base.resolve()) or not path.is_relative_to(ROOT):
        raise ValueError(f'文件越界 {rel}')
    return path


def write_json(path, data):
    with tempfile.NamedTemporaryFile('w',dir=path.parent,encoding='utf8',delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    os.replace(f.name,path)


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def group(category, name):
    for i,(_,keys) in enumerate(GROUPS):
        if category.lower() in keys.split():
            return LABELS[i]
    for i,(_,keys) in enumerate(GROUPS):
        if any(k in name.lower() for k in keys.split() if len(k)>3):
            return LABELS[i]
    return EXTRA


def build():
    CACHE.mkdir(exist_ok=True)
    MEDIA.mkdir(parents=True,exist_ok=True)
    for label in LABELS+[EXTRA]:
        inside(MEDIA,label).mkdir(exist_ok=True)
    db, seen = {}, set()
    duplicates = 0

    def add(base, rel, source, category, length, digest, kit=None):
        nonlocal duplicates
        if digest in seen:
            duplicates += 1
            return
        seen.add(digest)
        path = base/rel
        if path.suffix.lower() not in EXT or not re.fullmatch('[a-f0-9]{64}',digest):
            raise ValueError(rel)
        key = kit['id'] if kit else 'lib-'+digest[:16]
        label = group(category,path.stem)
        stem = re.sub(r'[^\w.-]+','-',path.stem)[:50]
        dest = MEDIA/label/'库'/(key+('' if kit else '-'+stem)+path.suffix)
        if dest.is_symlink() or dest.parent.is_symlink() or (hasattr(dest.parent,'is_junction') and dest.parent.is_junction()):
            raise ValueError('不允许链接到其他目录')
        if dest.exists() and sha(dest)!=digest:
            raise ValueError(f'音效被改动，保留现场，请核对 {dest}')
        if not dest.exists() and path.is_file():
            if sha(inside(base,rel))!=digest:
                raise ValueError(f'源音效校验失败 {path}')
            inside(MEDIA,dest.relative_to(MEDIA)).parent.mkdir(exist_ok=True)
            with path.open('rb') as src,dest.open('xb') as out:
                shutil.copyfileobj(src,out)
        if kit and not dest.is_file():
            raise ValueError(f'缺少核心音效 {path}')
        db[key] = dict(group=label,file=dest.relative_to(MEDIA).as_posix(),available=dest.is_file(),
                       source=source,original=rel,sha256=digest,ms=round(float(length)*1000),
                       license='sfx-kit/LICENSE (CC0)' if kit else 'free-sfx-library/LICENSE-NOTES.md#'+source,
                       tags=' '.join(kit['tags']) if kit else category,
                       sync_ms=round(kit['sync']['at']*1000) if kit else 0,
                       gain_db=kit['under_voiceover_db']-8 if kit else -16)

    for s in load(KIT/'sounds.json')['sounds']:
        add(KIT,s['file'],'sfx-kit',s['category'],s['duration'],s['sha256'],s)
    base = EXP if (EXP/'CATALOG.csv').is_file() else LOCAL
    catalog = base/'CATALOG.csv'
    if catalog.is_file():
        if sha(catalog)!=CAT_SHA and hashlib.sha256(catalog.read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')).hexdigest()!=CAT_SHA:
            raise ValueError('扩展库清单版本不符')
        with catalog.open(encoding='utf-8-sig',newline='') as f:
            for s in csv.DictReader(f):
                add(base,s['path'],s['source'],s['category'],s['duration_s'],s['sha256'])
    for file in MEDIA.rglob('*'):
        if file.suffix.lower() not in EXT or not file.is_file():
            continue
        rel = file.relative_to(MEDIA)
        if len(rel.parts)>2 and rel.parts[1]=='库' and rel.parts[0] in LABELS+[EXTRA]:
            continue
        digest = sha(inside(MEDIA,rel))
        if digest in seen:
            duplicates += 1
            continue
        seen.add(digest)
        label = rel.parts[0] if rel.parts[0] in LABELS else LABELS[-1]
        db['local-'+digest[:16]] = dict(group=label,file=rel.as_posix(),available=True,
            source='local',original=rel.as_posix(),sha256=digest,license='需单独确认',tags=file.stem,
            ms=None,sync_ms=0,gain_db=-16)
    write_json(INDEX,db)
    listen(db)
    print('总条目',len(db),'本地可用',sum(x['available'] for x in db.values()),'重复已跳过',duplicates)
    PROFILE.mkdir(parents=True,exist_ok=True)
    recent = PROFILE/'recent-folders.json'
    if not recent.exists():
        write_json(recent,[dict(folder=str(MEDIA),openedAt=int(time.time()*1000))])
    return db


def download(url,path,expected):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if sha(path)!=expected:
            raise ValueError(f'已存在不同内容，未覆盖 {path}')
        return
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            with urllib.request.urlopen(url,timeout=60) as response:
                shutil.copyfileobj(response,f)
            f.close()
            if sha(tmp)!=expected:
                raise ValueError('文件校验失败')
            tmp.rename(path)
        finally:
            f.close()
            tmp.unlink(missing_ok=True)


def fetch(key):
    # Resolve the URL from the pinned upstream manifest, never from a user plan.
    base='https://raw.githubusercontent.com/Robj1925/free-sfx-library/'+REV+'/'
    catalog=LOCAL/'CATALOG.csv'
    download(base+'CATALOG.csv',catalog,CAT_SHA)
    if key!='catalog':
        with catalog.open(encoding='utf-8-sig',newline='') as f:
            s=next((r for r in csv.DictReader(f) if 'lib-'+r['sha256'][:16]==key),None)
        if not s:
            raise ValueError('无此扩展库 ID')
        download(base+urllib.parse.quote(s['path']),inside(LOCAL,s['path']),s['sha256'])
    build()


def listen(db):
    template=Path(__file__).with_name('listen.html').read_text(encoding='utf8')
    rows=[[key,s['group'],s['file'],s['ms'],s['source'],s['tags'] if s['source']=='sfx-kit' else '']
          for key,s in db.items() if s['available']]
    rows.sort(key=lambda x:(x[4]!='sfx-kit','soft' not in x[0],x[0]))
    data=json.dumps([rows,ALIASES],ensure_ascii=False).replace('<',r'\u003c')
    inside(MEDIA,'试听.html').write_text(template.replace('__SOUNDS__',data),encoding='utf8')


def search(query,all_items=False):
    words=[ALIASES.get(w,w).lower() for w in query.split()]
    matches=[]
    for key,s in load(INDEX).items():
        if not s['available'] and not all_items:
            continue
        corpus=' '.join([key,s['group'],s['tags'] if s['source']=='sfx-kit' else '',Path(s['original']).stem]).lower()
        if all(w in corpus for w in words):
            matches.append((not s['available'],s['source']!='sfx-kit','soft' not in key,key,s))
    for missing,_,_,k,s in sorted(matches)[:25]:
        print(k,s['group'],s['ms'],'ms',s['file'] if not missing else '待下载 '+s['original'])
    print('匹配',len(matches))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['build','search','fetch','install','open','check'])
    p.add_argument('value',nargs='?',default='')
    p.add_argument('--all',action='store_true')
    opt=p.parse_args()
    if opt.action=='build':
        build()
    elif opt.action=='search':
        search(opt.value,opt.all)
    elif opt.action=='fetch':
        fetch(opt.value)
    elif opt.action=='install':
        download('https://github.com/Stuyk/slip-sound/releases/download/v2.3.1/'+SLIP.name,SLIP,SLIP_SHA)
        print('Slip Sound 2.3.1 SHA256 OK')
    else:
        if not SLIP.is_file() or sha(SLIP)!=SLIP_SHA:
            raise ValueError('请先执行 install 获取已锁定的 Slip Sound 便携版')
        if opt.action=='open':
            if not INDEX.exists():
                build()
            subprocess.Popen([str(SLIP),'--user-data-dir='+str(PROFILE)],cwd=SLIP.parent)
        else:
            db=load(INDEX)
            active=[s for s in db.values() if s['available']]
            for s in active:
                if sha(inside(MEDIA,s['file']))!=s['sha256']:
                    raise ValueError(s['file'])
            print('Slip Sound SHA256 OK | 可用',len(active),'| 仅目录',len(db)-len(active))


if __name__=='__main__':
    main()
