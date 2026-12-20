use std::path::PathBuf;

use eframe::egui::{
    self, Align, Align2, Color32, FontId, Frame, Id, Layout, Pos2, Rect, RichText, Sense, Stroke,
    StrokeKind, Vec2,
};

use crate::modules::{
    adaptive_core::DeviceInfo,
    connect::ConnectState,
    core::CoreState,
    experience::{CardKind, ExperienceState, Profile},
    mind::MindState,
};
use crate::ui::{canvas, theme};

pub struct MeilisApp {
    core: CoreState,
    experience: ExperienceState,
    mind: MindState,
    device: DeviceInfo,
    connect: ConnectState,
    boot_view: bool,
    control_open: bool,
    device_open: bool,
    mind_open: bool,
    help_open: bool,
    screenshot: Option<PathBuf>,
    screenshot_frames: u32,
    screenshot_requested: bool,
    elapsed: f32,
}

impl MeilisApp {
    pub fn new(initial_view: String, screenshot: Option<PathBuf>) -> Self {
        let mut experience = ExperienceState::default();
        let (boot_view, control_open, device_open, mind_open) = match initial_view.as_str() {
            "boot" => (true, false, false, false),
            "control" => (false, true, false, false),
            "device" => (false, false, true, false),
            "mind" => (false, false, false, true),
            _ => (false, false, false, false),
        };
        experience.inspector_open = initial_view == "desktop";
        if !boot_view {
            if initial_view == "mind" {
                experience.select_profile(Profile::Creator);
            }
            if initial_view == "device" {
                experience.select_profile(Profile::Developer);
            }
        }
        let mut core = CoreState::default();
        if !boot_view {
            core.tick(2.0);
        } else if screenshot.is_some() {
            core.tick(0.95);
        }
        Self {
            core,
            experience,
            mind: MindState::default(),
            device: DeviceInfo::detect(),
            connect: ConnectState,
            boot_view,
            control_open,
            device_open,
            mind_open,
            help_open: false,
            screenshot,
            screenshot_frames: 0,
            screenshot_requested: false,
            elapsed: 0.0,
        }
    }

    fn show_boot(&mut self, ctx: &egui::Context, delta: f32) {
        if self.screenshot.is_none() {
            self.core.tick(delta);
            self.boot_view = !self.core.is_ready();
        }

        egui::CentralPanel::default()
            .frame(Frame::new().fill(theme::BACKGROUND))
            .show(ctx, |ui| {
                let rect = ui.max_rect();
                paint_ambience(ui, rect, self.elapsed, self.experience.reduced_motion);
                let center = rect.center();
                let painter = ui.painter();
                let pulse = if self.experience.reduced_motion {
                    0.0
                } else {
                    (self.elapsed * 1.5).sin().abs() * 7.0
                };
                for ring in 0..4 {
                    let radius = 40.0 + ring as f32 * 18.0 + pulse * (ring as f32 * 0.12 + 0.2);
                    painter.circle_stroke(
                        center + Vec2::new(0.0, -42.0),
                        radius,
                        Stroke::new(
                            1.0_f32,
                            Color32::from_rgba_unmultiplied(101, 226, 210, 95 - ring as u8 * 15),
                        ),
                    );
                }
                painter.circle_filled(
                    center + Vec2::new(0.0, -42.0),
                    10.0 + pulse * 0.22,
                    theme::TEAL,
                );
                painter.text(
                    center + Vec2::new(0.0, 56.0),
                    Align2::CENTER_CENTER,
                    "MEILIS",
                    FontId::proportional(36.0),
                    theme::TEXT,
                );
                painter.text(
                    center + Vec2::new(0.0, 96.0),
                    Align2::CENTER_CENTER,
                    "ПРОСТРАНСТВО, КОТОРОЕ ПОДСТРАИВАЕТСЯ ПОД ТЕБЯ",
                    FontId::proportional(10.0),
                    theme::MUTED,
                );

                let bar = Rect::from_center_size(
                    center + Vec2::new(0.0, 148.0),
                    Vec2::new(260.0, 4.0),
                );
                painter.rect_filled(bar, 2.0, Color32::from_rgb(35, 52, 72));
                painter.rect_filled(
                    Rect::from_min_size(
                        bar.min,
                        Vec2::new(bar.width() * self.core.progress(), bar.height()),
                    ),
                    2.0,
                    theme::TEAL,
                );
                painter.text(
                    center + Vec2::new(0.0, 172.0),
                    Align2::CENTER_CENTER,
                    self.core.stage.label(),
                    FontId::proportional(12.0),
                    theme::MUTED,
                );
                painter.text(
                    Pos2::new(rect.left() + 30.0, rect.bottom() - 28.0),
                    Align2::LEFT_CENTER,
                    "MEILIS EXPERIENCE · ПРЕДВАРИТЕЛЬНЫЙ ПРОТОТИП",
                    FontId::proportional(9.0),
                    Color32::from_rgba_unmultiplied(151, 168, 192, 150),
                );

                if self.screenshot.is_none() {
                    let button_rect = Rect::from_center_size(
                        center + Vec2::new(0.0, 230.0),
                        Vec2::new(230.0, 44.0),
                    );
                    if ui
                        .put(
                            button_rect,
                            egui::Button::new(
                                RichText::new("Открыть демонстрацию")
                                    .color(theme::BACKGROUND)
                                    .strong(),
                            )
                            .fill(theme::TEAL)
                            .corner_radius(12.0),
                        )
                        .clicked()
                    {
                        self.core.tick(2.0);
                        self.boot_view = false;
                    }
                }
            });
    }

