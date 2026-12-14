use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, SystemTime};

use tauri::menu::{CheckMenuItem, Menu, MenuItem, PredefinedMenuItem};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager, RunEvent, WebviewUrl, WebviewWindowBuilder, WindowEvent};
use tauri_plugin_autostart::ManagerExt as AutostartExt;
use tauri_plugin_notification::NotificationExt;

mod backend;
use backend::Backend;

const MAIN: &str = "main";
const APP_DIR_NAME: &str = "SaveYourDocuments";
const TAURI_SENTRY_DSN: &str =
    "https://5006122276614ce28f7e1c572f5ddf8c@o4512549862637568.ingest.de.sentry.io/4512551500578896";

static TELEMETRY_ACTIVE: AtomicBool = AtomicBool::new(false);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct AppPrefs {
    setup_done: bool,
    telemetry_enabled: bool,
    autostart_enabled: Option<bool>,
}

impl Default for AppPrefs {
    fn default() -> Self {
        Self {
            setup_done: false,
            telemetry_enabled: true,
            autostart_enabled: None,
        }
    }
}

impl AppPrefs {
    fn telemetry_allowed(self) -> bool {
        self.setup_done && self.telemetry_enabled
    }
}

fn syd_data_dir() -> Option<PathBuf> {
    if let Ok(env) = std::env::var("SYD_DATA_DIR") {
        let trimmed = env.trim();
        if !trimmed.is_empty() {
            return Some(PathBuf::from(trimmed));
        }
    }
    #[cfg(windows)]
    {
        if let Ok(appdata) = std::env::var("APPDATA") {
            return Some(PathBuf::from(appdata).join(APP_DIR_NAME));
        }
        if let Ok(profile) = std::env::var("USERPROFILE") {
            return Some(PathBuf::from(profile).join("AppData").join("Roaming").join(APP_DIR_NAME));
        }
        None
    }
    #[cfg(not(windows))]
    {
        if let Ok(xdg) = std::env::var("XDG_DATA_HOME") {
            if !xdg.trim().is_empty() {
                return Some(PathBuf::from(xdg).join(APP_DIR_NAME));
            }
        }
        std::env::var("HOME")
            .ok()
            .map(|h| PathBuf::from(h).join(".local").join("share").join(APP_DIR_NAME))
    }
}

fn read_app_prefs(dir: &Path) -> AppPrefs {
    let Ok(raw) = std::fs::read_to_string(dir.join("config.json")) else {
        return AppPrefs::default();
    };
    let Ok(val) = serde_json::from_str::<serde_json::Value>(&raw) else {
        return AppPrefs::default();
    };
    AppPrefs {
        setup_done: val.get("setup_done").and_then(|v| v.as_bool()).unwrap_or(false),
        telemetry_enabled: val
            .get("telemetry_enabled")
            .and_then(|v| v.as_bool())
            .unwrap_or(true),
        autostart_enabled: val.get("autostart_enabled").and_then(|v| v.as_bool()),
    }
}

fn scrub_stacktrace(stacktrace: &mut sentry::protocol::Stacktrace) {
    stacktrace.registers.clear();
    for frame in &mut stacktrace.frames {
        frame.symbol = None;
        frame.package = None;
        frame.filename = None;
        frame.abs_path = None;
        frame.pre_context.clear();
        frame.context_line = None;
        frame.post_context.clear();
        frame.vars.clear();
        frame.image_addr = None;
        frame.instruction_addr = None;
        frame.symbol_addr = None;
        frame.addr_mode = None;
    }
}

fn scrub_sentry_event(
    mut event: sentry::protocol::Event<'static>,
) -> Option<sentry::protocol::Event<'static>> {
    if event.exception.values.is_empty() {
        return None;
    }

    event.culprit = None;
    event.transaction = None;
    event.message = None;
    event.logentry = None;
    event.logger = None;
    event.modules.clear();
    event.server_name = None;
    event.user = None;
    event.request = None;
    event.contexts.clear();
    event.breadcrumbs.values.clear();
    event.threads.values.clear();
    event.tags.clear();
    event.extra.clear();
    event.fingerprint = std::borrow::Cow::Owned(Vec::new());
    event.debug_meta.to_mut().sdk_info = None;
    event.debug_meta.to_mut().images.clear();
    event.template = None;
    if let Some(stacktrace) = event.stacktrace.as_mut() {
        scrub_stacktrace(stacktrace);
    }
    for exception in &mut event.exception.values {
        exception.value = Some("<redacted>".to_owned());
        exception.raw_stacktrace = None;
        exception.thread_id = None;
        exception.mechanism = None;
        if let Some(stacktrace) = exception.stacktrace.as_mut() {
            scrub_stacktrace(stacktrace);
        }
    }
    Some(event)
}

