import unittest
from engine import Exercise, STEPS, CASES, chain_valid, OFFSETS

class Scenario(unittest.TestCase):
    def setUp(self):
        self.x=Exercise()
        self.addCleanup(self.x.db.close)
    def play(self,n=5):
        for p in STEPS[:n]:
            self.x.advance(p)
    def test_input(self):
        self.assertEqual(len(self.x.rows('message')),8)
        self.assertEqual(len(self.x.rows('event')),11)
    def test_domains(self):
        self.assertTrue(all(c['domain'].endswith(('.example','.invalid')) for c in CASES))
    def test_selected(self):
        self.assertEqual(self.x.candidates(),['M02','M04','M06'])
    def test_false_positive(self):
        self.assertEqual(self.x.metrics(1)['fp'],1)
    def test_missed_message(self):
        self.assertEqual(self.x.metrics(3)['fn'],1)
    def test_empty_precision(self):
        self.assertIsNone(self.x.metrics(4)['precision'])
    def test_range(self):
        with self.assertRaises(ValueError):self.x.candidates(0)
    def test_report_required(self):
        self.x.db.execute("DELETE FROM event WHERE kind='report'")
        self.assertEqual(self.x.candidates(),[])
    def test_late_report(self):
        self.x.db.execute("UPDATE event SET sec=91 WHERE kind='report'")
        self.assertEqual(self.x.candidates(),[])
    def test_order(self):
        with self.assertRaises(ValueError):self.x.advance('Recover')
    def test_repeat(self):
        self.play(1)
        with self.assertRaises(ValueError):self.x.advance('Detect')
    def test_containment(self):
        self.play(2)
        self.assertEqual(sum(m['folder']=='Quarantine' for m in self.x.rows('message')),3)
        self.assertFalse(self.x.permits('notice.invalid'))
        self.assertTrue(self.x.permits('team.example'))
    def test_removal(self):
        self.play(3)
        self.assertEqual(sum(m['folder']=='Removed' for m in self.x.rows('message')),3)
        self.assertEqual(sum(m['folder']=='Inbox' for m in self.x.rows('message')),5)
    def test_rollback(self):
        self.play(3)
        with self.x.db as db:db.execute('DELETE FROM blocked')
        with self.assertRaises(ValueError):self.x.advance('Recover')
        self.assertEqual(self.x.rows('incident')[0]['phase'],'Eradicate')
        self.assertEqual(len(self.x.rows('action')),3)
    def test_control_events(self):
        self.play(4)
        self.assertEqual([e['kind'] for e in self.x.rows('event')[-2:]],['replay denied','control permitted'])
    def test_valid_chain(self):
        self.play()
        self.assertTrue(chain_valid(self.x.rows('action')))
        self.assertEqual([r['sec'] for r in self.x.rows('action')],OFFSETS)
    def test_tamper(self):
        self.play()
        a=self.x.rows('action')
        a[1]['detail']='modified'
        self.assertFalse(chain_valid(a))
    def test_foreign_keys(self):
        self.play()
        self.assertEqual(self.x.db.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_closed(self):
        self.play()
        with self.assertRaises(ValueError):self.x.advance('Close')
    def test_fresh_state(self):
        self.play()
        other=Exercise()
        self.addCleanup(other.db.close)
        self.assertFalse(other.rows('blocked'))
        self.assertFalse(other.rows('action'))

if __name__=='__main__':unittest.main(verbosity=2)
