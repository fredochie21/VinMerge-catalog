# Source rights triage and five fitment exceptions — 2026-12-07

Source-level review only; never a legal approval, data import, or proof of exact applicability. Input: 63 research batches at b6b3a54. Counts below count profiles referencing the named publisher, distinct model IDs and distinct URLs within that group. Models overlap across groups.

| Source group | Profiles | Models | Terms review disposition |
|---|---:|---:|---|
| Swiss FEDRO / ASTRA | 524 | 404 | Its February 2026 TAS data newsletter expressly identifies the datasets as OGD available for free use with source credit. Conditional reuse basis identified. No Swiss approval-to-Kenya vehicle transfer; monthly updates can overwrite records, so snapshot digest and approval number remain mandatory. |
| Japan MLIT | 143 | 143 | Current ministry terms apply PDL 1.0 to covered content (commercial use allowed), subject to citation, disclosure of edits, third-party rights and other exceptions. Check each historical source file for overrides before approval. |
| French ADEME / UTAC | 54 | 54 | Current Car Labelling dataset indicates Open Licence 2.0; historical archive indicates Open Licence without an explicit version on the landing page. Confirm historical version and source-specific conditions. Preserve publisher, date and attribution. |
| UK DfT / DVLA | 27 | 27 | Dataset landing page states OGL v3 unless otherwise specified. Confirm the actual file and exceptions, including third-party rights; registration aggregates are not type approval or serial decoding. |
| US EPA / DOE FuelEconomy.gov | 193 | 193 | Developer downloads and integration are advertised, but website notice limits certain documents to noncommercial reuse. Hold commercial redistribution of dataset until dataset-specific rights basis clarified; do not import manufacturer photos. |

The first three groups touch 484 distinct model IDs (not the sum of group counts); this is source-policy triage, not 484 cleared models. All five touch 565 distinct IDs, including groups on hold. Rights and record accuracy are independent.

Sources checked:
- FEDRO terms: https://opendata.astra.admin.ch/ivzod/5000-Newsletter/2026_1/Newsletter_Fahrzeugdaten_1_2026_EN.pdf — page 2, general information about type approval data products.
- MLIT terms: https://www.mlit.go.jp/page/kanbo01_hy_003776.html — using website content; https://www.digital.go.jp/en/resources/open_data/public_data_license_v1.0 — Japanese government PDL 1.0.
- ADEME current: https://www.data.gouv.fr/datasets/ademe-car-labelling ; historical: https://www.data.gouv.fr/datasets/emissions-de-co2-et-de-polluants-des-vehicules-commercialises-en-france ; https://www.etalab.gouv.fr/wp-content/uploads/2018/11/open-licence.pdf (indexed terms, direct open failed).
- UK landing: https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files — footer; direct OGL text fetch failed.
- US: https://www.fueleconomy.gov/feg/download.shtml ; https://www.fueleconomy.gov/feg/ws/ ; https://www.fueleconomy.gov/feg/ORNL-disclaimer.htm. No assumption that government publication alone establishes unrestricted commercial reuse.

## Fitment exceptions: five Power HMD catalogue references

All five existing rows are deliberately null in the manufacturer and OE fields. Do not copy distributor references directly into either field.

| Canonical model | Reference investigated | Review outcome |
|---|---|---|
| JAC_T6 | 1109130P3030 | AZUMI A80078 and JS A8113 published component application, HFC1037DKV 2.0 L 4DB2-1D1 from Jan 2018; both report 300 x 233 x 45 mm and JAC references 1109130P3030 / 1109130P3040. Do not infer same end date as distributor, exact installed part, or that both supplier catalogues are independent. |
| JAC_T8 | 1109130P3030 | Same supplier listings, 2.0 L HFC4DB21D1 from Aug 2018. T8 Pro HFC4DB2-2E separately listed. Distinct configuration and exact date/market still required. |
| GAC_GS4 | 10110442010100 | Mancando catalogue also reports the reference among a broad multi-model oil-filter row. No sufficiently narrow OEM application; keep HOLD. |
| CHERY_TIGGO_2 | B14-1117110 | MotorTec supplier identifies reference as fuel filter and names Tiggo 2; Shindary names Tiggo 2 Pro list. Exact engine, configuration and OEM EPC not confirmed; do not collapse these variants. |
| CHANGAN_HUNTER | 8119030-BU02 | Original distributor row reappeared; no independent authoritative application located. Remains unresolved. |

Sources:
- AZUMI https://azfilter.jp/catalogue/110650743
- JS Filters https://www.jsfilter.jp/catalogue/filter/110650741/A8113
- Mancando https://www.mancando.cn/EN/images/Product%20Catalogue_Oil%20Filter.pdf#page=464
- MotorTec https://www.motortec.com.cn/product/B14-1117110-Auto-Spare-Parts-Fuel-Filter-for-Chery-Tiggo-2-Pro-Car-Auto-Parts-1966.html
- Shindary https://www.shindary.com/news/shindary-productsspare-parts-numbers-for-chery-tiggo2-pro.html
- Original Power HMD https://benitomo.com/wp-content/uploads/2025/01/CATALOGO-DE-REPUESTO-AUTOS-CHINOS.pdf

Two tighter supplier application candidates found, two additional loose references corroborated, one unresolved. All five retain HOLD for exact vehicle, OEM part/supersession and commercial rights review. No modification to existing evidence records.
