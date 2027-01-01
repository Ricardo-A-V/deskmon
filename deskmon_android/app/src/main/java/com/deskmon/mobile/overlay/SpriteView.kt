package com.deskmon.mobile.overlay

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Rect
import android.view.View
import kotlin.math.min
import kotlin.math.roundToInt

/**
 * Draws a single cell from a 4x3 pixel-art spritesheet using nearest-neighbor scaling.
 * Row 0 = idle, Row 1 = walk_l, Row 2 = walk_r.
 */
class SpriteView(context: Context) : View(context) {
    private var sheet: Bitmap? = null
    private var cellW: Int = 64
    private var cellH: Int = 64
    private var row: Int = 0
    private var col: Int = 0
    private var surfaceAngle: Int = 0

    private val srcRect = Rect()
    private val dstRect = Rect()
    private val paint = Paint().apply {
        isFilterBitmap = false
        isAntiAlias = false
        isDither = false
    }
    private var shinyTransitionProgress: Float? = null
    private val flashPaint = Paint().apply {
        color = Color.rgb(255, 239, 170)
        style = Paint.Style.FILL
        isAntiAlias = false
    }
    private val pixelParticles = arrayOf(
        floatArrayOf(-2f, -3f, -5f, -7f),
        floatArrayOf(0f, -4f, 1f, -8f),
        floatArrayOf(3f, -2f, 7f, -5f),
        floatArrayOf(4f, 0f, 8f, 1f),
        floatArrayOf(2f, 3f, 5f, 7f),
        floatArrayOf(0f, 4f, -1f, 8f),
        floatArrayOf(-3f, 2f, -7f, 5f),
        floatArrayOf(-4f, 0f, -8f, -1f),
    )

    fun setSprite(bitmap: Bitmap?, cellWidth: Int, cellHeight: Int) {
        val old = sheet
        sheet = bitmap
        cellW = cellWidth.coerceAtLeast(1)
        cellH = cellHeight.coerceAtLeast(1)
        if (old != null && old !== bitmap && !old.isRecycled) {
            old.recycle()
        }
        invalidate()
    }

    fun setFrame(rowIndex: Int, colIndex: Int) {
        val r = rowIndex.coerceIn(0, 2)
        val c = colIndex.coerceIn(0, 3)
        if (r != row || c != col) {
            row = r
            col = c
            invalidate()
        }
    }

    fun setSurfaceAngle(angle: Int) {
        val normalized = ((angle % 360) + 360) % 360
        if (normalized != surfaceAngle) {
            surfaceAngle = normalized
            invalidate()
        }
    }

    fun setShinyTransitionProgress(progress: Float?) {
        shinyTransitionProgress = progress?.coerceIn(0f, 1f)
        invalidate()
    }

    fun release() {
        sheet?.let {
            if (!it.isRecycled) it.recycle()
        }
        sheet = null
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val bmp = sheet ?: return
        if (bmp.isRecycled) return

        val sx = (col * cellW).coerceAtMost(bmp.width - 1)
        val sy = (row * cellH).coerceAtMost(bmp.height - 1)
        srcRect.set(sx, sy, (sx + cellW).coerceAtMost(bmp.width), (sy + cellH).coerceAtMost(bmp.height))
        if (surfaceAngle % 180 == 0) {
            dstRect.set(0, 0, width, height)
        } else {
            val fitScale = min(
                height.toFloat() / cellW,
                width.toFloat() / cellH,
            )
            val drawW = (cellW * fitScale).roundToInt().coerceAtLeast(1)
            val drawH = (cellH * fitScale).roundToInt().coerceAtLeast(1)
            dstRect.set(
                (width - drawW) / 2,
                (height - drawH) / 2,
                (width + drawW) / 2,
                (height + drawH) / 2,
            )
        }
        canvas.save()
        canvas.rotate(surfaceAngle.toFloat(), width / 2f, height / 2f)
        canvas.drawBitmap(bmp, srcRect, dstRect, paint)
        canvas.restore()

        shinyTransitionProgress?.let { progress ->
            drawShinyFlash(canvas, progress)
        }
    }

    private fun drawShinyFlash(canvas: Canvas, progress: Float) {
        val cx = width / 2f
        val cy = height / 2f
        val unit = (min(width, height) / 22f).coerceAtLeast(2f)
        val growth = (progress * 2f).coerceIn(0f, 1f)

        if (progress <= 0.5f) {
            drawPixelStar(canvas, cx, cy, unit, 1 + (growth * 7f).toInt(), (growth * 255f).toInt())
            return
        }

        val dissolve = ((progress - 0.5f) * 2f).coerceIn(0f, 1f)
        drawPixelStar(canvas, cx, cy, unit, 8, ((1f - dissolve) * 255f).toInt())

        val spread = 1f - (1f - dissolve) * (1f - dissolve)
        val particleAlpha = (
            min(1f, dissolve * 2.5f) * (1f - dissolve) * 255f
        ).toInt()
        pixelParticles.forEachIndexed { index, particle ->
            flashPaint.color = if (index % 3 == 0) Color.WHITE else Color.rgb(255, 220, 125)
            flashPaint.alpha = particleAlpha
            val x = cx + (particle[0] + (particle[2] - particle[0]) * spread) * unit
            val y = cy + (particle[1] + (particle[3] - particle[1]) * spread) * unit
            canvas.drawRect(x, y, x + unit, y + unit, flashPaint)
        }
    }

    private fun drawPixelStar(
        canvas: Canvas,
        cx: Float,
        cy: Float,
        unit: Float,
        segments: Int,
        alpha: Int,
    ) {
        flashPaint.color = Color.rgb(255, 239, 170)
        flashPaint.alpha = alpha
        for (step in 1..segments) {
            val offset = step * unit
            canvas.drawRect(cx - unit / 2f, cy - offset, cx + unit / 2f, cy - offset + unit, flashPaint)
            canvas.drawRect(cx - unit / 2f, cy + offset - unit, cx + unit / 2f, cy + offset, flashPaint)
            canvas.drawRect(cx - offset, cy - unit / 2f, cx - offset + unit, cy + unit / 2f, flashPaint)
            canvas.drawRect(cx + offset - unit, cy - unit / 2f, cx + offset, cy + unit / 2f, flashPaint)
        }

        flashPaint.color = Color.WHITE
        flashPaint.alpha = alpha
        canvas.drawRect(cx - unit, cy - unit, cx + unit, cy + unit, flashPaint)
    }
}
