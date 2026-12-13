"""TelNova v0.4: v0.3 with BSN, IBAN, phone and IMEI made provably invalid and e-mail on reserved domains. All other values unchanged.
Usage: python make_v04.py telnova_customers_v03.parquet telnova_customers_v04.parquet
- bsn: last digit adjusted so the number fails the 11-test (elfproef); a number that fails it cannot be a BSN.
- iban: 'NL00 TEST' + the original 13 trailing characters, or 'NL01 TEST' where 00 would happen to pass mod 97. Check digits 00 and 01
  are never issued, TEST is no Dutch bank code, and every value fails the mod-97 check.
- telefoon: 'TEST-' + number + '0': marked, and 11 digits, which no Dutch number has.
- email: domains on reserved names only (RFC 2606 / RFC 6761): example.com stays, example.nl -> example.net,
  voorbeeld.nl -> voorbeeld.test, test.nl -> mail.test. The local part is unchanged.
- toestel_imei: the first two digits set to 00 (the reporting-body code reserved for test IMEIs), and where the
  Luhn check would then pass, the last digit +1, so no value passes the IMEI check digit.
The output is deterministic for DuckDB 2.0.1 with these settings: run twice, compare SHA-256.
"""
import sys, duckdb
src, dst = sys.argv[1], sys.argv[2]
c = duckdb.connect(); c.execute('set enable_progress_bar=false'); c.execute('set threads=4'); c.execute('set preserve_insertion_order=true')
assert duckdb.__version__ == '2.0.1'
cols = [r[0] for r in c.execute('select * from read_parquet(?) limit 0', [src]).description]
d = lambda col, i: f"(substr({col},{i},1)::int)"
elf = '+'.join(f"{w}*{d('bsn',i+1)}" for i, w in enumerate([9,8,7,6,5,4,3,2])) + f"-{d('bsn',9)}"
bsn = f"case when ({elf})%11=0 then substr(bsn,1,8)||(({d('bsn',9)}+1)%10)::varchar else bsn end"
# Luhn over 15 digits: from the right, every second digit doubled
luhn_terms = []
for k in range(15):
    pos = 15 - k
    x = d('toestel_imei', pos)
    luhn_terms.append(x if k % 2 == 0 else f"(case when {x}*2>9 then {x}*2-9 else {x}*2 end)")
luhn = '+'.join(luhn_terms)
imei0 = "('00'||substr(toestel_imei,3))"
luhn = luhn.replace('toestel_imei', imei0)
imei = f"case when toestel_imei is null then null when ({luhn})%10=0 then substr({imei0},1,14)||(({d(imei0,15)}+1)%10)::varchar else {imei0} end"
email = ("case split_part(email,'@',2) when 'example.com' then email when 'example.nl' then split_part(email,'@',1)||'@example.net' "
         "when 'voorbeeld.nl' then split_part(email,'@',1)||'@voorbeeld.test' when 'test.nl' then split_part(email,'@',1)||'@mail.test' end")
acct = "replace(substr(iban,10),' ','')"
iban = f"case when ('29142829'||{acct}||'232100')::hugeint % 97 = 1 then 'NL01 TEST' else 'NL00 TEST' end||substr(iban,10)"
expr = {'bsn': bsn, 'iban': iban, 'telefoon': "'TEST-'||telefoon||'0'", 'toestel_imei': imei, 'email': email}
select = ','.join(f"{expr[x]} as {x}" if x in expr else x for x in cols)
c.execute(f"copy (select {select} from read_parquet(?) order by customer_id) to '{dst}' (format parquet, compression zstd, row_group_size 122880)", [src])
print('written', dst)
