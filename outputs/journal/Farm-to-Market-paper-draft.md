# Farm to Market: A Multilingual Web Platform for Source-Attributed Agricultural Prices and Cost-Aware Market Planning

**Working manuscript — 6 October 2026.** Authors, affiliations, target journal, and journal formatting remain to be supplied. This is a system implementation paper draft, not a completed farmer evaluation study.

## Abstract

Agricultural sale planning requires farmers to interpret commodity prices alongside market locations, weather conditions, and their own costs. This paper presents Farm to Market, a browser-based platform that brings these tasks into a single multilingual workflow. A React and TypeScript frontend communicates with a Flask backend and PostgreSQL database. The interface supports English, Hindi, Tamil, Telugu, Kannada, and Malayalam, with contextual text assistance and browser-dependent voice input and output. Price records retain their reporting date, variety, original unit, and source. Public official reports are combined with account-scoped private uploads, while location links and weather forecasts support planning. An initial published snapshot contains 64 reports covering 17 of 44 selectable crops. Estimated proceeds are calculated from reported prices, farmer-entered harvest quantities, and recorded costs. Engineering checks support functional operation; no farmer usability study or financial impact evaluation has been conducted. The contribution is an implemented integration of source-attributed information and cost-aware planning, rather than a new forecasting algorithm. A comparative evaluation protocol is proposed to test whether the integrated workflow improves task completion and understanding.

**Keywords:** agricultural information systems; multilingual interfaces; mandi prices; market planning; data provenance; web applications.

## 1. Introduction

A quoted commodity price alone does not determine a farmer's expected return. Quantity, production expenditure, transport expense, reporting date, and commodity variety also affect the usefulness of a price observation. Farmers may additionally need weather information and directions before visiting a market. Farm to Market explores how these inputs can be presented together through a responsive website.

Existing agricultural platforms already address many of these needs. Therefore, the question considered here is not whether agricultural information can be delivered digitally, but whether an explicit, integrated price-to-proceeds workflow can support understandable planning. The proposed platform emphasizes six-language navigation, visible source attribution, private record imports, and a clear distinction between a reported price and a completed sale.

The implementation contributions are: (i) an integrated multilingual planning workflow; (ii) a price service combining dated public reports with private user records; and (iii) transparent calculations linking quantity and costs to estimated proceeds. These are implementation contributions. Unique market-wide capability or superiority over commercial platforms is not established.

## 2. Related Systems and Research

The eNAM mobile application documents nearby mandi discovery, commodity price lookup, and directions [1]. It is an important comparison for market navigation; its trading ecosystem extends beyond this project's planning records. DeHaat describes mandi rates, weather reports, crop advice, regional-language voice calls, expert consultation, and input/output services [2]. Its existing integration means that combining agricultural services alone cannot be claimed as novel.

TNAU Agritech provides crop production and agricultural marketing resources, with dedicated weather advisory pages [3,4]. Cropin describes farm digitization, geotagging, monitoring, and advisory functions [5]. Plantix focuses on image-based crop diagnosis and treatment guidance [6]. These systems overlap with parts of Farm to Market but also provide capabilities that the present implementation does not offer.

Research on interpretable produce price forecasting has used Agmarknet observations, collaborative filtering for sparse data, and models accompanied by explanatory historical observations [7]. Farm to Market does not implement that forecasting method. Its graphs represent reported observations, and missing future prices are not generated. Forecasting is a possible future research direction requiring sufficient historical data and independent validation.

| System | Documented focus | Comparison with Farm to Market |
|---|---|---|
| eNAM | Market access, prices, nearby mandis, directions | Related market workflow; actual trading is outside this project's implementation |
| DeHaat | Advisory, weather, mandi rates, regional voice, agricultural services | Closely related integrated services; no superiority claim is made |
| TNAU Agritech | Crop knowledge, marketing resources, weather advisories | A resource reference for crop information |
| Cropin | Farm digitization and monitoring | Related records and maps; advanced remote sensing is outside project scope |
| Plantix | Crop problem diagnosis from photographs | Adjacent farmer assistance; disease diagnosis is not implemented here |

This comparison uses provider documentation, not a controlled hands-on benchmark. An omitted feature must not be interpreted as evidence that a competing platform lacks it.

## 3. System Design

