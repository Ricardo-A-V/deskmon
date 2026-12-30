package com.deskmon.mobile.ui

import android.graphics.Bitmap
import android.util.LruCache
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView
import com.deskmon.mobile.R
import com.deskmon.mobile.data.PetEntry
import com.deskmon.mobile.data.PetRepository
import com.google.android.material.card.MaterialCardView
import java.util.concurrent.Executors

class PetAdapter(
    private val onSelect: (PetEntry) -> Unit
) : RecyclerView.Adapter<PetAdapter.PetViewHolder>() {

    private var items: List<PetEntry> = emptyList()
    private var selectedId: String? = null
    private var shinyMode: Boolean = false

    private val thumbExecutor = Executors.newFixedThreadPool(2)
    private val thumbCache = object : LruCache<String, Bitmap>(200) {}

    fun submit(list: List<PetEntry>, selectedPetId: String?, useShiny: Boolean) {
        items = list
        selectedId = selectedPetId
        shinyMode = useShiny
        notifyDataSetChanged()
    }

    fun updateSelection(selectedPetId: String?, useShiny: Boolean) {
        val changedMode = shinyMode != useShiny
        selectedId = selectedPetId
        shinyMode = useShiny
        if (changedMode) {
            notifyDataSetChanged()
        } else {
            notifyDataSetChanged()
        }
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
        private val card: MaterialCardView = itemView.findViewById(R.id.cardPet)
        private val ivPreview: ImageView = itemView.findViewById(R.id.ivPreview)
        private val tvName: TextView = itemView.findViewById(R.id.tvPetName)
        private val tvMeta: TextView = itemView.findViewById(R.id.tvPetMeta)
        private val tvShiny: TextView = itemView.findViewById(R.id.tvShinyBadge)

        fun bind(pet: PetEntry) {
            val ctx = itemView.context
            tvName.text = pet.name
            tvMeta.text = if (pet.flying) "Volador" else "Terrestre"
            tvShiny.visibility = if (pet.hasShiny && shinyMode) View.VISIBLE else View.GONE

            val isSelected = pet.id == selectedId
            card.setCardBackgroundColor(
                ContextCompat.getColor(ctx, if (isSelected) R.color.card_selected else R.color.card_dark)
            )
            card.strokeWidth = if (isSelected) 2 else 0
            card.strokeColor = ContextCompat.getColor(ctx, if (shinyMode && pet.hasShiny) R.color.accent_shiny else R.color.accent)

            val showShiny = shinyMode && pet.hasShiny
            val cacheKey = "${pet.id}_${if (showShiny) "s" else "n"}"
            ivPreview.tag = cacheKey
            val cached = thumbCache.get(cacheKey)
            if (cached != null && !cached.isRecycled) {
                ivPreview.setImageBitmap(cached)
            } else {
                ivPreview.setImageDrawable(null)
                thumbExecutor.execute {
                    val bmp = PetRepository.loadPreviewFrame(ctx.applicationContext, pet, showShiny)
                    if (bmp != null) {
                        thumbCache.put(cacheKey, bmp)
                        ivPreview.post {
                            if (ivPreview.tag == cacheKey) {
                                ivPreview.setImageBitmap(bmp)
                            }
                        }
                    }
                }
            }

            itemView.setOnClickListener { onSelect(pet) }
        }
    }
}
