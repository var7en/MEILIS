use eframe::egui::Vec2;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Profile {
    Simple,
    Kids,
    Creator,
    Developer,
}

impl Profile {
    pub const ALL: [Self; 4] = [Self::Simple, Self::Kids, Self::Creator, Self::Developer];

    pub fn label(self) -> &'static str {
        match self {
            Self::Simple => "Simple",
            Self::Kids => "Kids",
            Self::Creator => "Creator",
            Self::Developer => "Developer",
        }
    }

    pub fn description(self) -> &'static str {
        match self {
            Self::Simple => "Спокойная рабочая поверхность",
            Self::Kids => "Крупные подписи и яркие акценты",
            Self::Creator => "Пространство для идей и инструментов",
            Self::Developer => "Статусы модулей и сведения о среде",
        }
    }

    pub fn text_scale(self) -> f32 {
        if self == Self::Kids { 1.12 } else { 1.0 }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum CardKind {
    Core,
    Experience,
    Mind,
    Adaptive,
    Connect,
    Note,
}

impl CardKind {
    pub fn label(self) -> &'static str {
        match self {
            Self::Core => "MEILIS Core",
            Self::Experience => "MEILIS Experience",
            Self::Mind => "MEILIS Mind",
            Self::Adaptive => "Adaptive Core",
            Self::Connect => "MEILIS Connect",
            Self::Note => "Локальная заметка",
        }
    }

    pub fn all_modules() -> [Self; 5] {
        [
            Self::Core,
            Self::Experience,
            Self::Mind,
            Self::Adaptive,
            Self::Connect,
        ]
    }
}

#[derive(Clone, Debug)]
pub struct CanvasCard {
    pub id: u64,
    pub kind: CardKind,
    pub title: String,
    pub detail: String,
    pub position: Vec2,
    pub size: Vec2,
    pub visible: bool,
    pub snap_target: Option<Vec2>,
}

impl CanvasCard {
    fn module(id: u64, kind: CardKind, position: Vec2, size: Vec2, detail: &str) -> Self {
        Self {
            id,
            kind,
            title: kind.label().to_owned(),
            detail: detail.to_owned(),
            position,
            size,
            visible: true,
            snap_target: None,
        }
    }
}

#[derive(Debug)]
pub struct ExperienceState {
    pub profile: Profile,
    pub reduced_motion: bool,
    pub accent: usize,
    pub inspector_open: bool,
    pub cards: Vec<CanvasCard>,
    pub selected: Option<u64>,
    next_id: u64,
}

impl Default for ExperienceState {
    fn default() -> Self {
        let cards = vec![
            CanvasCard::module(
                1,
                CardKind::Core,
                Vec2::new(30.0, 100.0),
                Vec2::new(260.0, 154.0),
                "Локальный desktop-процесс.\nСистемного ядра нет.",
            ),
            CanvasCard::module(
                2,
                CardKind::Experience,
                Vec2::new(320.0, 78.0),
                Vec2::new(282.0, 162.0),
                "Рабочее полотно и профили\nнастроены в этом приложении.",
            ),
            CanvasCard::module(
                3,
                CardKind::Mind,
                Vec2::new(635.0, 112.0),
                Vec2::new(248.0, 168.0),
                "Визуализация для демонстрации.\nМодель ИИ не подключена.",
            ),
            CanvasCard::module(
                4,
                CardKind::Adaptive,
                Vec2::new(130.0, 330.0),
                Vec2::new(284.0, 162.0),
                "Показывает сведения о хосте.\nСовместимость не оценивает.",
            ),
            CanvasCard::module(
                5,
                CardKind::Connect,
                Vec2::new(470.0, 362.0),
                Vec2::new(286.0, 158.0),
                "Транспорт не настроен.\nУстройства не обнаруживаются.",
            ),
        ];
        Self {
            profile: Profile::Simple,
            reduced_motion: false,
            accent: 0,
            inspector_open: true,
            cards,
            selected: Some(2),
            next_id: 6,
        }
    }
}

impl ExperienceState {
    pub fn select_profile(&mut self, profile: Profile) {
        self.profile = profile;
        self.accent = match profile {
            Profile::Simple => 0,
            Profile::Kids => 2,
            Profile::Creator => 1,
            Profile::Developer => 3,
        };
        if profile == Profile::Developer {
            self.inspector_open = true;
        }
    }

    pub fn selected_card(&self) -> Option<&CanvasCard> {
        self.cards.iter().find(|card| Some(card.id) == self.selected)
    }

    pub fn selected_card_mut(&mut self) -> Option<&mut CanvasCard> {
        self.cards.iter_mut().find(|card| Some(card.id) == self.selected)
    }

    pub fn restore_module(&mut self, kind: CardKind) {
        if let Some(card) = self.cards.iter_mut().find(|card| card.kind == kind) {
            card.visible = true;
            self.selected = Some(card.id);
            return;
        }
        let id = self.next_id;
        self.next_id += 1;
        let offset = ((id - 1) % 5) as f32 * 28.0;
        let detail = match kind {
            CardKind::Core => "Локальный desktop-процесс.\nЯдра ОС нет.",
            CardKind::Experience => "Полотно и профили этого приложения.",
            CardKind::Mind => "Демонстрационная визуализация.\nИИ не подключён.",
            CardKind::Adaptive => "Сведения о Mac; совместимость не оценивается.",
            CardKind::Connect => "Транспорт не настроен.",
            CardKind::Note => "Локальная заметка.",
        };
        self.cards.push(CanvasCard::module(
            id,
            kind,
            Vec2::new(50.0 + offset, 90.0 + offset),
            Vec2::new(270.0, 158.0),
            detail,
        ));
        self.selected = Some(id);
    }

    pub fn add_note(&mut self) {
        let id = self.next_id;
        self.next_id += 1;
        self.cards.push(CanvasCard {
            id,
            kind: CardKind::Note,
            title: "Новая заметка".to_owned(),
            detail: "Нажмите карточку и измените этот текст в инспекторе.".to_owned(),
            position: Vec2::new(220.0, 190.0),
            size: Vec2::new(300.0, 176.0),
            visible: true,
            snap_target: None,
        });
        self.selected = Some(id);
    }

    pub fn reset_layout(&mut self) {
        *self = Self::default();
    }
}

#[cfg(test)]
mod tests {
    use super::{CardKind, ExperienceState, Profile};

    #[test]
    fn profiles_are_explicit_and_independent() {
        assert_eq!(Profile::ALL.map(Profile::label), ["Simple", "Kids", "Creator", "Developer"]);
        assert!(Profile::Kids.text_scale() > Profile::Simple.text_scale());
    }

    #[test]
    fn hidden_module_can_be_restored_without_duplicates() {
        let mut state = ExperienceState::default();
        let count = state.cards.len();
        state.cards[0].visible = false;
        state.restore_module(CardKind::Core);
        state.restore_module(CardKind::Core);
        assert_eq!(state.cards.len(), count);
        assert!(state.cards[0].visible);
    }

    #[test]
    fn user_can_add_editable_note_card() {
        let mut state = ExperienceState::default();
        state.add_note();
        assert_eq!(state.selected_card().unwrap().kind, CardKind::Note);
    }
}
