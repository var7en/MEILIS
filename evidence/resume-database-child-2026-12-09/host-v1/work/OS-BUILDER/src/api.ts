import { invoke } from "@tauri-apps/api/core";
import type { NativeMenuLabels } from "./i18n";
import type {
  AppSettings,
  CapabilityStatus,
  DashboardData,
  Operation,
  Project,
  ProjectInput,
  VirtualStatus,
} from "./types";

export const api = {
  inspectVirtual: () => invoke<VirtualStatus>("virtual_system", { action: "inspect" }),
  prepareVirtual: () => invoke<VirtualStatus>("virtual_system", { action: "prepare" }),
  launchVirtual: (portrait: boolean) => invoke<{ serialLog: string }>(
    "virtual_system", { action: portrait ? "launch-portrait" : "launch" },
  ),
  dashboard: () => invoke<DashboardData>("get_dashboard"),
  capabilities: () => invoke<CapabilityStatus[]>("get_capabilities"),
  listProjects: () => invoke<Project[]>("list_projects"),
  createProject: (input: ProjectInput) =>
    invoke<Project>("create_project", { input }),
  openProject: (id: number) => invoke<Project>("open_project", { id }),
  updateProject: (id: number, input: ProjectInput) =>
    invoke<Project>("update_project", { id, input }),
  deleteProject: (id: number, confirmed: boolean) =>
    invoke<void>("delete_project", { id, confirmed }),
  getSettings: () => invoke<AppSettings>("get_settings"),
  saveSettings: (settings: AppSettings) =>
    invoke<AppSettings>("save_settings", { settings }),
  setNativeMenuLanguage: (labels: NativeMenuLabels) =>
    invoke<void>("set_native_menu_language", { labels }),
  recentOperations: (limit: number) =>
    invoke<Operation[]>("recent_operations", { limit }),
};
