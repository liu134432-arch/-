import json
from pathlib import Path
import tempfile
import unittest
import workflow as w

SRT = """1
00:00:00,000 --> 00:00:01,000
按图纸做

2
00:00:01,000 --> 00:00:02,200
验收却过不了
"""


class TestWorkflow(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.dest = self.root/'director'
        self.srt = self.root/'captions.srt'
        self.srt.write_text(SRT, encoding='utf-8-sig')
        self.put('packaging', dict(mode='packaging', timeline='locked', cuts=[], duration_ms=2200))

    def put(self, name, data):
        (self.root/(name+'.json')).write_text(json.dumps(data), encoding='utf-8')

    def test_pack(self):
        self.put('tool-comparison', dict(account='工装'))
        orig = self.srt.read_bytes()
        result = w.on_pack_ready(self.root)
        self.assertEqual(len(result['steps']), 6)
        self.assertEqual(sum(len(v['guides']) for v in result['steps'].values()), 13)
        self.assertEqual(result['account'], '工装')
        self.assertIn('蒙版', result['opening'])
        self.assertEqual(result['shots'][1]['start_ms'], 1000)
        self.assertTrue(result['pending'])
        self.assertEqual(orig, self.srt.read_bytes())
        with self.assertRaises(FileExistsError):
            w.on_pack_ready(self.root)

    def test_separation(self):
        self.put('tool-comparison', dict(account='家装'))
        self.assertNotIn('工装开场', w.report(w.build(self.root)))
        self.assertEqual(w.build(self.srt)['account'], '待核对')

    def test_bad_input(self):
        self.put('packaging', dict(timeline='unlocked'))
        with self.assertRaises(ValueError):
            w.build(self.root)
        for src in [SRT.replace('01,000 -->','00,999 -->'), '无时间', SRT.replace('02,200','02,201')]:
            with self.assertRaises(ValueError):
                w.captions(src, 2200)

    def test_empty(self):
        self.srt.write_text('', encoding='utf-8')
        self.assertEqual(w.build(self.srt)['shots'], [])

    def test_animation_selection(self):
        w.on_pack_ready(self.root)
        opts = w.read(self.dest/'animation-options.json')
        review = w.read(self.dest/'review.json')
        scene = opts['template']
        scene.update(start_ms=0, end_ms=1000, goal='比较读数', reference='测试参考',
                     reason='量尺清楚', compared={k:'对照说明' for k in opts['tools']})
        # Three stand-in image files exercise paths and duplicate detection only.
        for label, v in scene['variants'].items():
            (self.dest/(label+'.png')).write_bytes(label.encode())
            v.update(image=label+'.png', frame_ms=400, design='设计'+label, style='风格'+label, action='揭示', sound='短扫')
        review['animations'] = [scene]
        plan = dict(duration_ms=2200, overlays=[dict(role='mg',start_ms=0,end_ms=1000)])
        def run():
            self.put('director/review', review)
            w.motion.before_render(self.root, plan)
        with self.assertRaisesRegex(ValueError,'等待用户选版'):
            run()
        scene.update(user_instruction='本片开场选B', choice='B')
        with self.assertRaisesRegex(ValueError,'待用户确认动画生成风格'):
            run()
        scene.update(confirmed_style='风格A',style_confirmation='测试指定风格A')
        with self.assertRaisesRegex(ValueError,'确认不符'):
            run()
        scene.update(confirmed_style='风格B',style_confirmation='测试指定风格B')
        run()
        v['frame_ms'] = 500
        with self.assertRaisesRegex(ValueError,'同一时间点'):
            run()
        v.update(frame_ms=400,image='A.png')
        with self.assertRaisesRegex(ValueError,'三种不同'):
            run()
        v['image']='C.png'
        plan['overlays'].append(dict(role='mg', start_ms=1100, end_ms=2000))
        with self.assertRaisesRegex(ValueError,'1100–2000ms 缺选型记录'):
            run()
        issues = w.motion.check_scenes(self.dest,review,2200,final=True)
        self.assertTrue(any('renderer' in m for m in issues))
        scene.update(renderer='本地绘制',evidence='测试记录')
        self.assertFalse(w.motion.check_scenes(self.dest,review,2200,final=True))

    def test_missing_styles(self):
        result = w.motion.options(w.build(self.srt), root=self.root)
        self.assertEqual(result['available'],0)
        self.assertTrue(result['missing'])
        self.assertFalse(result['tools']['Lemo']['guide_available'])
        self.assertTrue(all(not group['styles'] for group in result['groups']))

    def test_audit(self):
        data = w.on_pack_ready(self.root)
        self.assertTrue(w.audit(self.dest, self.root))
        event = dict(action='标线', at_ms=1000, missing_reason='未找到匹配声音')
        log = dict(srt_sha256=data['srt_sha256'], events=[event], reference_notes='测试记录', coverage_checked=True)
        self.put('director/review', log)
        self.assertIn('未配声', w.audit(self.dest, self.root)[0])
        event.pop('missing_reason')
        event.update(name='测试', library='测试', id='01', license='测试', licensed=True,
                     gain_db=-8, trim_ms=[0, 60], listening='测试')
        self.put('director/review', log)
        self.assertEqual(w.audit(self.dest, self.root), [])
        event.update(at_ms=2200, licensed=False)
        self.put('director/review', log)
        self.assertEqual(len(w.audit(self.dest, self.root)), 2)
        self.srt.write_text(SRT.replace('图纸', '图示'), encoding='utf-8')
        with self.assertRaises(ValueError):
            w.audit(self.dest, self.root)


if __name__ == '__main__':
    unittest.main()
