"""Run with python scripts/test_fed_source_gate.py; no network required."""
from check_fed_liquidity import valid_source
d = "2026-12-09"
cases = [
 ("fed_assets","https://www.federalreserve.gov/releases/h41/data/FRB_h41_xml.zip",True),
 ("tga","https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance?filter=record_date:eq:2026-12-09&page[size]=50",True),
 ("rrp_overnight","https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate=2026-11-29&endDate=2026-12-09",True),
 ("rrp_overnight","https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate=2026-11-28&endDate=2026-12-09",False),
 ("tga","https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance?filter=record_date:eq:2026-12-08&page[size]=50",False),
 ("fed_assets","https://www.federalreserve.gov/releases/h41/current/",True),
 ("tga","https://www.federalreserve.gov/releases/h41/current/",True),
 ("fed_assets","https://fred.stlouisfed.org/graph/fredgraph.csv?id=WALCL",True),
 ("tga","https://fred.stlouisfed.org/graph/fredgraph.csv?id=WDTGAL",True),
 ("rrp_overnight","https://fred.stlouisfed.org/graph/fredgraph.csv?id=RRPONTSYD",True),
 ("rrp_overnight","https://markets.newyorkfed.org/api/rp/reverserepo/all/results/last/10.json",True),
 ("fed_assets","https://fred.stlouisfed.org/graph/fredgraph.csv?id=WALCL&id=WALCL",False),
 ("fed_assets","https://fred.stlouisfed.org/graph/fredgraph.csv?id=WDTGAL",False),
 ("fed_assets","https://user@www.federalreserve.gov/releases/h41/current/",False),
 ("fed_assets","https://www.federalreserve.gov:443/releases/h41/current/",False),
 ("tga","https://www.federalreserve.gov/releases/h41/current/#x",False),
 ("tga","https://www.federalreserve.gov.evil/releases/h41/current/",False),
]
for key,url,expected in cases:
 assert valid_source(key,url,d) is expected, (key,url)
print(str(len(cases))+"/17 official, legacy and hostile URL checks PASS")
