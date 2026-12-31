package com.deskmon.mobile

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.text.Editable
import android.text.TextWatcher
import android.view.View
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.deskmon.mobile.data.AppPrefs
import com.deskmon.mobile.data.PetEntry
import com.deskmon.mobile.data.PetRepository
import com.deskmon.mobile.overlay.PetOverlayService
import com.deskmon.mobile.ui.PetAdapter

class MainActivity : AppCompatActivity() {

    private lateinit var prefs: AppPrefs
    private lateinit var allPets: List<PetEntry>
    private lateinit var adapter: PetAdapter

    private lateinit var btnPower: TextView
    private lateinit var btnShiny: TextView
    private lateinit var sliderFlyHeight: SeekBar
    private lateinit var tvFlyHeightValue: TextView
    private lateinit var sliderSize: SeekBar
    private lateinit var tvSizeValue: TextView
    private lateinit var sliderGroundOffset: SeekBar
    private lateinit var tvGroundOffsetValue: TextView
    private lateinit var tvSelectedStatus: TextView
    private lateinit var cardPermission: LinearLayout
    private lateinit var btnGrantPermission: TextView
    private lateinit var etSearch: EditText
    private lateinit var btnFilterFavorites: LinearLayout
    private lateinit var ivFilterHeart: ImageView
    private lateinit var tvFilterFavorites: TextView
    private lateinit var tvEmptyState: TextView

    private var favoritesOnly = false
    private var currentQuery = ""
    private var isExiting = false

