use serde::Serialize;

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CapabilityStatus {
    pub key: &'static str,
    pub title_key: &'static str,
    pub status: &'static str,
    pub detail_key: &'static str,
    pub available: bool,
}

pub fn capability_catalog() -> Vec<CapabilityStatus> {
    vec![
        CapabilityStatus {
            key: "desktop",
            title_key: "capability.desktop.title",
            status: "ready",
            detail_key: "capability.desktop.detail",
            available: true,
        },
        CapabilityStatus {
            key: "core",
            title_key: "capability.core.title",
            status: "partial",
            detail_key: "capability.core.detail",
            available: true,
        },
        CapabilityStatus {
            key: "configuration",
            title_key: "capability.configuration.title",
            status: "ready",
            detail_key: "capability.configuration.detail",
            available: true,
        },
        CapabilityStatus {
            key: "projectManager",
            title_key: "capability.projectManager.title",
            status: "ready",
            detail_key: "capability.projectManager.detail",
            available: true,
        },
        CapabilityStatus {
            key: "storage",
            title_key: "capability.storage.title",
            status: "ready",
            detail_key: "capability.storage.detail",
            available: true,
        },
        CapabilityStatus {
            key: "platforms",
            title_key: "capability.platforms.title",
            status: "selectionOnly",
            detail_key: crate::platforms::STATUS_KEY,
            available: true,
        },
        CapabilityStatus {
            key: "compatibility",
            title_key: "capability.compatibility.title",
            status: "notImplemented",
            detail_key: crate::compatibility::STATUS_KEY,
            available: false,
        },
        CapabilityStatus {
            key: "dependencyResolver",
            title_key: "capability.dependencyResolver.title",
            status: "notImplemented",
            detail_key: crate::dependency_resolver::STATUS_KEY,
            available: false,
        },
        CapabilityStatus {
            key: "repositories",
            title_key: "capability.repositories.title",
            status: "notImplemented",
            detail_key: crate::repositories::STATUS_KEY,
            available: false,
        },
        CapabilityStatus {
            key: "devices",
            title_key: "capability.devices.title",
            status: "partial",
            detail_key: crate::devices::STATUS_KEY,
            available: true,
        },
        CapabilityStatus {
            key: "builders",
            title_key: "capability.builders.title",
            status: "partial",
            detail_key: crate::builders::STATUS_KEY,
            available: true,
        },
        CapabilityStatus {
            key: "plugins",
            title_key: "capability.plugins.title",
            status: "interfaceOnly",
            detail_key: crate::plugins::STATUS_KEY,
            available: false,
        },
        CapabilityStatus {
            key: "security",
            title_key: "capability.security.title",
            status: "partial",
            detail_key: crate::security::STATUS_KEY,
            available: true,
        },
        CapabilityStatus {
            key: "installer",
            title_key: "capability.installer.title",
            status: "partial",
            detail_key: crate::installer::STATUS_KEY,
            available: true,
        },
    ]
}
