import unittest
from unittest.mock import patch
from datetime import date
from published_prices import DATA,reports,prices,combined_reports

class PublishedReports(unittest.TestCase):
    def test_provenance_units_locations(self):
        self.assertEqual(len(DATA['records']),64)
        for r in DATA['records']:
            self.assertGreater(r['price'],0)
            self.assertFalse(r['is_predicted'])
            self.assertTrue(r['sourceUrl'].startswith('https://'))
            self.assertLessEqual(date.fromisoformat(r['date']),date(2026,10,5))
            self.assertAlmostEqual(r['price'],r['originalPrice']/(100 if r['originalUnit']=='INR/quintal' else 1))
            self.assertIn(r['market'],{m['name'] for m in DATA['markets']})
    def test_coconut_is_public_and_specific(self):
        with patch('price_imports.read_imports',return_value=[]):
            result=prices(None,'Coconut','Pollachi')
        self.assertEqual(result[0]['price'],47)
        self.assertEqual(result[0]['date'],'2026-09-30')
        self.assertEqual(reports('Wheat'),[])
    def test_private_override_and_variety_separation(self):
        row={**reports('Coconut')[0],'price':49,'sourceFile':'private.csv'}
        with patch('price_imports.read_imports',return_value=[row]):
            result=combined_reports(None,'Coconut')
        self.assertEqual(len(result),2)
        self.assertEqual(next(r for r in result if r['market']==row['market'])['price'],49)

