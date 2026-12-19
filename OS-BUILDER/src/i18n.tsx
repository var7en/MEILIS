import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import english from "../locales/en.json";
import russian from "../locales/ru.json";

const localePacks = { ru: russian, en: english } as const;

export type Language = keyof typeof localePacks;
export type TranslationKey = keyof typeof russian;

export interface NativeMenuLabels {
  app: string;
  about: string;
  hide: string;
  hideOthers: string;
  showAll: string;
  quit: string;
  file: string;
  closeWindow: string;
  edit: string;
  undo: string;
  redo: string;
  cut: string;
  copy: string;
  paste: string;
  selectAll: string;
  view: string;
  fullscreen: string;
  window: string;
  minimize: string;
  zoom: string;
}

export const LANGUAGE_OPTIONS: { code: Language; label: string }[] = (
  Object.keys(localePacks) as Language[]
).map((code) => ({
  code,
  label: localePacks[code]["language.self"],
}));

export function nativeMenuLabels(language: Language): NativeMenuLabels {
  const selected = localePacks[language] as Record<string, string>;
  const fallback = russian as Record<string, string>;
  const get = (key: string) => selected[key] ?? fallback[key] ?? key;
  return {
    app: get("nativeMenu.app"),
    about: get("nativeMenu.about"),
    hide: get("nativeMenu.hide"),
    hideOthers: get("nativeMenu.hideOthers"),
    showAll: get("nativeMenu.showAll"),
    quit: get("nativeMenu.quit"),
    file: get("nativeMenu.file"),
    closeWindow: get("nativeMenu.closeWindow"),
    edit: get("nativeMenu.edit"),
    undo: get("nativeMenu.undo"),
    redo: get("nativeMenu.redo"),
    cut: get("nativeMenu.cut"),
    copy: get("nativeMenu.copy"),
    paste: get("nativeMenu.paste"),
    selectAll: get("nativeMenu.selectAll"),
    view: get("nativeMenu.view"),
    fullscreen: get("nativeMenu.fullscreen"),
    window: get("nativeMenu.window"),
    minimize: get("nativeMenu.minimize"),
    zoom: get("nativeMenu.zoom"),
  };
}

interface I18nContextValue {
  language: Language;
  setLanguage: (language: string) => void;
  t: (key: TranslationKey, values?: Record<string, string | number>) => string;
}

const I18nContext = createContext<I18nContextValue | null>(null);

export function normalizeLanguage(value: string): Language {
  return value in localePacks ? (value as Language) : "ru";
}

export function I18nProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>("ru");
  const setLanguage = useCallback((value: string) => {
    setLanguageState(normalizeLanguage(value));
  }, []);

  const t = useCallback(
    (key: TranslationKey, values?: Record<string, string | number>) => {
      const selected = localePacks[language] as Record<string, string>;
      const fallback = russian as Record<string, string>;
      const template = selected[key] ?? fallback[key] ?? key;
      return template.replace(/\{([a-zA-Z0-9_]+)\}/g, (match, name: string) =>
        values?.[name] === undefined ? match : String(values[name]),
      );
    },
    [language],
  );

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  const value = useMemo(() => ({ language, setLanguage, t }), [language, setLanguage, t]);
  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18nContextValue {
  const context = useContext(I18nContext);
  if (!context) throw new Error("I18nProvider is required.");
  return context;
}
