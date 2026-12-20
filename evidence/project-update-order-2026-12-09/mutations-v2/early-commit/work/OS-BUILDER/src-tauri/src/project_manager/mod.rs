use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};

use rusqlite::{params, Connection, OptionalExtension};
use serde::{Deserialize, Serialize};

use crate::platforms;
use crate::storage::{ensure_managed_projects_dir, now_unix, record_operation};

const PROJECT_MANIFEST_VERSION: u32 = 1;
const PROJECT_MANIFEST_LIMIT: usize = 65_536;

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ProjectInput {
    pub name: String,
    pub description: String,
    pub target_kind: String,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Project {
    pub id: i64,
    pub name: String,
    pub description: String,
    pub target_kind: String,
    pub created_at: i64,
    pub updated_at: i64,
    pub project_dir: String,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ProjectManifest {
    schema_version: u32,
    id: i64,
    name: String,
    description: String,
    target_kind: String,
    created_at: i64,
    updated_at: i64,
}

pub fn list(connection: &Connection, projects_root: &Path) -> Result<Vec<Project>, String> {
    let mut statement = connection
        .prepare(
            "SELECT id, name, description, target_kind, created_at, updated_at
             FROM projects ORDER BY updated_at DESC, id DESC",
        )
        .map_err(|error| format!("Could not list local projects: {error}"))?;

    let rows = statement
        .query_map([], |row| {
            let id: i64 = row.get(0)?;
            Ok(Project {
                id,
                name: row.get(1)?,
                description: row.get(2)?,
                target_kind: row.get(3)?,
                created_at: row.get(4)?,
                updated_at: row.get(5)?,
                project_dir: projects_root.join(id.to_string()).display().to_string(),
            })
        })
        .map_err(|error| format!("Could not read local projects: {error}"))?;

    rows.collect::<Result<Vec<_>, _>>()
        .map_err(|error| format!("Could not decode local project row: {error}"))
}

pub fn create(
    connection: &mut Connection,
    projects_root: &Path,
    input: ProjectInput,
) -> Result<Project, String> {
    let input = validate(input)?;
    let projects_root = ensure_managed_projects_dir(projects_root)?;

    let transaction = connection
        .transaction()
        .map_err(|error| format!("Could not start project transaction: {error}"))?;
    let now = now_unix();
    transaction
        .execute(
            "INSERT INTO projects(name, description, target_kind, project_dir, created_at, updated_at)
             VALUES (?1, ?2, ?3, 'pending', ?4, ?4)",
            params![input.name, input.description, input.target_kind, now],
        )
        .map_err(|error| format!("Could not create local project metadata: {error}"))?;
    let id = transaction.last_insert_rowid();
    let relative_dir = id.to_string();
    let project_dir = projects_root.join(&relative_dir);

    let manifest = ProjectManifest {
        schema_version: PROJECT_MANIFEST_VERSION,
        id,
        name: input.name.clone(),
        description: input.description.clone(),
        target_kind: input.target_kind.clone(),
        created_at: now,
        updated_at: now,
    };

    transaction
        .execute(
            "UPDATE projects SET project_dir = ?1 WHERE id = ?2",
            params![relative_dir, id],
        )
        .map_err(|error| format!("Could not finalize project metadata: {error}"))?;
    record_operation(&transaction, "project.create", &input.name)?;

    // A collision can be a directory left by an earlier run. Only clean up
    // after this operation has successfully created its own directory.
    fs::create_dir(&project_dir)
        .map_err(|error| format!("Could not create managed project folder: {error}"))?;
    let result = write_project_files(&project_dir, &manifest).and_then(|()| {
        transaction
            .commit()
            .map_err(|error| format!("Could not commit project creation: {error}"))
    });
    if let Err(error) = result {
        return match fs::remove_dir_all(&project_dir) {
            Ok(()) => Err(error),
            Err(cleanup) => Err(format!("{error}; could not clean up new project folder: {cleanup}")),
        };
    }

    Ok(Project {
        id,
        name: input.name,
        description: input.description,
        target_kind: input.target_kind,
        created_at: now,
        updated_at: now,
        project_dir: project_dir.display().to_string(),
    })
}

pub fn open(
    connection: &mut Connection,
    projects_root: &Path,
    id: i64,
) -> Result<Project, String> {
    let project = get(connection, projects_root, id)?;
    let (_, manifest) = safe_project_dir(projects_root, id)?;
    if manifest.id != project.id || manifest.name != project.name {
        return Err("Project metadata does not match its local manifest.".to_owned());
    }

    let transaction = connection
        .transaction()
        .map_err(|error| format!("Could not start project-open operation: {error}"))?;
    record_operation(
        &transaction,
        "project.open",
        &project.name,
    )?;
    transaction
        .commit()
        .map_err(|error| format!("Could not record project-open operation: {error}"))?;
    Ok(project)
}

pub fn update(
    connection: &mut Connection,
    projects_root: &Path,
    id: i64,
    input: ProjectInput,
) -> Result<Project, String> {
    let input = validate(input)?;
    let existing = get(connection, projects_root, id)?;
    let (project_dir, _) = safe_project_dir(projects_root, id)?;
    let updated_at = now_unix();
    let manifest = ProjectManifest {
        schema_version: PROJECT_MANIFEST_VERSION,
        id,
        name: input.name.clone(),
        description: input.description.clone(),
        target_kind: input.target_kind.clone(),
        created_at: existing.created_at,
        updated_at,
    };

    let transaction = connection
        .transaction()
        .map_err(|error| format!("Could not start project-update transaction: {error}"))?;
    let changed = transaction
        .execute(
            "UPDATE projects SET name = ?1, description = ?2, target_kind = ?3, updated_at = ?4
             WHERE id = ?5",
            params![input.name, input.description, input.target_kind, updated_at, id],
        )
        .map_err(|error| format!("Could not update project metadata: {error}"))?;
    if changed != 1 {
        return Err("Project no longer exists.".to_owned());
    }
    record_operation(
        &transaction,
        "project.update",
        &input.name,
    )?;
    transaction
        .commit()
        .map_err(|error| format!("Could not commit project update: {error}"))?;
    write_project_files(&project_dir, &manifest)?;

    Ok(Project {
        id,
        name: input.name,
        description: input.description,
        target_kind: input.target_kind,
        created_at: existing.created_at,
        updated_at,
        project_dir: project_dir.display().to_string(),
    })
}

pub fn delete(
    connection: &mut Connection,
    projects_root: &Path,
    id: i64,
    confirmed: bool,
) -> Result<(), String> {
    if !confirmed {
        return Err("ERR_DELETE_CONFIRMATION".to_owned());
    }
    let project = get(connection, projects_root, id)?;
    let (source_dir, _) = safe_project_dir(projects_root, id)?;
    let trash_dir = projects_root.join(format!(".delete-{id}-{}", now_unix()));
    fs::rename(&source_dir, &trash_dir)
        .map_err(|error| format!("Could not move managed project to deletion staging: {error}"))?;

    let transaction = match connection.transaction() {
        Ok(transaction) => transaction,
        Err(error) => {
            let _ = fs::rename(&trash_dir, &source_dir);
            return Err(format!("Could not start project deletion: {error}"));
        }
    };
    let result = transaction
        .execute("DELETE FROM projects WHERE id = ?1", params![id])
        .map_err(|error| format!("Could not delete project metadata: {error}"))
        .and_then(|deleted| {
            if deleted != 1 {
                return Err("Project no longer exists.".to_owned());
            }
            record_operation(
                &transaction,
                "project.delete",
                &project.name,
            )
        });
    if let Err(error) = result {
        drop(transaction);
        let _ = fs::rename(&trash_dir, &source_dir);
        return Err(error);
    }
    if let Err(error) = transaction.commit() {
        let _ = fs::rename(&trash_dir, &source_dir);
        return Err(format!("Could not commit project deletion: {error}"));
    }
    fs::remove_dir_all(&trash_dir)
        .map_err(|error| format!("Metadata was removed, but local project files remain staged: {error}"))
}

pub fn get(connection: &Connection, projects_root: &Path, id: i64) -> Result<Project, String> {
    if id <= 0 {
        return Err("Invalid project identifier.".to_owned());
    }
    connection
        .query_row(
            "SELECT id, name, description, target_kind, created_at, updated_at
             FROM projects WHERE id = ?1",
            params![id],
            |row| {
                let id: i64 = row.get(0)?;
                Ok(Project {
                    id,
                    name: row.get(1)?,
                    description: row.get(2)?,
                    target_kind: row.get(3)?,
                    created_at: row.get(4)?,
                    updated_at: row.get(5)?,
                    project_dir: projects_root.join(id.to_string()).display().to_string(),
                })
            },
        )
        .optional()
        .map_err(|error| format!("Could not read project: {error}"))?
        .ok_or_else(|| "ERR_PROJECT_NOT_FOUND".to_owned())
}

fn validate(input: ProjectInput) -> Result<ProjectInput, String> {
    let name = input.name.trim().to_owned();
    let description = input.description.trim().to_owned();
    if name.is_empty() {
        return Err("ERR_PROJECT_NAME_REQUIRED".to_owned());
    }
    if name.chars().count() > 80 {
        return Err("ERR_PROJECT_NAME_TOO_LONG".to_owned());
    }
    if description.chars().count() > 2000 {
        return Err("ERR_PROJECT_DESCRIPTION_TOO_LONG".to_owned());
    }
    if !platforms::is_supported_selection(&input.target_kind) {
        return Err("ERR_UNSUPPORTED_TARGET".to_owned());
    }
    Ok(ProjectInput {
        name,
        description,
        target_kind: input.target_kind,
    })
}

fn write_project_files(dir: &Path, manifest: &ProjectManifest) -> Result<(), String> {
    reject_symlink_or_non_file(&dir.join("project.json"))?;
    reject_symlink_or_non_file(&dir.join("config.toml"))?;
    let json = serde_json::to_vec_pretty(manifest)
        .map_err(|error| format!("Could not encode project manifest: {error}"))?;
    let toml = format!(
        "schema_version = 1\nproject_id = {}\nname = {}\ndescription = {}\ntarget_kind = {}\n",
        manifest.id,
        toml_string(&manifest.name),
        toml_string(&manifest.description),
        toml_string(&manifest.target_kind)
    );
    fs::write(dir.join("project.json"), json)
        .map_err(|error| format!("Could not write project.json: {error}"))?;
    fs::write(dir.join("config.toml"), toml)
        .map_err(|error| format!("Could not write config.toml: {error}"))
}

fn read_project_manifest(path: &Path) -> Result<ProjectManifest, String> {
    reject_symlink_or_non_file(path)?;
    let file = fs::File::open(path)
        .map_err(|error| format!("Could not read managed project manifest: {error}"))?;
    let metadata = file.metadata()
        .map_err(|error| format!("Could not inspect managed project manifest: {error}"))?;
    if !metadata.is_file() {
        return Err("Project manifest is not a regular file.".to_owned());
    }
    decode_project_manifest(file)
}

fn decode_project_manifest(reader: impl Read) -> Result<ProjectManifest, String> {
    let mut contents = Vec::new();
    reader.take((PROJECT_MANIFEST_LIMIT + 1) as u64)
        .read_to_end(&mut contents)
        .map_err(|error| format!("Could not read managed project manifest: {error}"))?;
    if contents.len() > PROJECT_MANIFEST_LIMIT {
        return Err(format!("Project manifest exceeds the {PROJECT_MANIFEST_LIMIT}-byte limit."));
    }
    let manifest: ProjectManifest = serde_json::from_slice(&contents)
        .map_err(|error| format!("Managed project manifest is invalid: {error}"))?;
    if manifest.schema_version != PROJECT_MANIFEST_VERSION {
        return Err(format!(
            "Unsupported project manifest schema version {}; no changes were made.",
            manifest.schema_version
        ));
    }
    Ok(manifest)
}

fn safe_project_dir(projects_root: &Path, id: i64) -> Result<(PathBuf, ProjectManifest), String> {
    if id <= 0 {
        return Err("Invalid project identifier.".to_owned());
    }
    let root = ensure_managed_projects_dir(projects_root)?;
    let candidate = root.join(id.to_string());
    let metadata = fs::symlink_metadata(&candidate)
        .map_err(|error| format!("Managed project directory is unavailable: {error}"))?;
    if metadata.file_type().is_symlink() || !metadata.is_dir() {
        return Err("Project path is not a regular managed directory.".to_owned());
    }
    let canonical = fs::canonicalize(&candidate)
        .map_err(|error| format!("Could not verify managed project directory: {error}"))?;
    let expected_name = id.to_string();
    if canonical.parent() != Some(root.as_path())
        || canonical.file_name().and_then(|name| name.to_str()) != Some(expected_name.as_str())
    {
        return Err("Project path escaped the managed storage boundary.".to_owned());
    }
    let manifest = read_project_manifest(&canonical.join("project.json"))?;
    if manifest.id != id {
        return Err("Managed project identifier does not match its folder.".to_owned());
    }
    Ok((canonical, manifest))
}

fn reject_symlink_or_non_file(path: &Path) -> Result<(), String> {
    match fs::symlink_metadata(path) {
        Ok(metadata) if metadata.file_type().is_symlink() || !metadata.is_file() => {
            Err(format!("Refusing to access unexpected project file: {}", path.display()))
        }
        Ok(_) => Ok(()),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => Ok(()),
        Err(error) => Err(format!("Could not inspect project file: {error}")),
    }
}

fn toml_string(value: &str) -> String {
    use std::fmt::Write as _;

    let mut encoded = String::from("\"");
    for character in value.chars() {
        match character {
            '\\' => encoded.push_str("\\\\"),
            '"' => encoded.push_str("\\\""),
            '\t' => encoded.push_str("\\t"),
            '\n' => encoded.push_str("\\n"),
            '\r' => encoded.push_str("\\r"),
            '\0'..='\u{1f}' | '\u{7f}' => {
                write!(encoded, "\\u{:04X}", u32::from(character))
                    .expect("writing to a String cannot fail");
            }
            _ => encoded.push(character),
        }
    }
    encoded.push('"');
    encoded
}

#[cfg(test)]
mod manifest_tests;

#[cfg(test)]
mod update_tests;

#[cfg(test)]
mod tests {
    use super::{create, delete, list, open, update, ProjectInput};
    use crate::storage::initialize_schema;
    use rusqlite::Connection;
    use std::fs;
    use std::path::PathBuf;
    use std::sync::atomic::{AtomicU64, Ordering};

    static TEST_ROOT_SEQUENCE: AtomicU64 = AtomicU64::new(0);

    fn test_root() -> PathBuf {
        let sequence = TEST_ROOT_SEQUENCE.fetch_add(1, Ordering::Relaxed);
        let path = std::env::temp_dir().join(format!(
            "meilis-os-builder-test-{}-{}",
            std::process::id(),
            sequence
        ));
        fs::create_dir_all(path.join("projects")).unwrap();
        path
    }

    fn input(name: &str) -> ProjectInput {
        ProjectInput {
            name: name.to_owned(),
            description: "Local prototype project".to_owned(),
            target_kind: "desktop".to_owned(),
        }
    }

    #[test]
    fn project_crud_stays_inside_owned_storage() {
        let root = test_root();
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();

        let created = create(&mut connection, &root.join("projects"), input("Sample")).unwrap();
        assert!(PathBuf::from(&created.project_dir).join("project.json").is_file());
        assert!(PathBuf::from(&created.project_dir).join("config.toml").is_file());
        assert_eq!(list(&connection, &root.join("projects")).unwrap().len(), 1);

        let opened = open(&mut connection, &root.join("projects"), created.id).unwrap();
        assert_eq!(opened.name, "Sample");

        let updated = update(
            &mut connection,
            &root.join("projects"),
            created.id,
            input("Renamed"),
        )
        .unwrap();
        assert_eq!(updated.name, "Renamed");

        assert!(delete(&mut connection, &root.join("projects"), created.id, false).is_err());
        delete(&mut connection, &root.join("projects"), created.id, true).unwrap();
        assert!(list(&connection, &root.join("projects")).unwrap().is_empty());
        let _ = fs::remove_dir_all(root);
    }

    #[test]
    fn rejects_invalid_target_and_empty_name() {
        let root = test_root();
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();

        let mut empty = input("  ");
        assert!(create(&mut connection, &root.join("projects"), empty.clone()).is_err());
        empty.name = "Valid".to_owned();
        empty.target_kind = "unknown".to_owned();
        assert!(create(&mut connection, &root.join("projects"), empty).is_err());
        assert!(list(&connection, &root.join("projects")).unwrap().is_empty());
        let _ = fs::remove_dir_all(root);
    }

    #[test]
    fn create_preserves_existing_folder_and_rolls_back_metadata() {
        let root = test_root();
        let projects_root = root.join("projects");
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();
        let existing = projects_root.join("1");
        fs::create_dir(&existing).unwrap();
        let marker = existing.join("keep.txt");
        fs::write(&marker, "must remain").unwrap();

        assert!(create(&mut connection, &projects_root, input("Collision")).is_err());
        assert_eq!(fs::read_to_string(marker).unwrap(), "must remain");
        assert!(list(&connection, &projects_root).unwrap().is_empty());
        let operations: i64 = connection
            .query_row("SELECT COUNT(*) FROM operations", [], |row| row.get(0))
            .unwrap();
        assert_eq!(operations, 0);
        fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn project_config_escapes_control_characters_from_metadata() {
        let root = test_root();
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();
        let mut project_input = input("Проект");
        project_input.description = "line\tone\nline\u{000c}two\u{007f} \\".to_owned();

        let project = create(&mut connection, &root.join("projects"), project_input).unwrap();
        let config = fs::read_to_string(PathBuf::from(project.project_dir).join("config.toml"))
            .unwrap();
        assert!(config.contains("name = \"Проект\"\n"));
        assert!(config.contains("description = \"line\\tone\\nline\\u000Ctwo\\u007F \\\\\"\n"));
        fs::remove_dir_all(root).unwrap();
    }

    #[cfg(unix)]
    #[test]
    fn delete_refuses_symlinked_project_directory() {
        use std::os::unix::fs::symlink;

        let root = test_root();
        let projects_root = root.join("projects");
        let mut connection = Connection::open_in_memory().unwrap();
        initialize_schema(&connection).unwrap();
        let project = create(&mut connection, &projects_root, input("Protected")).unwrap();
        let managed_path = projects_root.join(project.id.to_string());
        let outside = root.join("outside");
        fs::create_dir_all(&outside).unwrap();
        let marker = outside.join("keep.txt");
        fs::write(&marker, "must remain").unwrap();
        fs::remove_dir_all(&managed_path).unwrap();
        symlink(&outside, &managed_path).unwrap();

        assert!(delete(&mut connection, &projects_root, project.id, true).is_err());
        assert_eq!(fs::read_to_string(marker).unwrap(), "must remain");

        fs::remove_file(managed_path).unwrap();
        let _ = fs::remove_dir_all(root);
    }
}
