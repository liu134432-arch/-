"""One-time hook for the local speech/pack.py with an exact template check."""
from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[2]
path=root/'speech'/'pack.py'
old=path.read_text(encoding='utf8')
anchor="    if plan['burn_subtitles']:"
hook="""    if any('transition_in' in x or 'transition_out' in x for x in plan['overlays']):
        if str(ROOT) not in sys.path:
            sys.path.insert(0,str(ROOT))
        from animation.transitions.bridge import attach
        base=attach(plan,v,w,h,src,args,chain,base,call,CACHE)
"""
if hook in old:
    print('转场入口已就绪')
elif old.count(anchor)==1 and "base=f'lay{i}'" in old and 'audio_identical' in old:
    backup=root/'cache'/('before-transition-'+hashlib.sha256(path.read_bytes()).hexdigest()[:12]+'.py')
    if not backup.exists():
        backup.write_bytes(path.read_bytes())
    new=old.replace(anchor,hook+anchor)
    compile(new,str(path),'exec')
    path.write_text(new,encoding='utf8')
    print('已接入可选转场，原入口备份',backup)
else:
    raise SystemExit('当前包装脚本版本不兼容，未修改')
