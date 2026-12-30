import unittest
import app
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

class LabTests(unittest.TestCase):
    def test_comparison(self):
        for profile, expected in [('baseline',3),('improved',5)]:
            self.assertEqual(sum(app.detect(key,app.events(key),profile) for key in app.SCENARIOS),expected)
    def test_no_events(self):
        for key in app.SCENARIOS:
            self.assertFalse(app.detect(key, [], 'improved'))
    def test_history_and_exports(self):
        with TemporaryDirectory() as tmp, patch.object(app,'DB',Path(tmp)/'test.sqlite'):
            self.assertIn('enregistrée',app.view('/run',{'scenario':'all'},True)[2])
            self.assertEqual(len(json.loads(app.view('/export.json',{},False)[2])),10)
            self.assertEqual(len(app.view('/export.csv',{},False)[2].splitlines()),11)
    def test_rule_ignores_near_threshold_and_wrong_platform(self):
        batch = app.events('auth')
        self.assertFalse(app.detect('auth',batch[:-1],'improved'))
        wrong = [{**entry,'platform':'wrong'} for entry in batch]
        self.assertFalse(app.detect('auth',wrong,'improved'))
        self.assertTrue(app.detect('auth',batch,'improved'))

    def test_csv_escapes_spreadsheet_formula_prefix(self):
        self.assertIn("'=1+1",app.export([{'scenario':'=1+1'}],'csv')[1])

    def test_unknown_scenario(self):
        self.assertEqual(app.view('/run',{'scenario':'bad'},True)[0],404)
