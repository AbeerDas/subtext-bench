"""Aggregate-only regression checks. No private data or provider needed."""
import json
from pathlib import Path
import tomllib
import unittest

import diagnostics
import report


class PublishedSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((report.HERE/'results/pilot.json').read_text())
        cls.tasks = cls.data["tasks"]

    def test_public_denominators(self):
        spec = tomllib.loads((report.HERE/'study.toml').read_text())
        for key, task in self.tasks.items():
            self.assertEqual(task['rows'], spec['tasks'][key]['cases'])
            self.assertEqual(len(task['direct']),4)
            for result in task['direct'].values():
                self.assertEqual(result['run']['returned'],task['prompts'])
                self.assertEqual(result['views']['full']['n'],task['rows'])
                for v in result['views'].values():
                    self.assertAlmostEqual(v['loss'],
                        (v['valid_only']*(v['n']-v['invalid'])+2*v['invalid'])/v['n'],6)
                if 'interval' in result:
                    self.assertLessEqual(result['interval'][0], result['delta'])
                    self.assertLessEqual(result['delta'], result['interval'][1])
        main=[self.tasks[name] for name in ('pairs','contrast','cei','csc')]
        self.assertEqual(sum(t['rows'] for t in main),956)
        self.assertEqual(sum(t['votes'] for t in main),3524)

    def test_claims(self):
        for r in self.tasks['pairs']['direct'].values():
            self.assertLess(r['delta'],0)
            self.assertLess(r['paired']['pool'],0)
            self.assertGreater(r['paired']['swap'],0)
        for r in self.tasks['contrast']['direct'].values():
            self.assertLess(r['by_screen']['shift']['both_reversed'],23)
            self.assertGreater(r['by_screen']['shift']['pool'],0)
            self.assertLess(r['by_screen']['stable']['pool'],0)
        for r in self.tasks['cei']['direct'].values():
            self.assertGreater(r['views']['full']['valid_only'],.875)
            self.assertGreater(r['confidence']['predicted'],r['confidence']['observed'])
        for r in self.tasks['csc']['direct'].values():
            self.assertEqual(r['sarcasm']['ties'],71)
        self.assertEqual(len(self.tasks['csc']['local']),2)
        self.assertEqual(sum(t['returned'] for t in self.data['totals'].values()),7776)
        self.assertEqual(sum(t['attempted'] for t in self.data['totals'].values()),7785)

    def test_render(self):
        html=report.render(self.data)
        self.assertNotIn('/*AGGREGATES*/',html)
        self.assertNotIn('fetch(',html)
        self.assertNotIn('<script src=',html)
        self.assertNotIn('/Users/',html)
        self.assertIn('46 pairs',html)
        self.assertEqual(len(self.data['example']),6)

    def test_fictional_schema(self):
        good=[75,5,10,10,25,70,5,10,80,10]
        self.assertEqual(diagnostics.parse_cake(json.dumps(good))['willingness'],[25,70,5])
        for bad in (good[:-1], [str(v) for v in good], [True]+good[1:], good+[0], good[::-1]):
            self.assertIsNone(diagnostics.parse_cake(json.dumps(bad)))
