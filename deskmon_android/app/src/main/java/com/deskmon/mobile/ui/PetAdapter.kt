package com.deskmon.mobile.ui

import android.graphics.Bitmap
import android.util.LruCache
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView
import com.deskmon.mobile.R
import com.deskmon.mobile.data.PetEntry
import com.deskmon.mobile.data.PetRepository
import java.util.concurrent.Executors

class PetAdapter(
    private val onSelect: (PetEntry) -> Unit,
    private val onToggleFavorite: (PetEntry) -> Unit,
) : RecyclerView.Adapter<PetAdapter.PetViewHolder>() {

    private var items: List<PetEntry> = emptyList()
    private var selectedId: String? = null
    private var shinyMode: Boolean = false
    private var favorites: Set<String> = emptySet()

    private val thumbExecutor = Executors.newFixedThreadPool(2)
    private val thumbCache = object : LruCache<String, Bitmap>(220) {}

    fun submit(
        list: List<PetEntry>,
        selectedPetId: String?,
        useShiny: Boolean,
        favoriteIds: Set<String>,
    ) {
        items = list
        selectedId = selectedPetId
        shinyMode = useShiny
        favorites = favoriteIds
        notifyDataSetChanged()
    }

    fun updateState(selectedPetId: String?, useShiny: Boolean, favoriteIds: Set<String>) {
        selectedId = selectedPetId
        shinyMode = useShiny
        favorites = favoriteIds
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): PetViewHolder {
        val view = LayoutInflater.from(parent.context).inflate(R.layout.item_pet, parent, false)
        return PetViewHolder(view)
    }

    override fun getItemCount(): Int = items.size

    override fun onBindViewHolder(holder: PetViewHolder, position: Int) {
        holder.bind(items[position])
    }

    fun shutdown() {
        thumbExecutor.shutdownNow()
        thumbCache.evictAll()
    }

    inner class PetViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
        private val card: LinearLayout = itemView.findViewById(R.id.cardPet)
        private val ivPreview: ImageView = itemView.findViewById(R.id.ivPreview)
        private val tvName: TextView = itemView.findViewById(R.id.tvPetName)
        private val tvMeta: TextView = itemView.findViewById(R.id.tvPetMeta)
        private val ivShiny: ImageView = itemView.findViewById(R.id.ivShinyBadge)
        private val btnFavorite: ImageView = itemView.findViewById(R.id.btnFavorite)

        fun bind(pet: PetEntry) {
            val ctx = itemView.context
            tvName.text = pet.displayName
            val metaRes = when {
                pet.flying -> R.string.meta_flying
                pet.climbing -> R.string.meta_climbing
                else -> R.string.meta_ground
            }
            tvMeta.text = ctx.getString(metaRes)
            tvMeta.setTextColor(
                ContextCompat.getColor(ctx, R.color.text_secondary)
            )
            ivShiny.visibility = if (pet.hasShiny && shinyMode) View.VISIBLE else View.GONE

            val isSelected = pet.id == selectedId
            val bgRes = when {
                isSelected && shinyMode && pet.hasShiny -> R.drawable.bg_pixel_card_selected_shiny
                isSelected -> R.drawable.bg_pixel_card_selected
                else -> R.drawable.bg_pixel_card
            }
            card.setBackgroundResource(bgRes)

            val isFav = favorites.contains(pet.id)
            btnFavorite.setImageResource(
                if (isFav) R.drawable.ic_heart_filled else R.drawable.ic_heart_outline
            )
            btnFavorite.setOnClickListener { onToggleFavorite(pet) }

            val showShiny = shinyMode && pet.hasShiny
            val cacheKey = "${pet.id}_${if (showShiny) "s" else "n"}"
            ivPreview.tag = cacheKey
            val cached = thumbCache.get(cacheKey)
            if (cached != null && !cached.isRecycled) {
                ivPreview.setImageBitmap(cached)
            } else {
                ivPreview.setImageDrawable(null)
                thumbExecutor.execute {
                    val raw = PetRepository.loadPreviewFrame(ctx.applicationContext, pet, showShiny)
                    if (raw != null) {
                        // Scale up with nearest-neighbor filtering for crisp pixel-art previews
                        val scale = 2
                        val crisp = Bitmap.createScaledBitmap(
                            raw,
                            (raw.width * scale).coerceAtLeast(1),
                            (raw.height * scale).coerceAtLeast(1),
                            false
                        )
                        if (crisp !== raw) raw.recycle()
                        thumbCache.put(cacheKey, crisp)
                        ivPreview.post {
                            if (ivPreview.tag == cacheKey) {
                                ivPreview.setImageBitmap(crisp)
                            }
                        }
                    }
                }
            }

            card.setOnClickListener { onSelect(pet) }
        }
    }
}
