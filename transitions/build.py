"""Build the offline Chinese gallery from the pinned MIT selection."""
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
GL=HERE.parent/'tools'/'gl-transitions'
REV='fb93ad347452b5050dfac660ec5a60fe8b3977bf'
GALLERY=HERE.parents[1]/'转场预览.html'


def catalog():
    head=subprocess.check_output(['git','-c','safe.directory='+GL.as_posix(),'-C',str(GL),'rev-parse','HEAD'],text=True).strip()
    if head!=REV:
        raise ValueError('请恢复已固定的 gl-transitions 版本')
    items=json.loads((HERE/'presets.json').read_text(encoding='utf8'))
    for s in items:
        code=(GL/'transitions'/(s['shader']+'.glsl')).read_text(encoding='utf8')
        if not re.search(r'^// License: MIT\s*$',code,re.M) or '</script' in code.lower():
            raise ValueError(s['shader'])
        s['code']=code
    return items


if __name__=='__main__':
    items=catalog()
    notice='https://github.com/gl-transitions/gl-transitions/tree/'+REV+'\n\n'
    notice+='\n'.join(i['id']+'  '+i['shader']+'  '+i['code'].splitlines()[0] for i in items)
    notice+='\n\n'+(GL/'LICENSE').read_text(encoding='utf8')
    html=(HERE/'gallery.html').read_text(encoding='utf8')
    html=html.replace('__ENGINE__',(HERE/'engine.js').read_text(encoding='utf8'))
    data=json.dumps(dict(items=items,notice=notice),ensure_ascii=False)
    GALLERY.write_text(html.replace('__CATALOG__',data),encoding='utf8')
    print(len(items),GALLERY)