    fn show_desktop(&mut self, ctx: &egui::Context, delta: f32) {
        self.mind.tick(delta, self.experience.reduced_motion);
        self.show_top_bar(ctx);
        self.show_navigation(ctx);
        self.show_footer(ctx);
        if self.experience.inspector_open {
            self.show_inspector(ctx);
        }
        self.show_canvas(ctx);
        self.show_control_center(ctx);
        self.show_device_panel(ctx);
        self.show_mind_panel(ctx);
        self.show_help_panel(ctx);
    }

    fn show_top_bar(&mut self, ctx: &egui::Context) {
        egui::TopBottomPanel::top("meilis-topbar")
            .exact_height(66.0)
            .frame(
                Frame::new()
                    .fill(Color32::from_rgb(12, 20, 36))
                    .stroke(Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(136, 163, 191, 26))),
            )
            .show(ctx, |ui| {
                ui.horizontal_centered(|ui| {
                    ui.add_space(12.0);
                    ui.label(
                        RichText::new("M")
                            .size(21.0)
                            .strong()
                            .color(theme::ACCENTS[self.experience.accent % theme::ACCENTS.len()]),
                    );
                    ui.vertical(|ui| {
                        ui.label(RichText::new("MEILIS").size(15.0).strong().color(theme::TEXT));
                        ui.label(
                            RichText::new("ПРОСТРАНСТВО")
                                .size(8.0)
                                .color(theme::MUTED),
                        );
                    });
                    ui.add_space(28.0);
                    ui.label(RichText::new("Рабочее полотно").size(15.0).color(theme::TEXT));
                    ui.add_space(8.0);
                    ui.label(
                        RichText::new("Локальная сессия")
                            .size(10.0)
                            .color(theme::MUTED),
                    );
                    ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                        ui.add_space(12.0);
                        let control_button = ui.add(
                            egui::Button::new(RichText::new("Центр управления").size(11.0))
                                .fill(Color32::from_rgb(27, 42, 62))
                                .stroke(Stroke::new(
                                    1.0_f32,
                                    Color32::from_rgba_unmultiplied(127, 161, 187, 65),
                                ))
                                .corner_radius(11.0),
                        );
                        if control_button.clicked() {
                            self.control_open = !self.control_open;
                        }
                        ui.add_space(9.0);
                        let mind_button = ui.add(
                            egui::Button::new(
                                RichText::new("MEILIS Mind")
                                    .size(11.0)
                                    .color(theme::LILAC),
                            )
                            .fill(Color32::from_rgb(35, 31, 58))
                            .corner_radius(11.0),
                        );
                        if mind_button.clicked() {
                            self.mind_open = !self.mind_open;
                        }
                        ui.add_space(8.0);
                        egui::ComboBox::from_id_salt("profile-picker")
                            .selected_text(
                                RichText::new(format!("Profile  /  {}", self.experience.profile.label()))
                                    .size(11.0)
                                    .color(theme::TEXT),
                            )
                            .width(142.0)
                            .show_ui(ui, |ui| {
                                for profile in Profile::ALL {
                                    let response = ui.selectable_label(
                                        self.experience.profile == profile,
                                        profile.label(),
                                    );
                                    if response.clicked() {
                                        self.experience.select_profile(profile);
                                    }
                                }
                            });
                    });
                });
            });
    }

    fn show_navigation(&mut self, ctx: &egui::Context) {
        egui::SidePanel::left("meilis-rail")
            .exact_width(82.0)
            .frame(Frame::new().fill(Color32::from_rgb(12, 20, 36)))
            .show(ctx, |ui| {
                ui.add_space(22.0);
                nav_button(ui, "W", "Полотно", true, theme::TEAL);
                if nav_button(ui, "M", "Mind", self.mind_open, theme::LILAC) {
                    self.mind_open = !self.mind_open;
                }
                if nav_button(ui, "D", "Устройство", self.device_open, theme::GOLD) {
                    self.device_open = !self.device_open;
                }
                if nav_button(ui, "C", "Connect", false, theme::CORAL) {
                    self.help_open = true;
                }
                ui.with_layout(Layout::bottom_up(Align::Center), |ui| {
                    if nav_button(ui, "?", "О проекте", self.help_open, theme::MUTED) {
                        self.help_open = !self.help_open;
                    }
                    ui.add_space(10.0);
                });
            });
    }

    fn show_footer(&self, ctx: &egui::Context) {
        egui::TopBottomPanel::bottom("meilis-footer")
            .exact_height(30.0)
            .frame(
                Frame::new()
                    .fill(Color32::from_rgb(12, 20, 36))
                    .stroke(Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(136, 163, 191, 22))),
            )
            .show(ctx, |ui| {
                ui.horizontal_centered(|ui| {
                    ui.add_space(12.0);
                    ui.label(RichText::new("MEILIS EXPERIENCE").size(9.0).color(theme::TEAL));
                    ui.add_space(14.0);
                    ui.label(RichText::new("PREVIEW  0.1.0").size(9.0).color(theme::MUTED));
                    ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                        ui.add_space(14.0);
                        ui.label(RichText::new("ОФЛАЙН · ДАННЫЕ НЕ ОТПРАВЛЯЮТСЯ").size(9.0).color(theme::MUTED));
                    });
                });
            });
    }

    fn show_canvas(&mut self, ctx: &egui::Context) {
        egui::CentralPanel::default()
            .frame(Frame::new().fill(theme::BACKGROUND).inner_margin(14.0))
            .show(ctx, |ui| {
                ui.horizontal(|ui| {
                    ui.label(
                        RichText::new("Пространство")
                            .size(18.0 * self.experience.profile.text_scale())
                            .strong()
                            .color(theme::TEXT),
                    );
                    ui.add_space(6.0);
                    ui.label(RichText::new("Удерживай заголовок, чтобы переместить").size(10.0).color(theme::MUTED));
                    ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                        if ui.small_button("+ Заметка").clicked() {
                            self.experience.add_note();
                        }
                    });
                });
                ui.add_space(11.0);
                let canvas_rect = ui.available_rect_before_wrap();
                let reduced_motion = self.experience.reduced_motion;
                canvas::show(
                    ui,
                    canvas_rect,
                    &mut self.experience,
                    &self.mind,
                    &self.device,
                    self.connect.label(),
                    self.elapsed,
                    reduced_motion,
                );
                ui.allocate_rect(canvas_rect, Sense::hover());
            });
    }

    fn show_inspector(&mut self, ctx: &egui::Context) {
        egui::SidePanel::right("meilis-inspector")
            .resizable(true)
            .default_width(282.0)
            .width_range(238.0..=430.0)
            .frame(
                Frame::new()
                    .fill(Color32::from_rgb(14, 23, 40))
                    .stroke(Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(136, 163, 191, 35)))
                    .inner_margin(16.0),
            )
            .show(ctx, |ui| {
                ui.horizontal(|ui| {
                    ui.label(RichText::new("Инспектор").size(16.0).strong().color(theme::TEXT));
                    ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                        if ui.small_button("×").clicked() {
                            self.experience.inspector_open = false;
                        }
                    });
                });
                ui.label(RichText::new("Настройка текущего пространства").size(10.0).color(theme::MUTED));
                ui.add_space(15.0);

                ui.label(RichText::new("ПРОФИЛЬ").size(9.0).strong().color(theme::TEAL));
                ui.label(RichText::new(self.experience.profile.description()).size(11.0).color(theme::TEXT));
                ui.add_space(10.0);
                ui.horizontal_wrapped(|ui| {
                    for profile in Profile::ALL {
                        let selected = self.experience.profile == profile;
                        let button = ui.add(
                            egui::Button::new(RichText::new(profile.label()).size(9.0))
                                .fill(if selected { Color32::from_rgb(42, 65, 83) } else { theme::PANEL })
                                .corner_radius(8.0),
                        );
                        if button.clicked() {
                            self.experience.select_profile(profile);
                        }
                    }
                });

                ui.add_space(18.0);
                ui.label(RichText::new("ЭЛЕМЕНТЫ ПОЛОТНА").size(9.0).strong().color(theme::TEAL));
                let hidden: Vec<CardKind> = CardKind::all_modules()
                    .into_iter()
                    .filter(|kind| {
                        !self
                            .experience
                            .cards
                            .iter()
                            .any(|card| card.kind == *kind && card.visible)
                    })
                    .collect();
                if hidden.is_empty() {
                    ui.label(RichText::new("Все модули добавлены").size(10.0).color(theme::MUTED));
                } else {
                    for kind in hidden {
                        if ui
                            .add(
                                egui::Button::new(RichText::new(format!("+  {}", kind.label())).size(10.0))
                                    .fill(theme::PANEL)
                                    .corner_radius(8.0),
                            )
                            .clicked()
                        {
                            self.experience.restore_module(kind);
                        }
                    }
                }
                if ui
                    .add(
                        egui::Button::new(RichText::new("+  Новая заметка").size(10.0))
                            .fill(theme::PANEL)
                            .corner_radius(8.0),
                    )
                    .clicked()
                {
                    self.experience.add_note();
                }

                ui.add_space(18.0);
                ui.label(RichText::new("ВЫБРАННЫЙ ЭЛЕМЕНТ").size(9.0).strong().color(theme::TEAL));
                if self.experience.selected_card().is_some() {
                    let card = self.experience.selected_card_mut().expect("selection checked");
                    ui.label(RichText::new(card.kind.label()).size(11.0).color(theme::TEXT));
                    if card.kind == CardKind::Note {
                        ui.add_space(7.0);
                        ui.label(RichText::new("Заголовок").size(9.0).color(theme::MUTED));
                        ui.add(egui::TextEdit::singleline(&mut card.title).desired_width(f32::INFINITY));
                        ui.label(RichText::new("Содержание").size(9.0).color(theme::MUTED));
                        ui.add(
                            egui::TextEdit::multiline(&mut card.detail)
                                .desired_rows(4)
                                .desired_width(f32::INFINITY),
                        );
                    } else {
                        ui.label(RichText::new(card.detail.clone()).size(10.0).color(theme::MUTED));
                    }
                    ui.add_space(8.0);
                    ui.label(RichText::new("Перемещай за заголовок; тяни угол для размера.").size(9.0).color(theme::MUTED));
                } else {
                    ui.label(RichText::new("Выбери карточку на полотне.").size(10.0).color(theme::MUTED));
                }

                if self.experience.profile == Profile::Developer {
                    ui.add_space(20.0);
                    ui.label(RichText::new("СРЕДА ПРОТОТИПА").size(9.0).strong().color(theme::GOLD));
                    ui.label(RichText::new(format!("{} · {}", self.device.architecture, self.device.os_version)).size(10.0).color(theme::TEXT));
                    ui.label(RichText::new("Нет ядра ОС · нет активных сервисов").size(9.0).color(theme::MUTED));
                }

                ui.with_layout(Layout::bottom_up(Align::Min), |ui| {
                    if ui.button("Сбросить полотно").clicked() {
                        self.experience.reset_layout();
                    }
                });
            });
    }

    fn show_control_center(&mut self, ctx: &egui::Context) {
        let mut open = self.control_open;
        egui::Window::new("Центр управления")
            .id(Id::new("control-center"))
            .open(&mut open)
            .resizable(true)
            .default_pos([780.0, 90.0])
            .default_size([390.0, 470.0])
            .frame(
                Frame::new()
                    .fill(Color32::from_rgb(20, 30, 49))
                    .stroke(Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(151, 176, 202, 60)))
                    .corner_radius(20.0)
                    .inner_margin(18.0),
            )
            .show(ctx, |ui| {
                ui.label(RichText::new("Пространство настраивается локально").size(11.0).color(theme::MUTED));
                ui.add_space(12.0);

                ui.label(RichText::new("Профиль опыта").size(12.0).strong().color(theme::TEXT));
                for profile in Profile::ALL {
                    let selected = self.experience.profile == profile;
                    let response = ui.add(
                        egui::Button::new(
                            RichText::new(format!("{}   ·   {}", profile.label(), profile.description()))
                                .size(10.0)
                                .color(theme::TEXT),
                        )
                        .fill(if selected { Color32::from_rgb(42, 62, 81) } else { Color32::from_rgb(25, 37, 59) })
                        .corner_radius(10.0),
                    );
                    if response.clicked() {
                        self.experience.select_profile(profile);
                    }
                }
                ui.add_space(12.0);
                ui.label(RichText::new("Акцент").size(12.0).strong().color(theme::TEXT));
                ui.horizontal(|ui| {
                    for (index, color) in theme::ACCENTS.iter().enumerate() {
                        let (rect, response) =
                            ui.allocate_exact_size(Vec2::splat(32.0), Sense::click());
                        ui.painter().circle_filled(rect.center(), 11.0, *color);
                        if index == self.experience.accent {
                            ui.painter().circle_stroke(rect.center(), 15.0, Stroke::new(1.5_f32, theme::TEXT));
                        }
                        if response.clicked() {
                            self.experience.accent = index;
                        }
                    }
                });
                ui.add_space(8.0);
                ui.checkbox(&mut self.experience.reduced_motion, "Снизить декоративную анимацию");
                ui.checkbox(&mut self.experience.inspector_open, "Показывать инспектор");
                ui.add_space(8.0);
                ui.label(RichText::new("Настройки действуют только в этом окне и сбросятся после выхода.").size(9.0).color(theme::MUTED));
                ui.label(RichText::new("Профили меняют только интерфейс, не права доступа и не безопасность системы.").size(9.0).color(theme::GOLD));
            });
        self.control_open = open;
    }

    fn show_device_panel(&mut self, ctx: &egui::Context) {
        let mut open = self.device_open;
        egui::Window::new("Устройство · фактические данные")
            .id(Id::new("device-info"))
            .open(&mut open)
            .resizable(true)
            .default_pos([400.0, 150.0])
            .default_size([420.0, 390.0])
            .frame(
                Frame::new()
                    .fill(Color32::from_rgb(20, 30, 49))
                    .stroke(Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(151, 176, 202, 60)))
                    .corner_radius(20.0)
                    .inner_margin(20.0),
            )
            .show(ctx, |ui| {
                ui.label(RichText::new("АДАПТИВНОЕ ЯДРО · ОБЗОР ХОСТА").size(9.0).strong().color(theme::GOLD));
                ui.add_space(14.0);
                info_row(ui, "Идентификатор", &self.device.model_identifier);
                info_row(ui, "Архитектура", &self.device.architecture);
                info_row(
                    ui,
                    "Процессоры",
                    &self.device.cpu_cores.map(|v| v.to_string()).unwrap_or_else(|| "Нет данных".into()),
                );
                info_row(
                    ui,
                    "Память",
                    &self.device.memory_gib.map(|v| format!("{v} ГиБ")).unwrap_or_else(|| "Нет данных".into()),
                );
                info_row(ui, "Система", &format!("macOS {}", self.device.os_version));
                ui.add_space(12.0);
                ui.label(RichText::new(self.device.capability_note()).size(10.0).color(theme::MUTED));
                ui.add_space(8.0);
                ui.label(RichText::new("Драйверы, безопасность и совместимость не проверяются и не изменяются.").size(9.0).color(theme::GOLD));
            });
        self.device_open = open;
    }

    fn show_mind_panel(&mut self, ctx: &egui::Context) {
        let mut open = self.mind_open;
        egui::Window::new("MEILIS Mind · визуальный центр")
            .id(Id::new("mind-center"))
            .open(&mut open)
            .resizable(true)
            .default_pos([340.0, 130.0])
            .default_size([490.0, 490.0])
            .frame(
                Frame::new()
                    .fill(Color32::from_rgb(20, 28, 50))
                    .stroke(Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(190, 166, 255, 90)))
                    .corner_radius(22.0)
                    .inner_margin(20.0),
            )
            .show(ctx, |ui| {
                ui.horizontal(|ui| {
                    ui.label(RichText::new("DEMO").size(9.0).strong().color(theme::LILAC));
                    ui.label(RichText::new("Модель ИИ не подключена").size(10.0).color(theme::MUTED));
                });
                ui.add_space(8.0);
                paint_mind_diagram(ui, self.mind.phase(), self.experience.reduced_motion);
                ui.add_space(7.0);
                ui.label(RichText::new("Узлы и линии — только визуальная схема. Никакие выводы или действия не выполняются.").size(9.0).color(theme::MUTED));
            });
        self.mind_open = open;
    }

    fn show_help_panel(&mut self, ctx: &egui::Context) {
        let mut open = self.help_open;
        egui::Window::new("О MEILIS")
            .id(Id::new("meilis-about"))
            .open(&mut open)
            .resizable(false)
            .default_pos([420.0, 250.0])
            .default_size([380.0, 230.0])
            .frame(Frame::new().fill(theme::PANEL).corner_radius(18.0).inner_margin(18.0))
            .show(ctx, |ui| {
                ui.label(RichText::new("MEILIS Experience Preview").size(16.0).strong().color(theme::TEXT));
                ui.add_space(8.0);
                ui.label(RichText::new(self.core.description()).size(11.0).color(theme::MUTED));
                ui.add_space(8.0);
                ui.label(RichText::new("Mind — демо-визуализация. Connect — без транспорта. Adaptive Core — только сведения об устройстве.").size(10.0).color(theme::MUTED));
                ui.label(RichText::new(self.connect.detail()).size(10.0).color(theme::MUTED));
            });
        self.help_open = open;
    }

    fn capture_screenshot(&mut self, ctx: &egui::Context) {
        let Some(path) = self.screenshot.as_ref() else {
            return;
        };
        self.screenshot_frames += 1;
        let required_frames = std::env::var("MEILIS_SHOT_FRAMES")
            .ok()
            .and_then(|value| value.parse::<u32>().ok())
            .unwrap_or(34);
        if self.screenshot_frames >= required_frames && !self.screenshot_requested {
            self.screenshot_requested = true;
            ctx.send_viewport_cmd(egui::ViewportCommand::Screenshot(egui::UserData::default()));
        }

        let image = ctx.input(|input| {
            input.raw.events.iter().find_map(|event| {
                if let egui::Event::Screenshot { image, .. } = event {
                    Some(image.clone())
                } else {
                    None
                }
            })
        });
        if let Some(image) = image {
            let [width, height] = image.size;
            let mut bytes = Vec::with_capacity(width * height * 4);
            for pixel in &image.pixels {
                bytes.extend_from_slice(&[pixel.r(), pixel.g(), pixel.b(), 255]);
            }
            if let Some(parent) = path.parent() {
                let _ = std::fs::create_dir_all(parent);
            }
            if let Some(buffer) = image::RgbaImage::from_raw(width as u32, height as u32, bytes) {
                match buffer.save(path) {
                    Ok(()) => println!("saved screenshot to {}", path.display()),
                    Err(error) => eprintln!("could not save screenshot: {error}"),
                }
            }
            ctx.send_viewport_cmd(egui::ViewportCommand::Close);
        }
    }
}

