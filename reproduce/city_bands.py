"""Recompute aggregate evidence. Uses Python 3.10+ and requests. No raw data is written."""
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv
import io
import json

DENVER = 'https://data.colorado.gov/resource/66zf-qjdd.csv?$limit=100000&$order=objectid'
DC = 'https://maps2.dcgis.dc.gov/dcgis/rest/services/DCGIS_DATA/Public_Service_WebMercator/MapServer/50/query'
STATES = set(('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN '
              'MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC').split())
KEY = 'TRANSACTION_DATE,AGENCY,TRANSACTION_AMOUNT,VENDOR_NAME,VENDOR_STATE_PROVINCE,MCC_DESCRIPTION'.split(',')
PERIODS = [('01-01','02-28'),('03-01','04-30'),('05-01','06-30'),
           ('07-01','08-31'),('09-01','10-31'),('11-01','11-25')]


def bands(groups, denver):
    unit = 'hundredths' if denver else 'cents'
    col = 'transaction_amount' if denver else 'TRANSACTION_AMOUNT'
    result = []
    for size in ('1','2','3+'):
        row = dict(group_size=size, groups=0, rows=0)
        if denver:
            row['multiple_descriptions'] = 0
        row['all_'+unit] = row['once_'+unit] = 0
        result.append(row)
    for lines in groups.values():
        target = result[min(len(lines),3)-1]
        target['groups'] += 1
        target['rows'] += len(lines)
        if denver:
            target['multiple_descriptions'] += int(len({x['item_description'] for x in lines}) > 1)
        n = Decimal(str(lines[0][col])) * 100
        if not n.is_finite() or n != int(n):
            raise ValueError('Unexpected amount precision')
        target['all_'+unit] += int(n)*len(lines)
        target['once_'+unit] += int(n)
    return result


def group_denver(rows):
    groups = defaultdict(list)
    for r in rows:
        if not r['reference_number'].strip():
            raise ValueError('Missing reference')
        groups[r['reference_number']].append(r)
    for field in ('transaction_amount','merchant','merchant_state','transaction_date','payment_date','purchase_type'):
        if any(len({x[field] for x in g}) > 1 for g in groups.values()):
            raise ValueError('Conflicting '+field)
    return bands(groups,True)


def group_dc(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in KEY)].append(r)
    return bands(groups,False)


def create_files(denver, dc):
    output = {}
    for ix,(start,end) in enumerate(PERIODS,8):
        part = [r for r in denver if '2025-'+start <= r['transaction_date'][:10] <= '2025-'+end]
        output[f'denver-d{ix:03}.csv'] = (part,group_denver(part))
    for ix,m in enumerate((4,5),14):
        part = [r for r in dc if datetime.fromtimestamp(r['TRANSACTION_DATE']/1000,timezone.utc).month==m]
        output[f'dc-d{ix:03}.csv'] = (part,group_dc(part))
    if sum(len(rows) for rows,buckets in output.values()) != len(denver)+len(dc):
        raise ValueError('Rows outside date windows')
    directory = Path('rebuilt-cities')
    directory.mkdir(exist_ok=True)
    for name,(rows,buckets) in output.items():
        digest = sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        if any(b['groups']<10 for b in buckets):
            raise ValueError('Do not publish small groups')
        with (directory/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=buckets[0].keys(),lineterminator='\n')
            writer.writeheader()
            writer.writerows(buckets)
        print(name,digest,sha256((directory/name).read_bytes()).hexdigest())


def main():
    import requests
    def fetch(url, **params):
        r = requests.get(url,params=params,timeout=100)
        r.raise_for_status()
        return r
    data = fetch(DENVER).content
    print('Denver CSV',sha256(data).hexdigest())
    raw = list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
    if len(raw)>=100000 or len({x['objectid'] for x in raw})!=len(raw):
        raise ValueError('Check Denver pagination and row IDs')
    pcards=[r for r in raw if r['purchase_type']=='PCard' and r['transaction_date'][:4]=='2025']
    group_denver(pcards)  # Check references across periods and states before partitioning.
    denver = [r for r in pcards if r['merchant_state'] in STATES and r['transaction_date'][:10]<='2025-11-25']
    p = dict(where="TRANSACTION_DATE >= DATE '2025-04-01' AND TRANSACTION_DATE < DATE '2025-06-01'", f='json')
    count = fetch(DC, **p, returnCountOnly='true').json()['count']
    dc = []
    for start in range(0,count,1000):
        page = fetch(DC,**p,outFields='OBJECTID,'+','.join(KEY),orderByFields='OBJECTID',
                     resultRecordCount=1000,resultOffset=start,returnGeometry='false').json()
        dc.extend(r['attributes'] for r in page['features'])
    if len(dc)!=count or len({r['OBJECTID'] for r in dc})!=count:
        raise ValueError('Check DC pagination and row IDs')
    create_files(denver,dc)


if __name__ == '__main__':
    main()
