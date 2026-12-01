package io.github.kaanfirat34.kumsaati

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.PorterDuff
import android.graphics.PorterDuffXfermode
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.util.AttributeSet
import android.view.View
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt

/** İki LED matrisi 45° döndürülmüş halde, köşelerinden birleşik olarak çizer. */
class HourglassView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
) : View(context, attrs) {

    var sim: HourglassSim? = null

    /** Kum saatinin ekrandaki dönüşü (radyan, saat yönü). Sensörsüz modda kullanılır. */
    var theta = 0f

    /** true ise kum saati her açıda dönebilecek şekilde küçültülür. */
    var fitRotation = false

    var ledColor: Int = 0xFFFFB020.toInt()
        set(value) {
            field = value
            sprite = buildSprite(value)
            invalidate()
        }

    private var sprite: Bitmap = buildSprite(ledColor)

    private val boardPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF0D0F13.toInt() }
    private val boardStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        color = 0xFF1E222A.toInt()
    }
    private val offPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0x0DFFFFFF }
    private val ledPaint = Paint(Paint.FILTER_BITMAP_FLAG).apply {
        xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) // üst üste binen ışıltı toplanır
    }
    private val rect = RectF()

    override fun onDraw(canvas: Canvas) {
        val s = sim ?: return
        val w = width.toFloat()
        val h = height.toFloat()
        // D: bir matrisin köşegen yüksekliği
        val d = if (fitRotation) min(w, h) * 0.94f / sqrt(5f) else min(w * 0.92f, h * 0.94f / 2f)
        val n = s.n
        val p = d / (SQRT2 * (n + 1.2f))
        val off = d / 2f + p * 0.15f

        canvas.save()
        canvas.translate(w / 2f, h / 2f)
        canvas.rotate(Math.toDegrees(theta.toDouble()).toFloat())
        drawMatrix(canvas, s.m[0], -off, p, n)
        drawMatrix(canvas, s.m[1], off, p, n)
        canvas.restore()
    }

    private fun drawMatrix(c: Canvas, g: ByteArray, cy: Float, p: Float, n: Int) {
        val size = p * (n + 1.2f)
        c.save()
        c.translate(0f, cy)
        c.rotate(45f)

        rect.set(-size / 2f, -size / 2f, size / 2f, size / 2f)
        c.drawRoundRect(rect, p * 0.7f, p * 0.7f, boardPaint)
        boardStroke.strokeWidth = max(1f, p * 0.08f)
        c.drawRoundRect(rect, p * 0.7f, p * 0.7f, boardStroke)

        val o = -n * p / 2f + p / 2f
        val r = p * 0.3f
        for (y in 0 until n) for (x in 0 until n) {
            if (g[y * n + x].toInt() == 0) c.drawCircle(o + x * p, o + y * p, r, offPaint)
        }

        val half = p * 1.3f
        for (y in 0 until n) for (x in 0 until n) {
            if (g[y * n + x].toInt() == 0) continue
            val cx = o + x * p
            val cyy = o + y * p
            rect.set(cx - half, cyy - half, cx + half, cyy + half)
            c.drawBitmap(sprite, null, rect, ledPaint)
        }
        c.restore()
    }

    private fun buildSprite(col: Int): Bitmap {
        val s = 128
        val bmp = Bitmap.createBitmap(s, s, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        fun withAlpha(a: Int) = (col and 0x00FFFFFF) or (a shl 24)
        val shader = RadialGradient(
            s / 2f, s / 2f, s / 2f,
            intArrayOf(Color.WHITE, col, col, withAlpha(0x66), withAlpha(0x1A), withAlpha(0)),
            floatArrayOf(0f, 0.12f, 0.30f, 0.36f, 0.6f, 1f),
            Shader.TileMode.CLAMP,
        )
        c.drawRect(0f, 0f, s.toFloat(), s.toFloat(), Paint().apply { this.shader = shader })
        return bmp
    }
}
