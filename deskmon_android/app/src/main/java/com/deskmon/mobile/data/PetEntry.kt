package com.deskmon.mobile.data

data class PetEntry(
    val id: String,
    val name: String,
    val size: Int,
    val speed: Float,
    val flying: Boolean,
    val offsetY: Int,
    val frameActiveMs: Long,
    val frameIdleMs: Long,
    val hasShiny: Boolean,
    val cellW: Int,
    val cellH: Int,
)
