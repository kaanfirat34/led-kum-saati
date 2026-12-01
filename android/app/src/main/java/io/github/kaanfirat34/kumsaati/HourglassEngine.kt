package io.github.kaanfirat34.kumsaati

import kotlin.math.min

internal const val SQRT2 = 1.4142135f

/**
 * Zamanlama ve boğaz mantığı: simülasyonu sabit adımla ilerletir, taneleri
 * süreye göre boğazdan geçirir, kalan süreyi ve bitişi hesaplar.
 * gx, gy: ekran koordinatında yer çekimi (aşağı = +y, g birimiyle).
 */
class HourglassEngine(n: Int, grains: Int) {

    val sim = HourglassSim(n, grains)

    var minutes = 1
    var neckAcc = 0f
        private set
    var lastUpper = 0
        private set
    var upperCount = grains
        private set

    private var prevUpperCount = grains
    private var finished = false
    private var physAcc = 0f

    val intervalMs: Float get() = minutes * 60_000f / sim.grains

    /** Tüm kumu şu anki "üst" hazneye koyar. */
    fun reset(gy: Float) {
        val upper = if (gy < -FLOW_THRESHOLD) 1 else 0
        sim.fill(upper)
        lastUpper = upper
        upperCount = sim.grains
        prevUpperCount = sim.grains
        neckAcc = 0f
        finished = false
    }

    fun restore(neckAcc: Float, lastUpper: Int) {
        this.neckAcc = neckAcc
        this.lastUpper = lastUpper
        upperCount = sim.count(lastUpper)
        prevUpperCount = upperCount
        finished = upperCount == 0
    }

    /** Bir kare ilerletir. Kum bu karede bittiyse true döner. */
    fun update(dtMs: Float, gx: Float, gy: Float): Boolean {
        // ekran → matris yerel koordinatı (matrisler 45° döndürülmüş)
        val lx = (gx + gy) / SQRT2
        val ly = (gy - gx) / SQRT2

        physAcc += dtMs
        while (physAcc >= PHYS_DT) {
            sim.step(lx, ly)
            physAcc -= PHYS_DT
        }

        val iv = intervalMs
        val flow = flowOf(gy)
        if (flow != 0) {
            neckAcc = min(neckAcc + dtMs, iv)
            if (neckAcc >= iv && sim.transfer(flow)) neckAcc -= iv
        }

        val upper = when {
            flow > 0 -> 0
            flow < 0 -> 1
            else -> lastUpper
        }
        val cnt = sim.count(upper)
        upperCount = cnt
        var justFinished = false
        if (upper != lastUpper) {
            lastUpper = upper
            prevUpperCount = cnt
            finished = cnt == 0
        } else {
            if (prevUpperCount > 0 && cnt == 0 && !finished) {
                finished = true
                justFinished = true
            }
            if (cnt > 0) finished = false
            prevUpperCount = cnt
        }
        return justFinished
    }

    /**
     * Uygulama arka plandayken geçen süreyi telafi eder: kum saatinin son
     * bırakıldığı yönde akmaya devam ettiği varsayılır.
     */
    fun catchUp(elapsedMs: Long, flow: Int) {
        if (flow == 0 || elapsedMs <= 0) return
        val iv = intervalMs
        val total = elapsedMs + neckAcc
        var pending = (total / iv).toInt()
        neckAcc = total % iv
        val lx = flow / SQRT2
        val ly = flow / SQRT2
        val src = if (flow > 0) 0 else 1
        var guard = 0
        while (pending > 0 && sim.count(src) > 0 && guard < 50_000) {
            sim.step(lx, ly)
            if (sim.transfer(flow)) pending--
            guard++
        }
        repeat(60) { sim.step(lx, ly) }
        lastUpper = src
        upperCount = sim.count(src)
        prevUpperCount = upperCount
        finished = upperCount == 0 // arka planda bittiyse alarm çalmadan "Bitti" gösterilir
        if (finished) neckAcc = 0f
    }

    fun remainingMs(): Float = upperCount * intervalMs - if (upperCount > 0) neckAcc else 0f

    companion object {
        const val PHYS_DT = 1000f / 45f
        const val FLOW_THRESHOLD = 0.3f

        fun flowOf(gy: Float): Int = when {
            gy > FLOW_THRESHOLD -> 1
            gy < -FLOW_THRESHOLD -> -1
            else -> 0
        }
    }
}
