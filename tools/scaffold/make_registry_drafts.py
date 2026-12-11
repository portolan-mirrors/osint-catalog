"""Write the draft registry tools/sources.d/*.json (scaffold, 2026-12-11).

Run once to create the drafts. After that, edit the JSON files directly:
builders correct them as they verify sources. Do not re-run this script
over edited drafts.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "sources.d"


def C(id, group, tier, mode, geometry, license, license_class, source_page,
      source_name, providers, assets=None, **kw):
    d = dict(id=id, group=group, built=False, tier=tier, mode=mode,
             geometry=geometry, source_name=source_name,
             source_page=source_page, license=license,
             license_class=license_class, providers=providers,
             source_assets=assets or [])
    d.update(kw)
    return d


def P(name, url, roles=("producer", "licensor")):
    return dict(name=name, url=url, roles=list(roles))


UCDP = P("Uppsala Conflict Data Program (UCDP), Uppsala University", "https://ucdp.uu.se/")
GDELT = P("The GDELT Project", "https://www.gdeltproject.org/")
GUR = P("Defence Intelligence of Ukraine (GUR), War & Sanctions portal", "https://war-sanctions.gur.gov.ua")
OFAC = P("U.S. Department of the Treasury, Office of Foreign Assets Control", "https://ofac.treasury.gov/")
UNOSAT = P("United Nations Satellite Centre (UNOSAT)", "https://unosat.org/")
UNOSAT_PORTOLAN = P("Portolan mirrors: UNOSAT Rapid Mapping Archive",
                    "https://source.coop/portolan-mirrors/unosat", ("processor",))
FIRMS_PORTOLAN = P("Portolan mirrors: NASA FIRMS catalog",
                   "https://source.coop/portolan-mirrors/firms-catalog", ("processor",))
GDELT_LICENSE = dict(
    license_title="GDELT terms of use",
    license_url="https://www.gdeltproject.org/about.html",
    license_note="'You may redistribute, rehost, republish, and mirror any of the GDELT "
                 "datasets in any form.' Citation and link required. Re-read and quote in full.",
)
GUR_LICENSE = dict(
    license_note="No license on the portal. Maintainer decision 2026-12-11: publish "
                 "rights-reserved with attribution, research-use notice and takedown contact.",
    attribution="Source: Defence Intelligence of Ukraine (GUR), War & Sanctions portal, "
                "war-sanctions.gur.gov.ua",
)

files = {}

files["conflict-events"] = dict(collections=[
    C("ucdp-ged", "conflict-events", 1, "mirror", "point", "CC-BY-4.0", "open",
      "https://ucdp.uu.se/downloads/", "UCDP Georeferenced Event Dataset (GED) Global 26.1", [UCDP],
      [dict(key="csv", href="https://ucdp.uu.se/downloads/ged/ged261-csv.zip",
            type="application/zip", title="GED 26.1 CSV")],
      license_url="https://creativecommons.org/licenses/by/4.0/",
      license_note="'licensed under CC BY 4.0' on https://ucdp.uu.se/downloads/ (read 2026-12-11). "
                   "Copy the required citations from the download page.",
      release="26.1 (1989-2025)",
      join_role="curated event anchor; where_prec precision; feeds all-conflict-events"),
    C("ucdp-candidate", "conflict-events", 1, "mirror", "point", "CC-BY-4.0", "open",
      "https://ucdp.uu.se/downloads/", "UCDP Candidate Events Dataset 26.0.x (monthly)", [UCDP],
      [dict(key="csv", href="https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_10.csv",
            type="text/csv", title="Candidate 26.0.10 CSV")],
      release="26.0.10, monthly",
      notes="Preliminary; rows revised in the next annual GED. Keep ucdp_version per row. "
            "Candidate for automated monthly updates."),
    C("ucdp-violent-political-protest", "conflict-events", 2, "mirror", "point", "CC-BY-4.0", "open",
      "https://ucdp.uu.se/downloads/", "UCDP Violent Political Protest GED", [UCDP],
      [dict(key="csv", href="https://ucdp.uu.se/downloads/vpp/GEDEvent_v26_1_4_1101_2512.csv",
            type="text/csv", title="VPP 26.1.4 CSV")]),
    C("polecat", "conflict-events", 2, "mirror", "point", "CC0-1.0", "open",
      "https://dataverse.harvard.edu/dataverse/POLECAT", "POLECAT weekly event data (PLOVER)",
      [P("POLECAT project (Harvard Dataverse)", "https://dataverse.harvard.edu/dataverse/POLECAT")],
      license_note="CC0 on weekly record DOI 10.7910/DVN/AJGVIT per search snippet; UNVERIFIED on the record.",
      notes="Open decision: size and duplication before mirroring (HANDOFF 2)."),
    C("crowd-counting-consortium", "conflict-events", 2, "mirror", "point", "CC0-1.0", "open",
      "https://dataverse.harvard.edu/dataverse/crowdcountingconsortium",
      "Crowd Counting Consortium protest events (US, 2017-)",
      [P("Crowd Counting Consortium (Harvard Kennedy School / UConn)",
         "https://ash.harvard.edu/programs/crowd-counting-consortium/")],
      license_note="CC0 per snippet; UNVERIFIED on the record."),
    C("priogrid-cells", "conflict-events", 2, "mirror", "polygon", "ODC-By-1.0", "open",
      "https://grid.prio.org/", "PRIO-GRID 0.5 degree cells",
      [P("Peace Research Institute Oslo (PRIO)", "https://www.prio.org/")],
      license_note="Dataset ODC-By 1.0, code MIT (github.com/prio-data/priogrid LICENSE.md, snippet). "
                   "Cell geometry only; source variables keep their own licenses."),
    C("views-forecasts", "conflict-events", 2, "mirror", "polygon", "CC-BY-SA-4.0", "share-alike",
      "https://viewsforecasting.org/data/", "VIEWS fatality forecasts, PRIO-GRID-month",
      [P("Violence & Impacts Early-Warning System (VIEWS), Uppsala University / PRIO",
         "https://viewsforecasting.org/")],
      [dict(key="pgm",
            href="https://viewsforecasting.org/wp-content/uploads/2026/11/fatalities003_2026_10_t01_pgm.csv",
            type="text/csv", title="pgm forecasts, run 2026-10")],
      license_note="'CC by-SA 4.0 (Share-Alike)' on https://viewsforecasting.org/data/ (read 2026-12-11).",
      join_role="joined to priogrid-cells on priogrid_gid"),
], assessed_sources=[
    dict(name="ACLED", url="https://acleddata.com/eula", verdict="rejected",
         reason="EULA §3.1: only transformative non-commercial outputs that cannot be "
                "reverse-engineered; no functional substitute."),
    dict(name="Global Terrorism Database", url="https://www.start.umd.edu/gtd-terms", verdict="rejected",
         reason="Revocable non-transferable license; commercial use needs an agreement."),
    dict(name="Airwars", url="https://github.com/Airwars-org/codebook", verdict="rejected",
         reason="Data by email request only."),
    dict(name="ICEWS", url="https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/28075",
         verdict="not planned", reason="Discontinued April 2023; superseded by POLECAT."),
    dict(name="Mass Mobilization", url="https://dataverse.harvard.edu/dataverse/MMdata",
         verdict="not planned", reason="No coordinates; ends 2020."),
    dict(name="SCAD", url="https://www.strausscenter.org/ccaps-research-areas/social-conflict/database/",
         verdict="not planned", reason="No license; stalled 2017."),
])

files["gdelt"] = dict(collections=[
    C("gdelt-events", "gdelt", 1, "mirror", "point", "other", "open",
      "https://www.gdeltproject.org/data.html", "GDELT 2.0 Event Database (full, 2015-)", [GDELT],
      [dict(key="masterfilelist", href="http://data.gdeltproject.org/gdeltv2/masterfilelist.txt",
            type="text/plain", title="All 15-minute files since 2015"),
       dict(key="lastupdate", href="http://data.gdeltproject.org/gdeltv2/lastupdate.txt",
            type="text/plain", title="Latest files")],
      heavy=True,
      notes="~25 GB Parquet; partition year=/month=; tiles for the trailing 12 months only. "
            "See docs/research/gdelt.md.",
      **GDELT_LICENSE),
    C("gdelt-conflict-events", "gdelt", 1, "mirror", "point", "other", "open",
      "https://www.gdeltproject.org/data.html",
      "GDELT 2.0 events, CAMEO roots 14, 17-20, geolocated", [GDELT], heavy=True, **GDELT_LICENSE),
    C("gdelt-event-grid", "gdelt", 2, "mirror", "polygon", "other", "open",
      "https://www.gdeltproject.org/data.html", "GDELT events aggregated to H3 r4/r6 per month",
      [GDELT], heavy=True, join_role="joins worldpop-h3 on the H3 cell", **GDELT_LICENSE),
    C("gdelt-mentions", "gdelt", 2, "mirror", "none", "other", "open",
      "https://www.gdeltproject.org/data.html", "GDELT 2.0 Mentions for conflict events",
      [GDELT], heavy=True, **GDELT_LICENSE),
    C("gdelt-gkg-conflict", "gdelt", 2, "mirror", "none", "other", "open",
      "https://www.gdeltproject.org/data.html",
      "GDELT GKG 2.1 (slim, no GCAM) for conflict-event articles", [GDELT], heavy=True,
      notes="Measure one day first; checkpoint the projected size with the maintainer. "
            "GKG zips returned 0 bytes from the maintainer's network on 2026-12-11.",
      **GDELT_LICENSE),
    C("gdelt-gkg-locations", "gdelt", 2, "mirror", "point", "other", "open",
      "https://www.gdeltproject.org/data.html",
      "GDELT GKG place mentions for conflict-event articles", [GDELT], heavy=True, **GDELT_LICENSE),
    C("gdelt-gkg", "gdelt", 2, "link-only", "none", "other", "open",
      "https://www.gdeltproject.org/data.html", "GDELT GKG 2.1, full (link-only for size)", [GDELT],
      [dict(key="bigquery",
            href="https://console.cloud.google.com/bigquery?p=gdelt-bq&d=gdeltv2&t=gkg_partitioned",
            type="text/html", title="BigQuery gdelt-bq.gdeltv2.gkg_partitioned")],
      notes="Link-only because of size (~1.5 TB zipped), not terms. Document the zip URL pattern "
            "and BigQuery access.",
      **GDELT_LICENSE),
])

GUR_TABLES = [
    ("vessels", "none", "shadow-fleet vessels", 1404,
     "v0.1 has no geometry; the port-visit table carries the map. Re-check for positions on re-scrape."),
    ("ports", "point", "ports called at by listed vessels", 1244, ""),
    ("port-visits", "point", "vessel port visits", 19678, "v0.1 name: visits."),
    ("companies", "none", "owners, managers and operators", 1518, ""),
    ("masters", "none", "ship masters (dob and tin dropped)", 534,
     "Personal data: drop dob and tin (HANDOFF decision 2)."),
]

files["shadow-fleet-sanctions"] = dict(collections=[
    *[C(f"gur-{n}", "shadow-fleet-sanctions", 1, "mirror", g, "proprietary", "rights-reserved",
        "https://war-sanctions.gur.gov.ua", f"GUR War & Sanctions: {t}", [GUR],
        v01_rows=r, v01_path=f"staging/gur-v0.1/{'visits' if n == 'port-visits' else n}/",
        notes=x, **GUR_LICENSE)
      for n, g, t, r, x in GUR_TABLES],
    C("ofac-sdn-vessels-aircraft", "shadow-fleet-sanctions", 1, "mirror", "none", "other", "open",
      "https://sanctionslist.ofac.treas.gov/", "OFAC SDN and Consolidated lists: vessels and aircraft",
      [OFAC], license_title="US Government work (17 U.S.C. 105)",
      license_note="No license text on the page; public domain UNVERIFIED. Confirm before publishing.",
      join_role="IMO join to gur-vessels"),
    C("uk-sanctions-list", "shadow-fleet-sanctions", 1, "mirror", "none", "OGL-UK-3.0", "open",
      "https://www.gov.uk/government/publications/the-uk-sanctions-list",
      "UK Sanctions List (FCDO): designated ships and entities",
      [P("UK Foreign, Commonwealth & Development Office",
         "https://www.gov.uk/government/organisations/foreign-commonwealth-development-office")],
      license_note="'licensed under the terms of the Open Government Licence v3.0 except where "
                   "otherwise stated' (snippet). The OFSI list closed 2026-01-28."),
    C("sanctioned-vessels", "shadow-fleet-sanctions", 3, "mirror", "point", "proprietary",
      "rights-reserved", "", "Sanctioned vessels crosswalk (GUR, OFAC, UK) by IMO", [],
      derived=True,
      inputs=["gur-vessels", "gur-port-visits", "ofac-sdn-vessels-aircraft", "uk-sanctions-list"]),
    *[C(f"gur-{n}", "shadow-fleet-sanctions", 2, "mirror", "none", "proprietary", "rights-reserved",
        "https://war-sanctions.gur.gov.ua", f"GUR War & Sanctions: {t} (lead)", [GUR], **GUR_LICENSE)
      for n, t in [("aircraft", "aircraft"),
                   ("weapon-components", "foreign components in Russian weapons")]],
], assessed_sources=[
    dict(name="OpenSanctions", url="https://www.opensanctions.org/licensing/", verdict="rejected",
         reason="CC BY-NC 4.0; use the primary lists."),
    dict(name="KSE Institute shadow fleet tracker", url="https://sanctions.kse.ua/", verdict="rejected",
         reason="PDF only; Kpler and Equasis inputs."),
    dict(name="EU Financial Sanctions Files", url="https://data.europa.eu/", verdict="not planned",
         reason="No vessels in the FSF; persons and entities only."),
    dict(name="GPSJam", url="https://gpsjam.org/", verdict="rejected",
         reason="No license; ADS-B Exchange upstream restricted."),
])

UNOSAT_SLICES = [
    ("gaza", "Gaza Strip", 1, "point", ["CE20231007PSE", "CE20210515PSE"]),
    ("ukraine", "Ukraine", 1, "point", ["CE20220223UKR"]),
    ("sudan", "Sudan", 2, "polygon", ["CE20230415SDN"]),
    ("syria", "Syria", 2, "point", ["CE20130604SYR"]),
]

files["damage-assessments"] = dict(collections=[
    *[C(f"unosat-{c}-damage", "damage-assessments", t, "slice", g, "various", "share-alike",
        "https://data.humdata.org/organization/unosat", f"UNOSAT damage assessments: {n}",
        [UNOSAT, UNOSAT_PORTOLAN],
        upstream="https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json",
        slice_filter=f"event_code IN {codes}; plus damage-area polygons from "
                     "complex-emergencies/<event>/ (open and share-alike layers only)")
      for c, n, t, g, codes in UNOSAT_SLICES],
    C("copernicus-ems-conflict", "damage-assessments", 3, "mirror", "polygon", "other", "open",
      "https://rapidmapping.emergency.copernicus.eu/",
      "Copernicus EMS rapid mapping, conflict activations",
      [P("Copernicus Emergency Management Service, European Union", "https://emergency.copernicus.eu/")],
      license_note="Credit '(c) European Union, EMSRnnn'; some activations restricted "
                   "(Art. 53 Reg. 2021/696). Terms page UNVERIFIED."),
])

files["investigations"] = dict(collections=[
    C("bellingcat-ukraine-civilian-harm", "investigations", 1, "mirror", "point", "proprietary",
      "rights-reserved", "https://ukraine.bellingcat.com/",
      "Bellingcat: Civilian Harm in Ukraine (TimeMap)", [P("Bellingcat", "https://www.bellingcat.com/")],
      [dict(key="api",
            href="https://bellingcat-embeds.ams3.cdn.digitaloceanspaces.com/production/ukr/timemap/api.json",
            type="application/json", title="TimeMap api.json (documented full download)")],
      license_note="No data license found; the repo README documents the download. "
                   "Maintainer decision 2026-12-11: mirror rights-reserved."),
    C("cir-sudan-witness", "investigations", 2, "mirror", "point", "proprietary", "rights-reserved",
      "https://sudanwitness.info-res.org/datasets", "CIR Sudan Witness incidents",
      [P("Centre for Information Resilience (CIR)", "https://www.info-res.org/")],
      notes="Use the WFS or GeoJSON; record the endpoint. No terms found."),
    C("geoconfirmed", "investigations", 2, "mirror", "point", "proprietary", "rights-reserved",
      "https://geoconfirmed.org/", "GeoConfirmed geolocated footage",
      [P("GeoConfirmed", "https://geoconfirmed.org/")],
      [dict(key="kml-ukraine", href="https://cdn.geoconfirmed.org/geoconfirmed/kmls/ukraine-google-earth.kml",
            type="application/vnd.google-earth.kml+xml", title="Ukraine KML")],
      notes="Read the ToS by hand first (403 to agents); robots Content-Signal use=reference, "
            "ai-train=no. Confirm with the maintainer before building."),
    C("icij-offshore-leaks", "investigations", 3, "mirror", "point", "ODbL-1.0", "share-alike",
      "https://offshoreleaks.icij.org/pages/database", "ICIJ Offshore Leaks Database",
      [P("International Consortium of Investigative Journalists (ICIJ)", "https://www.icij.org/")],
      [dict(key="csv", href="https://offshoreleaks-data.icij.org/offshoreleaks/csv/full-oldb.LATEST.zip",
            type="application/zip", title="Full CSV export")],
      license_note="Database ODbL; contents CC BY-SA. 'Always cite the International Consortium "
                   "of Investigative Journalists'.",
      notes="Geocoding approach is an open decision (HANDOFF 1)."),
])

files["frontlines"] = dict(collections=[
    C("deepstatemap", "frontlines", 1, "link-only", "polygon", "proprietary", "link-only",
      "https://deepstatemap.live/", "DeepStateMap occupied territory and frontline",
      [P("DeepState", "https://deepstatemap.live/")],
      license_url="https://deepstatemap.live/license-en.html",
      license_note="'Unauthorized distribution, publication, proxying, or other methods of "
                   "transferring the API to third parties are prohibited.'"),
    C("isw-control-of-terrain", "frontlines", 1, "link-only", "polygon", "proprietary", "link-only",
      "https://www.understandingwar.org/", "ISW/CTP assessed control of terrain in Ukraine",
      [P("Institute for the Study of War (ISW) and AEI Critical Threats", "https://www.understandingwar.org/")],
      license_url="https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb",
      license_note="'You may not use this geodata without the written consent of ISW.'"),
])

files["signals"] = dict(collections=[
    C("firms-conflict-fires", "signals", 1, "slice", "point", "CC0-1.0", "open",
      "https://firms.modaps.eosdis.nasa.gov/", "NASA FIRMS VIIRS detections in conflict zones",
      [P("NASA LANCE FIRMS", "https://firms.modaps.eosdis.nasa.gov/"), FIRMS_PORTOLAN],
      upstream="https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json",
      zones=[dict(zone="ukraine", start="2022-02-24", bbox=[22, 44, 41, 53]),
             dict(zone="gaza-israel-lebanon", start="2023-10-07", bbox=[34, 29.4, 36.7, 34.7]),
             dict(zone="sudan", start="2023-04-15", bbox=[21.8, 8.6, 38.6, 22.3]),
             dict(zone="myanmar", start="2021-02-01", bbox=[92.2, 9.6, 101.2, 28.6])],
      slice_filter="sensor VIIRS; within the zone bbox (refine to the admin boundary); "
                   "acq_date >= zone start"),
    C("ukraine-air-raid-alerts", "signals", 2, "mirror", "polygon", "MIT", "open",
      "https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset",
      "Ukraine air-raid alert history (official and volunteer)",
      [P("Vadym Klymenko (Vadimkin) and contributors",
         "https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset")],
      join_role="names joined to Fieldmaps subnational UKR ADM1-3"),
])


def R(id, catalog, collections, why, url):
    return C(id, "reference", 1, "reference", "various", "various", "open", url,
             f"Reference: {catalog} ({collections})", [], upstream=url,
             upstream_registry_id=catalog, why=why)


files["reference"] = dict(collections=[
    R("ref-fieldmaps-admin", "fieldmaps-subnational", "ADM1-ADM4",
      "aggregate events per admin area; air-raid alert join",
      "https://data.source.coop/fieldmaps/subnational/catalog.json"),
    R("ref-ghsl-population", "ghsl", "pop-2025", "people near events and damage",
      "https://data.source.coop/nlebovits/ghsl/catalog.json"),
    R("ref-worldpop-h3", "worldpop-h3", "worldpop_2025", "joins gdelt-event-grid on H3",
      "https://parquetry.geomermaids.com/worldpop/catalog/catalog.json"),
    R("ref-gem-energy", "global-energy-monitor-catalog", "power plants, LNG terminals, pipelines",
      "strikes on energy infrastructure; shadow-fleet calls at oil terminals",
      "https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/catalog.json"),
    R("ref-overture", "overture-portolan", "building, place, division",
      "buildings under damage points; place names",
      "https://nlebovits.github.io/overture-portolan/catalog.json"),
    R("ref-unosat", "unosat", "all events", "the full archive the damage slices come from",
      "https://data.source.coop/portolan-mirrors/unosat/catalog.json"),
    R("ref-firms", "nasa-firms-active-fire", "detections", "the global archive the fire slice comes from",
      "https://data.source.coop/portolan-mirrors/firms-catalog/catalog.json"),
    R("ref-maritime", "maritime-data-catalog", "ports, maritime-zones-lookup",
      "zone and port for shadow-fleet visits (not yet registered)",
      "https://github.com/portolan-mirrors/maritime-data-catalog"),
])

FEATURED = dict(
    id="all-conflict-events", group=None, built=False, tier=3, mode="mirror", geometry="point",
    derived=True, license_class="share-alike",
    inputs=["ucdp-ged", "ucdp-candidate", "gdelt-conflict-events", "polecat", "crowd-counting-consortium"],
    notes="Featured, at the catalog root. Open and share-alike inputs only. "
          "Common event core per BUILDER_BRIEF.",
)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, body in files.items():
        (OUT / f"{name}.json").write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n")
        print(name, len(body["collections"]))
    (OUT / "_featured.json").write_text(json.dumps(dict(collections=[FEATURED]), indent=1) + "\n")
