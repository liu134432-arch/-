"""Run after speech/test_pack.py. Use only that test's 8 second synthetic job."""
import array
import math
from pathlib import Path
import shutil
import subprocess
import sys
from finish import mix, resolve, suggest, run
from library import load, INDEX, sha


def pcm(path):
    raw=subprocess.check_output([shutil.which('ffmpeg'),'-v','error','-nostdin','-i',str(path),
        '-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-'])
    return array.array('f',raw)


def reject(event):
    try:
        resolve([event],8000)
    except ValueError:
        return
    raise AssertionError(event)


def main(job):
    plan=load(job/'packaging.json')
    assert plan['duration_ms']==8000 and Path(plan['source']).name=='合成 测试.mp4'
    assert not suggest({'duration_ms':8000,'overlays':[]},[dict(start=0,text='[待确认]10米')])
    assert len(suggest({'duration_ms':8000,'overlays':[]},[
        dict(start=0,text='真的吗？'),dict(start=4000,text='1.2毫米')]))==2
    db=load(INDEX)
    assert len(set(s['sha256'] for s in db.values()))==len(db)
    assert sum(s['source']=='sfx-kit' for s in db.values())==320
    for event in [dict(id='pop-small-in',at_ms=-1),dict(id='pop-small-in',at_ms=8000),
                  dict(id='../a.wav',at_ms=100),dict(id='pop-small-in',at_ms=5,gain_db=1)]:
        reject(event)
    dry=job/'preview.mp4'
    orig=sha(dry)
    cue=dict(at_ms=3000,id='data-number-land',gain_db=-8)
    manual=mix(job,[cue])
    assert sha(dry)==orig and load(manual.parent/'verification.json')['passed']
    audio,fx=pcm(dry),pcm(manual)
    def rms(start,end):
        d=[(x-y)**2 for x,y in zip(audio[start:end],fx[start:end])]
        return math.sqrt(sum(d)/len(d))
    quiet=rms(48000,96000)
    hit=rms(144000,151200)
    after=rms(192000,240000)
    print('rms before/during/after',quiet,hit,after)
    assert hit>max(quiet,after)*3 and hit>0.0005
    assert run('ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',manual)=='240'
    print('PASS')


if __name__=='__main__':
    main(Path(sys.argv[1]))
