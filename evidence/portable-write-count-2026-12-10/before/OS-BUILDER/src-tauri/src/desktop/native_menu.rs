use serde::Deserialize;
use tauri::{
    menu::{Menu, PredefinedMenuItem, Submenu},
    Manager, Wry,
};

const RUSSIAN_PACK: &str = include_str!("../../../locales/ru.json");

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct NativeMenuLabels {
    app: String,
    about: String,
    hide: String,
    hide_others: String,
    show_all: String,
    quit: String,
    file: String,
    close_window: String,
    edit: String,
    undo: String,
    redo: String,
    cut: String,
    copy: String,
    paste: String,
    select_all: String,
    view: String,
    fullscreen: String,
    window: String,
    minimize: String,
    zoom: String,
}

pub fn default_labels() -> NativeMenuLabels {
    labels_from_pack(
        &serde_json::from_str(RUSSIAN_PACK)
            .expect("the Russian locale pack must contain valid JSON"),
    )
}

pub fn build<M: Manager<Wry>>(manager: &M, labels: &NativeMenuLabels) -> tauri::Result<Menu<Wry>> {
    let about = PredefinedMenuItem::about(manager, Some(&labels.about), None)?;
    let app_separator = PredefinedMenuItem::separator(manager)?;
    let hide = PredefinedMenuItem::hide(manager, Some(&labels.hide))?;
    let hide_others = PredefinedMenuItem::hide_others(manager, Some(&labels.hide_others))?;
    let show_all = PredefinedMenuItem::show_all(manager, Some(&labels.show_all))?;
    let app_separator_two = PredefinedMenuItem::separator(manager)?;
    let quit = PredefinedMenuItem::quit(manager, Some(&labels.quit))?;
    let app_menu = Submenu::with_items(
        manager,
        &labels.app,
        true,
        &[
            &about,
            &app_separator,
            &hide,
            &hide_others,
            &show_all,
            &app_separator_two,
            &quit,
        ],
    )?;

    let close_window = PredefinedMenuItem::close_window(manager, Some(&labels.close_window))?;
    let file_menu =
        Submenu::with_items(manager, &labels.file, true, &[&close_window])?;

    let undo = PredefinedMenuItem::undo(manager, Some(&labels.undo))?;
    let redo = PredefinedMenuItem::redo(manager, Some(&labels.redo))?;
    let edit_separator = PredefinedMenuItem::separator(manager)?;
    let cut = PredefinedMenuItem::cut(manager, Some(&labels.cut))?;
    let copy = PredefinedMenuItem::copy(manager, Some(&labels.copy))?;
    let paste = PredefinedMenuItem::paste(manager, Some(&labels.paste))?;
    let select_all = PredefinedMenuItem::select_all(manager, Some(&labels.select_all))?;
    let edit_menu = Submenu::with_items(
        manager,
        &labels.edit,
        true,
        &[&undo, &redo, &edit_separator, &cut, &copy, &paste, &select_all],
    )?;

    let fullscreen = PredefinedMenuItem::fullscreen(manager, Some(&labels.fullscreen))?;
    let view_menu =
        Submenu::with_items(manager, &labels.view, true, &[&fullscreen])?;

    let minimize = PredefinedMenuItem::minimize(manager, Some(&labels.minimize))?;
    let zoom = PredefinedMenuItem::zoom(manager, Some(&labels.zoom))?;
    let window_menu =
        Submenu::with_items(manager, &labels.window, true, &[&minimize, &zoom])?;

    Menu::with_items(
        manager,
        &[&app_menu, &file_menu, &edit_menu, &view_menu, &window_menu],
    )
}

fn labels_from_pack(pack: &serde_json::Value) -> NativeMenuLabels {
    let get = |key: &str| {
        pack.get(format!("nativeMenu.{key}"))
            .and_then(serde_json::Value::as_str)
            .unwrap_or_default()
            .to_owned()
    };
    NativeMenuLabels {
        app: get("app"),
        about: get("about"),
        hide: get("hide"),
        hide_others: get("hideOthers"),
        show_all: get("showAll"),
        quit: get("quit"),
        file: get("file"),
        close_window: get("closeWindow"),
        edit: get("edit"),
        undo: get("undo"),
        redo: get("redo"),
        cut: get("cut"),
        copy: get("copy"),
        paste: get("paste"),
        select_all: get("selectAll"),
        view: get("view"),
        fullscreen: get("fullscreen"),
        window: get("window"),
        minimize: get("minimize"),
        zoom: get("zoom"),
    }
}
