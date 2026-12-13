import unittest
from copy import deepcopy
from engine import generate, solve, metrics, greedy, outage, differences, domain
from validate import accept, audit

class Scheduling(unittest.TestCase):
    def setUp(self):
        self.d=generate(4)
        self.p=greedy(self.d)['plan']

    def test_seed(self):
        self.assertEqual(self.d,generate(4))
        self.assertNotEqual(self.d,generate(4,41))
        self.assertEqual(self.p,greedy(self.d)['plan'])

    def test_missing(self):
        self.p.pop('P01-Intake')
        self.assertIn('Missing P01-Intake',audit(self.d,self.p))

    def test_bad_duration(self):
        self.p['P02-Task']['length']=1
        with self.assertRaises(ValueError):
            accept(self.d,self.p,True)

    def test_resource(self):
        self.p['P02-Scan']=dict(self.p['P01-Scan'])
        self.assertTrue(any('Resource conflict' in e for e in audit(self.d,self.p)))

    def test_person(self):
        self.p['P01-Task']['start']=self.p['P01-Intake']['start']
        errors=audit(self.d,self.p)
        self.assertIn('Participant conflict P01',errors)
        self.assertIn('Dependency P01',errors)

    def test_rest(self):
        self.p['P01-Task']['start']=self.p['P01-Intake']['start']+1
        self.assertIn('Rest P01',audit(self.d,self.p))

    def test_closed(self):
        self.d['resources']['Scanner']=[]
        result=solve(self.d)
        self.assertIsNone(result['plan'])
        self.assertEqual(result['status'],'INFEASIBLE')
        self.assertIn('Scan',result['note'])
        self.assertEqual(greedy(self.d)['status'],'UNKNOWN')

    def test_bounds(self):
        self.p['P01-Scan']['start']=69
        self.assertIn('Outside day P01-Scan',audit(self.d,self.p))
        self.assertNotIn(69,domain(self.d,'P01','Scan'))

    def test_daily_and_separation(self):
        self.d['people']['P01']['cap']=0
        self.d['people']['P01']['separate']=[['Intake','Task']]
        self.assertIn('Daily limit P01',audit(self.d,self.p))
        self.assertIn('Incompatible P01',audit(self.d,self.p))
        self.assertEqual(solve(self.d)['status'],'INFEASIBLE')

    def test_availability(self):
        self.d['people']['P01']['open']=[]
        self.assertIn('Unavailable P01-Task',audit(self.d,self.p))

    def test_requires_approval(self):
        with self.assertRaises(PermissionError):
            accept(self.d,self.p)
        approved=accept(self.d,self.p,True)
        self.assertEqual(approved,self.p)
        self.assertIsNot(approved,self.p)

    def test_timeout(self):
        r=solve(self.d,limit=0)
        self.assertEqual(r['status'],'UNKNOWN')
        self.assertIsNone(r['plan'])

    def test_repeat_solver(self):
        first=solve(self.d,limit=.35)
        self.assertEqual(first['status'],'OPTIMAL')
        self.assertEqual(first['plan'],solve(self.d,limit=.35)['plan'])

    def test_zero_rest(self):
        d=generate(1,rest=0)
        p=solve(d)['plan']
        self.assertEqual(audit(d,p),[])
        self.assertEqual(metrics(d,p)['waiting'],0)

    def test_disruption(self):
        d=generate(8)
        p=solve(d,limit=.35)['plan']
        saved=deepcopy(p)
        x=outage(d,p)
        self.assertTrue(audit(x,p))
        r=solve(x,'Repair',p,.35)['plan']
        self.assertFalse(audit(x,r))
        self.assertEqual(p,saved)
        self.assertTrue(differences(x,p,r))
        for key,t in x['locks'].items():
            self.assertEqual(r[key]['start'],t)
        fixed=x['outage']['fixed']
        r[fixed]['start']+=1
        self.assertIn('Locked '+fixed,audit(x,r))

    def test_app(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_file('app.py',default_timeout=30).run()
        def click(name):
            next(b for b in a.button if b.label==name).click().run()
            self.assertFalse(a.exception)
        old=a.session_state['active']
        click('Optimize schedule')
        self.assertEqual(old,a.session_state['active'])
        click('Discard proposal')
        self.assertEqual(old,a.session_state['active'])
        click('Optimize schedule')
        click('Approve changes')
        click('Simulate scanner outage')
        click('Approve changes')
        self.assertEqual(len(a.session_state['history']),2)
        self.assertFalse(audit(a.session_state['data'],a.session_state['active']))

if __name__=='__main__':
    unittest.main()

