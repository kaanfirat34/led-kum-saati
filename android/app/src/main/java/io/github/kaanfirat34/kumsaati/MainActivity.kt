package io.github.kaanfirat34.kumsaati

import android.animation.ObjectAnimator
import android.animation.ValueAnimator
import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.content.SharedPreferences
import android.content.res.ColorStateList
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.util.Log
import android.view.Choreographer
import android.view.Surface
import android.view.View
import android.view.WindowInsets
import android.view.WindowManager
import android.widget.NumberPicker
import android.widget.TextView
import com.google.android.play.core.appupdate.AppUpdateInfo
import com.google.android.play.core.appupdate.AppUpdateManager
import com.google.android.play.core.appupdate.AppUpdateManagerFactory
import com.google.android.play.core.appupdate.AppUpdateOptions
import com.google.android.play.core.install.model.AppUpdateType
import com.google.android.play.core.install.model.UpdateAvailability
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.min
import kotlin.math.sin

class MainActivity : Activity(), SensorEventListener {

    private lateinit var engine: HourglassEngine
    private lateinit var prefs: SharedPreferences

    private lateinit var hourglass: HourglassView
    private lateinit var timeView: TextView
    private lateinit var statusView: TextView
    private lateinit var hintView: TextView
    private lateinit var presetViews: List<Pair<TextView, Int>>
    private lateinit var customView: TextView
    private lateinit var flipView: TextView
    private lateinit var resetView: TextView
    private lateinit var colorView: TextView
    private lateinit var soundView: TextView

    private var sensorManager: SensorManager? = null
    private var sensor: Sensor? = null

    // ekran koordinatında yer çekimi (aşağı = +y, g birimiyle)
    private var gx = 0f
    private var gy = 1f

    // sensörsüz mod: kum saatinin dönüş açısı
    private var theta = 0f
    private var thetaTarget = 0f

    private var themeIdx = 0
    private var soundOn = true

    private var lastFrameNs = 0L
    private var pausedAt = 0L
    private var pausedFlow = 0
    private var lastTimeText = ""
    private var lastStatus = 0

    private lateinit var updates: AppUpdateManager
    private var updateDismissed = false // güncelleme ekranı kapatıldıysa bu açılışta bir daha sorulmaz