### 3.1 Architecture

The frontend uses React, TypeScript, and Vite. Flask exposes application endpoints for prices, reports, markets, weather, farm records, and account operations. PostgreSQL persists accounts and personal records. The deployed application uses Vercel and a hosted Neon PostgreSQL database. Recharts renders observed price histories; Leaflet and OpenStreetMap provide market visualization. External weather and geocoding services use Open-Meteo.

The information flow is:

`Official dated snapshot + authenticated private uploads → backend report service → prices, market cards, charts, and sale estimates`

`Farmer location or selected city → weather service → current conditions and forecast`

`Farmer quantity and recorded costs + selected reported market price → saved planning record → proceeds summary`

### 3.2 Multilingual Interaction

The six-language interface includes language selection during authentication. A help button opens text assistance, while browser speech recognition and synthesis provide optional voice interaction. Speech availability depends on browser support, permissions, and language resources. The deployed assistant provides basic task guidance; it is not a validated general-purpose agronomic expert or a deployed generative language model.

### 3.3 Price Provenance and Privacy

Each published observation retains crop, market, state, district, variety, date, source URL, original unit, and original value. Prices reported per quintal are normalized using:

`price_INR_per_kg = price_INR_per_quintal / 100`.

Private CSV, TSV, and XLSX imports are validated before persistence. Validation covers required fields, recognized crop names, dates, units, and valid price values. Account-scoped imports are combined with public reports within the owner's session. Matching private observations may override the corresponding public record for that owner. Other users do not receive the private file records. This design is not equivalent to an independent security audit.

### 3.4 Market and Weather Information

Market pins use saved approximate locations, including city-centre geocoding. Google Maps search and direction links support locating the actual market. The pins do not represent measured buyer demand, surveyed mandi entrances, or verified crop-health satellite analysis. Weather initially displays a clearly named Chennai location when no farm location exists; farmers can select another location. Forecasts are external service outputs, not project-trained predictions.

### 3.5 Cost-Aware Planning

For harvest quantity Q kilograms, observed price P rupees per kilogram, production cost C, and transport cost T, the implementation estimates:

`Gross revenue = Q × P`

`Net proceeds = Q × P − C − T`.

These estimates depend on farmer inputs and the selected observation. They do not guarantee a selling price or account automatically for grading, rejected produce, fees, spoilage, or negotiated discounts. A saved plan is not an executed sale or transport booking. Comparing markets by net proceeds is a useful research direction; automated optimal market selection is not claimed for the current implementation.

## 4. Data and Implementation Scope

The initial published dataset contains 62 observations from Maharashtra State Agricultural Marketing Board, dated 4–5 October 2026 [8], and two Coconut Development Board observations dated 30 September 2026 [9]. Together, these cover 17 crops and nine reporting locations. The application's catalog contains 44 selectable crops; therefore, snapshot coverage is 17/44, approximately 38.6%. This is catalog coverage, not national market coverage or model accuracy.

Supported snapshot crops are Apple, Brinjal, Cabbage, Carrot, Cauliflower, Coconut, Garlic, Ginger, Green Chilli, Groundnut, Okra, Onion, Orange, Papaya, Pomegranate, Potato, and Tomato. Reports preserve varieties rather than assuming every variety is interchangeable. A detailed price view separates market and variety groups. General market views select a representative available observation; they should not be interpreted as all-variety averages.

The bundled snapshot is updated manually. Reports older than seven days are flagged by an application rule; this threshold is not an empirically validated freshness standard. Unsupported crop selections show missing-data guidance and official resource links. No invented price fills a coverage gap. Personal farm and sale data remain empty until a farmer supplies them.

## 5. Functional Verification

Recorded engineering checks include frontend type checking, translation-key completeness, price parsing checks, public snapshot consistency checks, a production build, and public API smoke checks. Production price queries returned the two published Coconut observations, market queries exposed catalog and reporting locations, and the Chennai weather request returned a six-day forecast. Snapshot tests checked positive prices, valid source attribution, unit conversion, market registration, and owner-specific override behavior.

These checks establish limited functional evidence for the exercised paths. They do not establish exhaustive backend correctness, load capacity, universal browser voice support, clinical or agronomic safety, or farmer usability. No measured response-time distribution, price-forecast accuracy, adoption rate, or improvement in farmer income is available. Such results must not be inserted into the manuscript without collecting evidence.

