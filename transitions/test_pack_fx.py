"""Synthetic clips only. Exercise T03, T09, original audio, timing and safety checks."""
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import subprocess
import shutil
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'speech'))
import pack
from run import CACHE, OUT, call, load, save, digest

def test():
    base=Path(tempfile.mkdtemp(dir=CACHE,prefix='fx-test-'))
    src=base/'test.mp4'
    art=base/'cover.mp4'
    call('ffmpeg',['-nostdin','-v','error','-n','-f','lavfi','-i','color=c=0xB12C18:s=360x640:d=5:r=30',
         '-f','lavfi','-i','sine=frequency=330:duration=5','-c:v','libx264','-c:a','aac',src])
    call('ffmpeg',['-nostdin','-v','error','-n','-f','lavfi','-i','color=c=0x33CC44:s=360x640:d=3:r=30',
         '-c:v','libx264',art])
    src.with_suffix('.srt').write_text('1\n00:00:01,000 --> 00:00:04,000\n动画示意\n',encoding='utf8')
    before=digest(src)
    with patch.object(pack,'INBOX',base),patch.object(pack,'LIBRARIES',(base,OUT)):
        job=pack.prepare(src)
        plan=load(job/'packaging.json')
        x=dict(file=str(art.relative_to(ROOT)),start_ms=1000,end_ms=4000,transition_in='T03',transition_out='T09')
        plan.update(overlays=[x],burn_subtitles=True)
        for change in [dict(transition_in='no'),dict(end_ms=1400)]:
            save(job,'packaging.json',{**plan,'overlays':[{**x,**change}]})
            try:
                pack.render(job)
                raise AssertionError('invalid preset accepted')
            except ValueError as e:
                assert '转场' in str(e),str(e)
        save(job,'packaging.json',plan)
        final=pack.render(job)
        qa=load(final/'verification.json')
        assert qa['passed'] and qa['duration_ms']==5000 and qa['frames']=='150' and qa['audio_identical']
        assert before==digest(src)
        raw=subprocess.check_output([shutil.which('ffmpeg'),'-v','error','-i',str(final/'preview.mp4'),
          '-vf','scale=36:64','-pix_fmt','rgb24','-f','rawvideo','-'])
        f=np.frombuffer(raw,dtype=np.uint8).reshape(-1,64,36,3)[:,:45].mean(axis=(1,2))
        print(f[[29,36,42,97,109,120]])
        assert np.all(f[:30,0]>150) and np.all(f[120:,0]>150)
        assert np.all(f[42:98,1]>180)
        assert f[36,1]>60 and f[36,0]>60 and f[109,2]>1.6*max(f[109,0],f[109,1])
        print('PASS',final)

if __name__=='__main__':
    test()