impl eframe::App for MeilisApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        let delta = ctx.input(|input| input.stable_dt).clamp(0.0, 0.1);
        self.elapsed += delta;

        if self.boot_view {
            self.show_boot(ctx, delta);
        } else {
            self.show_desktop(ctx, delta);
        }
        self.capture_screenshot(ctx);
        ctx.request_repaint_after(std::time::Duration::from_millis(16));
    }
}

fn nav_button(ui: &mut egui::Ui, glyph: &str, label: &str, active: bool, accent: Color32) -> bool {
    let (rect, response) = ui.allocate_exact_size(Vec2::new(64.0, 58.0), Sense::click());
    if response.hovered() || active {
        ui.painter().rect_filled(
            rect.shrink2(Vec2::new(1.0, 2.0)),
            13.0,
            if active {
                Color32::from_rgba_unmultiplied(accent.r(), accent.g(), accent.b(), 30)
            } else {
                Color32::from_rgba_unmultiplied(136, 163, 191, 18)
            },
        );
    }
    ui.painter().text(
        Pos2::new(rect.center().x, rect.top() + 20.0),
        Align2::CENTER_CENTER,
        glyph,
        FontId::proportional(19.0),
        if active { accent } else { theme::MUTED },
    );
    ui.painter().text(
        Pos2::new(rect.center().x, rect.bottom() - 11.0),
        Align2::CENTER_CENTER,
        label,
        FontId::proportional(8.0),
        if active { theme::TEXT } else { theme::MUTED },
    );
    response.on_hover_text(label).clicked()
}

