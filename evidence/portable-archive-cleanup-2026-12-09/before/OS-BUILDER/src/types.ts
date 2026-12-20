import type { Language } from "./i18n";

export type TargetKind = "desktop" | "mobile" | "custom";
export type PageKey =
  | "dashboard"
  | "projects"
  | "constructor"
  | "devices"
  | "components"
  | "repositories"
  | "plugins"
  | "builds"
  | "installer"
  | "settings";

export interface Project {
  id: number;
  name: string;
  description: string;
  targetKind: TargetKind;
  createdAt: number;
  updatedAt: number;
  projectDir: string;
}

export interface ProjectInput {
  name: string;
  description: string;
  targetKind: TargetKind;
}

export interface BuildSummary {
  id: number;
  projectId: number;
  status: string;
  createdAt: number;
}

export interface DashboardData {
  projectCount: number;
  recentProjects: Project[];
  recentBuilds: BuildSummary[];
  repositoryCount: number | null;
  connectedDevices: number | null;
  deviceStatusKey: string;
  buildCount: number;
  buildStatusKey: string;
  repositoryStatusKey: string;
  notifications: string[];
}

export interface AppSettings {
  language: Language;
  compactMode: boolean;
  reducedMotion: boolean;
  accent: "teal" | "violet" | "amber";
}

export interface CapabilityStatus {
  key: string;
  titleKey: string;
  status: "ready" | "partial" | "selectionOnly" | "notImplemented" | "interfaceOnly" | "disabled";
  detailKey: string;
  available: boolean;
}

export interface Operation {
  id: number;
  action: string;
  details: string;
  occurredAt: number;
}

export interface VirtualStatus {
  checks: { key: string; ready: boolean; detail: string }[];
  installed: { artifact: string; sha256: string } | null;
  logPath: string | null;
}
