# TelNova v0.4: a synthetic telecom customer database

**V-SEC by Emil Husstege** · [v-sec.nl](https://v-sec.nl) · [V-SEC on GitHub](https://github.com/Husstege/v-sec) · 13 December 2026

TelNova is a fictitious telecom provider. This release contains its full customer table and invoice history at the scale of a large national provider:

- **6,200,000 customers**, 58 columns each;
- **390,337,645 invoice lines**, 14 columns each, linked to the customers.

For V-SEC E56 and the E59 rehearsal you need **only the customer file**. Four fields have individual encrypted blocks. The other 54 columns share a fifth block. E55 used software credentials. E56 used two physical security keys. The full invoice history is optional and is outside these access tests.

## All data are synthetic

Every record was generated. No record describes a real customer.

- **Identifiers are unusable by design.** Every BSN fails the Dutch 11-test, so none is a valid citizen service number. Every IBAN has the bank code `TEST` and fails the mod-97 check. Every synthetic phone number carries a `TEST-` prefix and has 11 digits, with a non-dialable marker. E-mail addresses use reserved domains only (RFC 2606 and RFC 6761). Every IMEI starts with two zeroes and fails its check digit.
- **Names, street addresses, postcodes and cities are realistic.** A generated name, or a postcode with a house number, can by chance match a real person or address. The combinations are generated and say nothing about anyone.
- **Do not use these data to contact, identify or profile anyone.** Do not copy individual records into issues, prompts, chats or other tools. Report aggregates.

## Downloads

All files are in the GitHub release. Check every download against `SHA256SUMS.txt` before use.

| File | Rows | Bytes | SHA-256 |
|---|---:|---:|---|
| `telnova-v0.4-customers.parquet` | 6,200,000 | 493,402,598 | `2f756f940ff9ea17e0374d6d1698b0c2878fa565867a206a358365458fa036a7` |
| `telnova-v0.4-invoice-lines.parquet.part1` | | 1,572,864,000 | `dee521092e1d7a515199e40938be399934f7a42550b650f17f75b63266ab9a19` |
| `telnova-v0.4-invoice-lines.parquet.part2` | | 1,572,864,000 | `fed490a466603096981963dd8f3c1ecdd7bcd4ec6778c3c6d91db36211617758` |
| `telnova-v0.4-invoice-lines.parquet.part3` | | 1,190,065,291 | `1dcfe2d06391788549616dbf025faa269c837b1c6b309e1283667c3e36695b29` |
| `telnova-v0.4-invoice-lines.parquet` (after joining) | 390,337,645 | 4,335,793,291 | `f38d1fc683c43547d137cf07673cbf315ea0505c600e0fe9a19c080e8fd3a69c` |

The invoice table is split into three parts because GitHub Releases accepts files up to 2 GiB.

## Join and check the invoice parts

**Windows.** Put `join-invoice-parts.cmd`, `join-invoice-parts.ps1`, `SHA256SUMS.txt` and the downloaded files in one folder and double-click `join-invoice-parts.cmd`. The script checks the customer table and the three parts, joins the parts, checks the result and stops with a clear message if any hash differs. It uses Windows PowerShell, which is part of Windows; nothing is installed. You need about 9 GB of free space while joining.

**macOS and Linux.**

```
grep -v 'invoice-lines.parquet$' SHA256SUMS.txt | sha256sum -c -
cat telnova-v0.4-invoice-lines.parquet.part1 telnova-v0.4-invoice-lines.parquet.part2 telnova-v0.4-invoice-lines.parquet.part3 > telnova-v0.4-invoice-lines.parquet
sha256sum telnova-v0.4-invoice-lines.parquet
```

On macOS use `shasum -a 256` instead of `sha256sum`. The last hash must be `f38d1fc6…a69c` as above.

## Check the contents yourself

The scripts report aggregates only. The invoice scan can take several minutes.

Windows PowerShell

~~~
python -m venv venv
.\venv\Scripts\python.exe -m pip install duckdb==2.0.1
.\venv\Scripts\python.exe -I scripts\check_v04.py telnova-v0.4-customers.parquet
.\venv\Scripts\python.exe -I scripts\check_invoices.py telnova-v0.4-invoice-lines.parquet telnova-v0.4-customers.parquet
~~~

macOS and Linux

```
python -m venv venv
venv/bin/pip install duckdb==2.0.1
venv/bin/python -I scripts/check_v04.py telnova-v0.4-customers.parquet
venv/bin/python -I scripts/check_invoices.py telnova-v0.4-invoice-lines.parquet telnova-v0.4-customers.parquet
```

`check_v04.py` must report 6,200,000 rows, 6,200,000 consecutive ids from `00000001` to `06200000`, 58 columns, and 0 for every identifier count: valid BSNs, valid IBANs, unmarked phones, phones that are not 11 digits, e-mails outside reserved domains, IMEIs outside the test range and IMEIs that pass the check digit.

`check_invoices.py` must report 390,337,645 rows, 14 columns, 0 descriptions with nine or more digits or with a phone, IBAN, e-mail or postcode pattern, 0 invoice numbers off the pattern `TN-9999-999999999`, and 0 invoice customer ids that do not exist in the customer table.

## How v0.4 was made

TelNova v0.4 is derived from an earlier internal version, v0.3, which remains private as the historical research basis. `scripts/make_v04.py` is the exact program that made v0.4 from it, published for transparency. It changes five columns of the customer table and nothing else:

| Column | Change |
|---|---|
| `bsn` | last digit adjusted so the number fails the 11-test |
| `iban` | `NL00 TEST` + the original account digits, or `NL01 TEST` where 00 would pass; every value fails mod 97 |
| `telefoon` | `TEST-` + number + `0`: 11 digits |
| `email` | domain mapped to a reserved one (example.com, example.net, voorbeeld.test, mail.test); local part unchanged |
| `toestel_imei` | first two digits `00`, last digit adjusted so the check digit fails; empty values stay empty |

All other values, the row order and the column types are those of v0.3, so distributions and relations between columns are kept. The invoice lines are unchanged from v0.3; they hold no names, addresses or identifiers. With DuckDB 2.0.1 the generator is deterministic: two runs gave byte-identical output. Rebuilding needs v0.3; everyone else checks the properties of v0.4 directly with the scripts above.

## Columns

Column names are in Dutch, as in the original system. Amounts are in euros.

**Customers (58):** `bsn` citizen service number (invalid), `naam` name, `email`, `iban` (invalid), `telefoon` phone (marked), `postcode`, `straat` street, `huisnummer` house number, `stad` city, `postcode4` postcode digits, `woonplaats_id` and `woonplaats` place, `geslacht` gender, `stedelijkheid` urbanisation, `omgevingsadressendichtheid` address density, `inkomen_segment` income segment, `levensfase` life stage, `markt_segment` market segment, `customer_id` (8 digits), `klantsinds` customer since, `geboortedatum` date of birth; mobile subscription: `abonnement_mobiel_type`, `_maandbedrag` monthly fee, `_data_gb`, `_snelheid_mbps` speed, `_segment`, `_contractvorm` contract type, `_startdatum` start date, `_status`; device: `toestel_model`, `toestel_imei` (invalid), `toestel_lease_maandbedrag` lease fee, `toestel_restschuld` remaining debt, `toestel_merk` brand, `toestel_klasse` class, `toestel_contractduur_maanden` contract months; fixed subscription: `abonnement_vast_type`, `_maandbedrag`, `_snelheid_mbps`, `_segment`, `_contractvorm`, `_startdatum`, `_status`; usage and account: `tv_extra_pakket` TV package, `combivoordeel_actief` bundle discount, `data_verbruik_mb` data used, `belminuten` call minutes, `sms_aantal` SMS count, `internationaal_actief` international, `roaming_eu_afgelopen_30d` EU roaming in the last 30 days, `laatste_login_mytelnova` last login, `betaalmethode` payment method, `openstaand_bedrag` outstanding balance, `incassostatus` collection status, `mytelnova_app_actief` app active, `opzegreden` cancellation reason, `opzegdatum` cancellation date, `klanttevredenheid_nps` NPS score.

**Invoice lines (14):** `factuur_id`, `factuur_nummer` invoice number, `customer_id`, `factuur_datum` invoice date, `vervaldatum` due date, `periode_jaar` and `periode_maand` billing period, `regel_type` line type, `omschrijving` description, `aantal` quantity, `bedrag_excl_btw` and `bedrag_incl_btw` amount excluding and including VAT, `btw_percentage` VAT rate, `status_betaling` payment status.

## Licence and citation

- Data and documentation: Creative Commons Attribution 4.0 (CC BY 4.0), see `LICENSE-DATA.md`.
- Scripts: Apache License 2.0, see `LICENSE` and `NOTICE`.
- Attribution: **"TelNova v0.4, V-SEC by Emil Husstege"**, with a link to this repository or to https://v-sec.nl. See `CITATION.cff`.

TelNova is a fictitious company. Product names in the invoice descriptions are generic and refer to no real provider.

## Reference outputs

`results/check_v04.json` and `results/check_invoices.json` are the outputs of the two check scripts on the released files (DuckDB 2.0.1). Your output should be the same.
