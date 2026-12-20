#[derive(Debug, Default)]
pub struct MindState {
    phase: f32,
}

impl MindState {
    pub fn tick(&mut self, delta: f32, reduced_motion: bool) {
        if !reduced_motion {
            self.phase = (self.phase + delta.max(0.0) * 0.65) % std::f32::consts::TAU;
        }
    }

    pub fn phase(&self) -> f32 {
        self.phase
    }

    pub fn status(&self) -> &'static str {
        "Визуальный режим · модель ИИ не подключена"
    }
}

#[cfg(test)]
mod tests {
    use super::MindState;

    #[test]
    fn reduced_motion_freezes_visual_phase() {
        let mut mind = MindState::default();
        mind.tick(1.0, true);
        assert_eq!(mind.phase(), 0.0);
    }
}