fn scrub_sentry_log(mut log: sentry::protocol::Log) -> Option<sentry::protocol::Log> {
    if log.body != "desktop.started" {
        return None;
    }
    log.body = "desktop.started".to_owned();
    log.attributes.clear();
    log.trace_id = None;
    Some(log)
}

fn sentry_options(dsn: &str) -> sentry::ClientOptions {
    let mut options = sentry::ClientOptions::default();
    options.dsn = Some(dsn.parse().expect("Ungültige Sentry-DSN"));
    options.release = sentry::release_name!();
    options.auto_session_tracking = true;
    options.session_mode = sentry::SessionMode::Application;
    options.send_default_pii = false;
    options.max_breadcrumbs = 0;
    options.before_send = Some(Arc::new(|event| {
        if !TELEMETRY_ACTIVE.load(Ordering::Relaxed) {
            return None;
        }
        scrub_sentry_event(event)
    }));
    options.before_send_log = Some(Arc::new(|log| {
        if !TELEMETRY_ACTIVE.load(Ordering::Relaxed) {
            return None;
        }
        scrub_sentry_log(log)
    }));
    options
}

struct SentryRuntime {
    dsn: String,
    guard: Option<sentry::ClientInitGuard>,
    logged_start: bool,
}

struct SentryController(Mutex<SentryRuntime>);

impl SentryController {
    fn new(dsn: String, initial_allowed: bool) -> Arc<Self> {
        let ctrl = Arc::new(Self(Mutex::new(SentryRuntime {
            dsn,
            guard: None,
            logged_start: false,
        })));
        ctrl.sync(initial_allowed);
        ctrl
    }

    fn sync(&self, allowed: bool) {
        let Ok(mut state) = self.0.lock() else { return };
        if !allowed || state.dsn.is_empty() {
            TELEMETRY_ACTIVE.store(false, Ordering::Relaxed);
            if let Some(guard) = state.guard.take() {
                guard.close(Some(Duration::from_secs(2)));
            }
            return;
        }
        TELEMETRY_ACTIVE.store(true, Ordering::Relaxed);
        if state.guard.is_none() {
            state.guard = Some(sentry::init(sentry_options(&state.dsn)));
        }
        if !state.logged_start {
            state.logged_start = true;
            sentry::logger_info!("desktop.started");
        }
    }
}

fn sync_os_autostart(app: &AppHandle, tray_auto: &CheckMenuItem<tauri::Wry>, desired: bool) {
    let launch = app.autolaunch();
    let current = match launch.is_enabled() {
        Ok(v) => v,
        Err(e) => {
            eprintln!("Autostart-Status konnte nicht gelesen werden: {e}");
            return;
        }
    };
    if current != desired {
        let res = if desired { launch.enable() } else { launch.disable() };
        if let Err(e) = res {
            report_autostart_error(
                app,
                "Autostart nicht geändert",
                &format!("Die Autostart-Einstellung konnte nicht übernommen werden: {e}"),
            );
            let _ = tray_auto.set_checked(current);
            return;
        }
    }
    let _ = tray_auto.set_checked(desired);
}

fn report_autostart_error(app: &AppHandle, title: &str, message: &str) {
    eprintln!("{message}");
    if let Err(e) = app
        .notification()
        .builder()
        .title(title)
        .body(message)
        .show()
    {
        eprintln!("Autostart-Fehler konnte nicht angezeigt werden: {e}");
    }
}

/// Zeigt das Fenster oder legt es an. Das Fenster lädt die Oberfläche direkt vom lokalen Backend.
fn show_main(app: &AppHandle, backend: &Backend) {
    if let Some(w) = app.get_webview_window(MAIN) {
        let _ = w.unminimize();
        let _ = w.show();
        let _ = w.set_focus();
        return;
    }
    let Ok(url) = backend.url().parse() else { return };
    let built = WebviewWindowBuilder::new(app, MAIN, WebviewUrl::External(url))
        .title("Save Your Documents")
        .inner_size(1280.0, 860.0)
        .min_inner_size(800.0, 600.0)
        .build();
    if let Ok(w) = built {
        let _ = w.set_focus();
    }
}

