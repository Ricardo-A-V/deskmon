package com.deskmon.mobile.overlay

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.SystemClock
import android.util.DisplayMetrics
import android.view.Gravity
import android.view.MotionEvent
import android.view.VelocityTracker
import android.view.WindowManager
import androidx.core.app.NotificationCompat
import com.deskmon.mobile.MainActivity
import com.deskmon.mobile.R
import com.deskmon.mobile.data.AppPrefs
import com.deskmon.mobile.data.PetEntry
import com.deskmon.mobile.data.PetRepository
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.random.Random

class PetOverlayService : Service() {

    private enum class State {
        ENTERING,
        IDLE,
        WALKING,
        CLIMBING,
        CLIMBING_SWITCH_EXIT,
        DRAGGING,
        THROWN,
        EXITING_STOP,
        EXITING_SWITCH,
    }

    private enum class ClimbingSurface {
        FLOOR,
        LEFT_WALL,
        RIGHT_WALL,
        CEILING,
    }

    private enum class ClimbSwitchExitPhase {
        NONE,
        TO_FLOOR,
        TO_CEILING,
        ACROSS_FLOOR,
        ACROSS_CEILING,
    }

    private lateinit var windowManager: WindowManager
    private lateinit var prefs: AppPrefs
    private var spriteView: SpriteView? = null
    private var layoutParams: WindowManager.LayoutParams? = null

    private val handler = Handler(Looper.getMainLooper())
    private var loopRunning = false
    private var screenOn = true

    private var screenW = 1080
    private var screenH = 2400
    private var viewW = 180
    private var viewH = 180

    private var currentPet: PetEntry? = null
    private var currentShiny = false
    private var pendingPetId: String? = null
    private var pendingShiny = false
    private var stopRequested = false
    private var shinyTransitionBitmap: Bitmap? = null
    private var shinyTransitionTarget = false
    private var shinyTransitionActive = false
    private var shinyTransitionElapsedMs = 0L
    private var shinyTransitionSwapped = false

    private var state = State.IDLE
    private var posX = 0f
    private var posY = 0f
    private var targetX = 0f
    private var velX = 0f
    private var velY = 0f
    private var exitDir = 1 // 1 right, -1 left
    private var climbingSurface = ClimbingSurface.FLOOR
    private var climbTarget = 0f
    private var climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
    private var climbSwitchExitTargetX = 0f
    private var climbSwitchExitDirection = 0
    private var surfaceAngle = 0
    private var idleUntilMs = 0L
    private var lastTickMs = 0L
    private var animAccumMs = 0L
    private var animFrame = 0
    private var bobPhase = 0f

    private var dragStartRawX = 0f
    private var dragStartRawY = 0f
    private var dragStartX = 0f
    private var dragStartY = 0f
    private var velocityTracker: VelocityTracker? = null

