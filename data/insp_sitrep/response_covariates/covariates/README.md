# Response covariates from INRB/INSP SitReps (BDBV 2026)
Source: only the PDFs in data/insp_sitrep. Built by scripts/run_all.sh then scripts/make_outputs.py. Weeks start Monday (week_start, iso_week). Date = report date.
Always check n_reports* columns: weekly sums depend on how many reports fell in that week.

## Health-zone x week
- hz_week_community_death_share: community vs treatment-centre deaths (post-mortem detection). From mid-July only. Blank where the report did not allocate deaths to zones (e.g. Ituri zones in SitReps 89-128).
- hz_week_cumulative_cfr: cumulative cases, deaths, CFR (from June).
- hz_week_health_worker_infections: infected front-line workers (Ituri, July-early Aug only).
- hz_week_response_event_mentions / hz_static_first_mention_*: text-mined event counts (resistance, insecurity, strikes, access, lab/centre/vaccination openings). Noisy; use as flags.
## Province x week
contact_followup, alert_surveillance, poe_poc_screening, laboratory_testing, safe_burials_EDS, ring_and_decontamination, bed_occupancy, vaccination, community_engagement, community_death_share, response_event_mentions.
Proportions above 1 (mismatched denominators in source) were set blank.

## Known gaps
- SitReps 1-17: no parseable province tables (early data are in processed/).
- SitRep 80 zone table corrupted; SitRep 20 zone table unparsed.
- PoE table unreadable in SitReps 179-199 (images).
- Narrative metrics (lab, EDS, rings, beds, vaccination) are regex-extracted from text: best effort, spot-check before relying on them.
- Report dates can be off by one day when two reports share a date.
