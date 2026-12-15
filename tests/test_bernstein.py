import unittest
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path
from edgescope.bernstein import analyze, thin, interval


def atom(z,n,i=1):
    return [str(F(1,2**(i+1))*comb(n,j)*z**j*(1-z)**(n-j+1))
            for j in range(n+1)]


def case(z):
    return dict(cut="1/2",kind="synthetic",
                context=dict(group="abstract",hierarchy="control",character="single",
                             tau="1",enumeration="toy",source="test_bernstein.py"),
                levels=[dict(degree=n,rows=[atom(z,n)]) for n in (2,4)])


class NativeTests(unittest.TestCase):
    def test_at_cut_and_vacuum(self):
        for z in (F(0),F(1,4),F(1,2),F(1)):
            result=analyze(case(z))
            self.assertEqual(result["verdict"],"UNRESOLVED")
            self.assertEqual(result["witnesses"],[])
        self.assertEqual(analyze(case(F(1,2)))["levels"][-1]["excess_lower"],"0")

    def test_slow(self):
        fixture=json.loads(Path(__file__).with_name('bernstein_example.json').read_text())
        self.assertEqual(fixture,case(F(3,4)))
        report=analyze(fixture)
        self.assertTrue(report["witnesses"])
        for row in report["levels"]:
            lo,hi=map(F,row['J'])
            self.assertTrue(0<lo<=F(1,64)<=hi)
        self.assertLessEqual(F(report['levels'][1]['J'][1]),F(report['levels'][0]['J'][1]))

    def test_interval(self):
        data=case(F(3,4))
        for level in data['levels']:
            level['rows'][0]=[[str(max(0,F(v)-F(1,10000))),str(F(v)+F(1,10000))]
                              for v in level['rows'][0]]
        self.assertTrue(analyze(data)['witnesses'])
        for level in data['levels']:
            level['rows'][0]=[[0,"1/2"] for _ in level['rows'][0]]
        self.assertEqual(analyze(data)['verdict'],'UNRESOLVED')

    def test_bad_thinning(self):
        data=case(F(3,4))
        data['levels'][1]['rows'][0]=atom(F(1,2),4)
        with self.assertRaisesRegex(ValueError,"thinning"):
            analyze(data)

    def test_thin(self):
        for n in range(2,10):
            for m in range(n):
                self.assertEqual(thin(list(map(interval,atom(F(3,5),n))),m),
                                 list(map(interval,atom(F(3,5),m))))

    def test_invalid_measure(self):
        for row in ([0,"1/5",0],[0,0,"1/3"],["1/16",0,"1/16"],[0.0,0,0]):
            data=case(F(1,2))
            data['levels']=data['levels'][:1]
            data['levels'][0]['rows'][0]=row
            with self.assertRaises(ValueError):
                analyze(data)

    def test_late_word(self):
        data=case(F(1,4))
        data['levels'][-1]['rows'].append(atom(F(3,4),4,2))
        report=analyze(data)
        self.assertTrue(report['witnesses'])
        self.assertTrue(all(w['word']==2 for w in report['witnesses']))

    def test_provenance(self):
        data=case(F(1,4))
        data['levels'][1]['context']=dict(data['context'],character='another')
        with self.assertRaises(ValueError):
            analyze(data)


if __name__=='__main__':unittest.main()
