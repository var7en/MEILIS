mod app;
mod modules;
mod ui;

use std::path::PathBuf;

fn main() -> eframe::Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let screenshot = args
        .iter()
        .position(|arg| arg == "--screenshot")
        .and_then(|index| args.get(index + 1))
        .map(PathBuf::from);
    let initial_view = std::env::var("MEILIS_VIEW").unwrap_or_else(|_| "boot".to_owned());

    let mut viewport = eframe::egui::ViewportBuilder::default()
        .with_inner_size([1440.0, 900.0])
        .with_min_inner_size([980.0, 640.0])
        .with_title("MEILIS");

    if screenshot.is_some() {
        viewport = viewport.with_active(false);
    }

    let options = eframe::NativeOptions {
        viewport,
        ..Default::default()
    };

    eframe::run_native(
        "MEILIS",
        options,
        Box::new(move |creation_context| {
            ui::theme::configure(&creation_context.egui_ctx);
            Ok(Box::new(app::MeilisApp::new(
                initial_view,
                screenshot,
            )))
        }),
    )
}
