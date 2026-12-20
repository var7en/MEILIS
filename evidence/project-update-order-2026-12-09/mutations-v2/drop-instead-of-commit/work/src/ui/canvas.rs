use eframe::egui::{Align2, Color32, FontId, Id, Pos2, Rect, Sense, Stroke, StrokeKind, Ui, Vec2};

use crate::modules::{
    adaptive_core::DeviceInfo,
    experience::{CardKind, ExperienceState},
    mind::MindState,
};
use crate::ui::theme;

pub fn show(
    ui: &mut Ui,
    rect: Rect,
    experience: &mut ExperienceState,
    mind: &MindState,
    device: &DeviceInfo,
    connect_status: &str,
    time: f32,
    reduced_motion: bool,
) {
    let painter = ui.painter().with_clip_rect(rect);
    painter.rect_filled(rect, 22.0, Color32::from_rgba_unmultiplied(14, 24, 42, 205));
    painter.rect_stroke(
        rect,
        22.0,
        Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(135, 165, 198, 40)),
        StrokeKind::Inside,
    );

    let grid_step = 34.0;
    let mut x = rect.left() + grid_step;
    while x < rect.right() {
        painter.line_segment(
            [Pos2::new(x, rect.top()), Pos2::new(x, rect.bottom())],
            Stroke::new(0.5_f32, Color32::from_rgba_unmultiplied(146, 175, 210, 11)),
        );
        x += grid_step;
    }
    let mut y = rect.top() + grid_step;
    while y < rect.bottom() {
        painter.line_segment(
            [Pos2::new(rect.left(), y), Pos2::new(rect.right(), y)],
            Stroke::new(0.5_f32, Color32::from_rgba_unmultiplied(146, 175, 210, 11)),
        );
        y += grid_step;
    }

    let anchors = magnet_anchors(rect);
    for (index, anchor) in anchors.iter().enumerate() {
        let phase = if reduced_motion { 0.0 } else { time * 1.6 + index as f32 * 0.8 };
        let radius = 3.0 + phase.sin().abs() * 2.0;
        painter.circle_stroke(
            *anchor,
            11.0 + radius,
            Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(104, 224, 210, 38)),
        );
        painter.circle_filled(
            *anchor,
            radius,
            Color32::from_rgba_unmultiplied(104, 224, 210, 82),
        );
    }

    let visible_count = experience.cards.iter().filter(|card| card.visible).count();
    painter.text(
        rect.left_top() + Vec2::new(20.0, 18.0),
        Align2::LEFT_TOP,
        format!("MAGNETIC SURFACE   /   {visible_count} ЭЛЕМЕНТОВ"),
        FontId::proportional(10.0),
        theme::MUTED,
    );
    painter.text(
        rect.right_top() + Vec2::new(-18.0, 18.0),
        Align2::RIGHT_TOP,
        "ЛОКАЛЬНАЯ СЕССИЯ",
        FontId::proportional(10.0),
        Color32::from_rgba_unmultiplied(155, 184, 204, 155),
    );

    let scale = experience.profile.text_scale();
    let mut drag_anchor: Option<Pos2> = None;
    let mut close_id = None;
    let mut selected_id = None;
    let mut resize_id = None;

    for card in experience.cards.iter_mut().filter(|card| card.visible) {
        if let Some(target) = card.snap_target {
            let delta = target - card.position;
            let blend = 1.0 - (-12.0 * ui.input(|input| input.stable_dt).max(0.0)).exp();
            card.position += delta * blend;
            if delta.length() < 0.8 {
                card.position = target;
                card.snap_target = None;
            }
        }

        let max_x = (rect.width() - card.size.x - 12.0).max(12.0);
        let max_y = (rect.height() - card.size.y - 12.0).max(74.0);
        card.position.x = card.position.x.clamp(12.0, max_x);
        card.position.y = card.position.y.clamp(70.0, max_y);
        let card_rect = Rect::from_min_size(rect.min + card.position, card.size);
        let selected = experience.selected == Some(card.id);
        let accent = accent_for(card.kind, experience.accent);
        let fill = if selected {
            Color32::from_rgb(25, 39, 61)
        } else {
            Color32::from_rgb(19, 30, 49)
        };

        painter.rect_filled(card_rect, 17.0, fill);
        painter.rect_stroke(
            card_rect,
            17.0,
            Stroke::new(
                if selected { 1.5_f32 } else { 1.0_f32 },
                if selected {
                    accent
                } else {
                    Color32::from_rgba_unmultiplied(138, 164, 190, 52)
                },
            ),
            StrokeKind::Inside,
        );
        painter.rect_filled(
            Rect::from_min_size(card_rect.min, Vec2::new(card_rect.width(), 3.0)),
            2.0,
            accent,
        );

        let header_rect = Rect::from_min_size(
            card_rect.min + Vec2::new(1.0, 4.0),
            Vec2::new(card_rect.width() - 42.0, 42.0),
        );
        let header_response = ui.interact(
            header_rect,
            Id::new(("card-header", card.id)),
            Sense::click_and_drag(),
        );
        if header_response.clicked() {
            selected_id = Some(card.id);
        }
        if header_response.dragged() {
            card.position += ui.input(|input| input.pointer.delta());
            card.snap_target = None;
            selected_id = Some(card.id);
            let nearest = anchors
                .iter()
                .min_by(|a, b| {
                    (card_rect.center() - **a)
                        .length_sq()
                        .total_cmp(&(card_rect.center() - **b).length_sq())
                })
                .copied();
            drag_anchor = nearest;
        }
        if header_response.drag_stopped() {
            let center = rect.min + card.position + card.size * 0.5;
            if let Some(anchor) = anchors
                .iter()
                .min_by(|a, b| {
                    (center - **a)
                        .length_sq()
                        .total_cmp(&(center - **b).length_sq())
                })
                .copied()
            {
                if center.distance(anchor) < 132.0 {
                    card.snap_target = Some(anchor - rect.min - card.size * 0.5);
                }
            }
        }

        painter.circle_filled(card_rect.min + Vec2::new(20.0, 25.0), 4.0, accent);
        painter.text(
            card_rect.min + Vec2::new(32.0, 15.0),
            Align2::LEFT_TOP,
            &card.title,
            FontId::proportional(14.0 * scale),
            theme::TEXT,
        );

        let close_rect = Rect::from_min_size(
            card_rect.right_top() + Vec2::new(-34.0, 11.0),
            Vec2::splat(22.0),
        );
        let close_response = ui.interact(
            close_rect,
            Id::new(("card-close", card.id)),
            Sense::click(),
        );
        painter.circle_filled(
            close_rect.center(),
            10.0,
            if close_response.hovered() {
                Color32::from_rgb(135, 67, 77)
            } else {
                Color32::from_rgba_unmultiplied(88, 105, 126, 95)
            },
        );
        painter.text(
            close_rect.center(),
            Align2::CENTER_CENTER,
            "×",
            FontId::proportional(15.0),
            theme::TEXT,
        );
        if close_response.clicked() {
            close_id = Some(card.id);
        }

        painter.line_segment(
            [
                Pos2::new(card_rect.left() + 16.0, card_rect.top() + 50.0),
                Pos2::new(card_rect.right() - 16.0, card_rect.top() + 50.0),
            ],
            Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(148, 171, 198, 24)),
        );

        let detail = match card.kind {
            CardKind::Core => "Desktop-приложение · ядра ОС нет",
            CardKind::Experience => "Рабочая поверхность MEILIS",
            CardKind::Mind => mind.status(),
            CardKind::Adaptive => {
                if device.model_identifier == "Не определено" {
                    "Параметры хоста недоступны"
                } else {
                    "Параметры хоста считаны локально"
                }
            }
            CardKind::Connect => connect_status,
            CardKind::Note => card.detail.as_str(),
        };
        let body_top = card_rect.top() + 64.0;
        let body_left = card_rect.left() + 17.0;
        let body_max = (card_rect.width() - 34.0).max(80.0);
        painter.text(
            Pos2::new(body_left, body_top),
            Align2::LEFT_TOP,
            detail,
            FontId::proportional(12.0 * scale),
            theme::MUTED,
        );

        if card.kind == CardKind::Mind {
            let center = Pos2::new(card_rect.right() - 38.0, card_rect.bottom() - 33.0);
            let pulse = if reduced_motion {
                0.0
            } else {
                (mind.phase() * 1.7).sin().abs() * 3.5
            };
            painter.circle_stroke(center, 15.0 + pulse, Stroke::new(1.0_f32, accent));
            painter.circle_filled(center, 5.0 + pulse * 0.25, accent);
        } else if card.kind == CardKind::Adaptive {
            painter.text(
                Pos2::new(body_left, body_top + 30.0),
                Align2::LEFT_TOP,
                format!("{}  ·  {}", device.architecture, device.os_version),
                FontId::proportional(10.0),
                accent,
            );
        } else if card.kind == CardKind::Connect {
            painter.circle_filled(
                Pos2::new(body_left + 5.0, body_top + 39.0),
                4.0,
                theme::GOLD,
            );
            painter.text(
                Pos2::new(body_left + 15.0, body_top + 32.0),
                Align2::LEFT_TOP,
                "ОФЛАЙН · ЛОКАЛЬНО",
                FontId::proportional(9.0),
                theme::MUTED,
            );
        } else if card.kind == CardKind::Note {
            let lines = card.detail.lines().count().max(1);
            painter.text(
                Pos2::new(card_rect.right() - 18.0, card_rect.bottom() - 18.0),
                Align2::RIGHT_BOTTOM,
                format!("{lines} строк"),
                FontId::proportional(9.0),
                theme::MUTED,
            );
        } else {
            painter.text(
                Pos2::new(body_left, body_top + 31.0),
                Align2::LEFT_TOP,
                match card.kind {
                    CardKind::Core => "СОСТОЯНИЕ  /  PREVIEW",
                    CardKind::Experience => "ПРОФИЛЬ  /  ACTIVE",
                    _ => "",
                },
                FontId::proportional(9.0),
                accent,
            );
        }

        let resize_rect = Rect::from_min_size(
            card_rect.right_bottom() - Vec2::splat(23.0),
            Vec2::splat(21.0),
        );
        let resize_response = ui.interact(
            resize_rect,
            Id::new(("card-resize", card.id)),
            Sense::drag(),
        );
        for offset in [0.0, 5.0, 10.0] {
            painter.line_segment(
                [
                    Pos2::new(resize_rect.right() - 4.0 - offset, resize_rect.bottom() - 2.0),
                    Pos2::new(resize_rect.right() - 2.0, resize_rect.bottom() - 4.0 - offset),
                ],
                Stroke::new(1.0_f32, Color32::from_rgba_unmultiplied(183, 202, 220, 120)),
            );
        }
        if resize_response.dragged() {
            card.size += ui.input(|input| input.pointer.delta());
            card.size.x = card.size.x.clamp(220.0, 480.0);
            card.size.y = card.size.y.clamp(138.0, 280.0);
            resize_id = Some(card.id);
        }
        if resize_response.drag_stopped() {
            selected_id = Some(card.id);
        }

        let card_hit = ui.interact(
            card_rect,
            Id::new(("card-body", card.id)),
            Sense::click(),
        );
        if card_hit.clicked() {
            selected_id = Some(card.id);
        }
        let _ = body_max;
    }

    if let Some(anchor) = drag_anchor {
        painter.circle_stroke(
            anchor,
            28.0,
            Stroke::new(2.0_f32, Color32::from_rgba_unmultiplied(101, 226, 210, 190)),
        );
    }
    if let Some(id) = close_id {
        if let Some(card) = experience.cards.iter_mut().find(|card| card.id == id) {
            card.visible = false;
        }
        if experience.selected == Some(id) {
            experience.selected = None;
        }
    }
    if let Some(id) = selected_id.or(resize_id) {
        experience.selected = Some(id);
    }
}

fn magnet_anchors(rect: Rect) -> [Pos2; 6] {
    [
        Pos2::new(rect.left() + rect.width() * 0.18, rect.top() + rect.height() * 0.25),
        Pos2::new(rect.center().x, rect.top() + rect.height() * 0.22),
        Pos2::new(rect.left() + rect.width() * 0.82, rect.top() + rect.height() * 0.25),
        Pos2::new(rect.left() + rect.width() * 0.2, rect.top() + rect.height() * 0.78),
        Pos2::new(rect.center().x, rect.top() + rect.height() * 0.78),
        Pos2::new(rect.left() + rect.width() * 0.8, rect.top() + rect.height() * 0.78),
    ]
}

fn accent_for(kind: CardKind, accent: usize) -> Color32 {
    match kind {
        CardKind::Core => theme::ACCENTS[accent % theme::ACCENTS.len()],
        CardKind::Experience => theme::TEAL,
        CardKind::Mind => theme::LILAC,
        CardKind::Adaptive => theme::GOLD,
        CardKind::Connect => theme::CORAL,
        CardKind::Note => Color32::from_rgb(159, 202, 255),
    }
}
