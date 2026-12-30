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
import com.google.android.material.button.MaterialButton
import com.google.android.material.card.MaterialCardView
import com.google.android.material.materialswitch.MaterialSwitch
import com.google.android.material.slider.Slider
import com.google.android.material.textfield.TextInputEditText

class MainActivity : AppCompatActivity() {

    private lateinit var prefs: AppPrefs
    private lateinit var allPets: List<PetEntry>
    private lateinit var adapter: PetAdapter

    private lateinit var switchPower: MaterialSwitch
    private lateinit var switchShiny: MaterialSwitch
    private lateinit var sliderFlyHeight: Slider
    private lateinit var tvFlyHeightValue: TextView
    private lateinit var sliderSize: Slider
    private lateinit var tvSizeValue: TextView
    private lateinit var sliderGroundOffset: Slider
    private lateinit var tvGroundOffsetValue: TextView
    private lateinit var tvSelectedStatus: TextView
    private lateinit var cardPermission: MaterialCardView
    private lateinit var btnGrantPermission: MaterialButton
    private lateinit var etSearch: TextInputEditText

    private var ignorePowerCallback = false

    private val stoppedReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action == PetOverlayService.BROADCAST_STOPPED) {
                ignorePowerCallback = true
                switchPower.isChecked = false
                ignorePowerCallback = false
                updateStatusText()
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        prefs = AppPrefs(this)
        allPets = PetRepository.loadAll(this)

        switchPower = findViewById(R.id.switchPower)
        switchShiny = findViewById(R.id.switchShiny)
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
        val rvPets: RecyclerView = findViewById(R.id.rvPets)

        adapter = PetAdapter { pet ->
            prefs.selectedPetId = pet.id
            adapter.updateSelection(pet.id, prefs.useShiny)
            updateStatusText()
            if (prefs.isEnabled && canDrawOverlays()) {
                val i = Intent(this, PetOverlayService::class.java).apply {
                    action = PetOverlayService.ACTION_SWITCH
                    putExtra(PetOverlayService.EXTRA_PET_ID, pet.id)
                    putExtra(PetOverlayService.EXTRA_SHINY, prefs.useShiny)
                }
                ContextCompat.startForegroundService(this, i)
            }
        }

        rvPets.layoutManager = LinearLayoutManager(this)
        rvPets.adapter = adapter
        adapter.submit(allPets, prefs.selectedPetId, prefs.useShiny)

        switchShiny.isChecked = prefs.useShiny
        switchShiny.setOnCheckedChangeListener { _, isChecked ->
            prefs.useShiny = isChecked
            adapter.updateSelection(prefs.selectedPetId, isChecked)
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

        sliderFlyHeight.value = prefs.flyHeightPercent.toFloat()
        tvFlyHeightValue.text = "${prefs.flyHeightPercent}%"
        sliderFlyHeight.addOnChangeListener { _, value, fromUser ->
            val pct = value.toInt()
            tvFlyHeightValue.text = "$pct%"
            if (fromUser) {
                prefs.flyHeightPercent = pct
                notifyConfigChanged()
            }
        }

        sliderSize.value = prefs.sizePercent.toFloat()
        tvSizeValue.text = "${prefs.sizePercent}%"
        sliderSize.addOnChangeListener { _, value, fromUser ->
            val pct = value.toInt()
            tvSizeValue.text = "$pct%"
            if (fromUser) {
                prefs.sizePercent = pct
                notifyConfigChanged()
            }
        }

        sliderGroundOffset.value = prefs.groundOffsetDp.toFloat()
        tvGroundOffsetValue.text = "${prefs.groundOffsetDp} dp"
        sliderGroundOffset.addOnChangeListener { _, value, fromUser ->
            val dp = value.toInt()
            tvGroundOffsetValue.text = "$dp dp"
            if (fromUser) {
                prefs.groundOffsetDp = dp
                notifyConfigChanged()
            }
        }

        btnGrantPermission.setOnClickListener {
            requestOverlayPermission()
        }

        ignorePowerCallback = true
        switchPower.isChecked = prefs.isEnabled && canDrawOverlays()
        ignorePowerCallback = false

        switchPower.setOnCheckedChangeListener { _, isChecked ->
            if (ignorePowerCallback) return@setOnCheckedChangeListener
            if (isChecked) {
                if (!canDrawOverlays()) {
                    ignorePowerCallback = true
                    switchPower.isChecked = false
                    ignorePowerCallback = false
                    requestOverlayPermission()
                    return@setOnCheckedChangeListener
                }
                requestNotificationPermissionIfNeeded()
                prefs.isEnabled = true
                val i = Intent(this, PetOverlayService::class.java).apply {
                    action = PetOverlayService.ACTION_START
                    putExtra(PetOverlayService.EXTRA_PET_ID, prefs.selectedPetId ?: "pikachu")
                    putExtra(PetOverlayService.EXTRA_SHINY, prefs.useShiny)
                }
                ContextCompat.startForegroundService(this, i)
                updateStatusText()
            } else {
                prefs.isEnabled = false
                val i = Intent(this, PetOverlayService::class.java).apply {
                    action = PetOverlayService.ACTION_STOP_GRACEFUL
                }
                startService(i)
                tvSelectedStatus.text = "Saliendo…"
            }
        }

        etSearch.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                filterPets(s?.toString().orEmpty())
            }
            override fun afterTextChanged(s: Editable?) {}
        })

        updatePermissionBanner()
        updateStatusText()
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
        updateStatusText()
    }

    override fun onDestroy() {
        adapter.shutdown()
        super.onDestroy()
    }

    private fun filterPets(query: String) {
        val q = query.trim().lowercase()
        val filtered = if (q.isEmpty()) allPets else allPets.filter { it.name.lowercase().contains(q) || it.id.contains(q) }
        adapter.submit(filtered, prefs.selectedPetId, prefs.useShiny)
    }

    private fun updatePermissionBanner() {
        cardPermission.visibility = if (canDrawOverlays()) View.GONE else View.VISIBLE
    }

    private fun updateStatusText() {
        val pet = allPets.firstOrNull { it.id == prefs.selectedPetId }
        val shinyTag = if (prefs.useShiny && pet?.hasShiny == true) " ★" else ""
        tvSelectedStatus.text = if (prefs.isEnabled) {
            "${getString(R.string.power_on)} · ${pet?.name ?: "—"}$shinyTag"
        } else {
            "${getString(R.string.power_off)} · ${pet?.name ?: "—"}$shinyTag"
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
