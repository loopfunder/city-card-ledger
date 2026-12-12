"""Rebuild the seven anonymous Austin evidence CSVs, Python 3.9+.

Usage: python3 reproduce/austin.py new-directory
Optional second parameter: saved six-column city CSV matching the digest.
"""
import csv
import hashlib
import io
import sys
import urllib.request
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

URL = ('https://data.austintexas.gov/resource/qtgj-aaqy.csv?'
       '$select=txn_number,doc_cd,doc_id,doc_actg_ln_no,purchase_date,item_total'
       '&$where=purchase_date%20%3E%3D%20%222026-08-13T00:00:00.000%22'
       '%20and%20purchase_date%20%3C%20%222026-11-11T00:00:00.000%22'
       '&$order=purchase_date,txn_number,doc_cd,doc_id,doc_actg_ln_no,item_total'
       '&$limit=50000')
DIGEST = 'e922e3182badf1b2b64febf4fab6ab68613aeef1fd2e68a4c096384e44d957f7'
BOUNDARIES = ['2026-08-13','2026-10-01','2026-10-08','2026-10-15','2026-10-22',
              '2026-10-29','2026-11-05','2026-11-11']

def rebuild(dst, data):
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise SystemExit('City export changed. Keep the published evidence and review the new release separately.')
    records = list(csv.DictReader(io.StringIO(data.decode('utf-8'))))
    dst.mkdir(exist_ok=True, parents=True)
    for i, (start, stop) in enumerate(zip(BOUNDARIES, BOUNDARIES[1:]), 1):
        by_bank = defaultdict(lambda: defaultdict(list))
        for row in records:
            if start <= row['purchase_date'][:10] < stop:
                key = (row['doc_cd'],row['doc_id'],row['doc_actg_ln_no'])
                cents = Decimal(row['item_total']) * 100
                if cents != int(cents):
                    raise ValueError('Fractional cent')
                by_bank[row['txn_number']][key].append(int(cents))
        # Local indices depend on nested amounts only. No original identifier survives.
        banks = sorted(sorted(sorted(v) for v in b.values()) for b in by_bank.values())
        with (dst / f'austin-d{i:03}.csv').open('w', encoding='utf-8', newline='') as out:
            write = csv.writer(out, lineterminator='\n').writerow
            write(['bank_group','line_group','amount_cents'])
            for bank_group, bank in enumerate(banks, 1):
                for line_group, amounts in enumerate(bank, 1):
                    for amount_cents in amounts:
                        write([bank_group,line_group,amount_cents])

if __name__ == '__main__':
    if len(sys.argv) == 3:
        raw = Path(sys.argv[2]).read_bytes()
    elif len(sys.argv) == 2:
        with urllib.request.urlopen(URL, timeout=90) as response:
            raw = response.read()
    else:
        raise SystemExit(__doc__)
    rebuild(Path(sys.argv[1]), raw)
