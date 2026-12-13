"""Check the TelNova v0.4 invoice lines (aggregates only, no records printed).
Usage: python check_invoices.py telnova-v0.4-invoice-lines.parquet [telnova-v0.4-customers.parquet]
Reports the row count, the columns, and counts of identifier-like text in the description and invoice
number. With the customer table given, also the number of invoice customer ids that do not exist there."""
import sys, json, re, duckdb
p = sys.argv[1]; customers = sys.argv[2] if len(sys.argv) > 2 else None
c = duckdb.connect(); c.execute('set enable_progress_bar=false')
out = {'duckdb': duckdb.__version__}
out['columns'] = [r[0] for r in c.execute('select * from read_parquet(?) limit 0', [p]).description]
out['rows'] = c.execute('select count(*) from read_parquet(?)', [p]).fetchone()[0]
q = r"""select count(distinct omschrijving),
  count(*) filter (where regexp_matches(omschrijving, '\d{9,}')),
  count(*) filter (where regexp_matches(omschrijving, '0\d{1,2}-?\d{7,8}')),
  count(*) filter (where regexp_matches(omschrijving, '[A-Z]{2}\d{2} ?[A-Z]{4}')),
  count(*) filter (where omschrijving like '%@%'),
  count(*) filter (where regexp_matches(omschrijving, '\d{4} ?[A-Z]{2}\b')),
  max(length(omschrijving)),
  count(*) filter (where not regexp_full_match(factuur_nummer, 'TN-\d{4}-\d{9}'))
  from read_parquet(?)"""
keys = ['distinct_descriptions', 'descriptions_with_9plus_digits', 'phone_like', 'iban_like', 'email_like', 'postcode_like', 'max_description_length', 'invoice_numbers_off_pattern']
out.update(dict(zip(keys, c.execute(q, [p]).fetchone())))
descr = [r[0] for r in c.execute('select distinct omschrijving from read_parquet(?)', [p]).fetchall()]
out['description_templates_after_masking_digits'] = len({re.sub(r'\d+', '#', d) for d in descr})
if customers:
    out['invoice_customer_ids_not_in_customers'] = c.execute('select count(*) from (select distinct customer_id from read_parquet(?)) f anti join read_parquet(?) k using (customer_id)', [p, customers]).fetchone()[0]
print(json.dumps(out, indent=1))
