package io.github.kaanfirat34.kumsaati

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.hypot
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.random.Random

/**
 * Kum simülasyonu — web sürümündeki HourglassSim'in birebir karşılığı.
 *
 * İki N×N matris. Matris A'nın (N-1,N-1) köşesi, matris B'nin (0,0) köşesine
 * "boğaz" ile bağlı. Yer çekimi matrisin yerel koordinatında (lx, ly) verilir.
 */
class HourglassSim(val n: Int, val grains: Int) {

    val m = arrayOf(ByteArray(n * n), ByteArray(n * n))

    private val listX = IntArray(n * n)
    private val listY = IntArray(n * n)
    private val keys = FloatArray(n * n)

    init {
        fill(0)
    }

    /** Tüm taneleri "üst" hazneye (0 = A, 1 = B) boğaza yığılmış halde koyar. */
    fun fill(upper: Int) {
        m[0].fill(0)
        m[1].fill(0)
        val sgn = if (upper == 0) -1 else 1 // A: boğaz (n-1,n-1); B: boğaz (0,0)
        val cells = (0 until n * n).sortedWith(
            compareBy<Int>({ sgn * ((it % n) + (it / n)) }, { abs((it % n) - (it / n)) })
        )
        for (i in 0 until min(grains, n * n)) m[upper][cells[i]] = 1
    }

    fun count(k: Int): Int = m[k].count { it.toInt() != 0 }

    /** Bir fizik adımı. lx, ly: yerel yer çekimi (g birimiyle, ~ -1..1). */
    fun step(lx: Float, ly: Float) {
        val mag = hypot(lx, ly)
        if (mag < 0.2f) return // telefon düz duruyor
        var i = (atan2(ly, lx) / (PI.toFloat() / 4f)).roundToInt()
        i = ((i % 8) + 8) % 8
        val d = DIRS[i]
        val a1 = DIRS[(i + 1) % 8]
        val a2 = DIRS[(i + 7) % 8]
        val pMove = min(1f, 0.35f + mag * 0.7f) // eğim azsa yavaş akar
        for (g in m) stepMatrix(g, d, a1, a2, pMove)
    }

    private fun stepMatrix(g: ByteArray, d: IntArray, a1: IntArray, a2: IntArray, pMove: Float) {
        var cnt = 0
        for (idx in 0 until n * n) {
            if (g[idx].toInt() == 0) continue
            val x = idx % n
            val y = idx / n
            listX[cnt] = x
            listY[cnt] = y
            // yer çekimi yönünde en ilerideki tane önce işlenir
            keys[cnt] = x * d[0] + y * d[1] + Random.nextFloat() * 0.3f
            cnt++
        }
        val order = (0 until cnt).sortedByDescending { keys[it] }
        for (j in order) {
            if (Random.nextFloat() > pMove) continue
            val x = listX[j]
            val y = listY[j]
            val first = if (Random.nextBoolean()) a1 else a2
            val second = if (first === a1) a2 else a1
            if (!tryMove(g, x, y, d) && !tryMove(g, x, y, first)) tryMove(g, x, y, second)
        }
    }

    private fun tryMove(g: ByteArray, x: Int, y: Int, o: IntArray): Boolean {
        val nx = x + o[0]
        val ny = y + o[1]
        if (nx < 0 || ny < 0 || nx >= n || ny >= n) return false
        if (g[ny * n + nx].toInt() != 0) return false
        // çapraz geçişte iki yan komşu da doluysa sıkışır, geçemez
        if (o[0] != 0 && o[1] != 0 && g[y * n + nx].toInt() != 0 && g[ny * n + x].toInt() != 0) return false
        g[y * n + x] = 0
        g[ny * n + nx] = 1
        return true
    }

    /** Boğazdan tek tane geçirir. flow > 0: A→B, flow < 0: B→A. */
    fun transfer(flow: Int): Boolean {
        val a = m[0]
        val b = m[1]
        val ca = n * n - 1
        val cb = 0
        if (flow > 0 && a[ca].toInt() != 0 && b[cb].toInt() == 0) {
            a[ca] = 0; b[cb] = 1; return true
        }
        if (flow < 0 && b[cb].toInt() != 0 && a[ca].toInt() == 0) {
            b[cb] = 0; a[ca] = 1; return true
        }
        return false
    }

    companion object {
        private val DIRS = arrayOf(
            intArrayOf(1, 0), intArrayOf(1, 1), intArrayOf(0, 1), intArrayOf(-1, 1),
            intArrayOf(-1, 0), intArrayOf(-1, -1), intArrayOf(0, -1), intArrayOf(1, -1),
        )
    }
}
