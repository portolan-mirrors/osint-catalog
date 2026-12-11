"""Column documentation for gur-rostec, gur-unmanned-systems and
gur-weapon-components, the three card-list collections
tools/collections/gur_mic_common.py builds.

This module builds nothing and fetches nothing. It only hands a builder
the `table:columns` entries that `osintcommon.write_collection(columns=...)`
expects: a list of {"name", "type", "description"} dicts, one list per
table name, the same shape gur_columns.py uses for the five transport
collections.

Every description names the GUR field a column comes from, or says
plainly that this catalog computed it. None of the three tables carries a
column that could identify a private individual: every row here names a
company, not a person. "Personal data and safety" in AGENTS.md therefore
does not require dropping anything from these three tables, unlike
gur-masters.
"""
from __future__ import annotations

SOURCE_PAGES: dict[str, str] = {
    "rostec": "https://war-sanctions.gur.gov.ua/en/rostec (listing, paginated)",
    "unmanned-systems": "https://war-sanctions.gur.gov.ua/en/uav/companies (listing, paginated)",
    "weapon-components": (
        "https://war-sanctions.gur.gov.ua/en/components/companies (listing, "
        "paginated). GUR also publishes a weapon-centred view of the same "
        "data at https://war-sanctions.gur.gov.ua/en/components/weapon, "
        "one page per named weapon or weapon family, each with its own "
        "component and manufacturer list and no shared id scheme across "
        "pages. This collection does not parse that view: see "
        "docs/HANDOFF.md and this collection's README for why."
    ),
}

TABLE_SUMMARY: dict[str, str] = {
    "rostec": (
        "One row per legal entity GUR lists as part of or affiliated with "
        "the Rostec state defence conglomerate."
    ),
    "unmanned-systems": (
        "One row per Russian legal entity GUR names as a manufacturer of "
        "unmanned systems (UAVs)."
    ),
    "weapon-components": (
        "One row per legal entity GUR names as supplying a foreign-made "
        "component found in a Russian weapon."
    ),
}

_ROSTEC = [
    {"name": "gur_id", "type": "varchar",
     "description": ("GUR's internal id for this entity. It is the number "
                      "in the entity's GUR profile URL, "
                      ".../rostec/{gur_id}.")},
    {"name": "name", "type": "varchar",
     "description": "Entity name. From the card's 'Name' field."},
    {"name": "registration_number", "type": "varchar",
     "description": ("State registration number GUR lists for the entity. "
                      "GUR's card sometimes labels this 'Registration "
                      "Number / TIN' with both values joined by ' / ', "
                      "sometimes 'Registration Number' alone when it gives "
                      "no TIN. This column holds the registration-number "
                      "half of either form.")},
    {"name": "tin", "type": "varchar",
     "description": ("Tax identification number GUR lists for the entity, "
                      "split out of the same 'Registration Number / TIN' "
                      "field as registration_number, or from a standalone "
                      "'TIN' field when GUR gives no registration number. "
                      "This is the entity's own corporate tax id, not a "
                      "person's; AGENTS.md's personal-data rule governs "
                      "gur-masters' individual dob/tin fields, not this "
                      "one.")},
    {"name": "sanctions", "type": "varchar",
     "description": ("The sanctioning jurisdictions GUR lists for this "
                      "entity, as a JSON array of strings, split on the "
                      "card's own ', ' separator. Null when the card's "
                      "'Sanctions' field is blank, which most rostec "
                      "entities' cards are: GUR lists Rostec affiliation "
                      "itself as the basis for inclusion here, not a "
                      "sanctions designation.")},
    {"name": "description", "type": "varchar",
     "description": ("Free text GUR publishes about the entity, as a JSON "
                      "array of paragraph strings in the order GUR shows "
                      "them. Split on the card's own '<br>' breaks.")},
    {"name": "photo_url", "type": "varchar",
     "description": ("URL of the entity's logo image on GUR's own upload "
                      "path, when the card shows one.")},
    {"name": "source_url", "type": "varchar",
     "description": "URL of this entity's GUR profile page."},
    {"name": "scrape_date", "type": "varchar",
     "description": ("Date this catalog scraped the GUR listing, in ISO "
                      "8601. This catalog's own record of when it fetched "
                      "the page, not a date GUR publishes.")},
]