fn info_row(ui: &mut egui::Ui, label: &str, value: &str) {
    ui.horizontal(|ui| {
        ui.label(RichText::new(label).size(10.0).color(theme::MUTED));
        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
            ui.label(RichText::new(value).size(10.0).strong().color(theme::TEXT));
        });
    });
    ui.add_space(5.0);
}

fn paint_ambience(ui: &egui::Ui, rect: Rect, time: f32, reduced_motion: bool) {
    let painter = ui.painter().with_clip_rect(rect);
    painter.rect_filled(rect, 0.0, theme::BACKGROUND);
    let drift = if reduced_motion { 0.0 } else { time };
    for (index, (x, y, radius, color)) in [
        (0.18, 0.25, 210.0, Color32::from_rgb(20, 79, 86)),
        (0.77, 0.35, 270.0, Color32::from_rgb(49, 38, 91)),
        (0.52, 0.82, 240.0, Color32::from_rgb(22, 63, 84)),
    ]
    .into_iter()
    .enumerate()
    {
        let wave = if reduced_motion {
            0.0
        } else {
            (drift * 0.16 + index as f32).sin() * 12.0
        };
        painter.circle_filled(
            Pos2::new(rect.left() + rect.width() * x + wave, rect.top() + rect.height() * y),
            radius,
            Color32::from_rgba_unmultiplied(color.r(), color.g(), color.b(), 23),
        );
    }
}

