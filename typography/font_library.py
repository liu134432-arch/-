"""Build an offline font catalog. Extract font bytes only, never install fonts."""
from pathlib import Path
from struct import unpack_from as get,pack_into
import argparse,hashlib,io,json,os,shutil,subprocess,tempfile,zipfile,re
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CACHE=ROOT/'cache'
BASE=ROOT/'免费商用字体'
STORE=CACHE/'font-files'
INDEX=CACHE/'font-index.json'
EXT={'.ttf','.otf','.ttc','.otc'}
UNRAR=shutil.which('UnRAR') or r'C:\Program Files\WinRAR\UnRAR.exe'
TAR=shutil.which('tar') or 'tar'
SAMPLE='护栏工厂家装楼梯扶手阳台高度0123456789'
def sha(b): return hashlib.sha256(b).hexdigest()
def write(p,data):
    with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=CACHE,delete=False) as tmp:
        json.dump(data,tmp,ensure_ascii=False,indent=1)
    os.replace(tmp.name,p)
def read(p): return json.loads(p.read_text(encoding='utf8'))
def command(*args):
    return subprocess.run(args,check=True,capture_output=True,timeout=180,stdin=subprocess.DEVNULL).stdout
def zipname(entry):
    if entry.flag_bits&2048: return entry.filename
    try:raw=entry.filename.encode('cp437')
    except UnicodeEncodeError:return entry.filename
    try:return raw.decode()
    except UnicodeDecodeError:return raw.decode('gb18030','replace')
def join_zip(first,last):
    # Two-volume, non-ZIP64 archives. Central directory lives on the last disk.
    data=bytearray(first+last)
    end=data.rindex(b'PK\x05\x06')
    disk,central,_,n,size,off=get('<4H2I',data,end+4)
    if (disk,central)!=(1,1) or off+size+len(first)!=end:raise ValueError('不支持该分卷')
    pos=off+len(first)
    pack_into('<HH',data,end+4,0,0)
    pack_into('<I',data,end+16,pos)
    for _ in range(n):
        if data[pos:pos+4]!=b'PK\x01\x02':raise ValueError('分卷目录异常')
        a,b,c,volume=get('<4H',data,pos+28)
        if volume:
            pack_into('<H',data,pos+34,0)
            pack_into('<I',data,pos+42,get('<I',data,pos+42)[0]+len(first))
        pos+=46+a+b+c
    return data
def members(p,depth=0):
    if depth>3:raise ValueError('压缩嵌套过深')
    ext=p.suffix.lower()
    if ext in EXT:
        yield p.name,p.read_bytes()
        return
    if ext=='.zip':
        reader=zipfile.ZipFile(p)
        names=[(zipname(i),i) for i in reader.infolist() if i.file_size]
        def extract(n,i):
            if i.file_size>384*1024**2:raise ValueError('单文件超过限制')
            if i.filename[:-4]+'.z01' in reader.NameToInfo:
                return join_zip(reader.read(i.filename[:-4]+'.z01'),reader.read(i))
            return reader.read(i)
    elif ext=='.rar':
        names=[(n,None) for n in command(UNRAR,'lb','-p-','-scur',p).decode('utf-16-le').splitlines()]
        def extract(n,i):return command(UNRAR,'p','-p-','-inul',p,n)
    elif ext=='.7z':
        names=[(n,None) for n in command(TAR,'-tf',p).decode('utf8').splitlines()]
        def extract(n,i):return command(TAR,'-xOf',p,'--',n)
    else:raise ValueError(ext)
    try:
        for name,info in names:
            if not name or '__MACOSX' in name or Path(name).name.startswith(('._','-','@')) or name.startswith(('-','@','/','\\')) or any(x in name for x in '*?'):continue
            suffix=Path(name).suffix.lower()
            if suffix in EXT:
                yield name,extract(name,info)
            elif suffix in ('.zip','.7z','.rar'):
                with tempfile.TemporaryDirectory(dir=CACHE) as folder:
                    sub=Path(folder)/('nested'+suffix)
                    sub.write_bytes(extract(name,info))
                    for inner,b in members(sub,depth+1):
                        yield name+'!'+inner,b
    finally:
        if ext=='.zip':reader.close()

def u16(b,o):return get('>H',b,o)[0]
def u32(b,o):return get('>I',b,o)[0]
def tables(b,off):
    if b[off:off+4] not in (b'OTTO',b'\x00\x01\x00\x00',b'true'):raise ValueError('字体头无效')
    n=u16(b,off+4)
    if n>256:raise ValueError('表数异常')
    tab={}
    for i in range(n):
        tag,ck,pos,size=get('>4sIII',b,off+12+16*i)
        if pos+size>len(b):raise ValueError('字体表越界')
        tab[tag]=(ck,pos,size)
    return tab
def standalone(b,off,tab):
    if not off:return b
    # Rebase the shared TTC tables, preserving the original name and glyph data.
    out=bytearray(b[off:off+12+16*len(tab)])
    for i,(name,(_,pos,size)) in enumerate(tab.items()):
        pos2=len(out)
        pack_into('>I',out,12+16*i+8,pos2)
        out.extend(b[pos:pos+size]);out.extend(bytes((-size)%4))
        if name==b'head':
            check=pos2+8
            pack_into('>I',out,check,0)
    pack_into('>I',out,check,(0xb1b0afba-int(np.frombuffer(out,dtype='>u4').sum()))&0xffffffff)
    return bytes(out)
