package com.deskmon.mobile.data

data class PetEntry(
    val id: String,
    val name: String,
    val size: Int,
    val speed: Float,
    val flying: Boolean,
    val climbing: Boolean,
    val offsetY: Int,
    val frameActiveMs: Long,
    val frameIdleMs: Long,
    val hasShiny: Boolean,
    val cellW: Int,
    val cellH: Int,
) {
    val displayName: String
        get() {
            FORM_NAMES[id.lowercase()]?.let { return it }

            val mega = Regex("""^(.+)_mega(?:_(\d+))?$""").matchEntire(id.lowercase())
            if (mega != null) {
                val base = baseName(mega.groupValues[1])
                return when (mega.groupValues[2]) {
                    "1" -> "Mega $base X"
                    "2" -> "Mega $base Y"
                    else -> "Mega $base"
                }
            }

            val numberedGigantamax = Regex("""^(.+)_(\d+)_gmax$""").matchEntire(id.lowercase())
            if (numberedGigantamax != null) {
                val base = baseName(numberedGigantamax.groupValues[1])
                val form = numberedGigantamax.groupValues[2]
                return "$base (Form $form, Gigantamax)"
            }

            val gigantamax = Regex("""^(.+)_gmax$""").matchEntire(id.lowercase())
            if (gigantamax != null) {
                return "${baseName(gigantamax.groupValues[1])} (Gigantamax)"
            }

            val female = Regex("""^(.+)_female$""").matchEntire(id.lowercase())
            if (female != null) {
                return "${baseName(female.groupValues[1])} (Female)"
            }

            val numbered = Regex("""^(.+)_(\d+)$""").matchEntire(id.lowercase())
            if (numbered != null) {
                return "${baseName(numbered.groupValues[1])} (Form ${numbered.groupValues[2]})"
            }

            if ('_' in id) {
                val parts = id.lowercase().split('_')
                val details = parts.drop(1).map { part ->
                    when {
                        part.all { it.isDigit() } -> "Form $part"
                        part == "gmax" -> "Gigantamax"
                        else -> part.replaceFirstChar { it.uppercase() }
                    }
                }
                return "${baseName(parts.first())} (${details.joinToString(", ")})"
            }

            return name
        }

    private fun baseName(idBase: String): String {
        val nameBase = name
            .replace(Regex("""(?i)^(?:mega|gmax)\s+"""), "")
            .replace(Regex("""(?i)(?:[\s_-]+(?:mega|gmax|gigantamax|female|\d+))+$"""), "")
        return nameBase.ifBlank {
            idBase.replace('_', ' ').split(' ').joinToString(" ") {
                it.replaceFirstChar { char -> char.uppercase() }
            }
        }
    }

    companion object {
        private val FORM_NAMES = mapOf(
            "arceus_1" to "Arceus (Fighting)",
            "arceus_2" to "Arceus (Flying)",
            "arceus_3" to "Arceus (Poison)",
            "arceus_4" to "Arceus (Ground)",
            "arceus_5" to "Arceus (Rock)",
            "arceus_6" to "Arceus (Bug)",
            "arceus_7" to "Arceus (Ghost)",
            "arceus_8" to "Arceus (Steel)",
            "arceus_9" to "Arceus (Normal)",
            "arceus_10" to "Arceus (Fire)",
            "arceus_11" to "Arceus (Water)",
            "arceus_12" to "Arceus (Grass)",
            "arceus_13" to "Arceus (Electric)",
            "arceus_14" to "Arceus (Psychic)",
            "arceus_15" to "Arceus (Ice)",
            "arceus_16" to "Arceus (Dragon)",
            "arceus_17" to "Arceus (Dark)",
            "arceus_18" to "Arceus (Fairy)",
            "calyrex_1" to "Calyrex (Ice Rider)",
            "calyrex_2" to "Calyrex (Shadow Rider)",
            "deoxys" to "Deoxys (Normal Form)",
            "deoxys_1" to "Deoxys (Attack Form)",
            "deoxys_2" to "Deoxys (Defense Form)",
            "deoxys_3" to "Deoxys (Speed Form)",
            "dialga_1" to "Dialga (Origin Form)",
            "darmanitan_2" to "Darmanitan (Zen Mode)",
            "giratina" to "Giratina (Altered Form)",
            "giratina_1" to "Giratina (Origin Form)",
            "hoopa" to "Hoopa (Confined)",
            "hoopa_1" to "Hoopa (Unbound)",
            "keldeo" to "Keldeo (Ordinary Form)",
            "keldeo_1" to "Keldeo (Resolute Form)",
            "kyurem_1" to "Kyurem (White)",
            "kyurem_2" to "Kyurem (Black)",
            "landorus_1" to "Landorus (Therian Form)",
            "meloetta_1" to "Meloetta (Pirouette Form)",
            "necrozma_1" to "Necrozma (Dusk Mane)",
            "necrozma_2" to "Necrozma (Dawn Wings)",
            "palkia_1" to "Palkia (Origin Form)",
            "rotom_1" to "Rotom (Heat)",
            "rotom_2" to "Rotom (Wash)",
            "rotom_3" to "Rotom (Frost)",
            "rotom_4" to "Rotom (Fan)",
            "rotom_5" to "Rotom (Mow)",
            "shaymin_1" to "Shaymin (Sky Form)",
            "thundurus_1" to "Thundurus (Therian Form)",
            "tornadus_1" to "Tornadus (Therian Form)",
            "zygarde" to "Zygarde (50% Form)",
            "zygarde1" to "Zygarde (10% Form)",
            "zygarde_1" to "Zygarde (10% Form)",
            "zygarde_2" to "Zygarde (Complete Form)",
        )
    }
}