_UNMANNED_SYSTEMS = [
    {"name": "gur_id", "type": "varchar",
     "description": ("GUR's internal id for this entity. It is the number "
                      "in the entity's GUR profile URL, "
                      ".../uav/companies/{gur_id}.")},
    {"name": "name", "type": "varchar",
     "description": "Entity name. From the card's 'Name' field."},
    {"name": "tin", "type": "varchar",
     "description": "Tax identification number. From the card's 'TIN' field."},
    {"name": "products", "type": "varchar",
     "description": ("UAV product names GUR links to this manufacturer, as "
                      "a JSON array of strings. From the card's 'Products' "
                      "field, which GUR itself renders as separate items "
                      "rather than one joined string.")},
    {"name": "sanction_jurisdictions", "type": "varchar",
     "description": ("The sanctioning jurisdictions GUR lists for this "
                      "entity, as a JSON array of strings, split on the "
                      "card's own ', ' separator. From the card's 'Sanction "
                      "Jurisdictions' field, null when it is blank.")},
    {"name": "description", "type": "varchar",
     "description": ("Free text GUR publishes about the entity, as a JSON "
                      "array of paragraph strings. Most uav/companies "
                      "cards carry none; null in that case.")},
    {"name": "photo_url", "type": "varchar",
     "description": ("URL of the entity's logo image on GUR's own upload "
                      "path, when the card shows one.")},
    {"name": "source_url", "type": "varchar",
     "description": "URL of this entity's GUR profile page."},
    {"name": "scrape_date", "type": "varchar",
     "description": ("Date this catalog scraped the GUR listing, in ISO "
                      "8601. This catalog's own record of when it fetched "
                      "the page, not a date GUR publishes.")},
]

_WEAPON_COMPONENTS = [
    {"name": "gur_id", "type": "varchar",
     "description": ("GUR's internal id for this entity. It is the number "
                      "in the entity's GUR profile URL, "
                      ".../components/companies/{gur_id}.")},
    {"name": "name", "type": "varchar",
     "description": "Entity name. From the card's 'Name' field."},
    {"name": "registration_number", "type": "varchar",
     "description": ("State registration number GUR lists for the entity. "
                      "From the card's 'Registration number' field.")},
    {"name": "tin", "type": "varchar",
     "description": "Tax identification number. From the card's 'TIN' field."},
    {"name": "weapons", "type": "varchar",
     "description": ("The weapon units GUR links this entity's components "
                      "to, as a JSON array of strings, split on the card's "
                      "own ', ' separator inside its 'Weapons' field. GUR "
                      "renders this as one comma-joined string rather than "
                      "separate items, so a weapon name that itself "
                      "contains ', ' would be split wrongly; no name in "
                      "the 685 enterprises checked on 2026-12-11 does.")},
    {"name": "description", "type": "varchar",
     "description": ("Free text GUR publishes about the entity and its "
                      "role supplying each listed weapon, as a JSON array "
                      "of paragraph strings in the order GUR shows them.")},
    {"name": "photo_url", "type": "varchar",
     "description": ("URL of the entity's logo image on GUR's own upload "
                      "path, when the card shows one.")},
    {"name": "source_url", "type": "varchar",
     "description": "URL of this entity's GUR profile page."},
    {"name": "scrape_date", "type": "varchar",
     "description": ("Date this catalog scraped the GUR listing, in ISO "
                      "8601. This catalog's own record of when it fetched "
                      "the page, not a date GUR publishes.")},
]

COLUMNS: dict[str, list[dict]] = {
    "rostec": _ROSTEC,
    "unmanned-systems": _UNMANNED_SYSTEMS,
    "weapon-components": _WEAPON_COMPONENTS,
}
