import json
import unittest
from dataclasses import replace
from collections import Counter
import emotion_design as d
from study_cases import Case, EMOTIONS


class Controls(unittest.TestCase):
    def setUp(self):
        self.rows = [Case(str(i), str(i//60), str(i), {"full": {"utterance": "to the speaker? "+str(i)}},
                          "Which primary emotion would a reader attribute to the speaker?",
                          EMOTIONS, (1, 0, 0, 0, 2, 0, 0, 0)) for i in range(300)]

    def test_frozen(self):
        for arm in d.ARMS:
            self.assertEqual(len(d.arm_plan(self.rows, arm)), 140 if arm in d.SHORT else 300)
            for r, text, _ in d.design(self.rows, arm):
                self.assertEqual(json.loads(text.split("\n\n")[1]), r.views["full"])
                self.assertNotIn("passive-aggression", text)
        for row in self.rows:
            old = d.prompt("cei", row, "full")
            self.assertEqual(old, d.control_prompt(row, "repeat"))
            self.assertEqual(old.replace("speaker?", "listener?", 1), d.control_prompt(row, "listener"))
            self.assertEqual(old, d.control_prompt(row, "guide").replace(d.GUIDE, ""))

    def test_balanced(self):
        selected = d.rotations(self.rows)
        self.assertEqual(Counter(selected.values()), {k:20 for k in range(1,8)})
        self.assertEqual(d.rotations([replace(r, counts=(0,)*8) for r in reversed(self.rows)]), selected)
        self.assertEqual(set(d.arm_plan(self.rows,"repeat")),set(d.arm_plan(self.rows,"cei")).intersection(d.arm_plan(self.rows,"repeat")))

    def test_undo(self):
        x = [1,2,3,4,5,6,7,72]
        for s in range(1,8):
            self.assertEqual(d.decode("rotate",json.dumps(x[s:]+x[:s]),s),x)
        named = dict(reversed(list(zip(EMOTIONS,x))))
        self.assertEqual(d.decode("named",json.dumps(named)),x)
        self.assertIsNone(d.decode("named",json.dumps(named)[:-1]+',"anger":1}'))
        for v in (True, 1.0, 0, -1):
            self.assertIsNone(d.decode("named",json.dumps({**named,"anger":v})))
        self.assertIsNone(d.decode("named","[]"))
        self.assertIsNone(d.decode("rotate","[0]"))