def names(b,offset):
    result={}
    for i in range(u16(b,offset+2)):
        platform,enc,lang,kind,n,off=get('>6H',b,offset+6+i*12)
        if platform not in (0,3) or kind not in (1,2,4,5,6):continue
        start=offset+u16(b,offset+4)+off
        s=b[start:start+n].decode('utf-16-be','ignore').strip('\x00 ')
        if s:result[lang,kind]=s
    def pick(kind,langs):
        return next((result[l,kind] for l in langs if (l,kind) in result),next((v for (l,k),v in result.items() if k==kind),''))
    return [pick(i,[2052,1028,1033,0]) for i in (1,2,4)]+[pick(i,[1033,0,2052]) for i in (1,5,6)]
def coverage(b,offset,text):
    need={ord(c) for c in text if not c.isspace()}
    for i in range(u16(b,offset+2)):
        platform,encoding,pos=get('>HHI',b,offset+4+i*8)
        if not (platform==0 or platform==3 and encoding in (1,10)):continue
        p=offset+pos
        if u16(b,p)==12:
            for j in range(u32(b,p+12)):
                a,z,g=get('>III',b,p+16+j*12)
                need={c for c in need if not (a<=c<=z and g+c-a)}
                if not need:break
        if u16(b,p)==4:
            n=u16(b,p+6)//2
            for j in range(n):
                t=p+14+j*2
                a,z,delta,ix=u16(b,t+2*n+2),u16(b,t),u16(b,t+4*n+2),t+6*n+2
                for c in list(need):
                    if a<=c<=z:
                        jump=u16(b,ix)
                        glyph=u16(b,ix+jump+(c-a)*2) if jump else c
                        if glyph and (glyph+delta)&65535:need.remove(c)
                if not need:break
        if not need:break
    return ''.join(map(chr,sorted(need)))
def missing(b,text):return coverage(b,tables(b,0)[b'cmap'][1],text)
def build():
    STORE.mkdir(exist_ok=True,parents=True)
    records={};seen={};errors=[];counts={};raw=faces=0
    archives=sorted(p for p in BASE.rglob('*') if p.suffix.lower() in EXT|{'.zip','.rar','.7z'} and p.is_file())
    if not archives:raise ValueError('未找到字体源，保留原索引')
    for path in archives:
        if not path.resolve().is_relative_to(BASE.resolve()) or not path.resolve().is_relative_to(ROOT):raise ValueError('字体越界')
        source=path.relative_to(BASE).as_posix()
        counts[source]=0
        try:
            for member,b in members(path):
                raw+=1
                offsets=[u32(b,12+i*4) for i in range(u32(b,8))] if b[:4]==b'ttcf' else [0]
                if len(offsets)>256:raise ValueError('集合字数异常')
                for off in offsets:
                    faces+=1
                    try:
                        tab=tables(b,off)
                        family,style,full,english,version,ps=names(b,tab[b'name'][1])
                        font=standalone(b,off,tab)
                        digest=sha(font)
                        origin=source+'!'+member
                        restricted='阿里巴巴' in origin or '华康' in origin
                        signature=(ps or digest,version,restricted)
                        if signature in seen:
                            records[seen[signature]]['also'].append(origin)
                            continue
                        fid='font-'+digest[:16]
                        target=STORE/(digest+('.otf' if font[:4]==b'OTTO' else '.ttf'))
                        if not target.exists() or sha(target.read_bytes())!=digest:target.write_bytes(font)
                        records[fid]=dict(name=full or family or ps,family=family,style=style,english=english,ps=ps,
                            version=version,source=source,member=member,also=[],file=target.relative_to(ROOT).as_posix(),
                            sha256=digest,missing=coverage(b,tab[b'cmap'][1],SAMPLE),restricted=restricted,
                            license='标注阿里平台可用，抖音项目停用' if restricted else '用户自备，按包内说明核对')
                        seen[signature]=fid
                        counts[source]+=1
                    except Exception as e:errors.append([source,member,str(e)])
        except Exception as e:errors.append([source,str(e)])
        print(source,counts[source],flush=True)
    report=dict(sources=counts,files=raw,faces=faces,unique=len(records),errors=errors)
    print(raw,faces,len(records),errors[:4])
    write(CACHE/'font-import.json',report)
    if errors:raise ValueError('部分字体读取失败，详见 cache/font-import.json，保留旧索引')
    write(INDEX,records)

def resolve(key,text=''):
    row=read(INDEX)[key]
    if row['restricted']:raise ValueError('此字体标注平台限制，未启用')
    p=(ROOT/row['file']).resolve(strict=True)
    if p.parent!=STORE.resolve() or not re.fullmatch('[a-f0-9]{64}[.][ot]tf',p.name):raise ValueError('字体路径异常')
    data=p.read_bytes()
    if sha(data)!=row['sha256']:raise ValueError('字体校验失败')
    lost=missing(data,text)
    if lost:raise ValueError('字体缺字 '+lost[:60])
    return row,p

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['build','search'])
    parser.add_argument('query',nargs='?',default='')
    parser.add_argument('--text',default='',help='按实际文案检验字形')
    args=parser.parse_args()
    if args.action=='build':
        build()
        import sys
        subprocess.run([sys.executable,'-X','utf8',HERE/'font_tests.py'],check=True)
    else:
        for key,row in read(INDEX).items():
            if row['restricted'] or not (row.get('browser') or row.get('ffmpeg')) or not all(w in ' '.join([row[k] for k in ('name','family','source','member','ps','english')]).lower() for w in args.query.lower().split()):continue
            if args.text and missing((ROOT/row['file']).read_bytes(),args.text):continue
            print(key,row['name'],row['ps'],row['source'],'动效' if row['browser'] else '', '烧录' if row['ffmpeg'] else '')