## 6. Proposed Farmer Evaluation

The principal hypothesis is that presenting source-attributed prices, locations, weather, and costs in one workflow can reduce the effort required to prepare a sale plan. This remains untested.

A future study should recruit consenting farmers with relevant language and device backgrounds. Sample size should be selected before data collection using feasibility constraints and an appropriate power analysis. Tasks should include locating a dated crop report, identifying its source and unit, finding a market, checking local weather, and preparing a proceeds estimate using provided quantities and costs.

Use counterbalanced task order when comparing Farm to Market with an appropriate existing platform or a multi-site baseline. Comparisons must use matched information and equivalent tasks; a platform that does not support a task should not be assigned a fabricated failure score. Record completion rate, task time, errors, comprehension of report dates and units, and perceived usability. Voice tasks should separately record browser and language availability. Report actual participant counts, missing observations, uncertainty, and limitations. Obtain any required institutional ethics review before recruitment.

Useful software experiments include account-isolation checks, malformed-file rejection, repeated-import behavior, price-to-unit conversion, location changes, mobile keyboard navigation, and empty-data recovery. Performance tests should report hardware, network, deployment configuration, request mix, and measurement dates.

## 7. Limitations and Future Work

The main limitations are incomplete crop coverage, manually updated price snapshots, approximate market coordinates, basic assistant behavior, browser-dependent speech support, and the absence of farmer evaluation. Actual trading, verified buyer demand, disease diagnosis, automated remote-sensing analysis, and validated future price prediction are not implemented.

Priority improvements are authorized regularly updated price ingestion, broader dated coverage, accurate market location metadata, accessibility testing across languages and devices, and controlled usability evaluation. Additional cost categories and sensitivity analysis could make sale estimates more informative. Any future forecasting model requires a chronological train/test split, comparison with simple baselines, and reporting of uncertainty and errors.

## 8. Conclusion

Farm to Market implements a multilingual web workflow connecting source-attributed agricultural price reports with market navigation, weather information, private records, and cost-aware sale planning. Its present contribution is the integration and transparent presentation of these functions. The current implementation does not establish superiority over established agricultural platforms. A farmer study and wider maintained data coverage are necessary to determine practical benefits and support stronger publication claims.

## References

Provider pages document advertised capabilities; they are not independent performance evaluations. Source observations should be archived with permission where needed because live pages may change.

1. National Agriculture Market. *eNAM Mobile Application User Guide*. https://enam.gov.in/web/docs/eNAMMobileApp.pdf
2. DeHaat. *Solution for Farmers*. https://agrevolution.in/solution-for-farmers
3. Tamil Nadu Agricultural University. *Agritech Portal*. https://www.agritech.tnau.ac.in/
4. Tamil Nadu Agricultural University. *National Agro Meteorological Advisory Service*. https://agritech.tnau.ac.in/agrometeorologicaladvisory/agro_meteorological_advisory_eng.html
5. Cropin. *Cropin Apps*. https://cropin.com/cropin-apps/
6. Plantix. *Crop Diagnosis and Treatments*. https://www.plantix.net/en/
7. *An Interpretable Produce Price Forecasting System for Small and Marginal Farmers in India using Collaborative Filtering and Adaptive Nearest Neighbors*. arXiv:1812.05173, 2018. https://arxiv.org/abs/1812.05173 — verify author list and final publication metadata before journal submission.
8. Maharashtra State Agricultural Marketing Board. *Daily Market Price Report*. https://www.msamb.com/Sakal.aspx — snapshot dated 4–5 October 2026, retained in project data.
9. Coconut Development Board. *Commodity Prices*. https://www.coconutboard.in/PriceAppScroll/commodity.aspx — Coconut observations dated 30 September 2026, retained in project data.

## Submission Checklist

- Supply author names, affiliations, correspondence details, and target journal template.
- Add a source-backed architecture figure and readable application screenshots.
- Complete farmer evaluation if making usability or comparative improvement claims.
- Verify all reference metadata and journal citation requirements.
- State funding, conflicts of interest, data availability, and applicable ethics details accurately.
- Preserve dated data provenance and the exact software version used for evaluation.
