import {regrid} from "./layout";
import {DeviceChoice} from "./DevicePanel";
import WorkspaceCanvas, {initial,type Screen} from "./WorkspaceCanvas";
import {invoke} from "@tauri-apps/api/core";
import { useCallback, useEffect, useMemo, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import { api } from "./api";
import VirtualMachinePage from "./VirtualMachinePage";
import {
  I18nProvider,
  LANGUAGE_OPTIONS,
  nativeMenuLabels,
  normalizeLanguage,
  useI18n,
} from "./i18n";
import type { Language, TranslationKey } from "./i18n";
import type {
  AppSettings,
  CapabilityStatus,
  DashboardData,
  Operation,
  PageKey,
  Project,
  ProjectInput,
  TargetKind,
} from "./types";

const NAV_ITEMS: { key: PageKey; labelKey: TranslationKey; short: string }[] = [
  { key: "dashboard", labelKey: "nav.dashboard", short: "◫" },
  { key: "projects", labelKey: "nav.projects", short: "▤" },
  { key: "constructor", labelKey: "nav.constructor", short: "⊞" },
  { key: "devices", labelKey: "nav.devices", short: "DV" },
  { key: "components", labelKey: "nav.components", short: "CP" },
  { key: "repositories", labelKey: "nav.repositories", short: "RP" },
  { key: "plugins", labelKey: "nav.plugins", short: "PL" },
  { key: "builds", labelKey: "nav.builds", short: "◇" },
  { key: "installer", labelKey: "nav.installer", short: "IN" },
  { key: "settings", labelKey: "nav.settings", short: "⚙" },
];

const TARGETS: {
  kind: TargetKind;
  titleKey: TranslationKey;
  summaryKey: TranslationKey;
  codeKey: TranslationKey;
}[] = [
  {
    kind: "desktop",
    titleKey: "target.desktop",
    summaryKey: "target.desktopSummary",
    codeKey: "target.desktopCode",
  },
  {
    kind: "mobile",
    titleKey: "target.mobile",
    summaryKey: "target.mobileSummary",
    codeKey: "target.mobileCode",
  },
  {
    kind: "custom",
    titleKey: "target.custom",
    summaryKey: "target.customSummary",
    codeKey: "target.customCode",
  },
];

const PAGE_CAPABILITY: Record<string, string> = {
  devices: "devices",
  components: "dependencyResolver",
  repositories: "repositories",
  plugins: "plugins",
  builds: "builders",
  installer: "installer",
};

const DEFAULT_SETTINGS: AppSettings = {
  language: "ru",
  compactMode: false,
  reducedMotion: false,
  accent: "teal",
};

function errorText(error: unknown, translate: (key: TranslationKey) => string): string {
  const message = typeof error === "string" ? error : error instanceof Error ? error.message : "";
  console.error("[MEILIS OS Builder]", error);
  const errorKeys: Record<string, TranslationKey> = {
    ERR_DATABASE: "error.database",
    ERR_APP_STATE: "error.appState",
    ERR_PROJECT_NAME_REQUIRED: "projectEditor.nameRequired",
    ERR_PROJECT_NAME_TOO_LONG: "error.projectNameTooLong",
    ERR_PROJECT_DESCRIPTION_TOO_LONG: "error.projectDescriptionTooLong",
    ERR_UNSUPPORTED_TARGET: "error.unsupportedTarget",
    ERR_PROJECT_NOT_FOUND: "error.projectNotFound",
    ERR_PROJECT_STORAGE: "error.projectStorage",
    ERR_PROJECT_MANIFEST: "error.projectManifest",
    ERR_DELETE_CONFIRMATION: "error.deleteConfirmation",
    ERR_INVALID_SETTINGS: "error.invalidSettings",
    ERR_INVALID_LANGUAGE: "error.language",
    ERR_NATIVE_MENU: "error.nativeMenu",
    ERR_LOCAL_STORAGE: "error.localStorage",
  };
  return translate(errorKeys[message] ?? "error.generic");
}

function formatDate(timestamp: number): string {
  if (!timestamp) return "—";
  const date = new Date(timestamp * 1000);
  const year = date.getUTCFullYear();
  const month = String(date.getUTCMonth() + 1).padStart(2, "0");
  const day = String(date.getUTCDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function targetLabel(target: TargetKind, translate: (key: TranslationKey) => string): string {
  const item = TARGETS.find((targetItem) => targetItem.kind === target);
  return item ? translate(item.titleKey) : translate("target.custom");
}

function statusLabel(
  status: CapabilityStatus["status"],
  translate: (key: TranslationKey) => string,
): string {
  return translate(`status.${status}` as TranslationKey);
}

function operationTitle(
  operation: Operation,
  translate: (key: TranslationKey, values?: Record<string, string | number>) => string,
): string {
  const legacyCreate = operation.details.match(/^Created project (\d+) \((.*)\)$/);
  const legacyId = operation.details.match(/^(?:Opened|Updated|Deleted) project (\d+)$/);
  const legacyDelete = operation.details.match(/^Deleted project (\d+) \((.*)\)$/);
  switch (operation.action) {
    case "project.create":
      return translate("activity.projectCreate", {
        name: legacyCreate?.[2] ?? operation.details,
      });
    case "project.open":
      return legacyId
        ? translate("activity.projectOpenId", { id: legacyId[1] })
        : translate("activity.projectOpen", { name: operation.details });
    case "project.update":
      return legacyId
        ? translate("activity.projectUpdateId", { id: legacyId[1] })
        : translate("activity.projectUpdate", { name: operation.details });
    case "project.delete":
      if (legacyDelete) {
        return translate("activity.projectDelete", { name: legacyDelete[2] });
      }
      return legacyId
        ? translate("activity.projectDeleteId", { id: legacyId[1] })
        : translate("activity.projectDelete", { name: operation.details });
    case "settings.save":
      return translate("activity.settingsSave");
    default:
      return translate("activity.generic", { action: operation.action });
  }
}

export default function App() {
  return (
    <I18nProvider>
      <AppContent />
    </I18nProvider>
  );
}

function AppContent() {
  const { language, setLanguage, t } = useI18n();
  const [page, setPage] = useState<PageKey>("constructor");
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [capabilities, setCapabilities] = useState<CapabilityStatus[]>([]);
  const [operations, setOperations] = useState<Operation[]>([]);
  const [settings, setSettings] = useState<AppSettings>(DEFAULT_SETTINGS);
  const [settingsDraft, setSettingsDraft] = useState<AppSettings>(DEFAULT_SETTINGS);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [editor, setEditor] = useState<{ project?: Project; target?: TargetKind } | null>(null);
  const [deleteCandidate, setDeleteCandidate] = useState<Project | null>(null);
  const [activeProject, setActiveProject] = useState<Project | null>(null);
  const [light,setLight]=useState(localStorage.getItem("builder.light")==="1");
  const [copy,setCopy]=useState<Screen>();

  const reload = useCallback(async (showLoading = false) => {
    if (showLoading) setLoading(true);
    setError("");
    try {
      const [nextDashboard, nextProjects, nextCapabilities, storedSettings, nextOperations] =
        await Promise.all([
          api.dashboard(),
          api.listProjects(),
          api.capabilities(),
          api.getSettings(),
          api.recentOperations(6),
        ]);
      const nextSettings = {
        ...storedSettings,
        language: normalizeLanguage(storedSettings.language),
      };
      setDashboard(nextDashboard);
      setProjects(nextProjects);
      if (showLoading) {
        const last = localStorage.getItem("screen.project");
        setActiveProject(nextProjects.find(p=>last===null ? p.name==="MEILIS · Судоку 88" : p.id===Number(last))??null);
      }
      setCapabilities(nextCapabilities);
      setSettings(nextSettings);
      setSettingsDraft(nextSettings);
      setOperations(nextOperations);
      setLanguage(nextSettings.language);
      void api.setNativeMenuLanguage(nativeMenuLabels(nextSettings.language)).catch((menuError) => {
        console.error("[MEILIS OS Builder] Native menu localization failed.", menuError);
        setError(t("error.nativeMenu"));
      });
    } catch (caught) {
      setError(errorText(caught, t));
    } finally {
      setLoading(false);
    }
  }, [setLanguage, t]);

  useEffect(() => {
    void reload(true);
  }, [reload]);

  const capabilityByKey = useMemo(
    () => new Map(capabilities.map((capability) => [capability.key, capability])),
    [capabilities],
  );

  const runAction = async (action: () => Promise<void>) => {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await action();
    } catch (caught) {
      setError(errorText(caught, t));
    } finally {
      setBusy(false);
    }
  };

  const handleCreate = (input: ProjectInput,device="",rows=0) =>
    runAction(async () => {
      const created = await api.createProject(input);
      await reload();
      localStorage.setItem("screen.project",String(created.id));
      if(copy||device) {
        try { await invoke("save_screen",{id:created.id,screen:{...(rows?regrid(copy||initial,4,rows):copy||initial),device:device||copy?.device||""},previous:null}); }
        catch(e){setError(String(e));}
      }
      setActiveProject(created);
      setPage("constructor");
      setEditor(null);
      setNotice(t("toast.projectCreated", { name: created.name }));
    });

  const handleOpen = (project: Project) =>
    runAction(async () => {
      const opened = await api.openProject(project.id);
      localStorage.setItem("screen.project",String(opened.id));
      setActiveProject(opened);
      setPage("constructor");
    });

  const handleUpdate = (input: ProjectInput) => {
    if (!editor?.project) return Promise.resolve();
    const project = editor.project;
    return runAction(async () => {
      const updated = await api.updateProject(project.id, input);
      await reload();
      if(activeProject?.id===updated.id)setActiveProject(updated);
      setEditor(null);
      setNotice(t("toast.projectUpdated"));
    });
  };

  const handleDelete = () => {
    if (!deleteCandidate) return;
    const project = deleteCandidate;
    return runAction(async () => {
      await api.deleteProject(project.id, true);
      await reload();
      if (activeProject?.id === project.id) setActiveProject(null);
      setDeleteCandidate(null);
      setNotice(t("toast.projectDeleted", { name: project.name }));
    });
  };

  const handleSaveSettings = () =>
    runAction(async () => {
      const saved = await api.saveSettings(settingsDraft);
      const normalized = { ...saved, language: normalizeLanguage(saved.language) };
      setSettings(normalized);
      setSettingsDraft(normalized);
      setLanguage(normalized.language);
      void api.setNativeMenuLanguage(nativeMenuLabels(normalized.language)).catch((menuError) => {
        console.error("[MEILIS OS Builder] Native menu localization failed.", menuError);
        setError(t("error.nativeMenu"));
      });
      setNotice(t("settings.saved"));
    });

  const openCreate = (target?: TargetKind) => {
    setCopy(undefined); setEditor({ target: target ?? "mobile" });
  };

  const currentCapabilityKey = PAGE_CAPABILITY[page];
  const currentCapability = currentCapabilityKey
    ? capabilityByKey.get(currentCapabilityKey)
    : undefined;

  return (
    <div
      className={[
        "app-shell",light?"builder-light":"",
        settings.compactMode ? "app-shell--compact" : "",
        settings.reducedMotion ? "app-shell--reduced-motion" : "",
        `app-shell--accent-${settings.accent}`,
      ]
        .filter(Boolean)
        .join(" ")}
    >
      <aside className="sidebar">
        <div className="brand">
          <button className="builder-logo" aria-label="Сменить тему конструктора" title="Сменить тему конструктора"
             onClick={()=>{localStorage.setItem("builder.light",light?"0":"1");setLight(!light)}}>
             <img alt="MEILIS" src={light?"/light.png":"/dark.png"}/></button>
          <div>
            <div className="brand__name">{t("brand.meilis")}</div>
            <div className="brand__product">{t("brand.product")}</div>
          </div>
          <span className="brand__version">0.3.2</span>
        </div>

        <div className="workspace-label">{t("workspace.label")}</div>
        <nav className="main-nav" aria-label={t("nav.aria")}>
          {NAV_ITEMS.filter(item=>["constructor","projects","settings","builds","dashboard"].includes(item.key)).map((item) => (
            <button
              className={`nav-item ${page === item.key ? "nav-item--active" : ""}`}
              key={item.key}
              onClick={() => {
                setPage(item.key);
                setNotice(""); if(item.key==="dashboard")void reload();
              }}
              type="button"
            >
              <span className="nav-item__icon">{item.short}</span>
              <span>{t(item.labelKey)}</span>
              {item.key === "projects" && projects.length > 0 && (
                <span className="nav-item__count">{projects.length}</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-spacer" />
        <div className="local-card">
          <div className="local-card__dot" />
          <div>
            <strong>{t("workspace.local")}</strong>
            <span>{t("workspace.localDescription")}</span>
          </div>
        </div>
        <div className="sidebar-footer">{t("brand.phase")}</div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs">
            <span>{t("brand.meilis")}</span>
            <span className="breadcrumbs__divider">/</span>
            <strong>{t("brand.product")}</strong>
            <span className="breadcrumbs__divider">/</span>
            <span>{t(NAV_ITEMS.find((item) => item.key === page)?.labelKey ?? "nav.dashboard")}</span>
          </div>
          <div className="topbar__right">
            <span className="environment-badge">
              <span className="status-dot status-dot--green" />
              {t("common.offline")}
            </span>
            <button className="avatar-button" type="button" title={t("workspace.local")}>
              V
            </button>
          </div>
        </header>

        <div className="content-scroll">
          {error && (
            <div className="toast toast--error" role="alert">
              <span>{error}</span>
              <button type="button" onClick={() => setError("")} aria-label={t("common.closeError")}>
                ×
              </button>
            </div>
          )}
          {notice && (
            <div className="toast toast--success" role="status">
              <span>{notice}</span>
              <button type="button" onClick={() => setNotice("")} aria-label={t("common.closeNotice")}>
                ×
              </button>
            </div>
          )}

          {loading ? (
            <LoadingScreen />
          ) : page === "dashboard" ? (
            <Dashboard
              data={dashboard}
              operations={operations}
              onNavigate={setPage}
              onNewProject={() => openCreate()}
              onOpenProject={handleOpen}
            />
          ) : page === "projects" ? (
              <ProjectsPage
                projects={projects}
                busy={busy}
                onCreate={() => openCreate()}
                onOpen={handleOpen}
                onEdit={(project) => setEditor({ project })}
                onDelete={setDeleteCandidate}
              />
          ) : page === "constructor" ? (
            <WorkspaceCanvas key={activeProject?.id??0} project={activeProject} projects={projects}
              onOpen={id=>{
                const match=projects.find(p=>p.id===id);
                if(match)void handleOpen(match);
                else {setActiveProject(null);localStorage.setItem("screen.project","0")}
              }}
              onNew={screen=>{openCreate("mobile");setCopy(screen)}} />
          ) : page === "builds" || page === "installer" ? (
            <VirtualMachinePage />
          ) : page === "settings" ? (
              <SettingsPage
              language={language}
              saved={settings}
              draft={settingsDraft}
              busy={busy}
              onChange={(nextSettings) => {
                const normalized = { ...nextSettings, language: normalizeLanguage(nextSettings.language) };
                setSettingsDraft(normalized);
                setLanguage(normalized.language);
                void api.setNativeMenuLanguage(nativeMenuLabels(normalized.language)).catch((menuError) => {
                  console.error("[MEILIS OS Builder] Native menu localization failed.", menuError);
                  setError(t("error.nativeMenu"));
                });
              }}
              onSave={handleSaveSettings}
            />
          ) : currentCapability ? (
            <CapabilityPage page={page} capability={currentCapability} />
          ) : (
            <CapabilityPage
              page={page}
              capability={{
                key: page,
                titleKey: "brand.product",
                status: "notImplemented",
                detailKey: "module.unimplementedDescription",
                available: false,
              }}
            />
          )}
        </div>
      </main>

      {editor && (
        <ProjectEditor
          project={editor.project}
          initialTarget={editor.target}
          busy={busy}
          onClose={() => setEditor(null)}
          onSubmit={editor.project ? handleUpdate : handleCreate}
        />
      )}

      {deleteCandidate && (
        <ConfirmDialog
          title={t("delete.title")}
          description={t("delete.description", { name: deleteCandidate.name })}
          busy={busy}
          confirmLabel={t("delete.confirm")}
          onCancel={() => setDeleteCandidate(null)}
          onConfirm={() => void handleDelete()}
        />
      )}
    </div>
  );
}

function LoadingScreen() {
  const { t } = useI18n();
  return (
    <div className="loading-state">
      <div className="loading-state__orb" />
      <p>{t("common.loading")}</p>
    </div>
  );
}

function PageHeading({
  eyebrow,
  title,
  description,
  action,
}: {
  eyebrow: string;
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="page-heading">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      {action && <div className="page-heading__action">{action}</div>}
    </div>
  );
}

function Dashboard({
  data,
  operations,
  onNavigate,
  onNewProject,
  onOpenProject,
}: {
  data: DashboardData | null;
  operations: Operation[];
  onNavigate: (page: PageKey) => void;
  onNewProject: () => void;
  onOpenProject: (project: Project) => void;
}) {
  const { t } = useI18n();
  const projectCount = data?.projectCount ?? 0;
  return (
    <div className="page page--dashboard">
      <PageHeading
        eyebrow={t("dashboard.eyebrow")}
        title={t("dashboard.title")}
        description={t("dashboard.description")}
        action={
          <button className="button button--primary" type="button" onClick={onNewProject}>
            <span className="button__plus">+</span> {t("common.newProject")}
          </button>
        }
      />

      <section className="welcome-banner">
        <div className="welcome-banner__content">
          <span className="welcome-banner__tag">
            <span className="status-dot status-dot--green" />
            {t("workspace.local")}
          </span>
          <h2>{t("dashboard.hero.title")}</h2>
          <p>{t("dashboard.hero.description")}</p>
          <div className="virtual-actions">
            <button className="button button--primary" type="button" onClick={() => onNavigate("builds")}>
              {t("virtual.title")}
            </button>
            <button className="button button--subtle" type="button" onClick={() => onNavigate("constructor")}>
              {t("dashboard.openConstructor")} <span aria-hidden="true">→</span>
            </button>
          </div>
        </div>
        <div className="welcome-orbit" aria-hidden="true">
          <div className="welcome-orbit__ring welcome-orbit__ring--one" />
          <div className="welcome-orbit__ring welcome-orbit__ring--two" />
          <div className="welcome-orbit__core">M</div>
          <span className="welcome-orbit__node welcome-orbit__node--one" />
          <span className="welcome-orbit__node welcome-orbit__node--two" />
          <span className="welcome-orbit__node welcome-orbit__node--three" />
        </div>
      </section>

      <section className="stats-grid" aria-label={t("dashboard.summary")}>
        <StatCard
          label={t("dashboard.stat.projects")}
          value={String(projectCount)}
          detail={t("dashboard.stat.projectsDetail")}
          tone="teal"
          mark="PR"
        />
        <StatCard
          label={t("dashboard.stat.builds")}
          value={String(data?.buildCount ?? 0)}
          detail={t((data?.buildStatusKey ?? "dashboard.stat.buildsDetail") as TranslationKey)}
          tone="violet"
          mark="BU"
        />
        <StatCard
          label={t("dashboard.stat.repositories")}
          value={data?.repositoryCount == null ? "—" : String(data.repositoryCount)}
          detail={t((data?.repositoryStatusKey ?? "dashboard.stat.repositoriesDetail") as TranslationKey)}
          tone="amber"
          mark="RE"
        />
        <StatCard
          label={t("dashboard.stat.devices")}
          value={data?.connectedDevices == null ? "—" : String(data.connectedDevices)}
          detail={t((data?.deviceStatusKey ?? "dashboard.stat.devicesDetail") as TranslationKey)}
          tone="blue"
          mark="DV"
        />
      </section>

      <div className="dashboard-grid">
        <section className="panel panel--projects">
          <div className="panel-heading">
            <div>
              <div className="eyebrow">{t("dashboard.recentWork")}</div>
              <h2>{t("dashboard.recentProjects")}</h2>
            </div>
            <button className="text-button" type="button" onClick={() => onNavigate("projects")}>
              {t("common.allProjects")} <span aria-hidden="true">→</span>
            </button>
          </div>
          {data?.recentProjects.length ? (
            <div className="recent-project-list">
              {data.recentProjects.slice(0, 4).map((project) => (
                <button
                  className="recent-project"
                  key={project.id}
                  type="button"
                  onClick={() => onOpenProject(project)}
                >
                  <span className={`project-glyph project-glyph--${project.targetKind}`}>
                    {project.targetKind === "desktop" ? "D" : project.targetKind === "mobile" ? "M" : "C"}
                  </span>
                  <span className="recent-project__main">
                    <strong>{project.name}</strong>
                    <span>{targetLabel(project.targetKind, t)}</span>
                  </span>
                  <span className="recent-project__date">{formatDate(project.updatedAt)}</span>
                  <span className="recent-project__arrow" aria-hidden="true">↗</span>
                </button>
              ))}
            </div>
          ) : (
            <EmptyState
              title={t("dashboard.noProjectsTitle")}
              description={t("dashboard.noProjectsDescription")}
              action={
                <button className="button button--secondary" type="button" onClick={onNewProject}>
                  {t("common.createProject")}
                </button>
              }
            />
          )}
        </section>

        <section className="panel panel--activity">
          <div className="panel-heading">
            <div>
              <div className="eyebrow">{t("dashboard.localActivity")}</div>
              <h2>{t("dashboard.recentOperations")}</h2>
            </div>
            <span className="panel-heading__badge">SQLite</span>
          </div>
          {operations.length ? (
            <div className="activity-list">
              {operations.slice(0, 5).map((operation) => (
                <div className="activity-row" key={operation.id}>
                  <span className="activity-row__mark" />
                  <div>
                    <strong>{operationTitle(operation, t)}</strong>
                    <span>{formatDate(operation.occurredAt)} · {t("activity.localEntry")}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <EmptyState
              title={t("dashboard.operationsEmptyTitle")}
              description={t("dashboard.operationsEmptyDescription")}
            />
          )}
        </section>
      </div>

      <section className="panel system-status-panel">
        <div className="panel-heading">
          <div>
              <div className="eyebrow">{t("dashboard.systemStatus")}</div>
              <h2>{t("dashboard.systemStatusTitle")}</h2>
            </div>
          <span className="status-pill status-pill--partial">{t("common.phase")}</span>
        </div>
        <div className="system-status-grid">
          {(data?.notifications ?? []).map((notification, index) => (
            <div className="system-status-item" key={`${index}-${notification}`}>
              <span className={`status-dot ${index === 0 ? "status-dot--green" : "status-dot--amber"}`} />
              <span>{t(notification as TranslationKey)}</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function StatCard({
  label,
  value,
  detail,
  tone,
  mark,
}: {
  label: string;
  value: string;
  detail: string;
  tone: string;
  mark: string;
}) {
  return (
    <article className={`stat-card stat-card--${tone}`}>
      <div className="stat-card__top">
        <span>{label}</span>
        <span className="stat-card__mark">{mark}</span>
      </div>
      <strong className="stat-card__value">{value}</strong>
      <span className="stat-card__detail">{detail}</span>
    </article>
  );
}

function ProjectsPage({
  projects,
  busy,
  onCreate,
  onOpen,
  onEdit,
  onDelete,
}: {
  projects: Project[];
  busy: boolean;
  onCreate: () => void;
  onOpen: (project: Project) => void;
  onEdit: (project: Project) => void;
  onDelete: (project: Project) => void;
}) {
  const { t } = useI18n();
  return (
    <div className="page">
      <PageHeading
        eyebrow={t("projectManagement.eyebrow")}
        title={t("projectManagement.title")}
        description={t("projectManagement.description")}
        action={
          <button className="button button--primary" type="button" onClick={onCreate} disabled={busy}>
            + {t("common.newProject")}
          </button>
        }
      />
      {projects.length ? (
        <div className="project-grid">
          {projects.map((project) => (
            <article className="project-card" key={project.id}>
              <div className="project-card__top">
                <span className={`project-glyph project-glyph--${project.targetKind}`}>
                  {project.targetKind === "desktop" ? "D" : project.targetKind === "mobile" ? "M" : "C"}
                </span>
                <span className="status-pill status-pill--local">{t("common.local")}</span>
              </div>
              <h2>{project.name}</h2>
              <p>{project.description || t("projectManagement.descriptionEmpty")}</p>
              <div className="project-card__meta">
                <span>{targetLabel(project.targetKind, t)}</span>
                <span>{t("projectManagement.updatedAt", { date: formatDate(project.updatedAt) })}</span>
              </div>
              <div className="project-card__actions">
                <button className="button button--secondary" type="button" onClick={() => onOpen(project)} disabled={busy}>
                  {t("common.open")}
                </button>
                <button className="icon-button" type="button" onClick={() => onEdit(project)} aria-label={t("projectManagement.editNamed", { name: project.name })} disabled={busy}>
                  {t("common.editShort")}
                </button>
                <button className="icon-button icon-button--danger" type="button" onClick={() => onDelete(project)} aria-label={t("projectManagement.deleteNamed", { name: project.name })} disabled={busy}>
                  {t("common.delete")}
                </button>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <div className="panel">
          <EmptyState
            title={t("projectManagement.emptyTitle")}
            description={t("projectManagement.emptyDescription")}
            action={<button className="button button--primary" type="button" onClick={onCreate}>{t("common.createProject")}</button>}
          />
        </div>
      )}
      <p className="inline-note">
        {t("projectManagement.managedPathNote")}
      </p>
    </div>
  );
}

function SettingsPage({
  language,
  saved,
  draft,
  busy,
  onChange,
  onSave,
}: {
  language: Language;
  saved: AppSettings;
  draft: AppSettings;
  busy: boolean;
  onChange: (settings: AppSettings) => void;
  onSave: () => void;
}) {
  const { t } = useI18n();
  const dirty = JSON.stringify(saved) !== JSON.stringify(draft);
  return (
    <div className="page">
      <PageHeading
        eyebrow={t("settings.eyebrow")}
        title={t("settings.title")}
        description={t("settings.description")}
        action={
          <button className="button button--primary" type="button" onClick={onSave} disabled={!dirty || busy}>
            {t("common.save")}
          </button>
        }
      />
      <section className="panel settings-panel">
        <div className="settings-section">
          <div>
            <h2>{t("settings.appearance")}</h2>
            <p>{t("settings.appearanceDescription")}</p>
          </div>
          <div className="setting-row">
            <span><strong>{t("settings.language")}</strong><small>{t("settings.languageDescription")}</small></span>
            <div className="language-options" role="group" aria-label={t("settings.language")}>
              {LANGUAGE_OPTIONS.map((option) => (
                <button
                  className={language === option.code ? "language-option language-option--active" : "language-option"}
                  key={option.code}
                  aria-label={option.label}
                  type="button"
                  onClick={() => onChange({ ...draft, language: option.code })}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>
          <label className="setting-row">
            <span><strong>{t("settings.compact")}</strong><small>{t("settings.compactDescription")}</small></span>
            <input type="checkbox" checked={draft.compactMode} onChange={(event) => onChange({ ...draft, compactMode: event.target.checked })} />
          </label>
          <label className="setting-row">
            <span><strong>{t("settings.reduceMotion")}</strong><small>{t("settings.reduceMotionDescription")}</small></span>
            <input type="checkbox" checked={draft.reducedMotion} onChange={(event) => onChange({ ...draft, reducedMotion: event.target.checked })} />
          </label>
          <div className="setting-row">
            <span><strong>{t("settings.accent")}</strong><small>{t("settings.accentDescription")}</small></span>
            <select value={draft.accent} onChange={(event) => onChange({ ...draft, accent: event.target.value as AppSettings["accent"] })}>
              <option value="teal">{t("settings.accentTeal")}</option>
              <option value="violet">{t("settings.accentViolet")}</option>
              <option value="amber">{t("settings.accentAmber")}</option>
            </select>
          </div>
        </div>
        <div className="settings-disclaimer">
          <span className="status-dot status-dot--green" />
          <span>{t("settings.noCloud")}</span>
        </div>
      </section>
    </div>
  );
}

function CapabilityPage({ page, capability }: { page: PageKey; capability: CapabilityStatus }) {
  const { t } = useI18n();
  const labelKey = NAV_ITEMS.find((item) => item.key === page)?.labelKey ?? "nav.dashboard";
  return (
    <div className="page">
      <PageHeading
        eyebrow={t("module.eyebrow", { module: capability.key.toUpperCase() })}
        title={t(labelKey)}
        description={t("module.unimplementedDescription")}
      />
      <section className="panel capability-panel">
        <div className="capability-panel__icon">{capability.key.slice(0, 2).toUpperCase()}</div>
        <div className="capability-panel__body">
          <span className={`status-pill ${capability.available ? "status-pill--partial" : "status-pill--muted"}`}>
            {statusLabel(capability.status, t)}
          </span>
          <h2>{t(capability.titleKey as TranslationKey)}</h2>
          <p>{t(capability.detailKey as TranslationKey)}</p>
          <div className="capability-panel__boundary">{t("module.notAnAction")}</div>
        </div>
      </section>
    </div>
  );
}

function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="empty-state">
      <div className="empty-state__mark">—</div>
      <strong>{title}</strong>
      <p>{description}</p>
      {action}
    </div>
  );
}

function ProjectEditor({
  project,
  initialTarget,
  busy,
  onClose,
  onSubmit,
}: {
  project?: Project;
  initialTarget?: TargetKind;
  busy: boolean;
  onClose: () => void;
  onSubmit: (input: ProjectInput,device?:string,rows?:number) => Promise<void>;
}) {
  const { t } = useI18n();
  const [name, setName] = useState(project?.name ?? "");
  const [description, setDescription] = useState(project?.description ?? "");
  const [rows,setRows]=useState(0);
  const [device,chooseDevice]=useState("");
  const [targetKind, setTargetKind] = useState<TargetKind>(project?.targetKind ?? initialTarget ?? "mobile");
  const [localError, setLocalError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLocalError("");
    if (!name.trim()) {
      setLocalError(t("projectEditor.nameRequired"));
      return;
    }
    setSubmitting(true);
    try {
      await onSubmit({ name, description, targetKind },targetKind==="mobile"?device:"",targetKind==="mobile"?rows:0);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <form className="modal project-editor" onSubmit={(event) => void submit(event)} aria-labelledby="project-editor-title">
        <div className="modal__topline">
          <span className="eyebrow">{project ? t("projectEditor.editEyebrow") : t("projectEditor.createEyebrow")}</span>
          <button className="modal__close" type="button" onClick={onClose} aria-label={t("common.close")}>×</button>
        </div>
        <h2 id="project-editor-title">{project ? t("projectEditor.editTitle") : t("projectEditor.createTitle")}</h2>
        <p className="modal__description">{t("projectEditor.description")}</p>
        <label className="field">
          <span>{t("projectEditor.name")}</span>
          <input autoFocus maxLength={80} value={name} onChange={(event) => setName(event.target.value)} placeholder={t("projectEditor.namePlaceholder")} />
        </label>
        <label className="field">
          <span>{t("projectEditor.descriptionLabel")} <small>{t("projectEditor.optional")}</small></span>
          <textarea maxLength={2000} rows={3} value={description} onChange={(event) => setDescription(event.target.value)} placeholder={t("projectEditor.descriptionPlaceholder")} />
        </label>
        <label className="field">
          <span>{t("projectEditor.target")}</span>
          <select value={targetKind} onChange={(event) => setTargetKind(event.target.value as TargetKind)}>
            {TARGETS.map((target) => <option key={target.kind} value={target.kind}>{t(target.titleKey)}</option>)}
          </select>
        </label>
        {!project&&targetKind==="mobile"&&<DeviceChoice value={device} change={(v,r)=>{chooseDevice(v);setRows(r)}}/>}
        <div className="form-safety-note">{t("projectEditor.safety")}</div>
        {localError && <div className="form-error" role="alert">{localError}</div>}
        <div className="modal__actions">
          <button className="button button--secondary" type="button" onClick={onClose} disabled={busy || submitting}>{t("common.cancel")}</button>
          <button className="button button--primary" type="submit" disabled={busy || submitting}>
            {busy || submitting ? t("common.saving") : project ? t("common.save") : t("projectEditor.createButton")}
          </button>
        </div>
      </form>
    </div>
  );
}

function ConfirmDialog({
  title,
  description,
  confirmLabel,
  busy,
  onCancel,
  onConfirm,
}: {
  title: string;
  description: string;
  confirmLabel: string;
  busy: boolean;
  onCancel: () => void;
  onConfirm: () => void;
}) {
  const { t } = useI18n();
  return (
    <div className="modal-backdrop" role="presentation">
      <section className="modal confirm-dialog" role="alertdialog" aria-modal="true" aria-labelledby="confirm-title">
        <span className="confirm-dialog__symbol">!</span>
        <h2 id="confirm-title">{title}</h2>
        <p>{description}</p>
        <div className="modal__actions">
          <button className="button button--secondary" type="button" onClick={onCancel} disabled={busy}>{t("common.cancel")}</button>
          <button className="button button--danger" type="button" onClick={onConfirm} disabled={busy}>
            {busy ? t("common.deleting") : confirmLabel}
          </button>
        </div>
      </section>
    </div>
  );
}
