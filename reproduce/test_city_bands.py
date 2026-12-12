"""Offline guards. Run from the directory containing city_bands.py."""
import unittest
from city_bands import group_denver, group_dc

def den(key, value, item):
    return dict(reference_number=key, transaction_amount=value, item_description=item,
                transaction_date='2025-04-08', payment_date='2025-05-30', merchant='Store',
                merchant_state='CO', purchase_type='PCard')

class TestBands(unittest.TestCase):
    def test_reference_groups_keep_sign_and_separate_equal_charges(self):
        rows=[den('X','5.25','A'),den('X','5.25','B'),den('Y','5.25','A'),den('Z','-0.40','C')]
        got=group_denver(rows)
        self.assertIsNotNone(got)
        self.assertEqual(got[0]['all_hundredths'],485)
        self.assertEqual(got[1]['once_hundredths'],525)
        self.assertEqual(got[1]['multiple_descriptions'],1)

    def test_conflicting_reference_amounts_fail(self):
        with self.assertRaises(ValueError):
            group_denver([den('X','12.00','A'),den('X','11.50','B')])

    def test_dc_group_keeps_all_observations(self):
        base=dict(AGENCY='Agency',TRANSACTION_DATE=1744084800000,VENDOR_NAME='Store',
                  VENDOR_STATE_PROVINCE='DC',MCC_DESCRIPTION='Services',TRANSACTION_AMOUNT=1.01)
        rows=[dict(base,OBJECTID=i) for i in range(3)]+[dict(base,OBJECTID=4,AGENCY='Other')]
        got=group_dc(rows)
        self.assertIsNotNone(got)
        self.assertEqual(got[0]['all_cents'],101)
        self.assertEqual(got[2]['all_cents'],303)
        self.assertEqual(got[2]['once_cents'],101)
