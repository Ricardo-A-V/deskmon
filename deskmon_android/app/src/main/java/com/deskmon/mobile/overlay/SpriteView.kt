package com.deskmon.mobile.overlay

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.view.View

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

    private val srcRect = Rect()
    private val dstRect = Rect()
    private val paint = Paint().apply {
        isFilterBitmap = false
        isAntiAlias = false
        isDither = false
    }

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
        dstRect.set(0, 0, width, height)
        canvas.drawBitmap(bmp, srcRect, dstRect, paint)
    }
}
