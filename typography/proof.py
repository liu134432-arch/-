"""Render three still options on three actual frames. Does not select or export video."""
import argparse, json, shutil, subprocess, tempfile, uuid, math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job',type=Path,help='outputs/PACK_... prepared task directory')
    parser.add_argument('timing',type=Path,help='caption timing JSON including three previewTimes in seconds')
    args=parser.parse_args()
    job=args.job.resolve(strict=True)
    if job.parent!=(ROOT/'outputs').resolve() or not job.name.startswith('PACK_'):
        parser.error('请提供本项目包装任务目录')
    plan=read(job/'packaging.json')
    source=Path(plan['source']).resolve(strict=True)
    if not source.is_relative_to((ROOT/'待包装').resolve()) or '对标视频' in source.parts:
        parser.error('仅使用待包装中的主片')
    spec=read(args.timing)
    times=spec.get('previewTimes',[])
    if len(times)!=3 or not all(isinstance(t,(int,float)) and math.isfinite(t) and 0<=t<plan['duration_ms']/1000 for t in times):
        parser.error('previewTimes 必须有三个片内时间点，单位秒')
    if plan.get('embedded'):
        spec['lines']=[]
    if not all(any(a<=t<b for a,b,*_ in spec['lines']+spec['heads']) for t in times):
        parser.error('请选择有人物标题或字幕的画面')
    if spec.get('fontChoices'):
        from font_library import resolve
        parts=[line[2].split('*') for line in spec['lines']]
        texts=dict(title=''.join(h[3] for h in spec['heads']),
                   body=''.join(''.join(p[::2]) for p in parts),
                   accent=''.join(''.join(p[1::2]) for p in parts))
        for letter,choices in spec['fontChoices'].items():
            for role,key in choices.items():
                text=texts[role]
                if role=='body' and 'accent' not in choices and letter in ('B','C') and spec.get('family')!='serif':
                    text+=texts['accent']
                row,_=resolve(key,text)
                if not row.get('browser'):parser.error('字体不支持动效，请另选 '+key)
    ff,node=shutil.which('ffmpeg'),shutil.which('node')
    if not ff or not node:
        parser.error('需要 FFmpeg 与 Node')
    work=Path(tempfile.mkdtemp(dir=ROOT/'cache',prefix='caption-proof-'))
    (work/'frame.html').write_text('<!doctype html><meta charset="utf-8">',encoding='utf8')
    (work/'timing.json').write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8')
    for i,t in enumerate(times):
        subprocess.run([ff,'-v','error','-nostdin','-n','-ss',str(t),'-i',str(source),'-frames:v','1',
                        '-vf','scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2',
                        '-q:v','2',str(work/f'source{i}.jpg')],check=True)
    subprocess.run([node,str(HERE/'render.cjs'),str(work),'proof'],check=True)
    out=job/('选图_'+uuid.uuid4().hex[:8])
    out.mkdir()
    for i,t in enumerate(times):
        shutil.copyfile(work/f'styles{i}.jpg',out/f'对比_{i+1}_{t:.2f}s.jpg')
    shutil.copyfile(work/'timing.json',out/'timing.json')
    print('仅已生成对比图，请等待用户选定。',out)
if __name__=='__main__':
    main()
