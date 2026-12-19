"""Local editorial planning. No media, network, external scripts or rendering."""
import argparse
import hashlib
import json
import re
from pathlib import Path

if __package__:
    from . import motion
else:
    import motion

HERE = Path(__file__).resolve().parent
INPUTS = ('tool-comparison', 'reference-review', 'scene-options', 'broll-plan',
          'asset-options', 'sound-options', 'review-notes')
ROLES = {
    'open-edits': '同账号对标逐个拆开场，写下第一句、第一声、第一次画面变化和停顿。区分测量与听感。',
    'rea-video': '复看关键帧和原声。区分原片动作、后加动画、音乐鼓点与现场声，列出反证和未知项。',
    'generative-media-skills': '用一句话说明观众要弄明白什么。每处变化要提供新信息，删掉无意义的装饰。',
    'dsh-directorx': '确认视线、手势、方向和空间关系。图解与实物同向，硬切处用同一动作跨接。',
    'b-roll-skills': '在真人、局部贴图和全屏演示中选一种。人物能直接证明观点就保留，用画面遮穿帮。',
    'film-sound-design': '先听人声，区分引导、动作和落点。逐事件配声、标记授权和缺项，复听数字和否定词。'
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def verify():
    lock = read(HERE / 'sources.lock.json')
    if set(lock) != set(ROLES):
        raise ValueError('来源清单缺项')
    guides = {}
    for name, action in ROLES.items():
        row = lock[name]
        docs = []
        for rel, checksum in row['files'].items():
            path = HERE / 'knowledge' / name / (rel + '.txt' if rel.endswith('.md') else rel)
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != checksum:
                raise ValueError('指南或许可校验失败 ' + str(path))
            if rel.endswith('.md'):
                headings = re.findall(r'^##\s+(.+)$', data.decode('utf-8'), re.M)
                docs.append(dict(file=path.relative_to(HERE).as_posix(), sections=headings))
        if not docs or 'LICENSE' not in row['files']:
            raise ValueError('缺少指南或许可 ' + name)
        guides[name] = dict(step=row['stage'], action=action, commit=row['commit'], guides=docs)
    return guides


TIME = r'(\d+):([0-5]\d):([0-5]\d)[,.](\d{3})'


def captions(text, duration):
    rows = []
    for block in re.split(r'\n[ \t]*\n', text.strip().replace('\r', '')) if text.strip() else []:
        lines = block.splitlines()
        if lines[0].strip().isdigit():
            lines.pop(0)
        match = re.fullmatch(TIME + r'\s*-->\s*' + TIME, lines[0].strip()) if lines else None
        if not match or not ''.join(lines[1:]).strip():
            raise ValueError('字幕时间码或正文缺失')
        vals = list(map(int, match.groups()))
        a, b = [sum(n * m for n, m in zip(vals[i:i+4], (3600000, 60000, 1000, 1))) for i in (0, 4)]
        if b <= a or (rows and a < rows[-1]['end_ms']) or (duration is not None and b > duration):
            raise ValueError('字幕倒序、重叠或越界 ' + lines[0])
        rows.append(dict(start_ms=a, end_ms=b, text=''.join(lines[1:]).strip()))
    return rows


# A change in the information being conveyed can justify a new shot.
CUES = [
    ('后果', r'不够|过不了|不通过|验收不过|达不到|返工|延期|不合格|显窄',
     '保留上一镜参照，蒙版露出实际差异。只标出能从画面核实的那一处', '短促下落或干落点，避开否定词'),
    ('图纸', r'图纸|设计图|排单表|报价单',
     '局部展开真实图纸或表单，框出对应字段。缺原件时只画示意轮廓，不造数据', '纸张展开或短扫，落在展开动作'),
    ('实测', r'量一下|尺子|卷尺|测量|[0-9一二三四五六七八九十两]+(?:公分|毫米|厘米|米)|厚度',
     '先看手和刻度。读数清晰就留实拍，否则放大实测局部，起点与终点同时可见', '尺扣轻响，避开读数，已有同期声先复听'),
    ('基准变化', r'贴砖|抹灰|找平|垫上|地面抬高|完成面',
     '平面剖面固定栏杆顶部，分层揭示地面变化，尺寸线跟随起算面。无依据不填高度', '随层面上移的轻擦，落稳时收尾'),
    ('安装对比', r'侧装|正装|内装|外装',
     '同一视角对比安装位置，突出占用范围，保留真实比例', '方向短扫，切换处收住'),
    ('工序', r'焊接|满焊|喷涂|喷塑|色差|色板|切割|装车|打包',
     '匹配该工序的实拍动作或同光源样板对照，让动作跨过人物切点。不用无关空镜', '优先对应现场动作，核实来源再补拟音'),
    ('行动', r'下单之前|一定要|记住|提前确认|沟通好',
     '回到人物或实物，给出观众能执行的一步。结论清楚时不再加动画', '若有勾选动作，用短确认声')
]


def suggest(rows, broll, review):
    shots = []
    for i, row in enumerate(rows):
        a, b = row['start_ms'], row['end_ms']
        text = row['text']
        found = next(((kind, hit.group(), visual, sound) for kind, pattern, visual, sound in CUES
                      if (hit := re.search(pattern, text))), None)
        kind, word, visual, sound = found or ('人物', '', '保留自然表情和手势，检查读稿、遮挡和硬切', '')
        candidates = [j for j, item in enumerate(broll) if item.get('at') == a]
        checks = [j for j, item in enumerate(review) if item.get('start_ms') == a and item.get('needs_check')]
        if checks or '[待确认]' in text:
            visual = '先核对原音和画面，暂缓制作。' + visual
        # Never move a caption boundary. Adjacent lines can share one visual action.
        if shots and kind == shots[-1]['role'] and a - shots[-1]['end_ms'] < 500 and not checks and '[待确认]' not in text:
            prev = shots[-1]
            prev['end_ms'] = b
            prev['lines'].append(i+1)
            prev['text'] += ' / ' + text
            prev['broll_indexes'].extend(candidates)
            continue
        shots.append(dict(start_ms=a, end_ms=b, lines=[i+1], text=text, role=kind, cue=word,
                          picture=visual, sound_if_animated=sound, broll_indexes=candidates,
                          check_indexes=checks))
    return shots


def opening(shots):
    first = [s for s in shots if s['start_ms'] < 6000]
    setup = next((s for s in first if s['role'] == '图纸'), None)
    turn = next((s for s in first if s['role'] == '后果'), None)
    if setup and turn and setup['start_ms'] < turn['start_ms'] and '图纸' in setup['text'] and '验收' in ''.join(s['text'] for s in first):
        return ('按图纸做，验收却有落差。以图纸标线和现场同一位置做蒙版对照。'
                '图纸展开时用短纸声，转折前留空，差异显现时用一次干落点。原因留给后面的演示。')
    if not first:
        return '开头没有可用字幕，先听同期声再判断第一拍。'
    return '先看实际开场。' + ('让第一处可见差异承接转折，之前留白。' if turn else '保留第一句的自然节奏，有证据出现时再落第一声。')


def build(source):
    source = Path(source).resolve(strict=True)
    guides = verify()
    pack = source.is_dir()
    if not pack and source.suffix.lower() != '.srt':
        raise ValueError('请输入包装任务目录或 SRT')
    plan = read(source/'packaging.json') if pack else {}
    if pack and (plan.get('timeline') != 'locked' or plan.get('cuts') != [] or plan.get('mode') != 'packaging'):
        raise ValueError('只支持已锁定的包装任务')
    srt = source/'captions.srt' if pack else source
    rows = captions(srt.read_text(encoding='utf-8-sig'), plan.get('duration_ms'))
    inputs = {k: read(source/(k+'.json')) for k in INPUTS if pack and (source/(k+'.json')).is_file()}
    tools = inputs.get('tool-comparison') or {}
    refs = inputs.get('reference-review') or []
    account = tools.get('account') or plan.get('account') or '待核对'
    review = (inputs.get('review-notes') or {}).get('items', [])
    shots = suggest(rows, inputs.get('broll-plan') or [], review)
    problems = []
    if not rows:
        problems.append('无字幕，需先核对口播')
    if not refs:
        problems.append('缺同账号对标记录')
    if not plan.get('style_choice'):
        problems.append('待同帧 A/B/C 选图')
    if not inputs.get('sound-options'):
        problems.append('音效候选为空，动态事件需全库筛选及试听')
    return dict(account=account, status='仅供审片，不自动执行', steps=guides,
                opening=opening(shots), shots=shots, captions=len(rows),
                references=[Path(r.get('source','')).name for r in refs],
                available=list(inputs), missing=[n for n in INPUTS if n not in inputs],
                scene_count=len(inputs.get('scene-options') or []),
                sound_groups=list((inputs.get('asset-options') or {}).get('sfx') or {}),
                pending=problems, srt_sha256=hashlib.sha256(srt.read_bytes()).hexdigest(),
                duration_ms=plan.get('duration_ms', rows[-1]['end_ms'] if rows else 0))


def report(data):
    parts = ['# ' + data['account'] + '口播包装审片单', '', '仅为基于字幕和已有记录的初筛。未看画面、未听声音，不能视为已审片。',
             '', '## 开场', '', data['opening'], '',
             '字幕区间只用于查找。逐帧复看动作入点和落点，逐句试听关键词，不能直接按字幕起点加音。']
    if data['account'] == '工装':
        parts += ['', '对照本机 docs/工装开场音效对标.md，比较关键名词短音、转折扫声、自然同期声延后第一拍三种处理。']
    parts += ['', '## 待复核', '', '参考片记录 ' + ('、'.join(data['references']) or '无'),
              '', '缺少输入 ' + ('、'.join(data['missing']) or '无'), '']
    parts += ['- ' + issue for issue in data['pending']]
    parts += ['', '## 工作顺序', '']
    for key, step in data['steps'].items():
        parts += [f"- {step['step']}（{key}）　{step['action']}"]
    parts += ['', '## 字幕、音乐与账号封面', '',
              '按同账号对标核对字幕动作与发音。包装任务读取 caption-options.json，实际试听并记录每个动态事件。',
              '配乐按内容选用，独立成轨。加音乐时交付配乐版和无新增配乐版，复听对白、旁白及音效一致。',
              '查看 cover-review.json，核对同账号系列字形、配色、布局和本片实物。按 3:4 缩略图并排检查。']
    parts += ['', '## 画面和声音候选', '', '|区间 ms|原话|画面建议|仅在有动作时配声|','|---|---|---|---|']
    for s in data['shots']:
        fields = [f"{s['start_ms']}–{s['end_ms']}", s['text'], s['picture'], s['sound_if_animated'] or '保持原声']
        parts.append('|' + '|'.join(x.replace('|', r'\|') for x in fields) + '|')
    parts += ['', '逐项记录实际动作、音效来源、授权、试听结果或缺音原因。静态口播不逐字打点。']
    return '\n'.join(parts) + '\n'


def prepare(source, dest):
    data = build(source)
    dest = Path(dest)
    options = motion.options(data)
    dest.mkdir(exist_ok=False, parents=True)
    (dest/'animation-options.json').write_text(json.dumps(options, ensure_ascii=False, indent=2), encoding='utf-8')
    (dest/'plan.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    (dest/'审片单.md').write_text(report(data) + '\n'.join(motion.summary(options)) + '\n', encoding='utf-8')
    template = dict(srt_sha256=data['srt_sha256'], reference_notes='', coverage_checked=False, events=[], animations=[], feedback='')
    (dest/'review.json').write_text(json.dumps(template, ensure_ascii=False, indent=2), encoding='utf-8')
    return data

def on_pack_ready(out):
    """Called once by speech/pack.py after the source task is fully described."""
    return prepare(out, Path(out) / 'director')


def audit(dest, source):
    """Check the reviewer's log, not the footage itself."""
    source = Path(source)
    plan = read(dest/'plan.json')
    review = read(dest/'review.json')
    current = build(source)
    if review['srt_sha256'] != current['srt_sha256'] or any(
            plan[k] != current[k] for k in ('srt_sha256', 'duration_ms', 'account', 'shots', 'steps', 'references')):
        raise ValueError('计划或字幕已变化，请另建目录生成审片单，再核对旧记录')
    package = read(source/'packaging.json') if source.is_dir() else {}
    issues = motion.check_scenes(dest, review, current['duration_ms'], final=True, spans=motion.ranges(package))
    if not str(review.get('reference_notes') or '').strip():
        issues.append('缺少对标实看实听记录')
    if not review.get('coverage_checked') is True:
        issues.append('请对照时间轴核对全部动态事件')
    if current['captions'] == 0:
        issues.append('无字幕')
    events = review['events']
    if not isinstance(events, list):
        raise ValueError('events 应为列表')
    for i, e in enumerate(events, 1):
        t = e.get('at_ms')
        prefix = f'第{i}项 {t}ms '
        if type(t) is not int or not 0 <= t < plan['duration_ms']:
            issues.append(prefix + '入点无效')
        if not str(e.get('action') or '').strip():
            issues.append(prefix + '缺动作')
        if e.get('missing_reason'):
            issues.append(prefix + '未配声，' + str(e['missing_reason']))
            continue
        for k in ('name', 'library', 'id', 'license', 'listening'):
            if not str(e.get(k) or '').strip():
                issues.append(prefix + '缺 ' + k)
        if e.get('licensed') is not True:
            issues.append(prefix + '许可未确认')
        if type(e.get('gain_db')) not in (float, int):
            issues.append(prefix + '缺音量')
        region = e.get('trim_ms')
        if not (isinstance(region, list) and len(region) == 2 and all(type(v) is int for v in region)
                and 0 <= region[0] < region[1]):
            issues.append(prefix + '缺有效截取区间')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='cmd', required=True)
    cmds.add_parser('check')
    for mode in ('plan', 'audit'):
        sub = cmds.add_parser(mode)
        sub.add_argument('source', type=Path, help='PACK_ 目录或字幕 SRT')
        sub.add_argument('dest', type=Path, help='审片单目录，plan 只新建')
    args = parser.parse_args()
    try:
        if args.cmd == 'check':
            for name, item in verify().items():
                print(name, item['commit'][:12], len(item['guides']))
        elif args.cmd == 'plan':
            result = prepare(args.source, args.dest)
            print(args.dest, result['captions'], '条字幕', len(result['shots']), '段建议')
        else:
            issues = audit(args.dest, args.source)
            print('\n'.join(issues) if issues else '填写项完整。仍需人工核验画面、许可、混音和导出。')
            return int(bool(issues))
    except (OSError, TypeError, AttributeError, KeyError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
