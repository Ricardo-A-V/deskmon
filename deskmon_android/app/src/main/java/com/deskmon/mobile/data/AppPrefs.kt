package com.deskmon.mobile.data

import android.content.Context

class AppPrefs(context: Context) {
    private val prefs = context.getSharedPreferences("deskmon_prefs", Context.MODE_PRIVATE)

    var selectedPetId: String?
        get() = prefs.getString("selected_pet_id", "pikachu")
        set(value) = prefs.edit().putString("selected_pet_id", value).apply()

    var useShiny: Boolean
        get() = prefs.getBoolean("use_shiny", false)
        set(value) = prefs.edit().putBoolean("use_shiny", value).apply()

    var canGrab: Boolean
        get() = prefs.getBoolean("can_grab", true)
        set(value) = prefs.edit().putBoolean("can_grab", value).apply()

    var flyHeightPercent: Int
        get() = prefs.getInt("fly_height_percent", 50).coerceIn(0, 100)
        set(value) = prefs.edit().putInt("fly_height_percent", value.coerceIn(0, 100)).apply()

    var sizePercent: Int
        get() = prefs.getInt("size_percent", 50).coerceIn(10, 100)
        set(value) = prefs.edit().putInt("size_percent", value.coerceIn(10, 100)).apply()

    var groundOffsetDp: Int
        get() = prefs.getInt("ground_offset_dp", 0).coerceIn(-100, 120)
        set(value) = prefs.edit().putInt("ground_offset_dp", value.coerceIn(-100, 120)).apply()

    var ceilingOffsetDp: Int
        get() = prefs.getInt("ceiling_offset_dp", 0).coerceIn(-100, 120)
        set(value) = prefs.edit().putInt("ceiling_offset_dp", value.coerceIn(-100, 120)).apply()

    var wallOffsetDp: Int
        get() = prefs.getInt("wall_offset_dp", 0).coerceIn(-100, 120)
        set(value) = prefs.edit().putInt("wall_offset_dp", value.coerceIn(-100, 120)).apply()

    var isEnabled: Boolean
        get() = prefs.getBoolean("is_enabled", false)
        set(value) = prefs.edit().putBoolean("is_enabled", value).apply()

    var favoriteIds: Set<String>
        get() = prefs.getStringSet("favorite_ids", emptySet())?.toSet() ?: emptySet()
        set(value) = prefs.edit().putStringSet("favorite_ids", value.toSet()).apply()

    fun toggleFavorite(petId: String): Boolean {
        val current = favoriteIds.toMutableSet()
        val added = if (current.contains(petId)) {
            current.remove(petId)
            false
        } else {
            current.add(petId)
            true
        }
        favoriteIds = current
        return added
    }
}