fn german_date(iso: &str) -> String {
    let p: Vec<&str> = iso.split('-').collect();
    if p.len() == 3 {
        format!("{}.{}.{}", p[2], p[1], p[0])
    } else {
        iso.to_string()
    }
}

/// Holt jede Minute neue Erinnerungen vom Backend und zeigt sie als Benachrichtigung.
/// Ist das Archiv gesperrt, antwortet das Backend mit 423, dann wird später erneut gefragt.
fn spawn_reminder_loop(app: AppHandle, backend: Arc<Backend>) {
    std::thread::spawn(move || loop {
        std::thread::sleep(Duration::from_secs(60));
        let Ok((200, body)) = backend.request("GET", "/api/reminders/notifications") else {
            continue;
        };
        let Ok(v) = serde_json::from_str::<serde_json::Value>(&body) else { continue };
        for item in v["items"].as_array().cloned().unwrap_or_default() {
            let firma = item["company_name"].as_str().unwrap_or("Dokument");
            let art = item["type"].as_str().unwrap_or("Frist");
            let due = german_date(item["due_date"].as_str().unwrap_or(""));
            let _ = app
                .notification()
                .builder()
                .title(format!("Erinnerung: {firma}"))
                .body(format!("{art} am {due}"))
                .show();
        }
    });
}

fn spawn_prefs_sync_loop(
    app: AppHandle,
    tray_auto: CheckMenuItem<tauri::Wry>,
    sentry_ctrl: Arc<SentryController>,
    data_dir: Option<PathBuf>,
) {
    let Some(dir) = data_dir else { return };
    std::thread::spawn(move || {
        let cfg_path = dir.join("config.json");
        let mut last_mtime: Option<SystemTime> = None;
        loop {
            std::thread::sleep(Duration::from_secs(2));
            let mtime = std::fs::metadata(&cfg_path).ok().and_then(|m| m.modified().ok());
            if mtime == last_mtime {
                continue;
            }
            last_mtime = mtime;
            let prefs = read_app_prefs(&dir);
            sentry_ctrl.sync(prefs.telemetry_allowed());
            if prefs.setup_done {
                if let Some(desired) = prefs.autostart_enabled {
                    sync_os_autostart(&app, &tray_auto, desired);
                }
            }
        }
    });
}

fn setup_tray(
    app: &AppHandle,
    backend: Arc<Backend>,
    initial_autostart: bool,
) -> tauri::Result<CheckMenuItem<tauri::Wry>> {
    let open = MenuItem::with_id(app, "open", "Save Your Documents öffnen", true, None::<&str>)?;
    let auto = CheckMenuItem::with_id(
        app,
        "autostart",
        "Mit Windows starten",
        true,
        initial_autostart,
        None::<&str>,
    )?;
    let quit = MenuItem::with_id(app, "quit", "Beenden", true, None::<&str>)?;
    let menu = Menu::with_items(app, &[&open, &auto, &PredefinedMenuItem::separator(app)?, &quit])?;

    let click_backend = backend.clone();
    let menu_backend = backend.clone();
    let tray_auto = auto.clone();
    let mut builder = TrayIconBuilder::with_id("tray")
        .tooltip("Save Your Documents: empfängt Dokumente und erinnert an Fristen")
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_tray_icon_event(move |tray, event| {
            if let TrayIconEvent::Click { button: MouseButton::Left, button_state: MouseButtonState::Up, .. } = event {
                show_main(tray.app_handle(), &click_backend);
            }
        })
        .on_menu_event(move |app, event| match event.id.as_ref() {
            "open" => show_main(app, &menu_backend),
            "autostart" => {
                let launch = app.autolaunch();
                match launch.is_enabled() {
                    Ok(currently_on) => {
                        let target = !currently_on;
                        let res = if target { launch.enable() } else { launch.disable() };
                        match res {
                            Ok(()) => {
                                let _ = tray_auto.set_checked(target);
                                let body = format!("{{\"enabled\":{target}}}");
                                let _ = menu_backend.request_json("PUT", "/api/autostart", &body);
                            }
                            Err(e) => {
                                let _ = tray_auto.set_checked(currently_on);
                                report_autostart_error(
                                    app,
                                    "Autostart nicht geändert",
                                    &format!(
                                        "Die Autostart-Einstellung konnte nicht geändert werden: {e}"
                                    ),
                                );
                            }
                        }
                    }
                    Err(e) => report_autostart_error(
                        app,
                        "Autostart-Status nicht verfügbar",
                        &format!("Die Autostart-Einstellung konnte nicht gelesen werden: {e}"),
                    ),
                }
            }
            "quit" => {
                menu_backend.shutdown();
                app.exit(0);
            }
            _ => {}
        });
    if let Some(icon) = app.default_window_icon() {
        builder = builder.icon(icon.clone());
    }
    builder.build(app)?;
    Ok(auto)
}

