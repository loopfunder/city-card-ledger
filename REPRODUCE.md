# Austin purchasing card records

The seven cases use [City Purchasing Card Transactions](https://data.austintexas.gov/d/qtgj-aaqy) from the City of Austin, Austin Financial Services Department, retrieved December 11, 2026. The [portal terms](https://data.austintexas.gov/stories/s/ranj-cccq) prohibit attempts to identify or contact people represented in the data. The challenge uses local group numbers and signed cents only.

## Rebuild the anonymous CSVs

From the project root, use Python 3.9 or later with the standard library. This reads the same six-column city export linked in each case, checks its SHA-256 digest and writes the seven evidence files into a separate directory.

```sh
python3 reproduce/austin.py rebuilt
for f in evidence/austin-*.csv; do diff -u "$f" "rebuilt/${f##*/}"; done
```

The city can change its export. The build stops if the bytes differ. To replay an archived six-column export, pass its path after `rebuilt`. The expected SHA-256 is `e922e3182badf1b2b64febf4fab6ab68613aeef1fd2e68a4c096384e44d957f7`. Use the published evidence files to complete the challenge offline.

## Interpret the evidence

Purchase dates are inclusive. The first interval covers earlier purchases present in the release. It does not represent complete historical coverage. The remaining intervals start October 1 and end November 10. The [city release memo](https://services.austintexas.gov/edims/document.cfm?id=487144) explains the initial publication window and exclusions.

Each CSV preserves every accounting row in its interval. The [field definitions](https://data.austintexas.gov/api/views/qtgj-aaqy) explain that a bank transaction can have several detail lines.

* `bank_group` is a local index for a bank transaction number. It resets in each file.
* `line_group` is a local index within each bank group for the combination of city transaction type, city transaction ID and detail line number.
* `amount_cents` is the signed item total in US cents, converted with decimal arithmetic.

To assign anonymous indices, the script sorts signed amounts within each line key, sorts these lists within a bank group and then sorts bank groups by their nested lists. It preserves equal lists as separate groups when they came from different keys. Original identifiers do not appear in the evidence files.

The alternative count tests how much the result depends on the proposed line key. A repeated key alone cannot establish a duplicate payment. The export does not establish the signed amount that settled at the bank.


# Reproduce the eight Denver and DC checks

The snapshot is from December 11, 2026. Each CSV contains three aggregate bands. A band counts groups with one row, two rows or at least three rows. Use signed integer arithmetic. One-per-group sums are comparisons only. Neither method proves what settled.

## Run the extraction

Use Python 3.10 or later with the `requests` package. In the folder containing `city_bands.py`, run the following commands.

```sh
python3 -B -m unittest test_city_bands.py
python3 -B city_bands.py
```

The script reads public records into memory and writes only aggregates to `rebuilt-cities/`. For each file it prints the filename, the SHA-256 of its input slice and the SHA-256 of its generated CSV. Compare the first hash with the matching task source and the rebuilt CSV with the supplied evidence. A changed input hash calls for a review of source revisions before accepting any new result. Avoid posting any raw rows, names or free text.

The input hash covers the filtered rows in source ID order. The script serializes the array of row objects with Python `json.dumps(rows, sort_keys=True, separators=(',', ':'))` and hashes its UTF-8 bytes. This is a hash of the actual input rows. The linked catalog and field definition pages can change independently.

## Denver · d008 through d013

Download [Denver procurement transactions from Colorado](https://data.colorado.gov/d/66zf-qjdd), view 66zf-qjdd, as CSV in ascending numeric objectid order. The [city’s own field list](https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_ProcurementCard_2025/FeatureServer/68) documents source column types. The original CSV had 76,357 rows and SHA-256 `8044147af7f70362acebd50d37b1c37cb87a278a715200e523ca93fe0605b183`. Keep all CSV columns as text for hashing.

1. Keep exact `purchase_type` PCard and 2025 transaction dates. Check each reference has a consistent merchant, state, amount, transaction date and payment date across the file.
2. Select merchant state codes for the 50 US states and DC. Use the first ten characters of `transaction_date`. Split January through October into consecutive two-month windows, then use November 1–25 inclusive. These dates reflect the available file, which ends before year-end.
3. Within each window, group by `reference_number`. Use `transaction_amount` as a decimal and multiply by 100. The confusingly named `purchase_amount` holds category text. The file does not establish a currency.
4. Per band, count references, count rows and count references with more than one exact `item_description`. Sum all signed values, then sum one value per reference. Do not split references by department or remove credits.

## DC · d014 and d015

Use the [District’s purchase card table](https://maps2.dcgis.dc.gov/dcgis/rest/services/DCGIS_DATA/Public_Service_WebMercator/MapServer/50). Select April and May 2025 as separate transaction months. Fetch pages in ascending OBJECTID order with a maximum of 1,000 rows. Check the row count and unique ID count against a server count. Use OBJECTID plus the six fields below for hashing, with the original JSON value types.

1. Group on the exact values of AGENCY, TRANSACTION_DATE, TRANSACTION_AMOUNT, VENDOR_NAME, VENDOR_STATE_PROVINCE and MCC_DESCRIPTION. Retain all rows.
2. Within each band count combinations and rows. Convert signed amounts to integer cents. Sum every row and then one amount per combination.
3. Compare the two totals. OBJECTID identifies a published row. The source lacks a bank reference that would justify treating repeated combinations as duplicate charges.

When filtering Denver, compare only the first ten characters of transaction_date as calendar dates. The source includes a time-zone suffix. Filtering these strings against timestamp literals can shift boundaries by a day.