    private val handler = Handler(Looper.getMainLooper())
    private val choreographer: Choreographer by lazy { Choreographer.getInstance() }
    private val frameCallback = object : Choreographer.FrameCallback {
        override fun doFrame(frameTimeNanos: Long) {
            tick(frameTimeNanos)
            choreographer.postFrameCallback(this)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        applyInsets()

        prefs = getSharedPreferences("settings", MODE_PRIVATE)
        engine = HourglassEngine(N, GRAINS)
        engine.minutes = prefs.getInt(KEY_MINUTES, 1).coerceIn(1, MAX_MINUTES)
        themeIdx = prefs.getInt(KEY_THEME, 0).mod(THEMES.size)
        soundOn = prefs.getBoolean(KEY_SOUND, true)

        hourglass = findViewById(R.id.hourglass)
        timeView = findViewById(R.id.time)
        statusView = findViewById(R.id.status)
        hintView = findViewById(R.id.hint)
        customView = findViewById(R.id.preset_custom)
        flipView = findViewById(R.id.btn_flip)
        resetView = findViewById(R.id.btn_reset)
        colorView = findViewById(R.id.btn_color)
        soundView = findViewById(R.id.btn_sound)
        presetViews = listOf(
            findViewById<TextView>(R.id.preset_1) to 1,
            findViewById<TextView>(R.id.preset_3) to 3,
            findViewById<TextView>(R.id.preset_5) to 5,
            findViewById<TextView>(R.id.preset_10) to 10,
        )
        hourglass.sim = engine.sim

        sensorManager = getSystemService(SensorManager::class.java)
        sensor = sensorManager?.getDefaultSensor(Sensor.TYPE_GRAVITY)
            ?: sensorManager?.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
        val hasSensor = sensor != null
        hourglass.fitRotation = !hasSensor
        flipView.visibility = if (hasSensor) View.GONE else View.VISIBLE
        hintView.visibility = if (hasSensor) View.GONE else View.VISIBLE

        savedInstanceState?.let { restoreState(it) }

        for ((view, min) in presetViews) {
            view.text = getString(R.string.minutes_fmt, min)
            view.setOnClickListener { setMinutes(min) }
        }
        customView.setOnClickListener { showCustomDialog() }
        flipView.setOnClickListener { thetaTarget += PI.toFloat() }
        resetView.setOnClickListener { resetGlass() }
        colorView.setOnClickListener {
            themeIdx = (themeIdx + 1) % THEMES.size
            prefs.edit().putInt(KEY_THEME, themeIdx).apply()
            applyTheme()
        }
        soundView.setOnClickListener {
            soundOn = !soundOn
            prefs.edit().putBoolean(KEY_SOUND, soundOn).apply()
            updateControls()
        }

        applyTheme()

        updates = AppUpdateManagerFactory.create(applicationContext)
        updateDismissed = savedInstanceState?.getBoolean(KEY_UPDATE_DISMISSED) ?: false
        if (savedInstanceState == null) checkUpdate { it.updateAvailability() == UpdateAvailability.UPDATE_AVAILABLE }
    }

    override fun onResume() {
        super.onResume()
        // Güncelleme inerken uygulamadan çıkılıp dönüldüyse güncelleme ekranı kaldığı yerden sürer
        checkUpdate { it.updateAvailability() == UpdateAvailability.DEVELOPER_TRIGGERED_UPDATE_IN_PROGRESS }
        sensor?.let { sensorManager?.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME) }
        if (pausedAt > 0L) {
            engine.catchUp(SystemClock.elapsedRealtime() - pausedAt, pausedFlow)
            pausedAt = 0L
        }
        lastFrameNs = 0L
        choreographer.postFrameCallback(frameCallback)
    }

    override fun onPause() {
        super.onPause()
        sensorManager?.unregisterListener(this)
        choreographer.removeFrameCallback(frameCallback)
        pausedAt = SystemClock.elapsedRealtime()
        pausedFlow = HourglassEngine.flowOf(gy)
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putByteArray("a", engine.sim.m[0])
        outState.putByteArray("b", engine.sim.m[1])
        outState.putFloat("neck", engine.neckAcc)
        outState.putInt("upper", engine.lastUpper)
        outState.putFloat("theta", thetaTarget)
        outState.putBoolean(KEY_UPDATE_DISMISSED, updateDismissed)
    }

    private fun restoreState(b: Bundle) {
        val a = b.getByteArray("a") ?: return
        val bb = b.getByteArray("b") ?: return
        if (a.size != N * N || bb.size != N * N) return
        a.copyInto(engine.sim.m[0])
        bb.copyInto(engine.sim.m[1])
        engine.restore(b.getFloat("neck"), b.getInt("upper"))
        thetaTarget = b.getFloat("theta")
        theta = thetaTarget
    }

    // ---- güncelleme ----