    private val stoppedReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action == PetOverlayService.BROADCAST_STOPPED) {
                isExiting = false
                updatePowerButton()
                updateStatusText()
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        prefs = AppPrefs(this)
        allPets = PetRepository.loadAll(this)

        btnPower = findViewById(R.id.btnPower)
        btnShiny = findViewById(R.id.btnShiny)
        sliderFlyHeight = findViewById(R.id.sliderFlyHeight)
        tvFlyHeightValue = findViewById(R.id.tvFlyHeightValue)
        sliderSize = findViewById(R.id.sliderSize)
        tvSizeValue = findViewById(R.id.tvSizeValue)
        sliderGroundOffset = findViewById(R.id.sliderGroundOffset)
        tvGroundOffsetValue = findViewById(R.id.tvGroundOffsetValue)
        tvSelectedStatus = findViewById(R.id.tvSelectedStatus)
        cardPermission = findViewById(R.id.cardPermission)
        btnGrantPermission = findViewById(R.id.btnGrantPermission)
        etSearch = findViewById(R.id.etSearch)
        btnFilterFavorites = findViewById(R.id.btnFilterFavorites)
        ivFilterHeart = findViewById(R.id.ivFilterHeart)
        tvFilterFavorites = findViewById(R.id.tvFilterFavorites)
        tvEmptyState = findViewById(R.id.tvEmptyState)
        val rvPets: RecyclerView = findViewById(R.id.rvPets)

        adapter = PetAdapter(
            onSelect = { pet ->
                prefs.selectedPetId = pet.id
                adapter.updateState(pet.id, prefs.useShiny, prefs.favoriteIds)
                updateStatusText()
                if (prefs.isEnabled && canDrawOverlays()) {
                    val i = Intent(this, PetOverlayService::class.java).apply {
                        action = PetOverlayService.ACTION_SWITCH
                        putExtra(PetOverlayService.EXTRA_PET_ID, pet.id)
                        putExtra(PetOverlayService.EXTRA_SHINY, prefs.useShiny)
                    }
                    ContextCompat.startForegroundService(this, i)
                }
            },
            onToggleFavorite = { pet ->
                prefs.toggleFavorite(pet.id)
                applyFilter()
            },
        )

        rvPets.layoutManager = LinearLayoutManager(this)
        rvPets.adapter = adapter

        updateShinyButton()
        btnShiny.setOnClickListener {
            val isChecked = !prefs.useShiny
            prefs.useShiny = isChecked
            updateShinyButton()
            adapter.updateState(prefs.selectedPetId, isChecked, prefs.favoriteIds)
            updateStatusText()
            val selId = prefs.selectedPetId
            if (prefs.isEnabled && canDrawOverlays() && selId != null) {
                val i = Intent(this, PetOverlayService::class.java).apply {
                    action = PetOverlayService.ACTION_SWITCH
                    putExtra(PetOverlayService.EXTRA_PET_ID, selId)
                    putExtra(PetOverlayService.EXTRA_SHINY, isChecked)
                }
                ContextCompat.startForegroundService(this, i)
            }
        }

        // Fly Height: 0..100, step 5 (progress 0..20)
        sliderFlyHeight.progress = prefs.flyHeightPercent / 5
        tvFlyHeightValue.text = "${prefs.flyHeightPercent}%"
        sliderFlyHeight.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                val pct = (progress * 5).coerceIn(0, 100)
                tvFlyHeightValue.text = "$pct%"
                if (fromUser) {
                    prefs.flyHeightPercent = pct
                    notifyConfigChanged()
                }
            }
            override fun onStartTrackingTouch(seekBar: SeekBar?) {}
            override fun onStopTrackingTouch(seekBar: SeekBar?) {}
        })

        // Size: 10..100, step 5 (progress 0..18)
        sliderSize.progress = ((prefs.sizePercent - 10) / 5).coerceIn(0, 18)
        tvSizeValue.text = "${prefs.sizePercent}%"
        sliderSize.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                val pct = (10 + progress * 5).coerceIn(10, 100)
                tvSizeValue.text = "$pct%"
                if (fromUser) {
                    prefs.sizePercent = pct
                    notifyConfigChanged()
                }
            }
            override fun onStartTrackingTouch(seekBar: SeekBar?) {}
            override fun onStopTrackingTouch(seekBar: SeekBar?) {}
        })

        // Ground Offset: -100..120, step 5 (progress 0..44)
        sliderGroundOffset.progress = ((prefs.groundOffsetDp + 100) / 5).coerceIn(0, 44)
        tvGroundOffsetValue.text = "${prefs.groundOffsetDp} dp"
        sliderGroundOffset.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                val dp = (-100 + progress * 5).coerceIn(-100, 120)
                tvGroundOffsetValue.text = "$dp dp"
                if (fromUser) {
                    prefs.groundOffsetDp = dp
                    notifyConfigChanged()
                }
            }
            override fun onStartTrackingTouch(seekBar: SeekBar?) {}
            override fun onStopTrackingTouch(seekBar: SeekBar?) {}
        })

        btnGrantPermission.setOnClickListener {
            requestOverlayPermission()
        }

        btnPower.setOnClickListener {
            togglePower()
        }

        btnFilterFavorites.setOnClickListener {
            favoritesOnly = !favoritesOnly
            updateFavoritesChip()
            applyFilter()
        }

        etSearch.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                currentQuery = s?.toString().orEmpty()
                applyFilter()
            }
            override fun afterTextChanged(s: Editable?) {}
        })

        updateFavoritesChip()
        updatePermissionBanner()
        updatePowerButton()
        updateStatusText()
        applyFilter()
    }

    override fun onStart() {
        super.onStart()
        val filter = IntentFilter(PetOverlayService.BROADCAST_STOPPED)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            registerReceiver(stoppedReceiver, filter, Context.RECEIVER_NOT_EXPORTED)
        } else {
            registerReceiver(stoppedReceiver, filter)
        }
    }

    override fun onStop() {
        super.onStop()
        try {
            unregisterReceiver(stoppedReceiver)
        } catch (_: IllegalArgumentException) {
        }
    }

    override fun onResume() {
        super.onResume()
        updatePermissionBanner()
        updatePowerButton()
        updateStatusText()
    }

    override fun onDestroy() {
        adapter.shutdown()
        super.onDestroy()
    }

    private fun togglePower() {
        val currentlyOn = prefs.isEnabled && canDrawOverlays()
        if (!currentlyOn) {
            if (!canDrawOverlays()) {
                requestOverlayPermission()
                return
            }
            requestNotificationPermissionIfNeeded()
            isExiting = false
            prefs.isEnabled = true
            val i = Intent(this, PetOverlayService::class.java).apply {
                action = PetOverlayService.ACTION_START
                putExtra(PetOverlayService.EXTRA_PET_ID, prefs.selectedPetId ?: "pikachu")
                putExtra(PetOverlayService.EXTRA_SHINY, prefs.useShiny)
            }
            ContextCompat.startForegroundService(this, i)
            updatePowerButton()
            updateStatusText()
        } else {
            isExiting = true
            prefs.isEnabled = false
            val i = Intent(this, PetOverlayService::class.java).apply {
                action = PetOverlayService.ACTION_STOP_GRACEFUL
            }
            startService(i)
            updatePowerButton()
            tvSelectedStatus.text = getString(R.string.app_subtitle_exiting)
        }
    }

    private fun updatePowerButton() {
        val isOn = prefs.isEnabled && canDrawOverlays()
        btnPower.setBackgroundResource(
            if (isOn) R.drawable.bg_pixel_power_on else R.drawable.bg_pixel_power_off
        )
        btnPower.setText(if (isOn) R.string.power_on else R.string.power_off)
        btnPower.setTextColor(
            ContextCompat.getColor(this, if (isOn) R.color.power_on_green else R.color.text_secondary)
        )
    }

    private fun updateShinyButton() {
        val isOn = prefs.useShiny
        btnShiny.setBackgroundResource(
            if (isOn) R.drawable.bg_pixel_shiny_on else R.drawable.bg_pixel_shiny_off
        )
        btnShiny.setText(if (isOn) R.string.power_on else R.string.power_off)
        btnShiny.setTextColor(
            ContextCompat.getColor(this, if (isOn) R.color.accent_shiny else R.color.text_secondary)
        )
    }

    private fun updateFavoritesChip() {
        btnFilterFavorites.setBackgroundResource(
            if (favoritesOnly) R.drawable.bg_pixel_chip_on else R.drawable.bg_pixel_chip_off
        )
        ivFilterHeart.setImageResource(
            if (favoritesOnly) R.drawable.ic_heart_filled else R.drawable.ic_heart_outline
        )
        tvFilterFavorites.setTextColor(
            ContextCompat.getColor(this, if (favoritesOnly) R.color.heart_pink else R.color.text_secondary)
        )
    }

    private fun applyFilter() {
        val q = currentQuery.trim().lowercase()
        val favs = prefs.favoriteIds
        val filtered = allPets.filter { pet ->
            val matchesFav = !favoritesOnly || favs.contains(pet.id)
            val matchesQuery = q.isEmpty() || pet.displayName.lowercase().contains(q) || pet.id.contains(q)
            matchesFav && matchesQuery
        }
        adapter.submit(filtered, prefs.selectedPetId, prefs.useShiny, favs)

        if (filtered.isEmpty()) {
            tvEmptyState.visibility = View.VISIBLE
            tvEmptyState.setText(
                if (favoritesOnly && q.isEmpty()) R.string.empty_favorites else R.string.empty_search
            )
        } else {
            tvEmptyState.visibility = View.GONE
        }
    }

    private fun updatePermissionBanner() {
        cardPermission.visibility = if (canDrawOverlays()) View.GONE else View.VISIBLE
    }

    private fun updateStatusText() {
        if (isExiting) {
            tvSelectedStatus.text = getString(R.string.app_subtitle_exiting)
            return
        }
        val pet = allPets.firstOrNull { it.id == prefs.selectedPetId }
        val shinyTag = if (prefs.useShiny && pet?.hasShiny == true) " ★" else ""
        val label = "${pet?.displayName ?: "—"}$shinyTag"
        tvSelectedStatus.text = if (prefs.isEnabled && canDrawOverlays()) {
            getString(R.string.app_subtitle_on, label)
        } else {
            getString(R.string.app_subtitle_off, label)
        }
    }

    private fun notifyConfigChanged() {
        if (prefs.isEnabled) {
            val i = Intent(this, PetOverlayService::class.java).apply {
                action = PetOverlayService.ACTION_UPDATE_CONFIG
            }
            startService(i)
        }
    }

    private fun canDrawOverlays(): Boolean = Settings.canDrawOverlays(this)

    private fun requestOverlayPermission() {
        val intent = Intent(
            Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
            Uri.parse("package:$packageName")
        )
        startActivity(intent)
    }

    private fun requestNotificationPermissionIfNeeded() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED
            ) {
                ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.POST_NOTIFICATIONS), 101)
            }
        }
    }
}
