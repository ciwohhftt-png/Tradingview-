plugins {
    id("com.android.application")
}

android {
    namespace = "id.apotheosis.spike"
    compileSdk = 35

    defaultConfig {
        // applicationId spike terpisah: tidak menimpa Apotheosis 1.9.0
        // dan tidak butuh kunci rilis (tanda tangan debug bawaan Gradle).
        applicationId = "id.apotheosis.spike"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0-spike"
        ndk {
            // Satu ABI saja sesuai target Rust aarch64-linux-android.
            abiFilters += "arm64-v8a"
        }
    }

    buildTypes {
        debug {
            isMinifyEnabled = false
        }
        release {
            // Spike tidak merilis apa pun; release sengaja tidak
            // dikonfigurasi signing-nya.
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    packaging {
        jniLibs {
            // .so Rust dimuat GameActivity dari APK; useLegacyPackaging
            // memastikan ekstraksi ke filesystem agar dlopen selalu bisa.
            useLegacyPackaging = true
        }
    }
}

dependencies {
    // Versi WAJIB selaras crate android-activity 0.6.1 (transitif winit
    // 0.30.13 upstream): crate itu mendukung GameActivity Jetpack 4.4.0.
    // Jangan naikkan sendiri ke 4.4.2+ tanpa cek kompatibilitas crate-nya.
    implementation("androidx.games:games-activity:4.4.0")
    // GameActivity turunan AppCompatActivity: tema manifest harus
    // turunan Theme.AppCompat dan appcompat dinyatakan eksplisit.
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.core:core:1.13.1")
    implementation("org.jetbrains.kotlin:kotlin-stdlib-jdk8:1.9.20")
}
