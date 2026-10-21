Published data available to every account

The app includes 62 price reports from Maharashtra State Agricultural Marketing Board dated 4–5 October 2026, plus two Coconut Development Board reports dated 30 September 2026. These cover 17 of the 44 supported crops. Remaining crops have no verified price in this snapshot and must not be assigned invented prices.

Sources:
- https://www.msamb.com/Sakal.aspx
- https://www.coconutboard.in/PriceAppScroll/commodity.aspx

Backend published_reports.json retains original price, unit, market, variety, report date and source URL. MSAMB prices were converted from INR/quintal to INR/kg. The source's general reported rate was used without creating future predictions. Coconut prices already use INR/kg. Older reports are marked after seven days. This snapshot does not update automatically.

Public reports are available through /price-reports and /prices. Private uploaded reports are merged only within their owner's session. The /price-imports endpoint remains private. Markets, dashboard and sale-plan calculations share the published price service.

Market locations use Open-Meteo geocoding city centres, not surveyed APMC entrances. Google Maps search and direction links let the farmer locate the actual market. These areas do not represent measured buyer demand. Market risks are not verified scientific ratings.

TNAU Agritech and horticulture guides are linked for crop information. Weather defaults visibly to Chennai until the farmer chooses another city or supplies their farm location. Proceeds require a farmer's real harvest quantity, production costs and a saved market plan. No personal farm or sale records are seeded.
