"""Offline style retrieval and animation decisions for packaging jobs."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    'Lemo': ('upstream/styles', '比较视觉风格、图层和运动节奏。风格指南不等于成片渲染器。'),
    'Charles': ('tools/charles-video-maker/skills/charles-video-maker/SKILL.md', '核对实物、读数、单位与分层分镜。'),
    'OpenCode': ('tools/opencode-lemo-opuscar/agent/film-director.md', '检查视觉中心、视线、镜头衔接和解释顺序。'),
    'OpenFilm': ('../tools/OpenFilm/source/skills/openfilm/SKILL.md', '检查桌面原生蒙版、关键帧、分轨及回改便利性。'),
    '自定义': (None, '比较原创平面图解、跟踪蒙版的准确性和修改成本，记录实际脚本。')
}
# Search the full catalogue for each prompt. These hints are not approvals.
BRIEFS = [
    ('完成面|抹灰|贴砖|找平|地面抬高', '起算面怎样改变读数', '剖面 尺寸 工程 测量', 'blueprint flat-space-explainer telestrator'),
    ('图纸|尺寸|读数|毫米|公分|量尺|卷尺|厚度|间距', '让观众看清量哪里、从哪量', '工程 测量 线稿 标注', 'telestrator blueprint precise-mechanism'),
    ('正装|侧装|安装位置|固定座|立柱|横杆|配件', '比较安装位置和实际占用空间', '结构 拆解 说明书', 'instruction-manual teardown blueprint'),
    ('焊接|喷涂|喷塑|色板|色差|烘干|切割|工序|装车', '看清工序顺序或实物差异', '流程 工程 图解', 'assembly-line-diagram microscope telestrator'),
    ('排单|排产|交货|交期|工期|发货|订单', '解释先后顺序和关键节点', '表格 数据 时间', 'spreadsheet swiss-motion briefing-board'),
    ('预算|报价|成本|价格|费用', '比较同口径的数字', '数据 图表 表格', 'dataviz spreadsheet marker-paper'),
    ('不够|返工|过不了|验收不过|达不到|显窄', '用可见证据说明反差', '标注 对比 调查', 'telestrator visual-investigation flat-space-explainer')
]


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def catalog(root):
    index = root/'styles.json'
    if not index.is_file():
        return {}, ['styles.json'], None
    info = load(index)
    db, missing = {}, []
    for slug in dict.fromkeys(info['styles']):
        folder = root/'upstream'/'styles'/slug
        try:
            meta = load(folder/'style.json')
            guide = (folder/'STYLE.md').read_text(encoding='utf-8-sig')
            if not guide.strip() or meta.get('slug') != slug:
                raise ValueError('风格说明为空或索引不匹配')
            db[slug] = dict(name=meta['cn'], category=meta['category_cn'],
                            guide=f'upstream/styles/{slug}/STYLE.md',
                            terms=' '.join([slug, meta['cn'], meta['category_cn'], meta.get('en', ''),
                                            *(meta.get('aka') or []), *(meta.get('uses') or [])]).lower())
        except (OSError, KeyError, ValueError, TypeError) as error:
            missing.append(f'{slug} {error}')
    return db, missing, info.get('revision')


def options(data, root=ROOT):
    db, missing, revision = catalog(root)
    tools = {key: dict(path=path, compare=note, guide_available=(root/path).exists() if path else None)
             for key, (path, note) in TOOLS.items()}
    tools['Lemo']['guide_available'] = bool(db)
    groups = {}
    for shot in data['shots']:
        text = shot['text']
        matches = [item for item in BRIEFS if re.search(item[0], text)]
        if not matches and shot['start_ms'] < 6000:
            matches = [('', '开场的第一句靠什么画面成立', '标注 说明 调查', 'telestrator briefing-board visual-investigation')]
        for _, goal, terms, hints in matches:
            if goal not in groups:
                ranked = []
                for slug, entry in db.items():
                    hits = [w for w in terms.split() if w in entry['terms']]
                    hinted = slug in hints.split()
                    if not (hits or hinted or entry['name'] in text):
                        continue
                    weight = 10 - hints.split().index(slug) if hinted else 0
                    ranked.append((weight + len(hits) + 5 * (entry['name'] in text), slug))
                groups[goal] = dict(goal=goal, ranges_ms=[],
                                    styles=[slug for _, slug in sorted(ranked, reverse=True)[:6]])
            groups[goal]['ranges_ms'].append([shot['start_ms'], shot['end_ms']])
    return dict(revision=revision, available=len(db), missing=missing, tools=tools,
                catalog={k: {f: v for f, v in row.items() if f != 'terms'} for k, row in db.items()},
                groups=list(groups.values()), template=template())


def template():
    return dict(start_ms=None, end_ms=None, goal='', reference='', compared={key: '' for key in TOOLS},
                variants={k: dict(frame_ms=None, image='', design='', style='', action='', sound='') for k in 'ABC'},
                choice='', user_instruction='', confirmed_style='', style_confirmation='', reason='', renderer='', evidence='')


def summary(info):
    lines = ['', '## 动画选型与确认', '',
             f"可检索风格 {info['available']} 种，缺项 {len(info['missing'])}。详见 animation-options.json。",
             '初筛结果供人工比较。先看同账号对标和实拍，实拍能讲清就保留。', '']
    for name, tool in info['tools'].items():
        note = '（本地指南缺失）' if tool['guide_available'] is False else ''
        lines.append(f"- {name}{note}　{tool['compare']}")
    lines.append('')
    for group in info['groups']:
        names = '、'.join(info['catalog'][s]['name'] for s in group['styles'])
        lines.append(f"- {group['goal']}　{names or '需人工补查'}")
    lines += ['', '每组动画从本片同一时间点制作三版静帧，比较构图、演示方法、字体、重点词、配色、动效及配声。',
              '开场与工艺段分别记录。把 template 复制到 review.json 的 animations 数组，写清参考、选版和原因。',
              '给每版写明风格名。动画风格和画面方案分别由用户确认，可同一次答复。制作后另记渲染工具和证据。']
    return lines


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def check_scenes(dest, review, duration, final=False, spans=()):
    """Check submitted choices, never infer consent from candidate scores."""
    issues, covered = [], []
    scenes = review.get('animations', [])
    if not isinstance(scenes, list):
        return ['animations 应为数组']
    for i, s in enumerate(scenes, 1):
        prefix = f'动画 {i} '
        if not isinstance(s, dict):
            issues.append(prefix + '记录格式有误')
            continue
        a, b = s.get('start_ms'), s.get('end_ms')
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= duration:
            issues.append(prefix + '区间无效')
            continue
        covered.append((a, b))
        for field in ['goal', 'reference', 'reason', 'user_instruction'] + (['renderer', 'evidence'] if final else []):
            if not filled(s.get(field)):
                issues.append(prefix + '缺 ' + field)
        compared = s.get('compared')
        for tool in TOOLS:
            if not isinstance(compared, dict) or not filled(compared.get(tool)):
                issues.append(prefix + '缺工具比较 ' + tool)
        if not filled(s.get('confirmed_style')) or not filled(s.get('style_confirmation')):
            issues.append(prefix + '待用户确认动画生成风格，记录风格名和确认原话')
        if s.get('choice') == 'direct' and filled(s.get('user_instruction')):
            continue
        variants = s.get('variants')
        if not isinstance(variants, dict) or not all(k in variants for k in 'ABC'):
            issues.append(prefix + '缺 A/B/C 方案')
            continue
        if not filled(s.get('choice')) or s['choice'] not in variants:
            issues.append(prefix + '等待用户选版')
        elif isinstance(variants[s['choice']], dict) and variants[s['choice']].get('style') != s.get('confirmed_style'):
            issues.append(prefix + '所选画面风格与用户确认不符，请更新选版')
        frames, images, designs = set(), set(), set()
        for key, v in variants.items():
            if not isinstance(v, dict) or not all(filled(v.get(k)) for k in ('image', 'design', 'style', 'action', 'sound')):
                issues.append(prefix + key + ' 缺图、设计、风格、动作或配声说明')
                continue
            t = v.get('frame_ms')
            if type(t) is not int or not a <= t < b:
                issues.append(prefix + key + ' 时间点不在段内')
            else:
                frames.add(t)
            designs.add(v['design'].strip())
            path = (dest/v['image']).resolve()
            if (not path.is_relative_to(dest.parent.resolve()) or path.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.webp')
                    or not path.is_file() or not path.stat().st_size):
                issues.append(prefix + key + ' 需任务目录内的效果图')
            else:
                images.add(hashlib.sha256(path.read_bytes()).hexdigest())
        if len(frames) != 1 or len(images) < 3 or len(designs) < 3:
            issues.append(prefix + '需同一时间点的三种不同设计和图片')
    for start, end in spans:
        if not any(a <= start and end <= b for a, b in covered):
            issues.append(f'动画 {start}–{end}ms 缺选型记录')
    return issues


def ranges(plan):
    return [(clip['start_ms'], clip['end_ms']) for key in ('overlays', 'desktop_layers', 'openfilm_layers')
             for clip in plan.get(key, []) if str(clip.get('role', '')).lower() in ('mg', 'animation', '动画')]


def before_render(job, plan):
    dest = job/'director'
    spans = ranges(plan)
    if not (dest/'review.json').is_file() and not spans:
        return
    if not (dest/'review.json').is_file():
        raise ValueError('请先生成本片动画选型记录')
    review = load(dest/'review.json')
    if not spans and not review.get('animations'):
        return
    digest = hashlib.sha256((job/'captions.srt').read_bytes()).hexdigest()
    if review.get('srt_sha256') != digest:
        raise ValueError('字幕已变化，请按当前字幕复核动画时间并更新记录')
    issues = check_scenes(dest, review, plan['duration_ms'], spans=spans)
    if issues:
        raise ValueError('请先核对动画选型。' + '，'.join(issues))
