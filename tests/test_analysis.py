"""Run: python -m unittest discover -s tests -v (from project root)."""
import csv
import json
import sqlite3
import sys
import unittest
from decimal import Decimal
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'analysis'))
from analyze import clean_data, build_metrics, summarize, COLUMNS

class SalesAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv(ROOT/'data/source_dataset.csv')
        cls.clean=pd.read_csv(ROOT/'data/dataset.csv')
        cls.metrics=json.loads((ROOT/'analysis/metrics.json').read_text())

    def test_source_and_cleaned_preserve_every_value(self):
        pd.testing.assert_frame_equal(self.raw,self.clean)
        self.assertEqual(self.clean.shape,(500,10))

    def test_exact_decimal_controls_from_original_csv(self):
        with (ROOT/'data/source_dataset.csv').open() as f: rows=list(csv.DictReader(f))
        revenue=sum(Decimal(r['revenue']) for r in rows)
        target=sum(Decimal(r['target']) for r in rows)
        self.assertEqual(revenue,Decimal('112403305.67'))
        self.assertEqual(target,Decimal('112509362.47'))
        self.assertEqual(str(self.metrics['revenue']),str(revenue))
        self.assertEqual(sum(int(r['units_sold']) for r in rows),14570)
        self.assertTrue(all(Decimal(r['revenue'])==Decimal(r['unit_price'])*int(r['units_sold']) for r in rows))

    def test_cleaned_idempotence(self):
        pd.testing.assert_frame_equal(clean_data(self.clean),clean_data(clean_data(self.clean)))

    def test_no_missing_duplicate_or_invalid_values(self):
        self.assertFalse(self.clean.isna().any().any())
        self.assertEqual(int(self.clean.duplicated().sum()),0)
        self.assertTrue(self.clean.discount_pct.between(0,100).all())
        self.assertTrue(self.clean.sales_rep.str.fullmatch(r'REP\d+').all())

    def test_period_coverage_including_leap_day_and_partial_april(self):
        self.assertEqual(self.clean.date.min(),'2024-01-01')
        self.assertEqual(self.clean.date.max(),'2024-04-09')
        self.assertIn('2024-02-29',self.clean.date.tolist())
        self.assertEqual(self.clean.date.nunique(),100)
        m=pd.read_csv(ROOT/'analysis/summaries/monthly.csv')
        self.assertEqual(m.observed_days.tolist(),[31,29,31,9])
        self.assertEqual(m.partial_month.tolist(),[False,False,False,True])

    def test_aggregate_ratio_not_unweighted_average(self):
        sample=self.clean.iloc[:2].copy()
        sample['revenue']=[90.,10.];sample['target']=[100.,1.]
        metric=build_metrics(sample)
        self.assertAlmostEqual(metric['attainment_pct'],100*100/101)
        self.assertNotAlmostEqual(metric['attainment_pct'],(90+1000)/2)

    def test_zero_target_is_undefined_attainment(self):
        sample=self.clean.iloc[:3].copy();sample['target']=0.
        self.assertIsNone(build_metrics(sample)['attainment_pct'])
        self.assertTrue(all(x['attainment_pct'] is None for x in summarize(sample,'region')))

    def test_discount_does_not_change_canonical_revenue(self):
        sample=self.clean.copy();sample['discount_pct']=99.
        self.assertEqual(build_metrics(sample)['revenue'],self.metrics['revenue'])

    def test_group_totals_reconcile_in_every_slice(self):
        for key in ['region','category','sales_rep','product_id']:
            with self.subTest(dimension=key):
                rows=summarize(self.clean,key)
                self.assertAlmostEqual(sum(x['revenue'] for x in rows),self.metrics['revenue'],places=5)
                self.assertEqual(sum(x['records'] for x in rows),500)

    def test_preserve_many_category_and_many_region_relationships(self):
        self.assertEqual(int((self.clean.groupby('product_id').category.nunique()>1).sum()),49)
        self.assertEqual(int((self.clean.groupby('sales_rep').region.nunique()>1).sum()),20)

    def test_sql_matches_independent_source_controls_and_regions(self):
        with sqlite3.connect(ROOT/'sql/sales.db') as conn:
            self.assertEqual(conn.execute('select count(*),round(sum(revenue),2),round(sum(target),2),sum(units_sold) from sales').fetchone(),(500,112403305.67,112509362.47,14570))
            self.assertEqual(conn.execute('select count(*) from sales where abs(revenue-units_sold*unit_price)>0.005').fetchone()[0],0)
            for region,revenue in conn.execute('select region,revenue from region_performance'):
                self.assertAlmostEqual(revenue,self.clean.loc[self.clean.region.eq(region),'revenue'].sum(),places=5)

    def test_invalid_inputs_are_rejected(self):
        changes=[('date','2024-02-30'),('units_sold',1.5),('revenue',-1),('target',float('inf')),('discount_pct',101),('region','  '),('sales_rep','Jane Doe')]
        for col,value in changes:
            with self.subTest(col=col):
                sample=self.clean.copy();sample[col]=sample[col].astype(object);sample.loc[0,col]=value
                with self.assertRaises(ValueError): clean_data(sample)

    def test_missing_schema_and_empty_inputs_are_rejected(self):
        with self.assertRaises(ValueError): clean_data(self.clean.drop(columns='unit_price'))
        with self.assertRaises(ValueError): clean_data(self.clean.iloc[0:0])
        bad=self.clean.copy();bad.loc[0,'revenue']=None
        with self.assertRaises(ValueError): clean_data(bad)

    def test_dictionary_covers_all_columns_without_placeholders(self):
        with (ROOT/'data/data_dictionary.csv').open() as f:rows=list(csv.DictReader(f))
        self.assertEqual([r['column_name'] for r in rows],COLUMNS)
        self.assertTrue(all(len(r['description'])>0 and 'fill in' not in r['description'].lower() for r in rows))

    def test_chart_files_are_valid_high_resolution_images(self):
        from PIL import Image
        paths=list((ROOT/'analysis/charts').glob('*.png'))
        self.assertGreaterEqual(len(paths),6)
        for p in paths:
            with Image.open(p) as im:self.assertEqual(im.size,(1600,960));im.verify()

if __name__=='__main__': unittest.main(verbosity=2)
