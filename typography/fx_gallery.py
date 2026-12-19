"""Build a local, self-contained subtitle and CC0 audition sheet. No video input."""
from pathlib import Path
import base64, hashlib, json, tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOUNDS='zip-in-soft swipe-medium-soft keyboard-typing-quick-short foley-paper-slide appear-flip-quick click-tap-soft foley-fabric-slide pop-medium-bubble mechanical-shutter-light impact-heavy-firm writing-marker-draw pop-large-in impact-medium-soft mechanical-ratchet-light notification-attention-clear foley-card-slide'.split()
def build():
    rows=json.loads((HERE/'caption-fx.json').read_text(encoding='utf-8'))
    db=json.loads((ROOT/'cache/sound-index.json').read_text(encoding='utf-8-sig'))
    samples={}
    for item,key in zip(rows,SOUNDS,strict=True):
        row=db[key]
        path=(ROOT/'音效库'/row['file']).resolve()
        if (row['source']!='sfx-kit' or 'CC0' not in row['license'] or
                not path.is_relative_to(ROOT/'音效库') or path.suffix.lower()!='.wav'):
            raise ValueError('非指定 CC0 试听来源 '+key)
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('音效文件变化 '+key)
        item.update(sample=key,level=row['gain_db'],sync=row['sync_ms'])
        samples[key]='data:audio/wav;base64,'+base64.b64encode(raw).decode('ascii')
    html=(HERE/'fx_gallery.template.html').read_text(encoding='utf-8')
    html=html.replace('/*CODE*/',(HERE/'caption-fx.js').read_text(encoding='utf-8')).replace('/*DATA*/',json.dumps(rows,ensure_ascii=False)).replace('/*AUDIO*/',json.dumps(samples))
    out=Path(tempfile.mkdtemp(dir=ROOT/'outputs',prefix='字幕动效试听_'))
    result=out/'字幕动效与音效试听.html'
    result.write_bytes(html.encode('utf-8'))
    return result

if __name__=='__main__': print(build())
