import unittest, tempfile, json, contextlib, io
from pathlib import Path
import lab, review

class Checks(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def test_default_deny(self):
        self.assertEqual(lab.decision('/unknown', True),403)

    def test_health_stays_available(self):
        self.assertEqual(lab.decision('/health', True),200)

    def test_metrics_policy_change(self):
        self.assertEqual([lab.decision('/metrics',x) for x in (False,True)], [200,403])

    def test_live_loopback_and_corruption_detection(self):
        with contextlib.redirect_stdout(io.StringIO()):
            lab.run(self.root)
        events=json.loads((self.root/'events.json').read_text())
        self.assertEqual(len(events),13)
        path=self.root/'messages.pcap'
        review.validate(events,path)
        data=bytearray(path.read_bytes())
        data[-1]^=1
        path.write_bytes(data)
        with self.assertRaises(ValueError):
            review.validate(events,path)

    def parse(self,kind,data):
        p=self.root/'fixture.xml'
        p.write_text(data)
        return review.aggregate(kind,p)

    def test_synthetic_inventory(self):
        self.assertEqual(self.parse('inventory','<nmaprun><port><state state="closed"/></port></nmaprun>'),{'closed':1})

    def test_synthetic_severity_boundaries(self):
        body=''.join(f'<result><severity>{v}</severity></result>' for v in (0,0.1,4,7,9,10,-1))
        self.assertEqual(self.parse('severity','<report><results>'+body+'</results></report>'),
                         dict(Info=1,Low=1,Medium=1,High=1,Critical=2,Unrated=1))

    def test_reject_dtd(self):
        with self.assertRaises(ValueError):
            self.parse('inventory','<!DOCTYPE nmaprun><nmaprun/>')

    def test_synthetic_alert(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            review.alerts()
        self.assertEqual(out.getvalue().count('REVIEW'),1)
        self.assertIn('imbalance',next(x for x in out.getvalue().splitlines() if 'REVIEW' in x))

if __name__=='__main__':
    unittest.main(verbosity=2)
