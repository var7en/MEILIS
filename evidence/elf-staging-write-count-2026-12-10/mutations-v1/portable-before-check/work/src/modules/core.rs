#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BootStage {
    Signal,
    LocalRuntime,
    Experience,
    Ready,
}

impl BootStage {
    pub fn label(self) -> &'static str {
        match self {
            Self::Signal => "Проверка локального запуска",
            Self::LocalRuntime => "Подготовка desktop-процесса",
            Self::Experience => "Загрузка интерфейса Experience",
            Self::Ready => "Демо готово",
        }
    }
}

#[derive(Debug)]
pub struct CoreState {
    elapsed: f32,
    pub stage: BootStage,
}

impl Default for CoreState {
    fn default() -> Self {
        Self {
            elapsed: 0.0,
            stage: BootStage::Signal,
        }
    }
}

impl CoreState {
    pub fn tick(&mut self, delta: f32) {
        self.elapsed += delta.max(0.0);
        self.stage = if self.elapsed < 0.55 {
            BootStage::Signal
        } else if self.elapsed < 1.2 {
            BootStage::LocalRuntime
        } else if self.elapsed < 1.9 {
            BootStage::Experience
        } else {
            BootStage::Ready
        };
    }

    pub fn progress(&self) -> f32 {
        (self.elapsed / 1.9).clamp(0.0, 1.0)
    }

    pub fn is_ready(&self) -> bool {
        self.stage == BootStage::Ready
    }

    pub fn description(&self) -> &'static str {
        "Работает только приложение-прототип. Ядра операционной системы здесь нет."
    }
}

#[cfg(test)]
mod tests {
    use super::{BootStage, CoreState};

    #[test]
    fn boot_reaches_ready_without_claiming_os_kernel() {
        let mut core = CoreState::default();
        core.tick(2.0);
        assert_eq!(core.stage, BootStage::Ready);
        assert!(core.is_ready());
        assert!(core.description().contains("Ядра операционной системы здесь нет"));
    }
}