pub fn run() {
    let sentry_dsn = std::env::var("SENTRY_DSN").unwrap_or_else(|_| {
        if cfg!(debug_assertions) {
            String::new()
        } else {
            TAURI_SENTRY_DSN.to_owned()
        }
    });
    let data_dir = syd_data_dir();
    let initial_prefs = data_dir
        .as_deref()
        .map(read_app_prefs)
        .unwrap_or_default();
    let sentry_ctrl = SentryController::new(sentry_dsn, initial_prefs.telemetry_allowed());
    let exit_sentry = sentry_ctrl.clone();
    let exit_data_dir = data_dir.clone();

    let started_minimized = std::env::args().any(|a| a == "--minimized");

    let app = tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            // Zweiter Start: nur das vorhandene Fenster zeigen, kein zweiter Backend-Prozess
            if let Some(b) = app.try_state::<Arc<Backend>>() {
                show_main(app, &b);
            }
        }))
        .plugin(tauri_plugin_autostart::init(
            tauri_plugin_autostart::MacosLauncher::LaunchAgent,
            Some(vec!["--minimized"]),
        ))
        .plugin(tauri_plugin_notification::init())
        .on_window_event(|window, event| {
            // Fenster schließen = in den Tray, das Programm läuft weiter
            if let WindowEvent::CloseRequested { api, .. } = event {
                api.prevent_close();
                let _ = window.hide();
            }
        })
        .setup(move |app| {
            let resource_dir = app.path().resource_dir()?;
            let backend = match Backend::start(&resource_dir) {
                Ok(b) => Arc::new(b),
                Err(msg) => {
                    eprintln!("{msg}");
                    return Err(msg.into());
                }
            };
            app.manage(backend.clone());

            let prefs = data_dir
                .as_deref()
                .map(read_app_prefs)
                .unwrap_or_default();
            let os_autostart = app.autolaunch().is_enabled().unwrap_or(false);
            let initial_tray_checked = if prefs.setup_done {
                prefs.autostart_enabled.unwrap_or(os_autostart)
            } else {
                false
            };

            let tray_auto = setup_tray(app.handle(), backend.clone(), initial_tray_checked)?;
            if prefs.setup_done {
                match prefs.autostart_enabled {
                    Some(desired) => sync_os_autostart(app.handle(), &tray_auto, desired),
                    None => {
                        // Upgrade aus Vorversion: vorhandenen Autostart-Zustand erhalten und speichern.
                        let body = format!("{{\"enabled\":{os_autostart}}}");
                        let _ = backend.request_json("PUT", "/api/autostart", &body);
                    }
                }
            }
            spawn_prefs_sync_loop(app.handle().clone(), tray_auto, sentry_ctrl.clone(), data_dir);
            spawn_reminder_loop(app.handle().clone(), backend.clone());

            if !started_minimized {
                show_main(app.handle(), &backend);
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("Save Your Documents konnte nicht gestartet werden");

    app.run(move |handle, event| match event {
        // Läuft nur noch im Tray weiter, wenn alle Fenster zu sind
        RunEvent::ExitRequested { api, code, .. } if code.is_none() => api.prevent_exit(),
        RunEvent::Exit => {
            if let Some(dir) = exit_data_dir.as_deref() {
                let prefs = read_app_prefs(dir);
                exit_sentry.sync(prefs.telemetry_allowed());
                if prefs.setup_done {
                    if let Some(desired) = prefs.autostart_enabled {
                        let launch = handle.autolaunch();
                        if launch.is_enabled().ok() != Some(desired) {
                            let _ = if desired { launch.enable() } else { launch.disable() };
                        }
                    }
                }
            }
            exit_sentry.sync(false);
            if let Some(b) = handle.try_state::<Arc<Backend>>() {
                b.shutdown();
            }
        }
        _ => {}
    });
}

#[cfg(test)]
mod tests {
    use super::{
        read_app_prefs, scrub_sentry_event, scrub_sentry_log, sentry_options, AppPrefs,
    };
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn sentry_errors_keep_code_frames_but_remove_local_data() {
        let mut event: sentry::protocol::Event<'static> = Default::default();
        let mut frame = sentry::protocol::Frame::default();
        frame.filename = Some(r"C:\Users\person\archive.pdf".to_owned());
        frame.abs_path = Some(r"C:\Users\person\archive.pdf".to_owned());
        frame.function = Some("process_document".to_owned());
        frame.module = Some("syd::documents".to_owned());
        frame.lineno = Some(42);
        frame.vars.insert(
            "document_text".to_owned(),
            sentry::protocol::Value::String("private".to_owned()),
        );
        frame.context_line = Some("private source".to_owned());

        let mut exception = sentry::protocol::Exception::default();
        exception.ty = "RuntimeError".to_owned();
        exception.value = Some("private document text".to_owned());
        exception.stacktrace = Some(sentry::protocol::Stacktrace {
            frames: vec![frame],
            ..Default::default()
        });
        event.exception.values.push(exception);
        event.message = Some("private document text".to_owned());
        event.request = Some(Default::default());

        let event = scrub_sentry_event(event).expect("exception should be retained");
        assert!(event.message.is_none());
        assert!(event.request.is_none());
        assert_eq!(
            event.exception.values[0].value.as_deref(),
            Some("<redacted>")
        );
        let frame = &event.exception.values[0]
            .stacktrace
            .as_ref()
            .expect("safe stacktrace should be retained")
            .frames[0];
        assert_eq!(frame.function.as_deref(), Some("process_document"));
        assert_eq!(frame.lineno, Some(42));
        assert!(frame.filename.is_none());
        assert!(frame.abs_path.is_none());
        assert!(frame.vars.is_empty());
        assert!(frame.context_line.is_none());
    }

    #[test]
    fn sentry_logs_only_allow_the_static_startup_message() {
        let mut log = sentry::protocol::Log {
            level: sentry::protocol::LogLevel::Info,
            body: "desktop.started".to_owned(),
            trace_id: None,
            timestamp: SystemTime::now(),
            severity_number: None,
            attributes: Default::default(),
        };
        log.attributes.insert(
            "document_text".to_owned(),
            sentry::protocol::LogAttribute(sentry::protocol::Value::String("private".to_owned())),
        );
        let log = scrub_sentry_log(log).expect("startup message should be retained");
        assert_eq!(log.body, "desktop.started");
        assert!(log.attributes.is_empty());
        assert!(log.trace_id.is_none());

        let unsafe_log = sentry::protocol::Log {
            level: sentry::protocol::LogLevel::Info,
            body: "opened archive.pdf".to_owned(),
            trace_id: None,
            timestamp: SystemTime::now(),
            severity_number: None,
            attributes: Default::default(),
        };
        assert!(scrub_sentry_log(unsafe_log).is_none());
    }

    #[test]
    fn sentry_client_uses_release_health_for_the_application_release() {
        let options = sentry_options(super::TAURI_SENTRY_DSN);

        assert_eq!(options.release, sentry::release_name!());
        assert!(options.auto_session_tracking);
        assert!(matches!(
            options.session_mode,
            sentry::SessionMode::Application
        ));
    }

    #[test]
    fn telemetry_is_blocked_until_setup_completes_and_respects_opt_out() {
        let nonce = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = std::env::temp_dir().join(format!("syd-prefs-{nonce}"));
        std::fs::create_dir_all(&dir).unwrap();

        // Missing config.json (fresh first start before Gate.tsx) -> no telemetry.
        let missing = read_app_prefs(&dir);
        assert_eq!(missing, AppPrefs::default());
        assert!(!missing.telemetry_allowed());

        // Incomplete setup -> still blocked even if telemetry_enabled is true.
        std::fs::write(
            dir.join("config.json"),
            r#"{"setup_done": false, "telemetry_enabled": true}"#,
        )
        .unwrap();
        assert!(!read_app_prefs(&dir).telemetry_allowed());

        // Upgrade from older config without telemetry_enabled -> defaults to enabled once setup_done.
        std::fs::write(dir.join("config.json"), r#"{"setup_done": true}"#).unwrap();
        let upgraded = read_app_prefs(&dir);
        assert!(upgraded.telemetry_allowed());
        assert_eq!(upgraded.autostart_enabled, None);

        // Explicit opt-out -> blocked.
        std::fs::write(
            dir.join("config.json"),
            r#"{"setup_done": true, "telemetry_enabled": false, "autostart_enabled": false}"#,
        )
        .unwrap();
        let opted_out = read_app_prefs(&dir);
        assert!(!opted_out.telemetry_allowed());
        assert_eq!(opted_out.autostart_enabled, Some(false));

        std::fs::remove_dir_all(dir).unwrap();
    }
}
