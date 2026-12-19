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
