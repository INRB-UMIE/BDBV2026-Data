# INSP situation reports (SitRep MVE) — health-zone outbreak indicators

Daily **case, death, contact-tracing, hospitalisation, point-of-entry (PoE), and national cumulative** indicators, extracted from Institut National de Santé Publique (INSP) **Situation Reports** on the 2026 Bundibugyo Ebolavirus (BDBV) outbreak (`SitRep_MVE_*` PDFs in `raw/`).

These data complement WHO weekly external sitreps in `data/epi/` with **INSP-internal reporting** at sitrep date resolution and additional operational fields.

------------------------------------------------------------------------

## Digitisation Protocol

Due to the fast evolving nature of the situation, the sitrep information is continually updated and manually checked, and there are some unavoidable minor discrepancies between healthzone totals, national totals, healthzone info from day to day etc. Below we outline the exact decisions taken in the digitisation process in the interests of transparency.

### Sitrep Structure

Each sitrep consistently features a banner at the top with a description of the situation at a national level. The exact metrics displayed here may vary slightly, but for any national metrics (contained in the "\\\_national" files) we will populate these using this banner in the first instance.

### ![](images/clipboard-1364309355.png)

Many sitreps also contain healthzone level breakdowns (e.g. the below table from sitrep 13), and these are sometimes shared directly with INRB from INSP. These are used to calculate healthzone level information, and if a certain metric is not available at the national level, it may be calculated by summing across healthzones. ***Note that disagreements between summed healthzones and nationally reported metrics are not uncommon in these documents.***

![](images/clipboard-2694943476.png)

### Metric-wise decision protocol

For each metric tracked in the `processed` folder, below is the order of decisions to arrive at the reported figure:

-   `national_cumulative_confirmed_cases`: This is consistently reported in the banner and transcribed as-is.

-   `national_cumulative_confirmed_deaths`: This is consistently reported in the banner and transcribed as-is.

-   `national_cumulative_suspected_cases`: This was consistently reported in the banner as far as sitrep 16 and transcribed as is. From sitrep 16, this was divided into 'Cas suspects en cours d'investigation' (suspected cases under investigation) and 'Cas suspects en isolement' (suspected cases in isolation). We now sum those two categories to continue to give total suspected cases in this file.

-   `national_suspected_cases_under_investigation`: As stated above, this was added in Sitrep 16. We do not yet know how consistently this will be reported but for now we are transcribing it as-is into its own csv file.

-   `national_suspected_cases_in_isolation`: As stated above, this was added in Sitrep 16. We do not yet know how consistently this will be reported but for now we are transcribing it as-is into its own csv file.

-   `national_cumulative_suspected_deaths`: This is not consistently reported in the banner, so we are keeping a running total by adding new suspected deaths (those reported in the banner if available, otherwise the sum of suspected deaths across healthzones) to the previous total

#### Healthzone level files

Healthzone level files track healthzone metrics - after a healthzone reports its first suspected case, it will be tracked in each healthzone level files for that date and all dates thereafter (even if it stops reporting data; in that case the metric will receive ND - No Data).

-   `new_confirmed_cases`: This is often included in a sitrep subtable, and is transcribed as-is.

    -   0's are reported as 0

    -   If a healthzone has a blank tile, says ND, or is not included in the table but is already being tracked, we report ND.

<!-- -->

-   `cumulative_confirmed_cases`: If the metric is included in a sitrep subtable, it is transcribed as-is. If it is not included, the number of `new_confirmed_cases` is added to the previous number of `cumulative_confirmed_cases`.

    -   If `new_confirmed_cases` is 0, blank, says ND, or is not included in the table but is already being tracked, we keep the previous number of `cumulative_confirmed_cases` for that healthzone.

-   `new_suspected_cases:`This is often included in a sitrep subtable, and is transcribed as-is.

    -   0's are reported as 0

    -   If a healthzone has a blank tile, says ND, or is not included in the table but is already being tracked, we report ND.

-   `cumulative_suspected_cases`: This is not usually included in sub-tables. It is calculated by adding the number of `new_suspected_cases` to the previous number of `cumulative_suspected_cases`.

    -   If `new_suspected_cases` is 0, blank, says ND, or is not included in the table but is already being tracked, we keep the previous number of `cumulative_suspected_cases` for that healthzone.

-   `cumulative_suspected_deaths`

-   `cumulative_confirmed_deaths`

-   `new_suspected_deaths` :

