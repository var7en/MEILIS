use rusqlite::{params, Connection, OptionalExtension};
use serde::{Deserialize, Serialize};

use crate::storage::now_unix;

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct AppSettings {
    #[serde(default = "default_language")]
    pub language: String,
    pub compact_mode: bool,
    pub reduced_motion: bool,
    pub accent: String,
}

fn default_language() -> String {
    "ru".to_owned()
}

impl Default for AppSettings {
    fn default() -> Self {
        Self {
            language: default_language(),
            compact_mode: false,
            reduced_motion: false,
            accent: "teal".to_owned(),
        }
    }
}

pub fn load(connection: &Connection) -> Result<AppSettings, String> {
    let serialized = connection
        .query_row(
            "SELECT value FROM settings WHERE key = 'app_settings'",
            [],
            |row| row.get::<_, String>(0),
        )
        .optional()
        .map_err(|error| format!("Could not read app settings: {error}"))?;

    match serialized {
        Some(value) => serde_json::from_str(&value)
            .map_err(|error| format!("Stored app settings are invalid: {error}")),
        None => Ok(AppSettings::default()),
    }
}

pub fn save(connection: &mut Connection, settings: AppSettings) -> Result<AppSettings, String> {
    if !["teal", "violet", "amber"].contains(&settings.accent.as_str()) {
        return Err("ERR_INVALID_SETTINGS".to_owned());
    }
    if settings.language.is_empty()
        || settings.language.len() > 16
        || !settings
            .language
            .chars()
            .all(|character| character.is_ascii_alphanumeric() || character == '-')
    {
        return Err("ERR_INVALID_LANGUAGE".to_owned());
    }

    let serialized = serde_json::to_string(&settings)
        .map_err(|error| format!("Could not encode app settings: {error}"))?;
    let transaction = connection
        .transaction()
        .map_err(|error| format!("Could not start settings transaction: {error}"))?;
    transaction
        .execute(
            "INSERT INTO settings(key, value) VALUES ('app_settings', ?1)
             ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            params![serialized],
        )
        .map_err(|error| format!("Could not save app settings: {error}"))?;
    transaction
        .execute(
            "INSERT INTO operations(action, details, occurred_at)
             VALUES ('settings.save', '', ?1)",
            params![now_unix()],
        )
        .map_err(|error| format!("Could not record settings change: {error}"))?;
    transaction
        .commit()
        .map_err(|error| format!("Could not commit settings: {error}"))?;
    Ok(settings)
}

#[cfg(test)]
mod tests {
    use super::{load, save, AppSettings};
    use crate::storage::initialize_schema;
    use rusqlite::Connection;

    #[test]
    fn settings_round_trip_through_sqlite_and_reject_unknown_accent() {
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();
        let defaults = load(&connection).unwrap();
        assert!(!defaults.compact_mode);
        assert_eq!(defaults.language, "ru");

        let settings = AppSettings {
            language: "en".to_owned(),
            compact_mode: true,
            reduced_motion: true,
            accent: "violet".to_owned(),
        };
        save(&mut connection, settings.clone()).unwrap();
        assert_eq!(load(&connection).unwrap().accent, "violet");
        assert!(load(&connection).unwrap().compact_mode);
        assert_eq!(load(&connection).unwrap().language, "en");

        let invalid = AppSettings {
            accent: "not-a-color".to_owned(),
            ..settings
        };
        assert!(save(&mut connection, invalid).is_err());

        let legacy: AppSettings = serde_json::from_str(
            r#"{"compactMode":false,"reducedMotion":false,"accent":"teal"}"#,
        )
        .unwrap();
        assert_eq!(legacy.language, "ru");
    }
}
