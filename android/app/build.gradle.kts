import java.util.Properties

plugins {
    id("com.android.application")
}

android {
    namespace = "io.github.kaanfirat34.kumsaati"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.turquoisestudio.kumsaati"
        minSdk = 26
        targetSdk = 37
        versionCode = 3
        versionName = "1.1.1"
    }

    // Yükleme anahtarı: android/keystore/keystore.properties (depoya girmez)
    val ksProps = Properties().apply {
        val f = rootProject.file("keystore/keystore.properties")
        if (f.exists()) f.inputStream().use { load(it) }
    }
    signingConfigs {
        if (ksProps.isNotEmpty()) create("upload") {
            storeFile = rootProject.file("keystore/upload-keystore.jks")
            storePassword = ksProps.getProperty("storePassword")
            keyAlias = ksProps.getProperty("keyAlias")
            keyPassword = ksProps.getProperty("keyPassword")
        }
    }

    buildTypes {
        release {
            signingConfigs.findByName("upload")?.let { signingConfig = it }
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
    }
}

dependencies {
    implementation("androidx.fragment:fragment:1.8.6")   // app-update çok eski bir sürüm getiriyor, yükseltilir
    implementation("com.google.android.play:app-update:2.1.0")   // açılışta Google Play güncelleme ekranı
}
