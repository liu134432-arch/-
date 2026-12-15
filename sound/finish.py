"""Add a separately verified SFX mix to an existing locked-timeline PACK preview."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import uuid

if __package__:
    from .library import ROOT, MEDIA, INDEX, load, sha, inside, write_json
else:
    from library import ROOT, MEDIA, INDEX, load, sha, inside, write_json


def suggest(plan, captions):
    duration = plan['duration_ms']
    proposals = []
    for ov in plan['overlays']:
        start = ov['start_ms']
        if ov.get('alpha'):
            proposals.append((0,start,'pop-small-in','透明信息层出现'))
        elif 'MG_' in ov['file'] or 'animation' in ov['file'].lower():
            proposals.append((0,start+100,'whoosh-fast-soft','动画入场'))
    for sub in captions:
        text = sub['text'].strip()
        if '待确认' in text:
            continue
        if re.search(r'\d+(?:[.．]\d+)?\s*(?:毫米|mm|米|万元|元|天|吨|栋|%|％)',text,re.I):
            proposals.append((1,sub['start'],'data-number-land','数字所在字幕起点，复核落点'))
        elif re.search(r'注意|记住|划重点|重点是|千万别',text):
            proposals.append((2,sub['start'],'writing-highlighter','重点提示'))
        elif sub['start']<3500 and text.endswith(('？','?')):
            proposals.append((3,sub['start'],'impact-light-soft','开场提问'))
    events=[]
    for _,t,key,reason in sorted(proposals):
        if t+250<=duration and all(abs(e['at_ms']-t)>=2500 for e in events):
            events.append(dict(at_ms=t,id=key,reason=reason))
            if len(events)>=min(32,max(2,math.ceil(duration/5500))):
                break
    return sorted(events,key=lambda x:x['at_ms'])


def run(tool,*args):
    tool=shutil.which(tool) or tool
    r=subprocess.run([tool,*map(str,args)],capture_output=True,text=True,encoding='utf8',errors='replace')
    if r.returncode:
        raise RuntimeError(r.stderr[-1400:])
    return r.stdout.strip()


def probe(path):
    data=json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',path))
    tracks=[x for x in data['streams'] if x['codec_type']=='audio']
    if len(tracks)!=1 or tracks[0]['channels'] not in (1,2):
        raise ValueError('混音只接受单音轨的单声道或立体声预览')
    video=next(x for x in data['streams'] if x['codec_type']=='video')
    return video,tracks[0],round(float(data['format']['duration'])*1000)


def stream_hash(path,kind):
    return run('ffmpeg','-v','error','-nostdin','-i',path,'-map','0:'+kind+':0',
               '-c','copy','-f','hash','-hash','sha256','-')


def resolve(events, duration):
    db=load(INDEX)
    if not isinstance(events,list) or len(events)>48:
        raise ValueError('请提供至多 48 个音效点')
    resolved=[]
    for e in events:
        key=e['id']
        s=db.get(key)
        t=e['at_ms']
        if not s or not s['available']:
            raise ValueError(f'音效不在本地库 {key}')
        if type(t)!=int or not 0<=t<duration:
            raise ValueError('音效时间越界')
        if s['source']=='local' and e.get('rights_confirmed') is not True:
            raise ValueError('自备音效请先确认授权')
        gain=e.get('gain_db',s['gain_db'])
        if type(gain) not in (int,float) or not -60<=gain<=0:
            raise ValueError('音量须为 -60 到 0 dB')
        if any(abs(x['at_ms']-t)<120 for x in resolved):
            raise ValueError('音效过密，请检查时间点')
        path=inside(MEDIA,s['file'])
        if sha(path)!=s['sha256']:
            raise ValueError('音效哈希不符 '+key)
        start=t-s['sync_ms']
        length=e.get('length_ms',min(s['ms'] or 2500,3000))
        if type(length)!=int or not 1<=length<=10000:
            raise ValueError('单条音效最长 10 秒')
        length=min(length,duration-start,s['ms'] or length)
        if length<=s['sync_ms']:
            raise ValueError('音效截取未保留同步点')
        resolved.append(dict(id=key,at_ms=t,start_ms=max(start,0),skip_ms=max(-start,0),
                        length_ms=length-max(-start,0),gain_db=gain,reason=e.get('reason','手选'),
                        **{k:s[k] for k in ('source','file','sha256','license','original')}))
    return resolved


def mix(job,events):
    job=Path(job).resolve(strict=True)
    if job.parent!=ROOT/'outputs' or not job.name.startswith('PACK_'):
        raise ValueError('只接受 outputs 中的 PACK_ 包装任务')
    verification=load(job/'verification.json')
    plan=load(job/'packaging.json')
    if not all(verification.get(k) is True for k in ('passed','source_unchanged','audio_identical')) or (
        plan['mode']!='packaging' or plan['audio']!='copy' or plan['timeline']!='locked' or plan['cuts']!=[]):
        raise ValueError('仅在已通过原声校验的锁定时间轴上叠加音效')
    dry=inside(job,'preview.mp4')
    before=sha(dry)
    if before!=verification.get('preview_sha256'):
        raise ValueError('原声预览已变更或来自旧任务，请重新渲染')
    v,a,duration=probe(dry)
    if duration!=verification['duration_ms'] or abs(float(a.get('start_time',0)))>0.04:
        raise ValueError('预览时长或音轨起点异常，需复核')
    cues=resolve(events,duration)
    if not cues:
        print('没有合适的声音落点，保留原声版')
        return
    out=job/('SFX_'+uuid.uuid4().hex[:10])
    out.mkdir()
    write_json(out/'sfx-plan.json',events)
    write_json(out/'sfx-resolved.json',cues)
    dest=out/'preview-sfx.mp4'
    args=['-nostdin','-v','error','-n','-i',dry]
    layout='stereo' if a['channels']==2 else 'mono'
    fmt=f'aresample=48000,aformat=sample_fmts=fltp:channel_layouts={layout}'
    graph=[f'[0:a:0]{fmt},apad,atrim=end={duration/1000}[dry]']
    layers=['[dry]']
    for i,c in enumerate(cues,1):
        args+=['-i',inside(MEDIA,c['file'])]
        d=c['length_ms']/1000
        fade=min(d/3,0.025)
        graph.append(f"[{i}:a:0]{fmt},atrim=start={c['skip_ms']/1000}:duration={d},asetpts=PTS-STARTPTS,"
                     f"afade=t=out:st={d-fade:.6f}:d={fade:.6f},volume={c['gain_db']}dB,"
                     f"adelay={c['start_ms']}:all=1[fx{i}]")
        layers.append(f'[fx{i}]')
    graph.append(''.join(layers)+f'amix=inputs={len(layers)}:duration=first:normalize=0,'
                 'alimiter=limit=0.94:level=0:latency=1[mix]')
    script=out/'mix.ffgraph'
    script.write_text(';\n'.join(graph),encoding='ascii')
    run('ffmpeg',*args,'-/filter_complex',script,'-map','0:v:0','-map','[mix]','-c:v','copy',
        '-c:a','aac','-b:a','192k','-movflags','+faststart',dest)
    new,track,ms=probe(dest)
    run('ffmpeg','-nostdin','-v','error','-xerror','-i',dest,'-f','null','-')
    qa=dict(dry_unchanged=sha(dry)==before,video_identical=stream_hash(dry,'v')==stream_hash(dest,'v'),
            duration_ms=ms,frames=new.get('nb_frames'),audio_ms=round(float(track['duration'])*1000),
            events=len(cues),decoded=True)
    qa['passed']=(qa['dry_unchanged'] and qa['video_identical'] and abs(ms-duration)<=1000/float(Fraction(v['avg_frame_rate']))+1
                  and abs(qa['audio_ms']-duration)<=25 and track['channels']==a['channels']
                  and all(new.get(k)==v.get(k) for k in ('width','height','nb_frames','avg_frame_rate')))
    write_json(out/'verification.json',qa)
    if not qa['passed']:
        raise ValueError(f'混音未通过验证 {out}')
    print('音效版',dest)
    return dest


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('job',type=Path)
    args=p.parse_args()
    mix(args.job,load(args.job/'sfx-plan.json'))
