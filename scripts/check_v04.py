"""Check TelNova v0.4 (aggregates only, no records printed). Optional second argument: v0.3, to show that only five columns changed.
Usage: python check_v04.py telnova_customers_v04.parquet [telnova_customers_v03.parquet]"""
import sys, json, re, duckdb
p = sys.argv[1]; old = sys.argv[2] if len(sys.argv) > 2 else None
c = duckdb.connect(); c.execute('set enable_progress_bar=false')
out = {}
cols = [r[0] for r in c.execute('select * from read_parquet(?) limit 0', [p]).description]
out['columns'] = len(cols)
out['rows'], out['distinct_ids'], out['first'], out['last'] = c.execute("select count(*), count(distinct customer_id), min(customer_id), max(customer_id) from read_parquet(?)", [p]).fetchone()
out['ids_consecutive'] = c.execute("select count(*) from (select customer_id, row_number() over (order by customer_id) n from read_parquet(?)) where customer_id <> printf('%08d', n)", [p]).fetchone()[0] == 0
def elf(b): return sum(int(x)*w for x, w in zip(b, [9,8,7,6,5,4,3,2,-1])) % 11 == 0
def mod97(i):
    i = i.replace(' ', ''); r = i[4:] + i[:4]; return int(''.join(str(int(ch, 36)) for ch in r)) % 97 == 1
def luhn(x):
    s = 0
    for k, ch in enumerate(reversed(x)):
        v = int(ch) * (2 if k % 2 else 1); s += v - 9 if v > 9 else v
    return s % 10 == 0
cnt = dict(email_not_reserved=0, imei_not_test_range=0, bsn_valid=0, bsn_not_9_digits=0, iban_valid=0, iban_not_test=0, phone_unmarked=0, phone_not_11_digits=0, imei_valid=0)
cur = c.execute('select bsn, iban, telefoon, toestel_imei, email from read_parquet(?)', [p])
RESERVED = ('example.com', 'example.net', 'example.org')
while rows := cur.fetchmany(200_000):
    for b, i, t, m, e in rows:
        dom = e.rsplit('@', 1)[-1]
        if not (dom in RESERVED or dom.endswith(('.example', '.test', '.invalid', '.localhost'))): cnt['email_not_reserved'] += 1
        if m is not None and not m.startswith('00'): cnt['imei_not_test_range'] += 1
        if not re.fullmatch(r'\d{9}', b): cnt['bsn_not_9_digits'] += 1
        elif elf(b): cnt['bsn_valid'] += 1
        if not re.fullmatch(r'NL0[01] TEST \d{4} \d{4} \d{2}', i): cnt['iban_not_test'] += 1
        if mod97(i): cnt['iban_valid'] += 1
        if not t.startswith('TEST-'): cnt['phone_unmarked'] += 1
        if len(re.sub(r'\D', '', t)) != 11: cnt['phone_not_11_digits'] += 1
        if m is not None and luhn(m): cnt['imei_valid'] += 1
out.update(cnt)
rest = [x for x in cols if x not in ('openstaand_bedrag', 'iban', 'naam', 'telefoon')]
out['max_bytes'] = dict(zip(['iban', 'telefoon', 'naam', 'openstaand_bedrag', 'email', 'restricted_json'], c.execute("select max(octet_length(encode(iban))), max(octet_length(encode(telefoon))), max(octet_length(encode(naam))), max(octet_length(encode(openstaand_bedrag::decimal(18,2)::varchar))), max(length(email)), max(octet_length(encode(json_array(" + ','.join(rest) + ")))) from read_parquet(?)", [p]).fetchone()))
out['kit_slots_bytes'] = dict(openstaand_bedrag=18, iban=26, naam=138, telefoon=18, restricted_json=674)
if old:
    other = [x for x in cols if x not in ('bsn', 'iban', 'telefoon', 'toestel_imei', 'email')]
    cond = ' or '.join(f'a.{x} is distinct from b.{x}' for x in other)
    out['compared_with_v03'] = dict(other_columns=len(other),
        rows_differing_outside_five_columns=c.execute(f'select count(*) from read_parquet(?) a join read_parquet(?) b using (customer_id) where {cond}', [p, old]).fetchone()[0],
        joined_rows=c.execute('select count(*) from read_parquet(?) a join read_parquet(?) b using (customer_id)', [p, old]).fetchone()[0],
        schema_equal=[(r[0], r[1]) for r in c.execute('describe select * from read_parquet(?)', [p]).fetchall()] == [(r[0], r[1]) for r in c.execute('describe select * from read_parquet(?)', [old]).fetchall()])
print(json.dumps(out, indent=1))
