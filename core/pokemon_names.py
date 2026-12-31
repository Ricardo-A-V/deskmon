import re


_FORM_NAMES = {
    "arceus_1": "Arceus (Fighting)",
    "arceus_2": "Arceus (Flying)",
    "arceus_3": "Arceus (Poison)",
    "arceus_4": "Arceus (Ground)",
    "arceus_5": "Arceus (Rock)",
    "arceus_6": "Arceus (Bug)",
    "arceus_7": "Arceus (Ghost)",
    "arceus_8": "Arceus (Steel)",
    "arceus_9": "Arceus (Normal)",
    "arceus_10": "Arceus (Fire)",
    "arceus_11": "Arceus (Water)",
    "arceus_12": "Arceus (Grass)",
    "arceus_13": "Arceus (Electric)",
    "arceus_14": "Arceus (Psychic)",
    "arceus_15": "Arceus (Ice)",
    "arceus_16": "Arceus (Dragon)",
    "arceus_17": "Arceus (Dark)",
    "arceus_18": "Arceus (Fairy)",
    "calyrex_1": "Calyrex (Ice Rider)",
    "calyrex_2": "Calyrex (Shadow Rider)",
    "deoxys": "Deoxys (Normal Form)",
    "deoxys_1": "Deoxys (Attack Form)",
    "deoxys_2": "Deoxys (Defense Form)",
    "deoxys_3": "Deoxys (Speed Form)",
    "dialga_1": "Dialga (Origin Form)",
    "darmanitan_2": "Darmanitan (Zen Mode)",
    "giratina": "Giratina (Altered Form)",
    "giratina_1": "Giratina (Origin Form)",
    "hoopa": "Hoopa (Confined)",
    "hoopa_1": "Hoopa (Unbound)",
    "keldeo": "Keldeo (Ordinary Form)",
    "keldeo_1": "Keldeo (Resolute Form)",
    "kyurem_1": "Kyurem (White)",
    "kyurem_2": "Kyurem (Black)",
    "landorus_1": "Landorus (Therian Form)",
    "meloetta_1": "Meloetta (Pirouette Form)",
    "necrozma_1": "Necrozma (Dusk Mane)",
    "necrozma_2": "Necrozma (Dawn Wings)",
    "palkia_1": "Palkia (Origin Form)",
    "rotom_1": "Rotom (Heat)",
    "rotom_2": "Rotom (Wash)",
    "rotom_3": "Rotom (Frost)",
    "rotom_4": "Rotom (Fan)",
    "rotom_5": "Rotom (Mow)",
    "shaymin_1": "Shaymin (Sky Form)",
    "thundurus_1": "Thundurus (Therian Form)",
    "tornadus_1": "Tornadus (Therian Form)",
    "zygarde": "Zygarde (50% Form)",
    "zygarde1": "Zygarde (10% Form)",
    "zygarde_1": "Zygarde (10% Form)",
    "zygarde_2": "Zygarde (Complete Form)",
}


def display_species_name(species):
    """Return a readable name for a species or one of its alternate forms."""
    normalized = species.lower().replace("-", "_")
    if normalized in _FORM_NAMES:
        return _FORM_NAMES[normalized]

    mega_match = re.fullmatch(r"(.+)_mega(?:_(\d+))?", normalized)
    if mega_match:
        base, variant = mega_match.groups()
        mega = "Mega " + base.capitalize()
        if variant == "1":
            return mega + " X"
        if variant == "2":
            return mega + " Y"
        return mega

    numbered_gmax_match = re.fullmatch(r"(.+)_(\d+)_gmax", normalized)
    if numbered_gmax_match:
        base, number = numbered_gmax_match.groups()
        return f"{base.capitalize()} (Form {number}, Gigantamax)"

    gmax_match = re.fullmatch(r"(.+)_gmax", normalized)
    if gmax_match:
        return gmax_match.group(1).capitalize() + " (Gigantamax)"

    female_match = re.fullmatch(r"(.+)_female", normalized)
    if female_match:
        return female_match.group(1).capitalize() + " (Female)"

    numbered_match = re.fullmatch(r"(.+)_(\d+)", normalized)
    if numbered_match:
        base, number = numbered_match.groups()
        return f"{base.capitalize()} (Form {number})"

    if "_" in normalized:
        parts = normalized.split("_")
        base = parts.pop(0).capitalize()
        details = []
        for part in parts:
            if part.isdigit():
                details.append("Form " + part)
            elif part == "gmax":
                details.append("Gigantamax")
            else:
                details.append(part.capitalize())
        return f"{base} ({', '.join(details)})"

    return species.capitalize()
