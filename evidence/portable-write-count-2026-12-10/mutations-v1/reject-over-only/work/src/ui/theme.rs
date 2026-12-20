use eframe::egui::{self, Color32, CornerRadius, Stroke};

pub const BACKGROUND: Color32 = Color32::from_rgb(9, 15, 30);
pub const PANEL: Color32 = Color32::from_rgb(19, 28, 47);
pub const PANEL_STRONG: Color32 = Color32::from_rgb(25, 37, 60);
pub const TEXT: Color32 = Color32::from_rgb(232, 239, 248);
pub const MUTED: Color32 = Color32::from_rgb(151, 168, 192);
pub const TEAL: Color32 = Color32::from_rgb(101, 226, 210);
pub const LILAC: Color32 = Color32::from_rgb(184, 161, 255);
pub const GOLD: Color32 = Color32::from_rgb(244, 203, 126);
pub const CORAL: Color32 = Color32::from_rgb(255, 151, 139);

pub const ACCENTS: [Color32; 4] = [TEAL, LILAC, GOLD, CORAL];

pub fn configure(ctx: &egui::Context) {
    let mut visuals = egui::Visuals::dark();
    visuals.dark_mode = true;
    visuals.window_fill = PANEL;
    visuals.panel_fill = BACKGROUND;
    visuals.extreme_bg_color = Color32::from_rgb(12, 20, 35);
    visuals.faint_bg_color = Color32::from_rgb(32, 45, 66);
    visuals.selection.bg_fill = Color32::from_rgb(47, 92, 105);
    visuals.selection.stroke = Stroke::new(1.0_f32, TEAL);
    visuals.widgets.noninteractive.bg_fill = PANEL;
    visuals.widgets.noninteractive.fg_stroke.color = TEXT;
    visuals.widgets.inactive.bg_fill = PANEL_STRONG;
    visuals.widgets.inactive.fg_stroke.color = TEXT;
    visuals.widgets.hovered.bg_fill = Color32::from_rgb(37, 55, 80);
    visuals.widgets.hovered.fg_stroke.color = Color32::WHITE;
    visuals.widgets.active.bg_fill = Color32::from_rgb(50, 80, 99);
    visuals.widgets.active.fg_stroke.color = Color32::WHITE;
    visuals.window_corner_radius = CornerRadius::same(16);
    visuals.menu_corner_radius = CornerRadius::same(12);
    ctx.set_visuals(visuals);

    let mut style = (*ctx.style()).clone();
    style.spacing.item_spacing = egui::vec2(10.0, 9.0);
    style.spacing.button_padding = egui::vec2(12.0, 8.0);
    style.spacing.window_margin = egui::Margin::same(16);
    ctx.set_style(style);
}
