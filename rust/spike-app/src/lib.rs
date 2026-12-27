//! Spike egui/eframe di Android lewat GameActivity.
//!
//! Layar ini sengaja minimal: judul, tombol sentuh, penghitung.
//! Ia membuktikan rantai GameActivity -> android-activity -> winit ->
//! eframe (fork DegenView) -> wgpu -> layar HP, plus input sentuh.
//! Ia TIDAK membuktikan chart, data live, garis, indikator, atau alert
//! DegenView — itu tahap berikutnya (lihat README.md & SPIKE-STATUS.md).

use eframe::egui;

#[derive(Default)]
struct SpikeApp {
    ketukan: u32,
    #[cfg(target_os = "android")]
    android: Option<winit::platform::android::activity::AndroidApp>,
}

impl eframe::App for SpikeApp {
    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        // Turunkan isi layar setinggi status bar supaya judul tidak ketutup.
        #[cfg(target_os = "android")]
        {
            use winit::platform::android::activity::InsetType;
            if let Some(r) = self
                .android
                .as_ref()
                .and_then(|a| a.window_insets(InsetType::SystemBars))
            {
                ui.add_space(r.top as f32 / ui.ctx().pixels_per_point());
            }
            // Inset bisa baru tersedia sesudah frame pertama.
            ui.ctx()
                .request_repaint_after(std::time::Duration::from_millis(500));
        }
        ui.heading("Apotheosis Spike");
        ui.label("egui/eframe + GameActivity hidup di HP ini.");
        ui.label("Belum ada chart/data DegenView di layar ini.");
        if ui
            .add_sized([220.0, 56.0], egui::Button::new("Ketuk saya"))
            .clicked()
        {
            self.ketukan += 1;
        }
        ui.label(format!("Ketukan: {}", self.ketukan));
    }
}

/// Titik masuk Android. Dipanggil glue GameActivity (android-activity)
/// di thread terpisah; `app` wajib diteruskan ke NativeOptions.android_app
/// atau eframe menolak jalan di Android.
///
/// Catatan fork: upstream DegenView saat ini TIDAK punya jalur ini —
/// `degenview::run_gui_with()` membangun NativeOptions sendiri tanpa
/// android_app. Fork harus menambah parameter AndroidApp dan meneruskannya
/// (lihat README bagian "Langkah fork sesudah spike").
#[cfg(target_os = "android")]
#[unsafe(no_mangle)]
fn android_main(app: winit::platform::android::activity::AndroidApp) {
    let android = Some(app.clone());
    let options = eframe::NativeOptions {
        android_app: Some(app),
        ..Default::default()
    };
    if let Err(error) = eframe::run_native(
        "Apotheosis Spike",
        options,
        Box::new(move |_cc| {
            Ok(Box::new(SpikeApp {
                android,
                ..Default::default()
            }))
        }),
    ) {
        // Tanpa logcat crate tambahan: panic agar terlihat di logcat
        // sebagai crash dengan pesan, bukan layar hitam diam.
        panic!("eframe gagal jalan di Android: {error}");
    }
}
