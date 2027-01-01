package com.deskmon.mobile.data

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import org.json.JSONArray
import java.io.IOException

object PetRepository {
    private var cached: List<PetEntry>? = null

    fun loadAll(context: Context): List<PetEntry> {
        cached?.let { return it }
        val raw = context.assets.open("pets_index.json").bufferedReader().use { it.readText() }
        val arr = JSONArray(raw)
        val climbingRaw = context.assets.open("climbing_pets.json")
            .bufferedReader().use { it.readText() }
        val climbingIds = JSONArray(climbingRaw).let { climbingArray ->
            (0 until climbingArray.length())
                .mapTo(mutableSetOf()) { climbingArray.getString(it) }
        }
        val list = ArrayList<PetEntry>(arr.length())
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            val flying = o.getBoolean("flying")
            val id = o.getString("id")
            list.add(
                PetEntry(
                    id = id,
                    name = o.getString("name"),
                    size = o.getInt("size"),
                    speed = o.getDouble("speed").toFloat(),
                    flying = flying,
                    climbing = !flying && id in climbingIds,
                    offsetY = o.getInt("offsetY"),
                    frameActiveMs = o.getLong("frameActive").coerceAtLeast(60L),
                    frameIdleMs = o.getLong("frameIdle").coerceAtLeast(80L),
                    hasShiny = o.getBoolean("hasShiny"),
                    cellW = o.getInt("cellW"),
                    cellH = o.getInt("cellH"),
                )
            )
        }
        cached = list
        return list
    }

    fun findById(context: Context, id: String?): PetEntry? {
        if (id.isNullOrEmpty()) return null
        return loadAll(context).firstOrNull { it.id == id }
    }

    fun loadSpritesheet(context: Context, pet: PetEntry, shiny: Boolean): Bitmap? {
        val useShiny = shiny && pet.hasShiny
        val path = if (useShiny) "sprites/${pet.id}_shiny.png" else "sprites/${pet.id}.png"
        return try {
            context.assets.open(path).use { stream ->
                val opts = BitmapFactory.Options().apply { inScaled = false }
                BitmapFactory.decodeStream(stream, null, opts)
            }
        } catch (_: IOException) {
            null
        }
    }

    fun loadPreviewFrame(context: Context, pet: PetEntry, shiny: Boolean): Bitmap? {
        val sheet = loadSpritesheet(context, pet, shiny) ?: return null
        val w = pet.cellW.coerceAtMost(sheet.width)
        val h = pet.cellH.coerceAtMost(sheet.height)
        val frame = Bitmap.createBitmap(sheet, 0, 0, w, h)
        if (frame !== sheet) sheet.recycle()
        return frame
    }
}