    private val screenReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            when (intent?.action) {
                Intent.ACTION_SCREEN_OFF -> {
                    screenOn = false
                    stopLoop()
                }
                Intent.ACTION_SCREEN_ON -> {
                    screenOn = true
                    lastTickMs = SystemClock.uptimeMillis()
                    startLoop()
                }
            }
        }
    }

    private val tickRunnable = object : Runnable {
        override fun run() {
            if (!loopRunning || !screenOn) return
            val now = SystemClock.uptimeMillis()
            val dtSec = ((now - lastTickMs).coerceIn(1L, 80L)) / 1000f
            val dtMs = (now - lastTickMs).coerceIn(1L, 80L)
            lastTickMs = now

            updateSimulation(dtSec, dtMs, now)

            if (loopRunning && screenOn) {
                handler.postDelayed(this, TICK_MS)
            }
        }
    }

    override fun onCreate() {
        super.onCreate()
        windowManager = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        prefs = AppPrefs(this)
        updateScreenMetrics()
        createNotificationChannel()

        val filter = IntentFilter().apply {
            addAction(Intent.ACTION_SCREEN_OFF)
            addAction(Intent.ACTION_SCREEN_ON)
        }
        registerReceiver(screenReceiver, filter)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        updateScreenMetrics()
        val action = intent?.action ?: ACTION_START

        when (action) {
            ACTION_START -> {
                val petId = intent?.getStringExtra(EXTRA_PET_ID) ?: prefs.selectedPetId ?: "pikachu"
                val shiny = intent?.getBooleanExtra(EXTRA_SHINY, prefs.useShiny) ?: prefs.useShiny
                val pet = PetRepository.findById(this, petId) ?: PetRepository.loadAll(this).firstOrNull()
                if (pet == null) {
                    stopSelf()
                    return START_NOT_STICKY
                }
                startForeground(NOTIF_ID, buildNotification(pet.name))
                if (currentPet == null) {
                    spawnPet(pet, shiny, fromSide = null)
                } else {
                    requestSwitch(pet.id, shiny)
                }
            }

            ACTION_SWITCH -> {
                val petId = intent?.getStringExtra(EXTRA_PET_ID) ?: return START_NOT_STICKY
                val shiny = intent.getBooleanExtra(EXTRA_SHINY, prefs.useShiny)
                if (currentPet == null) {
                    val pet = PetRepository.findById(this, petId) ?: return START_NOT_STICKY
                    startForeground(NOTIF_ID, buildNotification(pet.name))
                    spawnPet(pet, shiny, fromSide = null)
                } else {
                    requestSwitch(petId, shiny)
                }
            }

            ACTION_UPDATE_CONFIG -> {
                val pet = currentPet
                if (pet == null) {
                    stopSelf()
                } else {
                    updateTouchabilityFlags()
                    if (!prefs.canGrab && state == State.DRAGGING) {
                        velocityTracker?.recycle()
                        velocityTracker = null
                        velX = 0f
                        velY = 0f
                        state = State.THROWN
                    }
                    if (intent?.getBooleanExtra(EXTRA_RECOMPUTE_GEOMETRY, true) != false) {
                        recomputeDimensions(pet, keepGrounded = true)
                    }
                    applyLayout()
                }
            }

            ACTION_STOP_GRACEFUL -> {
                if (currentPet == null) {
                    stopSelf()
                } else {
                    cancelShinyTransition()
                    pendingPetId = null
                    stopRequested = true
                    climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
                    startLoop()
                }
            }
        }

        return START_NOT_STICKY
    }

    private fun requestSwitch(petId: String, shiny: Boolean) {
        val cur = currentPet ?: return
        val desiredPet = PetRepository.findById(this, petId) ?: return
        val desiredShiny = shiny && desiredPet.hasShiny
        stopRequested = false

        if (cur.id == desiredPet.id) {
            pendingPetId = null
            climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
            if (state == State.CLIMBING_SWITCH_EXIT) {
                state = State.IDLE
                idleUntilMs = SystemClock.uptimeMillis() + Random.nextLong(700L, 1600L)
            }
            if (shinyTransitionActive) {
                if (desiredShiny == shinyTransitionTarget) return
                cancelShinyTransition()
            }
            if (state == State.EXITING_SWITCH || state == State.EXITING_STOP) {
                targetX = randomInsideX()
                state = State.ENTERING
                startLoop()
            }
            if (currentShiny != desiredShiny) beginShinyTransition(desiredPet, desiredShiny)
            return
        }

        pendingPetId = desiredPet.id
        pendingShiny = shiny
        if (state == State.DRAGGING || state == State.THROWN) {
            startLoop()
            return
        }
        if (cur.climbing && !cur.flying && climbingSurface != ClimbingSurface.FLOOR) {
            beginClimbingSwitchExit(cur)
            startLoop()
            return
        }
        if (state != State.EXITING_SWITCH && state != State.EXITING_STOP) {
            exitDir = nearestExitDirection()
        }
        climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
        state = State.EXITING_SWITCH
        startLoop()
    }

    private fun beginShinyTransition(pet: PetEntry, useShiny: Boolean) {
        val sheet = PetRepository.loadSpritesheet(this, pet, useShiny) ?: return
        cancelShinyTransition()
        shinyTransitionBitmap = sheet
        shinyTransitionTarget = useShiny
        shinyTransitionActive = true
        shinyTransitionElapsedMs = 0L
        shinyTransitionSwapped = false
        spriteView?.setShinyTransitionProgress(0f)
        startLoop()
    }

    private fun cancelShinyTransition() {
        shinyTransitionBitmap?.let { if (!it.isRecycled) it.recycle() }
        shinyTransitionBitmap = null
        shinyTransitionActive = false
        shinyTransitionElapsedMs = 0L
        shinyTransitionSwapped = false
        spriteView?.setShinyTransitionProgress(null)
    }

    private fun updateShinyTransition(dtMs: Long) {
        if (!shinyTransitionActive) return
        shinyTransitionElapsedMs += dtMs
        val progress = (shinyTransitionElapsedMs.toFloat() / SHINY_TRANSITION_DURATION_MS).coerceIn(0f, 1f)
        spriteView?.setShinyTransitionProgress(progress)

        if (!shinyTransitionSwapped && shinyTransitionElapsedMs >= SHINY_TRANSITION_DURATION_MS / 2) {
            val pet = currentPet
            val sheet = shinyTransitionBitmap
            if (pet != null && sheet != null) {
                shinyTransitionBitmap = null
                spriteView?.setSprite(sheet, pet.cellW, pet.cellH)
                currentShiny = shinyTransitionTarget
                shinyTransitionSwapped = true
            }
        }

        if (shinyTransitionElapsedMs >= SHINY_TRANSITION_DURATION_MS) {
            spriteView?.setShinyTransitionProgress(null)
            shinyTransitionActive = false
            shinyTransitionElapsedMs = 0L
            shinyTransitionSwapped = false
        }
    }

    private fun spawnPet(pet: PetEntry, shiny: Boolean, fromSide: Int?) {
        cancelShinyTransition()
        val useShiny = shiny && pet.hasShiny
        val sheet = PetRepository.loadSpritesheet(this, pet, useShiny)
            ?: PetRepository.loadSpritesheet(this, pet, false)
            ?: run {
                stopSelf()
                return
            }

        currentPet = pet
        currentShiny = useShiny

        recomputeDimensions(pet, keepGrounded = false)

        val view = spriteView ?: SpriteView(this).also { sv ->
            sv.setOnTouchListener { _, event -> handleTouch(event) }
            spriteView = sv
        }
        view.setSprite(sheet, pet.cellW, pet.cellH)
        view.setSurfaceAngle(0)

        val enterFromLeft = when (fromSide) {
            -1 -> true
            1 -> false
            else -> Random.nextBoolean()
        }
        posX = if (enterFromLeft) -viewW.toFloat() else screenW.toFloat()
        posY = if (pet.flying) computeFlyTargetY() else computeFloorY(pet)
        targetX = randomInsideX()
        velX = 0f
        velY = 0f
        bobPhase = 0f
        climbingSurface = ClimbingSurface.FLOOR
        climbTarget = 0f
        climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
        climbSwitchExitDirection = 0
        stopRequested = false
        surfaceAngle = 0
        animFrame = 0
        animAccumMs = 0L
        state = State.ENTERING

        val params = layoutParams ?: WindowManager.LayoutParams(
            viewW,
            viewH,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            overlayFlags(),
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            layoutParams = this
        }

        params.width = viewW
        params.height = viewH
        params.flags = overlayFlags()
        params.x = posX.roundToInt()
        params.y = posY.roundToInt()

        if (view.parent == null) {
            windowManager.addView(view, params)
        } else {
            windowManager.updateViewLayout(view, params)
        }

        updateNotification(pet.name)
        lastTickMs = SystemClock.uptimeMillis()
        startLoop()
    }

    private fun handleTouch(event: MotionEvent): Boolean {
        val pet = currentPet ?: return false
        if (!prefs.canGrab || state == State.EXITING_STOP || state == State.EXITING_SWITCH) return false

        when (event.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                velocityTracker?.recycle()
                velocityTracker = VelocityTracker.obtain()
                // Use raw screen coordinates so velocity isn't skewed by moving the overlay window
                val rawEvent = MotionEvent.obtain(event)
                rawEvent.setLocation(event.rawX, event.rawY)
                velocityTracker?.addMovement(rawEvent)
                rawEvent.recycle()

                state = State.DRAGGING
                climbingSurface = ClimbingSurface.FLOOR
                climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
                surfaceAngle = 0
                spriteView?.setSurfaceAngle(0)
                velX = 0f
                velY = 0f
                dragStartRawX = event.rawX
                dragStartRawY = event.rawY
                dragStartX = posX
                dragStartY = posY
                return true
            }

            MotionEvent.ACTION_MOVE -> {
                if (state == State.DRAGGING) {
                    val rawEvent = MotionEvent.obtain(event)
                    rawEvent.setLocation(event.rawX, event.rawY)
                    velocityTracker?.addMovement(rawEvent)
                    rawEvent.recycle()

                    val dx = event.rawX - dragStartRawX
                    val dy = event.rawY - dragStartRawY
                    val maxX = (screenW - viewW).coerceAtLeast(0).toFloat()
                    val maxY = if (pet.flying) (screenH - viewH).coerceAtLeast(0).toFloat() else computeFloorY(pet)
                    posX = (dragStartX + dx).coerceIn(0f, maxX)
                    posY = (dragStartY + dy).coerceIn(0f, maxY)
                    applyLayout()
                }
                return true
            }

            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                if (state == State.DRAGGING) {
                    val maxSpeed = 2400f * resources.displayMetrics.density * 0.55f
                    velocityTracker?.let { vt ->
                        val rawEvent = MotionEvent.obtain(event)
                        rawEvent.setLocation(event.rawX, event.rawY)
                        vt.addMovement(rawEvent)
                        rawEvent.recycle()
                        vt.computeCurrentVelocity(1000, maxSpeed)
                        velX = vt.xVelocity * 0.85f
                        velY = vt.yVelocity * 0.85f
                        vt.recycle()
                    }
                    velocityTracker = null

                    val speed = hypot(velX, velY)
                    val floor = computeFloorY(pet)
                    val shouldThrow = if (pet.flying) {
                        speed > 140f
                    } else {
                        posY < floor - 4f || speed > 140f
                    }
                    if (shouldThrow) {
                        state = State.THROWN
                    } else {
                        velX = 0f
                        velY = 0f
                        idleUntilMs = SystemClock.uptimeMillis() + Random.nextLong(1200L, 2800L)
                        state = State.IDLE
                    }
                }
                return true
            }
        }
        return false
    }

    private fun updateSimulation(dtSec: Float, dtMs: Long, nowMs: Long) {
        val pet = currentPet ?: return
        updateShinyTransition(dtMs)
        val speedPx = (pet.speed.coerceAtLeast(1f) * 34f) * resources.displayMetrics.density * 0.55f
        val exitSpeedPx = speedPx * 1.45f
        val floorY = computeFloorY(pet)

        if (
            stopRequested
            && state != State.EXITING_STOP
            && state != State.EXITING_SWITCH
        ) {
            if (
                pet.climbing
                && !pet.flying
                && climbingSurface != ClimbingSurface.FLOOR
                && state != State.DRAGGING
                && state != State.THROWN
                && state != State.CLIMBING_SWITCH_EXIT
            ) {
                beginClimbingSwitchExit(pet)
            } else if (state != State.CLIMBING_SWITCH_EXIT && canBeginSwitchExit(pet, floorY)) {
                exitDir = nearestExitDirection()
                state = State.EXITING_STOP
            }
        }

        if (
            pendingPetId != null
            && !stopRequested
            && state != State.EXITING_SWITCH
            && state != State.EXITING_STOP
        ) {
            if (
                pet.climbing
                && !pet.flying
                && climbingSurface != ClimbingSurface.FLOOR
                && state != State.DRAGGING
                && state != State.THROWN
                && state != State.CLIMBING_SWITCH_EXIT
            ) {
                beginClimbingSwitchExit(pet)
            } else if (canBeginSwitchExit(pet, floorY)) {
                exitDir = nearestExitDirection()
                state = State.EXITING_SWITCH
            }
        }

        var animRow = 0 // 0=idle, 1=walk_l, 2=walk_r
        var isMoving = false

        when (state) {
            State.ENTERING -> {
                val dx = targetX - posX
                if (abs(dx) <= speedPx * dtSec + 2f) {
                    posX = targetX
                    idleUntilMs = nowMs + Random.nextLong(1400L, 3500L)
                    state = State.IDLE
                } else {
                    val dir = if (dx > 0) 1f else -1f
                    posX += dir * speedPx * dtSec
                    animRow = if (dir > 0) 2 else 1
                    isMoving = true
                }
            }

            State.IDLE -> {
                if (pendingPetId == null && nowMs >= idleUntilMs) {
                    if (pet.climbing && !pet.flying && climbingSurface != ClimbingSurface.FLOOR) {
                        startRandomClimbWalk(floorY)
                    } else {
                        targetX = randomInsideX()
                        state = State.WALKING
                    }
                }
            }

            State.WALKING -> {
                val dx = targetX - posX
                if (abs(dx) <= speedPx * dtSec + 2f) {
                    val maxX = (screenW - viewW).coerceAtLeast(0).toFloat()
                    val atLeftWall = targetX <= 1f && maxX > 1f
                    val atRightWall = targetX >= maxX - 1f && maxX > 1f
                    if (pet.climbing && !pet.flying && (atLeftWall || atRightWall)) {
                        if (atLeftWall) {
                            climbingSurface = ClimbingSurface.LEFT_WALL
                            posX = computeLeftWallX()
                            surfaceAngle = 90
                        } else {
                            climbingSurface = ClimbingSurface.RIGHT_WALL
                            posX = computeRightWallX()
                            surfaceAngle = 270
                        }
                        climbTarget = nextVerticalClimbTarget(
                            posY,
                            floorY,
                            computeClimbCeilingY(pet),
                        )
                        animRow = climbingFrameRow(climbingSurface, -1f)
                        state = State.CLIMBING
                        isMoving = true
                    } else {
                        posX = targetX
                        idleUntilMs = nowMs + Random.nextLong(1800L, 4200L)
                        state = State.IDLE
                    }
                } else {
                    val dir = if (dx > 0) 1f else -1f
                    posX += dir * speedPx * dtSec
                    animRow = if (dir > 0) 2 else 1
                    isMoving = true
                }
            }

            State.CLIMBING -> {
                val result = advanceClimbingMovement(pet, speedPx * dtSec, nowMs, floorY)
                animRow = result.first
                isMoving = result.second
            }

            State.CLIMBING_SWITCH_EXIT -> {
                val result = advanceClimbingSwitchExit(pet, speedPx * dtSec)
                animRow = result.first
                isMoving = result.second
            }

            State.DRAGGING -> {
                animRow = 0
            }

            State.THROWN -> {
                val maxX = (screenW - viewW).coerceAtLeast(0).toFloat()
                if (pet.flying) {
                    // Air drag momentum for thrown flyers, then gently return to configured fly height
                    val maxY = (screenH - viewH).coerceAtLeast(0).toFloat()
                    posX += velX * dtSec
                    posY += velY * dtSec
                    if (posX < 0f) {
                        posX = 0f
                        velX = -velX * 0.55f
                    } else if (posX > maxX) {
                        posX = maxX
                        velX = -velX * 0.55f
                    }
                    if (posY < 0f) {
                        posY = 0f
                        velY = -velY * 0.55f
                    } else if (posY > maxY) {
                        posY = maxY
                        velY = -velY * 0.55f
                    }
                    val airDrag = (1f - 2.6f * dtSec).coerceAtLeast(0f)
                    velX *= airDrag
                    velY *= airDrag
                    animRow = if (abs(velX) > 25f) (if (velX > 0f) 2 else 1) else 0
                    isMoving = abs(velX) > 25f
                    if (hypot(velX, velY) < 45f) {
                        velX = 0f
                        velY = 0f
                        idleUntilMs = nowMs + Random.nextLong(1000L, 2200L)
                        state = State.IDLE
                    }
                } else {
                    val gravity = 2100f * resources.displayMetrics.density * 0.55f
                    val minBounceVy = 220f * resources.displayMetrics.density * 0.55f
                    velY += gravity * dtSec
                    posX += velX * dtSec
                    posY += velY * dtSec

                    val hitSurface = if (pet.climbing && !pet.flying) {
                        when {
                            posY <= computeClimbCeilingY(pet) && velY < 0f -> ClimbingSurface.CEILING
                            posX <= 0f && velX < 0f -> ClimbingSurface.LEFT_WALL
                            posX >= maxX && velX > 0f -> ClimbingSurface.RIGHT_WALL
                            posY >= floorY && velY > 0f -> ClimbingSurface.FLOOR
                            else -> null
                        }
                    } else {
                        null
                    }

                    if (hitSurface != null) {
                        attachClimberToSurface(pet, hitSurface, nowMs)
                    } else {
                        if (posX < 0f) {
                            posX = 0f
                            velX = -velX * 0.6f
                        } else if (posX > maxX) {
                            posX = maxX
                            velX = -velX * 0.6f
                        }
                        if (posY < 0f) {
                            posY = 0f
                            velY = -velY * 0.45f
                        }
                        if (posY >= floorY) {
                            posY = floorY
                            if (abs(velY) > minBounceVy) {
                                velY = -velY * 0.45f
                                velX *= 0.72f
                            } else {
                                velY = 0f
                                val floorFriction = (1f - 6.5f * dtSec).coerceAtLeast(0f)
                                velX *= floorFriction
                                if (abs(velX) < 35f) {
                                    velX = 0f
                                    idleUntilMs = nowMs + Random.nextLong(1200L, 2600L)
                                    state = State.IDLE
                                }
                            }
                        }
                    }
                }
            }

            State.EXITING_STOP, State.EXITING_SWITCH -> {
                posX += exitDir * exitSpeedPx * dtSec
                animRow = if (pet.climbing && climbingSurface == ClimbingSurface.CEILING) {
                    climbingFrameRow(climbingSurface, exitDir.toFloat())
                } else {
                    if (exitDir > 0) 2 else 1
                }
                isMoving = true

                val offLeft = posX + viewW <= -16f
                val offRight = posX >= screenW + 16f
                if (offLeft || offRight) {
                    if (state == State.EXITING_SWITCH && pendingPetId != null) {
                        val nextId = prefs.selectedPetId ?: pendingPetId!!
                        val nextShiny = prefs.useShiny
                        pendingPetId = null
                        val nextPet = PetRepository.findById(this, nextId)
                        if (nextPet != null) {
                            // Enter from the same side the previous Pokemon exited
                            val enterSide = if (offRight) 1 else -1
                            spawnPet(nextPet, nextShiny, fromSide = enterSide)
                            return
                        }
                    }
                    cleanupAndStop()
                    return
                }
            }
        }

        // Gentle constant-speed flying return to configured height (no sudden snapping)
        if (pet.flying && state != State.DRAGGING && state != State.THROWN) {
            bobPhase += dtSec * 2.0f
            val baseTargetY = computeFlyTargetY()
            val maxY = (screenH - viewH).coerceAtLeast(0).toFloat()
            val bobAmp = 10f * resources.displayMetrics.density * 0.5f
            val targetWithBob = (baseTargetY + sin(bobPhase) * bobAmp).coerceIn(0f, maxY)
            val flyVerticalSpeed = 48f * resources.displayMetrics.density * 0.55f
            val dy = targetWithBob - posY
            val maxStep = flyVerticalSpeed * dtSec
            if (abs(dy) <= maxStep) {
                posY = targetWithBob
            } else {
                posY += if (dy > 0f) maxStep else -maxStep
            }
        } else if (
            !pet.flying
            && state != State.DRAGGING
            && state != State.THROWN
            && state != State.CLIMBING
            && !(pet.climbing && climbingSurface != ClimbingSurface.FLOOR)
        ) {
            posY = floorY
        }

        // Advance sprite frame
        val frameInterval = if (isMoving) pet.frameActiveMs else pet.frameIdleMs
        animAccumMs += dtMs
        if (animAccumMs >= frameInterval) {
            animAccumMs %= frameInterval
            animFrame = (animFrame + 1) % 4
        }

        spriteView?.setFrame(animRow, animFrame)
        spriteView?.setSurfaceAngle(surfaceAngle)
        applyLayout()
    }

    private fun startRandomClimbWalk(floorY: Float) {
        val ceilingY = currentPet?.let(::computeClimbCeilingY) ?: return
        when (climbingSurface) {
            ClimbingSurface.LEFT_WALL, ClimbingSurface.RIGHT_WALL -> {
                climbTarget = nextVerticalClimbTarget(posY, floorY, ceilingY)
            }
            ClimbingSurface.CEILING -> {
                climbTarget = nextHorizontalClimbTarget(posX)
            }
            ClimbingSurface.FLOOR -> return
        }
        state = State.CLIMBING
    }

    private fun nextVerticalClimbTarget(currentY: Float, floorY: Float, ceilingY: Float): Float {
        val minDistance = ((floorY - ceilingY) * 0.12f).coerceAtLeast(1f)
        repeat(4) {
            val choice = Random.nextFloat()
            val target = when {
                choice < 0.22f -> ceilingY
                choice < 0.44f -> floorY
                else -> Random.nextFloat() * (floorY - ceilingY).coerceAtLeast(0f) + ceilingY
            }
            if (abs(target - currentY) >= minDistance) return target
        }
        return if (currentY <= (floorY + ceilingY) / 2f) floorY else ceilingY
    }

    private fun nextHorizontalClimbTarget(currentX: Float): Float {
        val left = computeLeftWallX()
        val right = computeRightWallX()
        val minDistance = ((right - left) * 0.12f).coerceAtLeast(1f)
        repeat(4) {
            val choice = Random.nextFloat()
            val target = when {
                choice < 0.22f -> left
                choice < 0.44f -> right
                else -> Random.nextFloat() * (right - left).coerceAtLeast(0f) + left
            }
            if (abs(target - currentX) >= minDistance) return target
        }
        return if (currentX <= (left + right) / 2f) right else left
    }

    private fun nextFloorTargetFromWall(wall: ClimbingSurface): Float {
        val maxX = (screenW - viewW).coerceAtLeast(0).toFloat()
        val minTravel = (viewW * 0.25f).coerceAtLeast(12f)
        val rangeStart = if (wall == ClimbingSurface.LEFT_WALL) {
            (posX + minTravel).coerceIn(0f, maxX)
        } else {
            0f
        }
        val rangeEnd = if (wall == ClimbingSurface.RIGHT_WALL) {
            (posX - minTravel).coerceIn(0f, maxX)
        } else {
            maxX
        }
        if (rangeEnd <= rangeStart) return if (wall == ClimbingSurface.LEFT_WALL) maxX else 0f
        return rangeStart + Random.nextFloat() * (rangeEnd - rangeStart)
    }

    private fun advanceClimbingMovement(
        pet: PetEntry,
        step: Float,
        nowMs: Long,
        floorY: Float,
    ): Pair<Int, Boolean> {
        val ceilingY = computeClimbCeilingY(pet)
        when (climbingSurface) {
            ClimbingSurface.LEFT_WALL, ClimbingSurface.RIGHT_WALL -> {
                val oldSurface = climbingSurface
                posX = if (climbingSurface == ClimbingSurface.LEFT_WALL) {
                    computeLeftWallX()
                } else {
                    computeRightWallX()
                }
                val targetY = climbTarget.coerceIn(ceilingY, floorY)
                val direction = if (targetY >= posY) 1f else -1f
                if (abs(targetY - posY) <= step + 2f) {
                    posY = targetY
                    if (targetY <= ceilingY + 2f) {
                        posY = ceilingY
                        climbingSurface = ClimbingSurface.CEILING
                        surfaceAngle = 180
                        climbTarget = nextHorizontalClimbTarget(posX)
                        state = State.CLIMBING
                    } else if (targetY >= floorY - 2f) {
                        posY = floorY
                        climbingSurface = ClimbingSurface.FLOOR
                        surfaceAngle = 0
                        targetX = nextFloorTargetFromWall(oldSurface)
                        state = State.WALKING
                    } else {
                        climbTarget = nextVerticalClimbTarget(posY, floorY, ceilingY)
                        state = State.IDLE
                        idleUntilMs = nowMs + Random.nextLong(1800L, 4200L)
                        return 0 to false
                    }
                    return if (climbingSurface == ClimbingSurface.FLOOR) {
                        (if (targetX > posX) 2 else 1) to true
                    } else {
                        climbingFrameRow(oldSurface, direction) to true
                    }
                }
                posY += direction * step
                return climbingFrameRow(climbingSurface, direction) to true
            }

            ClimbingSurface.CEILING -> {
                val oldSurface = climbingSurface
                posY = ceilingY
                val left = computeLeftWallX()
                val right = computeRightWallX()
                val target = climbTarget.coerceIn(left, right)
                val direction = if (target >= posX) 1f else -1f
                if (abs(target - posX) <= step + 2f) {
                    posX = target
                    if (target <= left + 2f) {
                        posX = left
                        climbingSurface = ClimbingSurface.LEFT_WALL
                        surfaceAngle = 90
                        climbTarget = nextVerticalClimbTarget(posY, floorY, ceilingY)
                    } else if (target >= right - 2f) {
                        posX = right
                        climbingSurface = ClimbingSurface.RIGHT_WALL
                        surfaceAngle = 270
                        climbTarget = nextVerticalClimbTarget(posY, floorY, ceilingY)
                    } else {
                        climbTarget = nextHorizontalClimbTarget(posX)
                        state = State.IDLE
                        idleUntilMs = nowMs + Random.nextLong(1800L, 4200L)
                        return 0 to false
                    }
                    state = State.CLIMBING
                    return climbingFrameRow(oldSurface, direction) to true
                }
                posX += direction * step
                return climbingFrameRow(climbingSurface, direction) to true
            }

            ClimbingSurface.FLOOR -> {
                state = State.IDLE
                idleUntilMs = nowMs + Random.nextLong(900L, 2400L)
                return 0 to false
            }
        }
    }

    private fun beginClimbingSwitchExit(pet: PetEntry) {
        val floorY = computeFloorY(pet)
        val ceilingY = computeClimbCeilingY(pet)
        when (climbingSurface) {
            ClimbingSurface.LEFT_WALL -> {
                climbSwitchExitDirection = 1
                climbSwitchExitPhase = if (abs(floorY - posY) <= abs(posY - ceilingY)) {
                    ClimbSwitchExitPhase.TO_FLOOR
                } else {
                    ClimbSwitchExitPhase.TO_CEILING
                }
            }
            ClimbingSurface.RIGHT_WALL -> {
                climbSwitchExitDirection = -1
                climbSwitchExitPhase = if (abs(floorY - posY) <= abs(posY - ceilingY)) {
                    ClimbSwitchExitPhase.TO_FLOOR
                } else {
                    ClimbSwitchExitPhase.TO_CEILING
                }
            }
            ClimbingSurface.CEILING -> {
                climbSwitchExitDirection = nearestExitDirection()
                climbSwitchExitTargetX = if (climbSwitchExitDirection > 0) {
                    computeRightWallX()
                } else {
                    computeLeftWallX()
                }
                climbSwitchExitPhase = ClimbSwitchExitPhase.ACROSS_CEILING
            }
            ClimbingSurface.FLOOR -> return
        }
        state = State.CLIMBING_SWITCH_EXIT
    }

    private fun advanceClimbingSwitchExit(pet: PetEntry, step: Float): Pair<Int, Boolean> {
        val floorY = computeFloorY(pet)
        val ceilingY = computeClimbCeilingY(pet)
        when (climbSwitchExitPhase) {
            ClimbSwitchExitPhase.TO_FLOOR, ClimbSwitchExitPhase.TO_CEILING -> {
                val goingToFloor = climbSwitchExitPhase == ClimbSwitchExitPhase.TO_FLOOR
                val targetY = if (goingToFloor) floorY else ceilingY
                posX = if (climbingSurface == ClimbingSurface.LEFT_WALL) {
                    computeLeftWallX()
                } else {
                    computeRightWallX()
                }
                val direction = if (targetY >= posY) 1f else -1f
                if (abs(targetY - posY) <= step + 2f) {
                    posY = targetY
                    if (goingToFloor) {
                        climbingSurface = ClimbingSurface.FLOOR
                        surfaceAngle = 0
                        climbSwitchExitPhase = ClimbSwitchExitPhase.ACROSS_FLOOR
                    } else {
                        climbingSurface = ClimbingSurface.CEILING
                        surfaceAngle = 180
                        climbSwitchExitPhase = ClimbSwitchExitPhase.ACROSS_CEILING
                    }
                    climbSwitchExitTargetX = if (climbSwitchExitDirection > 0) {
                        computeRightWallX()
                    } else {
                        computeLeftWallX()
                    }
                    val acrossDirection = if (climbSwitchExitTargetX >= posX) 1f else -1f
                    return climbingFrameRow(climbingSurface, acrossDirection) to true
                }
                posY += direction * step
                return climbingFrameRow(climbingSurface, direction) to true
            }

            ClimbSwitchExitPhase.ACROSS_FLOOR, ClimbSwitchExitPhase.ACROSS_CEILING -> {
                val acrossCeiling = climbSwitchExitPhase == ClimbSwitchExitPhase.ACROSS_CEILING
                if (acrossCeiling) posY = ceilingY else posY = floorY
                val dx = climbSwitchExitTargetX - posX
                if (abs(dx) <= step + 2f) {
                    posX = climbSwitchExitTargetX
                    if (acrossCeiling) {
                        climbingSurface = ClimbingSurface.CEILING
                        surfaceAngle = 180
                    } else {
                        climbingSurface = ClimbingSurface.FLOOR
                        surfaceAngle = 0
                    }
                    exitDir = climbSwitchExitDirection
                    climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
                    state = if (stopRequested) State.EXITING_STOP else State.EXITING_SWITCH
                    val exitRow = if (acrossCeiling) {
                        climbingFrameRow(ClimbingSurface.CEILING, exitDir.toFloat())
                    } else {
                        if (exitDir > 0) 2 else 1
                    }
                    return exitRow to true
                }
                val direction = if (dx > 0f) 1f else -1f
                posX += direction * step
                val animationSurface = if (acrossCeiling) {
                    ClimbingSurface.CEILING
                } else {
                    ClimbingSurface.FLOOR
                }
                return climbingFrameRow(animationSurface, direction) to true
            }

            ClimbSwitchExitPhase.NONE -> {
                state = State.IDLE
                idleUntilMs = SystemClock.uptimeMillis()
                return 0 to false
            }
        }
    }

    private fun attachClimberToSurface(pet: PetEntry, surface: ClimbingSurface, nowMs: Long) {
        climbingSurface = surface
        when (surface) {
            ClimbingSurface.LEFT_WALL -> {
                posX = computeLeftWallX()
                posY = posY.coerceIn(computeClimbCeilingY(pet), computeFloorY(pet))
                surfaceAngle = 90
            }
            ClimbingSurface.RIGHT_WALL -> {
                posX = computeRightWallX()
                posY = posY.coerceIn(computeClimbCeilingY(pet), computeFloorY(pet))
                surfaceAngle = 270
            }
            ClimbingSurface.CEILING -> {
                posX = posX.coerceIn(computeLeftWallX(), computeRightWallX())
                posY = computeClimbCeilingY(pet)
                surfaceAngle = 180
            }
            ClimbingSurface.FLOOR -> {
                posY = computeFloorY(pet)
                surfaceAngle = 0
            }
        }
        velX = 0f
        velY = 0f
        climbSwitchExitPhase = ClimbSwitchExitPhase.NONE
        idleUntilMs = nowMs + Random.nextLong(700L, 1600L)
        state = State.IDLE
    }

    private fun climbingFrameRow(surface: ClimbingSurface, direction: Float): Int =
        when (surface) {
            ClimbingSurface.LEFT_WALL -> if (direction < 0f) 1 else 2
            ClimbingSurface.RIGHT_WALL -> if (direction < 0f) 2 else 1
            ClimbingSurface.CEILING -> if (direction > 0f) 1 else 2
            ClimbingSurface.FLOOR -> if (direction > 0f) 2 else 1
        }

    private fun recomputeDimensions(pet: PetEntry, keepGrounded: Boolean) {
        val density = resources.displayMetrics.density
        // 50% maps strictly to 1.0x (the original default size)
        val scaleFactor = 0.4f + (prefs.sizePercent / 100f) * 1.2f
        val baseHeightPx = pet.size.coerceIn(52, 112) * 1.15f * density
        val targetHeightPx = (baseHeightPx * scaleFactor).roundToInt().coerceAtLeast((24 * density).roundToInt())
        val aspect = pet.cellW.toFloat() / pet.cellH.coerceAtLeast(1).toFloat()

        val oldW = viewW
        val oldH = viewH
        viewH = targetHeightPx
        viewW = (targetHeightPx * aspect).roundToInt().coerceAtLeast(targetHeightPx / 2)

        if (keepGrounded) {
            // Keep horizontally centered while resizing
            posX += (oldW - viewW) / 2f
            if (state == State.THROWN) {
                posY += (oldH - viewH) / 2f
            } else if (!pet.flying) {
                posY += (oldH - viewH) / 2f
                when (climbingSurface) {
                    ClimbingSurface.FLOOR -> posY = computeFloorY(pet)
                    ClimbingSurface.LEFT_WALL -> posX = computeLeftWallX()
                    ClimbingSurface.RIGHT_WALL -> posX = computeRightWallX()
                    ClimbingSurface.CEILING -> posY = computeClimbCeilingY(pet)
                }
            } else {
                posY += (oldH - viewH) / 2f
            }
        }

        layoutParams?.let { p ->
            p.width = viewW
            p.height = viewH
        }
    }

    private fun overlayFlags(): Int {
        var flags = WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN
        if (!prefs.canGrab) flags = flags or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE
        return flags
    }

    private fun updateTouchabilityFlags() {
        val params = layoutParams ?: return
        params.flags = if (prefs.canGrab) {
            params.flags and WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE.inv()
        } else {
            params.flags or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE
        }
    }

    private fun applyLayout() {
        val view = spriteView ?: return
        val params = layoutParams ?: return
        if (view.parent == null) return
        params.x = posX.roundToInt()
        params.y = posY.roundToInt()
        try {
            windowManager.updateViewLayout(view, params)
        } catch (_: IllegalArgumentException) {
            // View already detached
        }
    }

    private fun computeFloorY(pet: PetEntry): Float {
        val density = resources.displayMetrics.density
        val navMargin = 48f * density
        val userOffsetPx = prefs.groundOffsetDp * density
        val offset = pet.offsetY * density * 0.35f
        return (screenH - viewH - navMargin - userOffsetPx + offset).coerceAtLeast(0f)
    }

    private fun computeClimbCeilingY(pet: PetEntry): Float =
        (prefs.ceilingOffsetDp * resources.displayMetrics.density)
            .coerceAtMost(computeFloorY(pet))

    private fun computeLeftWallX(): Float {
        val maxX = (screenW - viewW).coerceAtLeast(0).toFloat()
        val offset = prefs.wallOffsetDp * resources.displayMetrics.density
        return offset.coerceAtMost(maxX / 2f)
    }

    private fun computeRightWallX(): Float =
        (screenW - viewW).coerceAtLeast(0) - computeLeftWallX()

    private fun computeFlyTargetY(): Float {
        val topMargin = 0f
        val maxY = (screenH - viewH).coerceAtLeast(0).toFloat()
        // 0% = bottom of screen, 100% = top of screen
        val ratio = (100 - prefs.flyHeightPercent) / 100f
        return (topMargin + maxY * ratio).coerceIn(topMargin, maxY)
    }

    private fun randomInsideX(): Float {
        val maxX = (screenW - viewW).coerceAtLeast(0).toFloat()
        val pet = currentPet
        if (
            pet?.climbing == true
            && !pet.flying
            && maxX > 0f
            && Random.nextFloat() < 0.25f
        ) {
            return if (Random.nextBoolean()) 0f else maxX
        }

        val margin = (24 * resources.displayMetrics.density)
        val innerMaxX = (screenW - viewW - margin).coerceAtLeast(margin)
        return if (innerMaxX <= margin) margin else Random.nextFloat() * (innerMaxX - margin) + margin
    }

    private fun nearestExitDirection(): Int {
        val center = posX + viewW / 2f
        return if (center >= screenW / 2f) 1 else -1
    }

    private fun canBeginSwitchExit(pet: PetEntry, floorY: Float): Boolean {
        if (state == State.DRAGGING || state == State.THROWN) return false
        val density = resources.displayMetrics.density
        return if (pet.flying) {
            val bobAmplitude = 10f * density * 0.5f
            abs(posY - computeFlyTargetY()) <= bobAmplitude + 2f
        } else {
            (!pet.climbing || climbingSurface == ClimbingSurface.FLOOR)
                && abs(posY - floorY) <= 2f
                && abs(velY) <= 1f
        }
    }

    private fun updateScreenMetrics() {
        val dm = DisplayMetrics()
        @Suppress("DEPRECATION")
        windowManager.defaultDisplay.getRealMetrics(dm)
        screenW = dm.widthPixels
        screenH = dm.heightPixels
    }

    private fun startLoop() {
        if (!loopRunning && screenOn) {
            loopRunning = true
            lastTickMs = SystemClock.uptimeMillis()
            handler.post(tickRunnable)
        }
    }

    private fun stopLoop() {
        loopRunning = false
        handler.removeCallbacks(tickRunnable)
    }

    private fun cleanupAndStop() {
        stopLoop()
        cancelShinyTransition()
        spriteView?.let { v ->
            if (v.parent != null) {
                try {
                    windowManager.removeView(v)
                } catch (_: IllegalArgumentException) {
                }
            }
            v.release()
        }
        spriteView = null
        currentPet = null
        stopRequested = false
        prefs.isEnabled = false
        sendBroadcast(Intent(BROADCAST_STOPPED).setPackage(packageName))
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = getSystemService(NotificationManager::class.java)
            val ch = NotificationChannel(
                CHANNEL_ID,
                getString(R.string.notif_channel_name),
                NotificationManager.IMPORTANCE_MIN
            ).apply {
                setShowBadge(false)
            }
            nm.createNotificationChannel(ch)
        }
    }

    private fun buildNotification(petName: String): Notification {
        val openIntent = PendingIntent.getActivity(
            this,
            0,
            Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.star_on)
            .setContentTitle(getString(R.string.notif_title))
            .setContentText(getString(R.string.notif_text, petName))
            .setPriority(NotificationCompat.PRIORITY_MIN)
            .setOngoing(true)
            .setContentIntent(openIntent)
            .build()
    }

    private fun updateNotification(petName: String) {
        val nm = getSystemService(NotificationManager::class.java)
        nm.notify(NOTIF_ID, buildNotification(petName))
    }

    override fun onDestroy() {
        stopLoop()
        cancelShinyTransition()
        try {
            unregisterReceiver(screenReceiver)
        } catch (_: IllegalArgumentException) {
        }
        spriteView?.let { v ->
            if (v.parent != null) {
                try {
                    windowManager.removeView(v)
                } catch (_: IllegalArgumentException) {
                }
            }
            v.release()
        }
        spriteView = null
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val ACTION_START = "com.deskmon.mobile.ACTION_START"
        const val ACTION_SWITCH = "com.deskmon.mobile.ACTION_SWITCH"
        const val ACTION_STOP_GRACEFUL = "com.deskmon.mobile.ACTION_STOP_GRACEFUL"
        const val ACTION_UPDATE_CONFIG = "com.deskmon.mobile.ACTION_UPDATE_CONFIG"
        const val BROADCAST_STOPPED = "com.deskmon.mobile.BROADCAST_STOPPED"

        const val EXTRA_PET_ID = "extra_pet_id"
        const val EXTRA_SHINY = "extra_shiny"
        const val EXTRA_RECOMPUTE_GEOMETRY = "extra_recompute_geometry"

        private const val CHANNEL_ID = "deskmon_overlay_channel"
        private const val NOTIF_ID = 1001
        private const val TICK_MS = 33L
        private const val SHINY_TRANSITION_DURATION_MS = 500L
    }
}
