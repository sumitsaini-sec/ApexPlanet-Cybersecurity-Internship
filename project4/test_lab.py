import unittest
import json
import tempfile
import contextlib
import io
from pathlib import Path
import lab
from triage import classify, FLOWS

class Triage(unittest.TestCase):
    def test_ordinary(self): self.assertEqual(classify(FLOWS['A']),(1,'Monitor'))
    def test_cluster(self): self.assertEqual(classify(FLOWS['B']),(6,'Review'))
    def test_success_after_failures(self): self.assertEqual(classify(FLOWS['C']),(5,'Priority review'))
    def test_spaced(self): self.assertEqual(classify(FLOWS['D']),(1,'Monitor'))
    def test_boundary(self): self.assertEqual(classify(FLOWS['E']),(5,'Review'))
    def test_shorter_window(self): self.assertEqual(classify(FLOWS['E'],window=59),(4,'Monitor'))
    def test_misordered(self):
        with self.assertRaises(ValueError): classify([(8,'failure'),(2,'success')])
    def test_reset(self):
        self.assertEqual(classify([(1,'failure'),(2,'success'),(3,'failure')],2),(1,'Monitor'))
    def test_invalid_threshold(self):
        with self.assertRaises(ValueError): classify([],0)
    def test_unknown(self):
        with self.assertRaises(ValueError): classify([(0,'unknown')])

class Controls(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr,lab,'OUT',lab.OUT)
        lab.OUT=Path(tmp.name)
        stream=contextlib.redirect_stdout(io.StringIO())
        stream.__enter__()
        self.addCleanup(stream.__exit__,None,None,None)
    def read(self,key):
        return json.loads((lab.OUT/(key+'.json')).read_text())
    def test_service_availability(self):
        lab.service()
        self.assertEqual(self.read('services')['after'],{'optional':'refused','required':'OK'})
    def test_integrity(self):
        lab.harden()
        data=self.read('integrity')
        self.assertNotEqual(data['baseline'],data['edited'])
        self.assertEqual(data['baseline'],data['restored'])
        self.assertEqual(data['final'],'0o600')
    def test_reject_mismatch(self):
        lab.save('static',{'sha256':'invalid'})
        with self.assertRaises(RuntimeError): lab.dynamic()
    def test_sample(self):
        lab.static()
        lab.dynamic()
        self.assertEqual(self.read('dynamic')['output'],['normal 3','review 2'])
    def test_minimal_export(self):
        lab.patch()
        self.assertEqual(self.read('export')['after'],['event','outcome'])
    def test_unexpected_field(self):
        self.assertEqual(lab.export_policy(dict(event='x',outcome='y',extra='z')),dict(event='x',outcome='y'))

if __name__=='__main__':
    unittest.main(verbosity=2)
