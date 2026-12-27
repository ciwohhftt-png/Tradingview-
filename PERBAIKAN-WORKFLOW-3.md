# Perbaikan workflow run #3

Run #3 commit cb2cf03: job 1 dan 2 hijau, job 3 gagal 3m49 exit code 1 di step 11 (Build APK debug/Gradle). Log detail butuh login, jadi penyebab persis belum terbukti.

Dugaan kuat: Gradle/AGP tidak menemukan Android SDK (ANDROID_HOME/local.properties) di runner, atau error scaffold lain yang hanya terlihat di log Gradle.

Perbaikan step "Build APK debug": tulis local.properties sdk.dir dari ANDROID_SDK_ROOT sebelum Gradle, tampilkan isi jniLibs, dan tee log Gradle ke gradle-build.log. Bila masih merah, screenshot baris error Gradle pertama dari log step itu.
