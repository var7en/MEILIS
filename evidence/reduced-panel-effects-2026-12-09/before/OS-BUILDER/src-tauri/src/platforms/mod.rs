pub const TARGETS: [&str; 3] = ["desktop", "mobile", "custom"];

pub fn is_supported_selection(target: &str) -> bool {
    TARGETS.contains(&target)
}

pub const STATUS_KEY: &str = "capability.platforms.detail";