### General decision protocol

Health zone level information should match exactly to the latest version of each SitRep (ex. v2 of Report 012). If there is an updated version of a SitRep released, we will update out .csv reports accordingly.

If a new SitRep disagrees with the previously reported values (i.e. reported cases decrease from report to report), we will report values exactly as is, with matching dates to track changes. While health zone level metrics may disagree with national values, we will report the tabular data verbatim.

Occasionally, health zone level data may be sent directly from INSP to INRB. This data may not feature in the SitRep PDFs but will be included in the csv files on this repo.

------------------------------------------------------------------------

## Source documents

**Publisher:** [Institut National de Santé Publique (INSP)](%5Bhttps://insp.cd/%5D(https://insp.cd/category/actualites/)), Democratic Republic of the Congo.

**Series:** SitRep **MVE** (maladie à virus Ebola), 2026.

**Committed PDFs (`raw/`):**

| File                      | Report |
|---------------------------|--------|
| `SitRep_MVE_001-2026.pdf` | 001    |
| `SitRep_MVE_002-2026.pdf` | 002    |
| `SitRep_MVE_004-2026.pdf` | 004    |
| `SitRep_MVE_005-2026.pdf` | 005    |
| `SitRep_MVE_006-2026.pdf` | 006    |
| `SitRep_MVE_007-2026.pdf` | 007    |
| `SitRep_MVE_008-2026.pdf` | 008    |
| `SitRep_MVE_009-2026.pdf` | 009    |
| `SitRep_MVE_010-2026.pdf` | 010    |
| `SitRep_MVE_011-2026.pdf` | 011    |
| `SitRep_MVE_012_2026.pdf` | 012    |
| `SitRep_MVE_013_2026.pdf` | 013    |
| `SitRep_MVE_014_2026.pdf` | 014    |
| `SitRep_MVE_015_2026.pdf` | 015    |
| `SitRep_MVE_016_2026.pdf` | 016    |
| `SitRep_MVE_017_2026.pdf` | 017    |
| `SitRep_MVE_018_2026.pdf` | 018    |
| `SitRep_MVE_019_2026.pdf` | 019    |
| `SitRep_MVE_020_2026.pdf` | 020    |
| `SitRep_MVE_021_2026.pdf` | 021    |
| `SitRep_MVE_022_2026.pdf` | 022    |
| `SitRep_MVE_023_2026.pdf` | 023    |
| `SitRep_MVE_024_2026.pdf` | 024    |
| `SitRep_MVE_025_2026.pdf` | 025    |
| `SitRep_MVE_026_2026.pdf` | 026    |
| `SitRep_MVE_027_2026.pdf` | 027    |
| `SitRep_MVE_029_2026.pdf` | 029    |
| `SitRep_MVE_030_2026.pdf` | 030    |
| `SitRep_MVE_031_2026.pdf` | 031    |
| `SitRep_MVE_032_2026.pdf` | 032    |
| `SitRep_MVE_033_2026.pdf` | 033    |
| `SitRep_MVE_034_2026.pdf` | 034    |
| `SitRep_MVE_035_2026.pdf` | 035    |
| `SitRep_MVE_036_2026.pdf` | 036    |
| `SitRep_MVE_037_2026.pdf` | 037    |
| `SitRep_MVE_038_2026.pdf` | 038    |
| `SitRep_MVE_039_2026.pdf` | 039    |
| `SitRep_MVE_040_2026.pdf` | 040    |
| `SitRep_MVE_041_2026.pdf` | 041    |
| `SitRep_MVE_042_2026.pdf` | 042    |
| `SitRep_MVE_044_2026.pdf` | 044    |
| `SitRep_MVE_046_2026.pdf` | 046    |
| `SitRep_MVE_047_2026.pdf` | 047    |
| `SitRep_MVE_048_2026.pdf` | 048    |
| `SitRep_MVE_049_2026.pdf` | 049    |
| `SitRep_MVE_050_2026.pdf` | 050    |
| `SitRep_MVE_051_2026.pdf` | 051    |
| `SitRep_MVE_052_2026.pdf` | 052    |
| `SitRep_MVE_053_2026.pdf` | 053    |
| `SitRep_MVE_054_2026.pdf` | 054    |
| `SitRep_MVE_055_2026.pdf` | 055    |
| `SitRep_MVE_056_2026.pdf` | 056    |
| `SitRep_MVE_057_2026.pdf` | 057    |
| `SitRep_MVE_058_2026.pdf` | 058    |
| `SitRep_MVE_060_2026.pdf` | 060    |
| `SitRep_MVE_062_2026.pdf` | 062    |
| `SitRep_MVE_064_2026.pdf` | 064    |
| `SitRep_MVE_065_2026.pdf` | 065    |
| `SitRep_MVE_066_2026.pdf` | 066    |
| `SitRep_MVE_067_2026.pdf` | 067    |
| `SitRep_MVE_069_2026.pdf` | 069    |
| `SitRep_MVE_070_2026.pdf` | 070    |
| `SitRep_MVE_072_2026.pdf` | 072    |
| `SitRep_MVE_073_2026.pdf` | 073    |
| `SitRep_MVE_074_2026.pdf` | 074    |
| `SitRep_MVE_077_2026.pdf` | 077    |
| `SitRep_MVE_078_2026.pdf` | 078    |
| `SitRep_MVE_079_2026.pdf` | 079    |
| `SitRep_MVE_080_2026.pdf` | 080    |
| `SitRep_MVE_081_2026.pdf` | 081    |
| `SitRep_MVE_082_2026.pdf` | 082    |
| `SitRep_MVE_083_2026.pdf` | 083    |
| `SitRep_MVE_089_2026.pdf` | 089    |
| `SitRep_MVE_093_2026.pdf` | 093    |
| `SitRep_MVE_094_2026.pdf` | 094    |
| `SitRep_MVE_096_2026.pdf` | 096    |
| `SitRep_MVE_097_2026.pdf` | 097    |
| `SitRep_MVE_099_2026.pdf` | 099    |
| `SitRep_MVE_101_2026.pdf` | 101    |
| `SitRep_MVE_102_2026.pdf` | 102    |
| `SitRep_MVE_104_2026.pdf` | 104    |
| `SitRep_MVE_106_2026.pdf` | 106    |
| `SitRep_MVE_108_2026.pdf` | 108    |
| `SitRep_MVE_109_2026.pdf` | 109    |
| `SitRep_MVE_110_2026.pdf` | 110    |
| `SitRep_MVE_111_2026.pdf` | 111    |
| `SitRep_MVE_112_2026.pdf` | 112    |
| `SitRep_MVE_113_2026.pdf` | 113    |
| `SitRep_MVE_114_2026.pdf` | 114    |
| `SitRep_MVE_115_2026.pdf` | 115    |
| `SitRep_MVE_116_2026.pdf` | 116    |
| `SitRep_MVE_117_2026.pdf` | 117    |
| `SitRep_MVE_118_2026.pdf` | 118    |
| `SitRep_MVE_119_2026.pdf` | 119    |
| `SitRep_MVE_122_2026.pdf` | 122    |
| `SitRep_MVE_124_2026.pdf` | 124    |
| `SitRep_MVE_125_2026.pdf` | 125    |
| `SitRep_MVE_130_2026.pdf` | 130    |
| `SitRep_MVE_135_2026.pdf` | 135    |
| `SitRep_MVE_138_2026.pdf` | 138    |
| `SitRep_MVE_142_2026.pdf` | 142    |
| `SitRep_MVE_143_2026.pdf` | 143    |
| `SitRep_MVE_144_2026.pdf` | 144    |
| `SitRep_MVE_145_2026.pdf` | 145    |
| `SitRep_MVE_146_2026.pdf` | 146    |
| `SitRep_MVE_147_2026.pdf` | 147    |
| `SitRep_MVE_148_2026.pdf` | 148    |
| `SitRep_MVE_149_2026.pdf` | 149    |
| `SitRep_MVE_150_2026.pdf` | 150    |
| `SitRep_MVE_155_2026.pdf` | 155    |
| `SitRep_MVE_164_2026.pdf` | 164    |
| `SitRep_MVE_165_2026.pdf` | 165    |
| `SitRep_MVE_166_2026.pdf` | 166    |
| `SitRep_MVE_167_2026.pdf` | 167    |
| `SitRep_MVE_168_2026.pdf` | 168    |
| `SitRep_MVE_169_2026.pdf` | 169    |
| `SitRep_MVE_170_2026.pdf` | 170    |
| `SitRep_MVE_171_2026.pdf` | 171    |
| `SitRep_MVE_173_2026.pdf` | 173    |
| `SitRep_MVE_174_2026.pdf` | 174    |
| `SitRep_MVE_175_2026.pdf` | 175    |
| `SitRep_MVE_176_2026.pdf` | 176    |
| `SitRep_MVE_177_2026.pdf` | 177    |
| `SitRep_MVE_178_2026.pdf` | 178    |
| `SitRep_MVE_179_2026.pdf` | 179    |
| `SitRep_MVE_180_2026.pdf` | 180    |
| `SitRep_MVE_181_2026.pdf` | 181    |
| `SitRep_MVE_182_2026.pdf` | 182    |
| `SitRep_MVE_183_2026.pdf` | 183    |
| `SitRep_MVE_184_2026.pdf` | 184    |
| `SitRep_MVE_185_2026.pdf` | 185    |
| `SitRep_MVE_186_2026.pdf` | 186    |
| `SitRep_MVE_187_2026.pdf` | 187    |
| `SitRep_MVE_188_2026.pdf` | 188    |
| `SitRep_MVE_189_2026.pdf` | 189    |
| `SitRep_MVE_190_2026.pdf` | 190    |
| `SitRep_MVE_191_2026.pdf` | 191    |
| `SitRep_MVE_192_2026.pdf` | 192    |
| `SitRep_MVE_193_2026.pdf` | 193    |   
| `SitRep_MVE_194_2026.pdf` | 194    |   
| `SitRep_MVE_195_2026.pdf` | 195    |   
| `SitRep_MVE_196_2026.pdf` | 196    |   
| `SitRep_MVE_197_2026.pdf` | 197    |   
| `SitRep_MVE_198_2026.pdf` | 198    |   
| `SitRep_MVE_199_2026.pdf` | 199    |   
| `SitRep_MVE_200_2026.pdf` | 200    |   
| `SitRep_MVE_201_2026.pdf` | 201    |   
| `SitRep_MVE_202_2026.pdf` | 202    |   
| `SitRep_MVE_203_2026.pdf` | 203    |   
| `SitRep_MVE_204_2026.pdf` | 204    |   
| `SitRep_MVE_205_2026.pdf` | 205    |   
| `SitRep_MVE_206_2026.pdf` | 206    |   
| `SitRep_MVE_207_2026.pdf` | 207    |   
| `SitRep_MVE_208_2026.pdf` | 208    |   
| `SitRep_MVE_209_2026.pdf` | 209    |   
| `SitRep_MVE_210_2026.pdf` | 210    |   
| `SitRep_MVE_211_2026.pdf` | 211    |   
| `SitRep_MVE_212_2026.pdf` | 212    |   
| `SitRep_MVE_213_2026.pdf` | 213    |   
| `SitRep_MVE_214_2026.pdf` | 214    |   
| `SitRep_MVE_215_2026.pdf` | 215    |   
| `SitRep_MVE_216_2026.pdf` | 216    |   
| `SitRep_MVE_217_2026.pdf` | 217    |   
| `SitRep_MVE_218_2026.pdf` | 218    |   
| `SitRep_MVE_219_2026.pdf` | 219    |   
| `SitRep_MVE_220_2026.pdf` | 220    |   
| `SitRep_MVE_221_2026.pdf` | 221    |   
| `SitRep_MVE_222_2026.pdf` | 222    |   
| `SitRep_MVE_223_2026.pdf` | 223    |   
| `SitRep_MVE_224_2026.pdf` | 224    |   
| `SitRep_MVE_225_2026.pdf` | 225    |   
| `SitRep_MVE_226_2026.pdf` | 226    |   
| `SitRep_MVE_227_2026.pdf` | 227    |   
| `SitRep_MVE_228_2026.pdf` | 228    |   
| `SitRep_MVE_229_2026.pdf` | 229    |   
| `SitRep_MVE_230_2026.pdf` | 230    |   

**Not in repo:** `SitRep_MVE_003-2026.pdf` (gap between 002 and 004).

**Extraction:** Values are **manually transcribed** from PDF tables. There is no PDF parser in this folder.

| Folder | Source | Grain | Role |
|------------------|------------------|------------------|------------------|
| `data/epi/` | WHO Weekly External Situation Report | Weekly | Official external case/death tables |
| `data/insp_sitrep/` | INSP SitRep MVE PDFs | Daily (per report date) | INSP operational and national summary metrics |

------------------------------------------------------------------------

## Repository layout

| Path | Description |
|------------------------------------|------------------------------------|
| `raw/SitRep_MVE_*.pdf` | Source sitreps (Git LFS) |
| `processed/insp_sitrep__*__daily.csv` | **28** contract tables (listed below) |
| `process.R` | Map `nom` to canonical shapefile names |
| `metadata.yaml` | Provenance and licence |

| Layer | Zones | Date range in CSVs |
|------------------------|------------------------|------------------------|
| Outbreak-zone metrics | **21** canonical `nom` values (see list below) | Mostly **2026-05-14** – **2026-05-24** (ISO); hospitalisation and PoE from **2026-05-20**; PoE through **2026-05-23** |
| National `national_*` metrics | **`nom` = `DRC`**, one row per date | **2026-05-14** – **2026-05-28** (ISO) |

PDFs **011** and **012** are in `raw/`; zone-level processed tables may not yet include rows from those reports until they are transcribed.

**Outbreak-affected zones in processed data:** Adi, Aru, Bambu, Bunia, Butembo, Goma, Kalunguta, Karisimbi, Katwa, Kilo, Komanda, Kyondo, Mahagi, Mangala, Miti-Murhesa, Mongbalu, Nizi, Nyakunde, Oicha, Rwampara, Tchomia.

------------------------------------------------------------------------

## Filename contract

``` text
insp_sitrep__<metric>__daily.csv
```

Grammar: `tools/lib/schema.py`. Each file is a long-format vector: **`nom`**, **`date`**, plus one metric column.

------------------------------------------------------------------------

## Processed outputs (28 files)

### Case, death, and contact tracing

| File | Value column | Notes |
|------------------------|------------------------|------------------------|
| `insp_sitrep__new_suspected_cases__daily.csv` | `new_suspected_cases` |  |
| `insp_sitrep__cumulative_suspected_cases__daily.csv` | `cumulative_suspected_cases` |  |
| `insp_sitrep__new_confirmed_cases__daily.csv` | `new_confirmed_cases` |  |
| `insp_sitrep__cumulative_confirmed_cases__daily.csv` | `cumulative_confirmed_cases` |  |
| `insp_sitrep__new_suspected_deaths__daily.csv` | `new_suspected_deaths` |  |
| `insp_sitrep__cumulative_suspected_deaths__daily.csv` | `cumulative_suspected_deaths` |  |
| `insp_sitrep__cumulative_confirmed_deaths__daily.csv` | `cumulative_confirmed_deaths` | No separate `new_confirmed_deaths` file |
| `insp_sitrep__new_contacts_listed__daily.csv` | `new_contacts_listed` |  |
| `insp_sitrep__cumulative_contacts_traced__daily.csv` | `cumulative_contacts_traced` |  |
| `insp_sitrep__new_contacts_isolated__daily.csv` | `new_contacts_isolated` |  |
| `insp_sitrep__cumulative_contacts_isolated__daily.csv` | `cumulative_contacts_isolated` |  |
| `insp_sitrep__contacts_seen__daily.csv` | `contacts_seen` |  |

### National cumulative totals (`nom` = `DRC`)

Republic-wide figures from the sitrep summary banner. **One row per report date** with `nom` = **`DRC`**:

| File | Value column | Notes |
|------------------------|------------------------|------------------------|
| `insp_sitrep__national_cumulative_suspected_cases__daily.csv` | `national_cumulative_suspected_cases` |  |
| `insp_sitrep__national_cumulative_confirmed_cases__daily.csv` | `national_cumulative_confirmed_cases` |  |
| `insp_sitrep__national_cumulative_suspected_deaths__daily.csv` | `national_cumulative_suspected_deaths` |  |
| `insp_sitrep__national_cumulative_confirmed_deaths__daily.csv` | `national_cumulative_confirmed_deaths` |  |

`tools.build_geojson` applies the **latest** `DRC` row for each metric to **all** health-zone features (same map behaviour as before, without 519 duplicate CSV rows).

### Hospitalisation (from 2026-05-20 in current data)

| File | Value column | Notes |
|------------------------|------------------------|------------------------|
| `insp_sitrep__hospitalised__daily.csv` | `hospitalised` |  |
| `insp_sitrep__in_bed_previous_day__daily.csv` | `in_bed_previous_day` |  |
| `insp_sitrep__new_hosp_admissions__daily.csv` | `new_all_admissions` | Metric token in filename is `new_hosp_admissions` |
| `insp_sitrep__new_hosp_detainees__daily.csv` | `new_hosp_detainees` |  |
| `insp_sitrep__new_hosp_other__daily.csv` | `new_other` |  |
| `insp_sitrep__hosp_escaped__daily.csv` | `escaped` |  |

### Points of entry (zone totals; 2026-05-20 – 2026-05-23)

| File | Value column |
|------------------------------------|------------------------------------|
| `insp_sitrep__total_poe_screened__daily.csv` | `total_poe_screened` |
| `insp_sitrep__total_poe_passed__daily.csv` | `total_poe_passed` |
| `insp_sitrep__total_poe_sanitised__daily.csv` | `total_poe_sanitised` |
| `insp_sitrep__total_poe_hand_washing__daily.csv` | `total_poe_hand_washing` |
| `insp_sitrep__total_poe_refused_screening__daily.csv` | `total_poe_refused_screening` |
| `insp_sitrep__total_poe_refused_hand_washing__daily.csv` | `total_poe_refused_hand_washing` |

Per-site PoE breakdown in the PDFs is not exported.

------------------------------------------------------------------------

## CSV contract

| Column | Description |
|------------------------------------|------------------------------------|
| `nom` | Canonical health-zone name after `process.R`, or **`Sans Fiche`** / **`NA`** for non-zone roll-ups (kept in CSV, omitted from GeoJSON) |
| `date` | Sitrep **report date** (ISO `YYYY-MM-DD`) |
| `<metric>` | Count, or **`ND`** if not reported in that sitrep |

**Special `nom` values:**

| `nom` | In CSV | In GeoJSON |
|-------------------|----------------------|-------------------------------|
| `Sans Fiche`, `NA` | Yes | No (omitted from map) |
| `DRC` | Yes (`national_*` files only) | Yes (broadcast to every zone) |

**Uniqueness:** one row per (`nom`, `date`) per file.

**Missing values:** treat `ND` as missing in analysis (`na.strings = "ND"` in R).

**Example (R):**

``` r
library(here)

cases <- read.csv(
  here("data/insp_sitrep/processed/insp_sitrep__cumulative_confirmed_cases__daily.csv"),
  na.strings = "ND"
)
cases[cases$date == "2026-05-24", c("nom", "cumulative_confirmed_cases")]
```

------------------------------------------------------------------------

## Workflow

### 1. Manual extraction

1.  Add `SitRep_MVE_###-2026.pdf` under `raw/` (use hyphen before `2026`; `012` is currently `SitRep_MVE_012_2026.pdf`).
2.  Append rows to the relevant `processed/*.csv` files using PDF zone labels in `nom`.
3.  Use **ISO dates** where possible.

### 2. Name normalisation (`process.R`)

From repo root:

``` bash
Rscript data/insp_sitrep/process.R
```

Maps PDF spellings via `data/aliases.csv` (e.g. `Mongbwalu` → `Mongbalu`, `Nyankunde` → `Nyakunde`, `Karissibi` → `Karisimbi`). Stops on unresolved names or duplicate (`nom`, `date`) keys.

### 3. QA and GeoJSON build

``` bash
python -m tools.qa insp_sitrep
python -m tools.build_geojson   # if vectors pass QA
```

------------------------------------------------------------------------

## Data quality and limitations

| Issue | Detail |
|------------------------------------|------------------------------------|
| Manual transcription | Verify against source PDFs before release. |
| Partial zone coverage | Only reported outbreak zones appear in zone-level files; missing zone ≠ zero. |
| `ND` cells | Metric not published for that zone/date. |
| Missing sitrep 003 | Gap between reports 002 and 004. |
| PDF vs processed lag | `raw/` includes 011–012; zone tables may end earlier until transcribed. |
| National files | Use `nom` = `DRC` only; do not duplicate republic totals across zone rows in CSV. |
| Hospitalisation column names | e.g. `new_all_admissions`, `new_other`, `escaped` differ from filename tokens. |
| No PDF automation | `process.R` only normalises `nom`. |

------------------------------------------------------------------------

## Provenance

-   **Reports:** `raw/SitRep_MVE_*.pdf`
-   **Geometry:** `data/shapefiles/DRC_Health_zones.shp`
-   **Aliases:** `data/aliases.csv`
-   **Metadata:** `metadata.yaml`
-   **INSP contact:** [pierre.akilimali\@insp.cd](mailto:pierre.akilimali@insp.cd)

See `data/README.md` for project-wide conventions.
