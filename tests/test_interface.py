import json
import hashlib
from fractions import Fraction as F
from pathlib import Path
from unittest import TestCase
from edgescope.__main__ import verify

def example(name):
    return json.loads((Path(__file__).resolve().parents[1]/'examples'/f'{name}.json').read_bytes())

def run(d,mode='band',width='1/2'):
    raw=json.dumps(d).encode()
    return verify(raw,mode,width)['result']


class Contract(TestCase):
    def test_band(self):
        d=example('cells')
        x,y=map(F,run(d)['unweighted_tent'][0])
        self.assertTrue(F(14,100)<x< F(19,100)< F(20,100)<y<F(25,100))
        del d['prefix'][0]['tail']
        self.assertEqual(run(d)['verdict'],'UNRESOLVED')
        d['prefix'][0]['cells'].append([23,96,'1/9217','1/530'])
        self.assertGreater(F(run(d)['unweighted_tent'][0][0]),0)

    def test_vacuum(self):
        d=example('cells')
        d['prefix'][0].update(cells=[[0,1,1,1]],tail=[1,1])
        self.assertEqual(run(d)['verdict'],'UNRESOLVED')

    def test_scope(self):
        for key,value in [('coverage','points'),('kind','empirical')]:
            d=example('cells')
            d[key]=value
            with self.assertRaises(ValueError):
                run(d)
        for key,value in [('i',True),('context',{}),('norm_squared',[2,2]),
                          ('cells',[[0,1,1,1],[2,3,1,1]]),('tail',[1,1])]:
            d=example('cells')
            d['prefix'][0][key]=value
            with self.assertRaises(ValueError):
                run(d)

    def test_moments(self):
        d=example('moments')
        self.assertEqual(run(d,'moments',None)['witnesses'][0]['lag'],2)
        for z in (F(1),F(1,2),F(1,4)):
            d['prefix'][0]['C']=[[str(z**n)]*2 for n in range(8)]
            self.assertEqual(run(d,'moments',None)['verdict'],'UNRESOLVED')

    def test_reject(self):
        for raw in (b'{"x":1,"x":2}',b'[NaN]',b'{"x":0.4}'):
            with self.assertRaises(ValueError):
                verify(raw,'moments')
        for v in ('-1','1e9999999','0','1/0',None):
            with self.assertRaises(ValueError):
                run(example('cells'),width=v)

    def test_digest(self):
        raw=json.dumps(example('bins')).encode()
        self.assertEqual(verify(raw,'bins')['sha256'],hashlib.sha256(raw).hexdigest())