    /**
     * Play'de daha yeni sürüm varsa Google Play'in tam ekran güncelleme sayfasını açar.
     * İnternet ya da Play Store yoksa veya uygulama Play'den kurulmadıysa sessizce geçilir.
     */
    private fun checkUpdate(wanted: (AppUpdateInfo) -> Boolean) {
        updates.appUpdateInfo
            .addOnSuccessListener { info ->
                if (isFinishing || isDestroyed || updateDismissed) return@addOnSuccessListener
                if (!wanted(info) || !info.isUpdateTypeAllowed(AppUpdateType.IMMEDIATE)) return@addOnSuccessListener
                try {
                    updates.startUpdateFlowForResult(
                        info, this, AppUpdateOptions.defaultOptions(AppUpdateType.IMMEDIATE), REQUEST_UPDATE,
                    )
                } catch (e: Exception) {
                    Log.w(TAG, "Güncelleme ekranı açılamadı", e)
                }
            }
            .addOnFailureListener { Log.i(TAG, "Güncelleme kontrolü yapılamadı: ${it.message}") }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQUEST_UPDATE && resultCode != RESULT_OK) updateDismissed = true
    }

    // ---- sensör ----

    override fun onSensorChanged(event: SensorEvent) {
        var x = event.values[0]
        var y = event.values[1]
        // ekran dönmüşse (ör. büyük ekranlarda) cihaz eksenlerini ekrana çevir
        val rot = displayRotation()
        if (rot != 0) {
            val a = rot * PI.toFloat() / 2f
            val sx = x * cos(a) - y * sin(a)
            val sy = x * sin(a) + y * cos(a)
            x = sx; y = sy
        }
        val nx = -x / SensorManager.GRAVITY_EARTH
        val ny = y / SensorManager.GRAVITY_EARTH
        val k = if (event.sensor.type == Sensor.TYPE_GRAVITY) 0.5f else 0.3f // yumuşatma
        gx += (nx - gx) * k
        gy += (ny - gy) * k
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit

    private fun displayRotation(): Int {
        val r = if (Build.VERSION.SDK_INT >= 30) {
            display?.rotation ?: Surface.ROTATION_0
        } else {
            @Suppress("DEPRECATION")
            windowManager.defaultDisplay.rotation
        }
        return when (r) {
            Surface.ROTATION_90 -> 1
            Surface.ROTATION_180 -> 2
            Surface.ROTATION_270 -> 3
            else -> 0
        }
    }

    // ---- ana döngü ----

    private fun tick(frameTimeNanos: Long) {
        val dt = if (lastFrameNs == 0L) 16f
        else ((frameTimeNanos - lastFrameNs) / 1_000_000f).coerceIn(0f, 100f)
        lastFrameNs = frameTimeNanos

        if (sensor == null) {
            theta += (thetaTarget - theta) * min(1f, dt / 110f)
            gx = sin(theta)
            gy = cos(theta)
        }

        if (engine.update(dt, gx, gy)) onFinished()

        val t = formatTime(engine.remainingMs())
        if (t != lastTimeText) {
            timeView.text = t
            lastTimeText = t
        }
        val status = when {
            hypot(gx, gy) < 0.25f -> R.string.status_flat
            engine.upperCount == 0 -> R.string.status_done
            HourglassEngine.flowOf(gy) == 0 -> R.string.status_paused
            else -> R.string.status_running
        }
        if (status != lastStatus) {
            statusView.setText(status)
            lastStatus = status
        }

        hourglass.theta = theta
        hourglass.invalidate()
    }

    private fun formatTime(ms: Float): String {
        val s = kotlin.math.ceil(ms.coerceAtLeast(0f) / 1000f).toInt()
        return "%02d:%02d".format(s / 60, s % 60)
    }

    // ---- eylemler ----

    private fun resetGlass() {
        engine.reset(gy)
    }

    private fun setMinutes(m: Int) {
        engine.minutes = m.coerceIn(1, MAX_MINUTES)
        prefs.edit().putInt(KEY_MINUTES, engine.minutes).apply()
        resetGlass()
        updateControls()
    }

    private fun showCustomDialog() {
        val picker = NumberPicker(this).apply {
            minValue = 1
            maxValue = MAX_MINUTES
            value = engine.minutes
            wrapSelectorWheel = false
        }
        AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
            .setTitle(R.string.custom_title)
            .setView(picker)
            .setPositiveButton(android.R.string.ok) { _, _ -> setMinutes(picker.value) }
            .setNegativeButton(android.R.string.cancel, null)
            .show()
    }

    private fun onFinished() {
        ObjectAnimator.ofFloat(timeView, View.ALPHA, 1f, 0.2f).apply {
            duration = 500
            repeatCount = 5
            repeatMode = ValueAnimator.REVERSE
            start()
        }
        vibrate()
        if (soundOn) beep()
    }

    private fun vibrate() {
        try {
            val v: Vibrator? = if (Build.VERSION.SDK_INT >= 31) {
                getSystemService(VibratorManager::class.java)?.defaultVibrator
            } else {
                getSystemService(Vibrator::class.java)
            }
            v?.vibrate(VibrationEffect.createWaveform(longArrayOf(0, 200, 100, 200, 100, 400), -1))
        } catch (_: Exception) {
        }
    }

    private fun beep() {
        try {
            val tg = ToneGenerator(AudioManager.STREAM_ALARM, 80)
            for (i in 0 until 3) {
                handler.postDelayed({ tg.startTone(ToneGenerator.TONE_PROP_BEEP, 200) }, i * 300L)
            }
            handler.postDelayed({ tg.release() }, 1200L)
        } catch (_: Exception) {
        }
    }

    // ---- görünüm ----

    private fun applyTheme() {
        val col = THEMES[themeIdx]
        hourglass.ledColor = col
        timeView.setTextColor(col)
        timeView.setShadowLayer(18f * resources.displayMetrics.density, 0f, 0f, (col and 0x00FFFFFF) or 0x73000000)
        updateControls()
    }

    private fun updateControls() {
        val isPreset = presetViews.any { it.second == engine.minutes }
        for ((view, min) in presetViews) stylePill(view, min == engine.minutes)
        stylePill(customView, !isPreset)
        customView.text = if (isPreset) getString(R.string.custom)
        else getString(R.string.minutes_fmt, engine.minutes)
        stylePill(flipView, false)
        stylePill(resetView, false)
        stylePill(colorView, false)
        stylePill(soundView, soundOn)

        val dp = resources.displayMetrics.density
        val swatch = GradientDrawable().apply {
            shape = GradientDrawable.OVAL
            setColor(THEMES[themeIdx])
            setSize((12 * dp).toInt(), (12 * dp).toInt())
        }
        swatch.setBounds(0, 0, (12 * dp).toInt(), (12 * dp).toInt())
        colorView.setCompoundDrawablesRelative(swatch, null, null, null)
        colorView.compoundDrawablePadding = (6 * dp).toInt()
    }

    private fun stylePill(v: TextView, selected: Boolean) {
        val dp = resources.displayMetrics.density
        val accent = THEMES[themeIdx]
        val shape = GradientDrawable().apply {
            cornerRadius = 999f * dp
            setColor(COLOR_PANEL)
            setStroke((1 * dp).toInt().coerceAtLeast(1), if (selected) accent else COLOR_LINE)
        }
        v.background = RippleDrawable(ColorStateList.valueOf(0x33FFFFFF), shape, null)
        v.setTextColor(if (selected) accent else COLOR_TEXT)
    }

    private fun applyInsets() {
        // Android 15+ uygulamayı kenardan kenara çizer; sistem çubuklarının altında kalmamak için boşluk bırak
        if (Build.VERSION.SDK_INT >= 35) {
            findViewById<View>(R.id.root).setOnApplyWindowInsetsListener { v, insets ->
                val b = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout())
                v.setPadding(b.left, b.top, b.right, b.bottom)
                insets
            }
        }
    }

    companion object {
        const val N = 16
        const val GRAINS = 160
        const val MAX_MINUTES = 180

        private const val TAG = "KumSaati"
        private const val REQUEST_UPDATE = 1
        private const val KEY_UPDATE_DISMISSED = "updateDismissed"

        private const val KEY_MINUTES = "minutes"
        private const val KEY_THEME = "theme"
        private const val KEY_SOUND = "sound"

        private const val COLOR_PANEL = 0xFF12141A.toInt()
        private const val COLOR_LINE = 0xFF262A33.toInt()
        private const val COLOR_TEXT = 0xFFE8E9EC.toInt()

        val THEMES = intArrayOf(
            0xFFFFB020.toInt(), // amber
            0xFFFF3B3B.toInt(), // kırmızı
            0xFF39FF6A.toInt(), // yeşil
            0xFF29D3FF.toInt(), // mavi
            0xFFFF4FD8.toInt(), // pembe
            0xFFF4F1EA.toInt(), // beyaz
        )
    }
}
