"""Attach selected local transition frames after picture overlays and before captions."""
from fractions import Fraction
import json
import math
from pathlib import Path
import tempfile
from .build import catalog, HERE


def attach(plan, v, w, h, src, args, chain, base, call, cache):
    items={i['id']:i for i in catalog()}
    rate=Fraction(v['avg_frame_rate'])
    if not 10<=rate<=120 or rate!=Fraction(v['r_frame_rate']) or float(v.get('start_time',0))!=0:
        raise ValueError('当前转场需恒定帧率、画面起点为零的已剪版，请移除转场或重新导出')
    if w*h>3840*2160 or v.get('color_transfer') in ('smpte2084','arib-std-b67'):
        raise ValueError('转场仅支持不超过 4K 的 SDR 画面')
    overlays=plan['overlays']
    jobs=[]
    for i,x in enumerate(overlays):
        if not any(k in x for k in ('transition_in','transition_out')):
            continue
        if x.get('alpha'):
            raise ValueError('透明信息层保持原有叠加方式，转场仅支持全屏空镜或动画')
        start=math.ceil(rate*x['start_ms']/1000)
        end=math.ceil(rate*x['end_ms']/1000)
        room=end-start
        for side in ('transition_in','transition_out'):
            if side not in x:
                continue
            key=x[side]
            if not isinstance(key,str) or key not in items:
                raise ValueError('未知转场编号，请用 T01 到 T16')
            item=items[key]
            frames=max(3,round(rate*item['ms']/1000))
            room-=frames
            if room<1:
                raise ValueError('转场占用时间超过覆盖片段，请选择更短的转场')
            pos=start if side=='transition_in' else end-frames
            jobs.append(dict(pos=pos,count=frames,item=item,art_index=i,reverse=side=='transition_out'))
    if not jobs:
        return base
    with tempfile.TemporaryDirectory(prefix='transition-',dir=cache,delete=False) as folder:
        root=Path(folder)
        for j,job in enumerate(jobs):
            x=overlays[job['art_index']]
            art=args[args.index('-i')+1+2*(job['art_index']+1)]
            t=job['pos']/rate
            pos_art=t+Fraction(x.get('in_ms',0)-x['start_ms'],1000)
            folder=root/str(j)
            folder.mkdir()
            job['dir']=str(folder)
            sides=[(src,t),(art,pos_art)]
            if job['reverse']:
                sides.reverse()
            for prefix,(path,offset) in zip('ab',sides):
                vf=(f'fps={rate}:round=near,scale={w}:{h}:force_original_aspect_ratio=decrease:'
                    f'force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1')
                call('ffmpeg',['-nostdin','-v','error','-n','-ss',f'{float(offset):.9f}','-i',path,
                    '-map','0:v:0','-vf',vf,'-frames:v',job['count'],'-start_number',0,folder/(prefix+'%04d.png')])
                if not (folder/(prefix+f"{job['count']-1:04}.png")).is_file():
                    raise ValueError('转场窗口内帧数不足，请核对覆盖片段及起止时间')
        manifest=root/'jobs.json'
        manifest.write_text(json.dumps(jobs),encoding='utf8')
        call('node',[HERE/'render.mjs',manifest])
        for j,job in enumerate(jobs):
            index=len(overlays)+1+j
            pos=job['pos']
            args.extend(['-framerate',str(rate),'-start_number',0,'-i',Path(job['dir'])/'fx%04d.png'])
            chain.append(f'[{index}:v:0]setpts=PTS-STARTPTS+{pos}[tr{j}]')
            chain.append(f"[{base}][tr{j}]overlay=eof_action=pass:repeatlast=0:enable='between(n,{pos},{pos+job['count']-1})'[tx{j}]")
            base=f'tx{j}'
    return base
