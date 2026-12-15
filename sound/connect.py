"""Connect to the workstation's existing packaging script; fail safely on unknown versions."""
from pathlib import Path
import hashlib

ROOT=Path(__file__).resolve().parents[2]
entry=ROOT/'speech'/'pack.py'
src=entry.read_text(encoding='utf8')
changes=[
("    save(out,'packaging.json',plan)\n    if sha!=digest(src):",
"""    plan['sfx']='auto'
    save(out,'packaging.json',plan)
    if sha!=digest(src):"""),
("    save(out,'verification.json',qa)",
"""    qa['preview_sha256']=digest(dest)
    save(out,'verification.json',qa)"""),
("    print('包装预览',dest)\n    return out",
"""    print('包装预览',dest)
    mode=plan.get('sfx','off')
    if mode!='off':
        if mode not in ('auto','manual'):
            raise ValueError('sfx 只能是 auto、manual 或 off')
        if str(ROOT) not in sys.path:
            sys.path.insert(0,str(ROOT))
        from animation.sound.finish import suggest, mix
        if mode=='manual':
            cues=load(job/'sfx-plan.json')
        else:
            text=(out/'captions.srt').read_text(encoding='utf-8-sig')
            cues=suggest(plan,read_srt(text,duration) if text.strip() else [])
        save(out,'sfx-plan.json',cues)
        mix(out,cues)
    return out""")]
if all(after in src for _,after in changes):
    print('音效入口已连接')
elif all(src.count(before)==1 and after not in src for before,after in changes):
    backup=ROOT/'cache'/('before-sfx-'+hashlib.sha256(entry.read_bytes()).hexdigest()[:12]+'.py')
    if not backup.exists():
        backup.write_bytes(entry.read_bytes())
    for before,after in changes:
        src=src.replace(before,after)
    compile(src,str(entry),'exec')
    entry.write_text(src,encoding='utf8')
    print('已连接包装入口。备份',backup)
else:
    raise SystemExit('包装入口版本不同，保持文件不变，请按 README 接入')
