# Messe Düsseldorf exhibitor scraper (Python): MEDICA, COMPAMED, K, interpack, ProWein exhibitor lists as JSON / CSV

Get the exhibitor list of a Messe Düsseldorf trade fair (MEDICA, COMPAMED, K, interpack, ProWein, wire, Tube, EuroShop, A+A, glasstec, REHACARE, Valve World Expo, boot) as clean rows with company name, e-mail, phone, website, street address, country, hall and stand, using Python and the [Messe Düsseldorf Exhibitor List Scraper](https://apify.com/rel8ble/messe-duesseldorf-exhibitors-scraper) on Apify. Plain HTTP, no browser, no login.

> Disclosure: I built this actor; it's a paid tool on Apify (new Apify accounts get free monthly credit to try it).

## Quick start

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>
python example.py medica --countries DE KR --email-only
python example.py k interpack --keyword extrusion --limit 0
python example.py --from-json sample.json      # offline demo on 20 real MEDICA 2026 rows
```

## Python

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("rel8ble/messe-duesseldorf-exhibitors-scraper").call(run_input={
    "fairs": ["aplusa"],                # A+A; also medica, compamed, k, interpack, prowein, wire, tube ...
    "countries": ["DE", "AT"],          # names or ISO codes
    "tags": ["Manufacturer"],
    "maxResultsPerFair": 0,             # 0 = the whole list
    "withEmailOnly": True,
})
for e in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(e["hallStand"], "|", e["companyName"], "|", e["country"], "|", e["email"])
```

## Node

```javascript
import { ApifyClient } from 'apify-client';
const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/messe-duesseldorf-exhibitors-scraper').call({
    fairs: ['medica'], keyword: 'catheter', maxResultsPerFair: 0, withEmailOnly: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'exhibitors');
```

## Input

| field | what it does |
|---|---|
| `fairs` | fair names (`medica`, `compamed`, `k`, `interpack`, `components`, `prowein`, `wire`, `tube`, `euroshop`, `eurocis`, `aplusa`, `glasstec`, `rehacare`, `valveworld`, `boot`, `caravansalon`, `beauty`), a fair website, or exhibitor profile URLs |
| `maxResultsPerFair` | rows per fair, default 20, `0` = everything |
| `keyword` | the fair's own search (company, products, categories), e.g. `catheter`, `extrusion`, `riesling` |
| `countries` | country names or ISO codes, checked before profiles are read |
| `tags` | exhibitor types: `Manufacturer`, `Distributor`, `Service`, `OEM` |
| `includeDetails` | read each profile for e-mail, phone, website, address, categories (default `true`); `false` = directory only, much faster |
| `includeSisterFairs` | keep the sister fair on shared directories (MEDICA + COMPAMED, wire + Tube, interpack + components) |
| `withEmailOnly` / `withPhoneOnly` / `withWebsiteOnly` | keep only exhibitors that publish that contact |
| `language` | `en` or `de` |

## Output (one real row, MEDICA 2026, trimmed)

```json
{
  "fair": "MEDICA",
  "event": "MEDICA 2026",
  "companyName": "3R LifeScience GmbH",
  "email": "info@3r-lifescience.com",
  "phone": "+49 30 93628123",
  "website": "https://www.3r-lifescience.com",
  "street": "Dahmestr. 16",
  "postalCode": "12527",
  "city": "Berlin",
  "country": "Germany",
  "countryCode": "DE",
  "hallStand": "Hall 15 / E24",
  "categories": [
    "Digital Medicine, Data & Artificial Intelligence > Artificial intelligence > Operational AI (processes, capacity, logistics)",
    "Healthcare Infrastructure, Manufacturing & Quality > Regulatory, quality & market access"
  ],
  "coExhibitorOf": "Berlin Partner für Wirtschaft und Technologie GmbH",
  "exhibitorId": "medica2026.3081413",
  "profileUrl": "https://www.medica-tradefair.com/vis/v1/en/exhprofiles/P9AyJKzMSXWYWaom38xtuw"
}
```

`example.py` on the bundled `sample.json` (20 real rows from the 1 Nov 2026 cloud run with the default input; personal-looking e-mail addresses are redacted in this repo, the actor returns them as published):

```
20 exhibitors, 19 with e-mail, 7 tagged Manufacturer -> exhibitors.csv
Top countries:
     5  Germany
     3  Korea, Republic
     2  Türkiye
     2  Italy
     2  United Kingdom of Great Britain and Northern Ireland
5 exhibit on a shared stand (pavilion or association):
     1  Berlin Partner für Wirtschaft und Technologie GmbH
     1  Innovative Gesundheitstechnologie Rheinland-Pfalz
     1  GAMBICA Association Ltd
Stand-visit plan by hall:
  Hall 1     5  B15 77 Elektronika Kft., D11 3DHISTECH Ltd., E33 3DBioFibR Inc. (+2 more)
  Hall 3     1  E80 32bit Gesundheitskollektiv MVZ GmbH
  Hall 4     1  D04 6th International Sports Pharmacy Symposium
  Hall 6     2  B24 3Teks Tekstil Gida Ithalat Ihracat San. Tic. Ltd. Sti., D08 A.d.M. srl
  Hall 7a    2  C09-3 21 Century Medical Co., Ltd., E04-7 A. Legrand SAS
  Hall 10    3  E09 A-ZoneTech Co., LTD, E60 7S Medical International AG, F20-3 3B Scientific GmbH
  Hall 11    2  A68..A88 1st German Health Resilience Conference, D84 42 Technology Ltd.
  Hall 15    3  A33-1 2A GROUP SRL, D24 3L consumables A/S Goloo (a part of 3L), E24 3R LifeScience GmbH
  Hall 16    1  A50-3 a.cure CO.,LTD
```

Fill rates on those 20 rows: e-mail 95%, phone 100%, website 95%, street address 100%, hall / stand 100%, categories 85%. On 121 ProWein, K and wire rows (1 Nov 2026 build tests): e-mail 98%, phone 99%, website 98%.

## Ideas

- Pre-show outreach: every exhibitor in your product category, with hall and stand, before the doors open (`example.py` writes the CSV in walking order).
- Distributor and supplier search: component makers at COMPAMED, wire makers at wire, packaging machinery at interpack.
- Country pavilions: `coExhibitorOf` names the trade agency or association hosting a shared stand, so you can find whole national delegations (Korean, Italian, Turkish ...).
- Market mapping: exhibitor counts by country and type, edition by edition; join on `exhibitorId` or `website`.

## Price and limits

- $0.95 per 1,000 exhibitors with the full profile, no start fee; filtered rows, sister-fair rows and failed requests are not charged.
- Each fair shows its current or most recent edition (`event` says which).
- Directory-only runs are fast (MEDICA's 3,810 exhibitors in 11.9 seconds locally); with full profiles each exhibitor is one more request, so a whole MEDICA run takes tens of minutes.
- Contact-person names are never collected. Cold e-mail rules (GDPR, CAN-SPAM) still apply to how you use business contacts.
- Not affiliated with Messe Düsseldorf or any fair.

Store page: https://apify.com/rel8ble/messe-duesseldorf-exhibitors-scraper
Tutorial: https://dev.to/rel8ble/getting-trade-fair-exhibitor-lists-medica-k-prowein-as-json-with-python-df4
Sister repo: https://github.com/Rel8ble/messe-frankfurt-exhibitors-scraper-python

MIT licensed.

Need a custom scraper or a ready dataset? Hire me on Fiverr: https://www.fiverr.com/rel8ble
