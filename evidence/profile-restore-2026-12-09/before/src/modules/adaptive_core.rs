use std::process::Command;

#[derive(Clone, Debug)]
pub struct DeviceInfo {
    pub model_identifier: String,
    pub architecture: String,
    pub cpu_cores: Option<u32>,
    pub memory_gib: Option<u64>,
    pub os_version: String,
}

impl DeviceInfo {
    pub fn detect() -> Self {
        let model_identifier = command_value("/usr/sbin/sysctl", &["-n", "hw.model"])
            .unwrap_or_else(|| "Не определено".to_owned());
        let cpu_cores = command_value("/usr/sbin/sysctl", &["-n", "hw.ncpu"])
            .and_then(|value| value.parse::<u32>().ok());
        let memory_gib = command_value("/usr/sbin/sysctl", &["-n", "hw.memsize"])
            .and_then(|value| value.parse::<u64>().ok())
            .map(|bytes| bytes / 1024 / 1024 / 1024);
        let os_version = command_value("/usr/bin/sw_vers", &["-productVersion"])
            .unwrap_or_else(|| "macOS".to_owned());

        Self {
            model_identifier,
            architecture: match std::env::consts::ARCH {
                "aarch64" => "ARM64 (Apple Silicon)".to_owned(),
                architecture => architecture.to_owned(),
            },
            cpu_cores,
            memory_gib,
            os_version,
        }
    }

    pub fn capability_note(&self) -> &'static str {
        "Сведения считаны с этого Mac. Проверка совместимости не реализована."
    }
}

fn command_value(program: &str, args: &[&str]) -> Option<String> {
    let output = Command::new(program).args(args).output().ok()?;
    if !output.status.success() {
        return None;
    }
    let value = String::from_utf8_lossy(&output.stdout).trim().to_owned();
    (!value.is_empty()).then_some(value)
}

#[cfg(test)]
mod tests {
    use super::DeviceInfo;

    #[test]
    fn device_information_is_labelled_as_observation_not_compatibility() {
        let info = DeviceInfo::detect();
        assert!(!info.architecture.is_empty());
        assert!(info.capability_note().contains("не реализована"));
    }
}
