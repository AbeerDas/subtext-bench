"""Independent invariants on the scorer and challenge selection."""
import unittest
from statistics import fmean

import contrast
import grade
from study_cases import Case


def fixture(i, answer):
    return Case(str(i), "group", str(i // 2), {"full": {"X": str(i), "Y": "same",
                "context": "setting"}}, "Question?", ("yes","no"), answer)


class Tests(unittest.TestCase):
    def test_hand_loss(self):
        self.assertAlmostEqual(grade.loss([.8,.2],[4,1]), .32)
        self.assertAlmostEqual(grade.loss([1,0],[4,1]), .4)
        self.assertEqual(grade.loss(None,[4,1]), 2.)
        self.assertEqual(grade.loss([.5,.5],[3,0]), .5)
        with self.assertRaises(ValueError):
            grade.loss([.1,.8], [4,1])

    def test_positive_negative_constant(self):
        rows = [fixture(0,(3,0)), fixture(1,(0,3))]
        correct = {"0":[1,0],"1":[0,1]}
        flat = {"0":[.5,.5],"1":[.5,.5]}
        for ps, gain in [(correct,2), (flat,0), ({"0":[0,1],"1":[1,0]},-2)]:
            self.assertEqual(grade.pair_check(rows,ps)["swap"],gain)
        self.assertEqual(grade.pair_check(rows,correct)["pool"],.5)
        r = grade.analyze("pairs",rows,dict(full=correct,answer=flat),100)
        self.assertEqual(r["interval"],[-.5,-.5])
        self.assertEqual(r["paired"]["both_reversed"],1)
        self.assertEqual(grade.pair_check(rows,dict(correct, **{"0":None}))["complete"],0)
        with self.assertRaises(ValueError):
            grade.analyze("pairs",rows,{"full":{}},100)

    def test_invalid_and_ties(self):
        rows=[fixture(0,(2,2)),fixture(1,(1,3))]
        r=grade.analyze("csc",rows,{"full":{"0":None,"1":[.25,.75]}})
        self.assertEqual(r["sarcasm"]["ties"],1)
        self.assertEqual(r["sarcasm"]["overcall"],.25)
        self.assertEqual(r["views"]["full"]["loss"],1.1875)
        self.assertIsNone(grade.top([.5,.5]))
        self.assertEqual(grade.top([.1,.9]),1)

    def test_no_screen_reuse(self):
        rows=[{"id":str(i),"context":"here","question-X":"q"+str(i),
               "canquestion-X":"","answer-Y":"a"+str(i//2)} for i in range(4)]
        def votes(i, held):
            v=[held]*5
            for j in contrast.vote_order(str(i))[:2]:
                v[j]="No" if i==1 else "Yes"
            return v
        for held in ("Yes","No","Unsure"):
            panels=[votes(i,held) for i in range(4)]
            pairs=contrast.select(rows,panels,set())
            self.assertEqual(pairs,[("shift",0,1),("stable",2,3)])
            for c in contrast.materialize(rows,panels,pairs):
                self.assertEqual(c.counts[c.options.index(held)],3)
                self.assertEqual(sum(c.counts),3)
        self.assertIsNone(contrast.screen("a", ["Yes"]*4))