fn paint_mind_diagram(ui: &mut egui::Ui, phase: f32, reduced_motion: bool) {
    let desired = Vec2::new(410.0, 290.0);
    let (rect, _) = ui.allocate_exact_size(desired, Sense::hover());
    let painter = ui.painter().with_clip_rect(rect);
    painter.rect_filled(rect, 18.0, Color32::from_rgb(13, 20, 39));
    painter.rect_stroke(
        rect,
        18.0,
        Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(177, 159, 227, 45)),
        StrokeKind::Inside,
    );
    let center = rect.center();
    let pulse = if reduced_motion { 0.0 } else { phase.sin().abs() * 6.0 };
    let nodes = [
        ("КОНТЕКСТ", Pos2::new(center.x - 112.0, center.y - 58.0), theme::TEAL),
        ("НАМЕРЕНИЕ", Pos2::new(center.x + 112.0, center.y - 58.0), theme::GOLD),
        ("СИНТЕЗ", Pos2::new(center.x, center.y + 85.0), theme::LILAC),
    ];
    for (_, pos, color) in nodes {
        painter.line_segment(
            [center, pos],
            Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(color.r(), color.g(), color.b(), 105)),
        );
    }
    painter.circle_stroke(
        center,
        48.0 + pulse,
        Stroke::new(1.5_f32, Color32::from_rgba_unmultiplied(184, 161, 255, 150)),
    );
    painter.circle_filled(center, 26.0 + pulse * 0.35, Color32::from_rgb(91, 75, 143));
    painter.circle_filled(center, 7.0, theme::LILAC);
    for (label, pos, color) in nodes {
        painter.circle_filled(pos, 12.0, Color32::from_rgb(33, 43, 67));
        painter.circle_stroke(pos, 12.0, Stroke::new(1.5_f32, color));
        painter.text(
            pos + Vec2::new(0.0, 24.0),
            Align2::CENTER_CENTER,
            label,
            FontId::proportional(8.0),
            theme::MUTED,
        );
    }
    painter.text(
        rect.left_top() + Vec2::new(15.0, 14.0),
        Align2::LEFT_TOP,
        "СИМВОЛИЧЕСКАЯ СХЕМА",
        FontId::proportional(8.0),
        Color32::from_rgba_unmultiplied(151, 168, 192, 175),
    );
}
