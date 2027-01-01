fn print_component(status: &ComponentStatus) {
    println!(
        "{}: {}",
        status.label,
        if status.ready { "ready" } else { "missing" }
    );
    println!("  path: {}", status.path.display());
    for missing in &status.missing {
        println!("  missing: {missing}");
    }
}

fn super_workspace_root() -> Result<PathBuf, String> {
    if let Some(path) = arg_path("--super-workspace") {
        return canonical_dir(path);
    }
    if let Some(path) = env::var_os("VAPOR_SUPER_WORKSPACE_ROOT") {
        return canonical_dir(PathBuf::from(path));
    }
    let current =
        env::current_dir().map_err(|error| format!("failed to read current dir: {error}"))?;
    if let Some(root) = find_upward(&current, SUPER_MANIFEST) {
        return Ok(root);
    }
    let canonical = canonical_superworkspace_root()?;
    if canonical.join(SUPER_MANIFEST).is_file() {
        Ok(canonical)
    } else {
        Err(format!(
            "could not find {SUPER_MANIFEST}; create Vapor's canonical source home or set VAPOR_SUPER_WORKSPACE_ROOT"
        ))
    }
}

fn canonical_superworkspace_root() -> Result<PathBuf, String> {
    vapor_core::product_layout::vapor_root().ok_or_else(|| {
        "Vapor root is not selected; choose a root before managing sources".to_owned()
    })
}

fn resolve_super_workspace_root(explicit: Option<&Path>) -> Result<PathBuf, String> {
    if let Some(path) = explicit {
        return canonical_dir(path.to_path_buf());
    }
    super_workspace_root()
}

fn find_upward(start: &Path, marker: &str) -> Option<PathBuf> {
    let mut current = start;
    for _ in 0..12 {
        if current.join(marker).is_file() {
            return Some(current.to_path_buf());
        }
        current = current.parent()?;
    }
    None
}

fn resolve_app_root(explicit: Option<PathBuf>) -> Result<PathBuf, String> {
    let mut candidates = Vec::<(String, PathBuf)>::new();
    if let Some(path) = explicit {
        let path = canonical_dir(path)
            .map_err(|error| format!("the explicit --app-root path is invalid: {error}"))?;
        require_app_root(&path).map_err(|error| {
            format!("the explicit --app-root path is not an installed Vapor app: {error}")
        })?;
        return Ok(path);
    }
    if let Some(value) = env::var_os(VAPOR_INSTALL_ROOT_ENV).filter(|value| !value.is_empty()) {
        let path = canonical_dir(PathBuf::from(value)).map_err(|error| {
            format!("{VAPOR_INSTALL_ROOT_ENV} points to an invalid app root: {error}")
        })?;
        require_app_root(&path).map_err(|error| {
            format!("{VAPOR_INSTALL_ROOT_ENV} does not identify an installed Vapor app: {error}")
        })?;
        return Ok(path);
    }
    if let Some(path) = candidate_app_root_from_exe() {
        candidates.push(("running executable".to_owned(), path));
    }
    for path in candidate_app_roots_from_tool_source() {
        candidates.push(("Vapor tool source".to_owned(), path));
    }

    let mut rejected = Vec::new();
    for (source, candidate) in dedupe_candidates(candidates) {
        match canonical_dir(candidate.clone()) {
            Ok(path) => match require_app_root(&path) {
                Ok(()) => return Ok(path),
                Err(error) => rejected.push(format!("{source}: {} ({error})", candidate.display())),
            },
            Err(error) => rejected.push(format!("{source}: {} ({error})", candidate.display())),
        }
    }
    let checked = if rejected.is_empty() {
        "no explicit app root or installed-release location".to_owned()
    } else {
        rejected.join("\n  - ")
    };

    Err(format!(
        "could not resolve the active Vapor app release\nchecked:\n  - {checked}\npass --app-root <installed-release> or launch from the selected Vapor root"
    ))
}

fn candidate_app_roots_from_tool_source() -> Vec<PathBuf> {
    let mut candidates = Vec::new();
    for path in tool_source_path_candidates() {
        let Some(path) = existing_absolute_path(&path) else {
            continue;
        };
        candidates.extend(
            path.ancestors()
                .filter(|ancestor| ancestor.join("Vapor-Home.toml").is_file())
                .map(Path::to_path_buf),
        );
    }
    dedupe_paths(candidates)
}

fn tool_source_path_candidates() -> Vec<PathBuf> {
    let mut candidates = Vec::new();
    candidates.push(PathBuf::from(file!()));
    for arg in env::args_os().take(3) {
        candidates.push(PathBuf::from(arg));
    }
    let mut expanded = Vec::new();
    for candidate in candidates {
        expanded.push(candidate.clone());
        if candidate.is_relative() {
            if let Ok(current) = env::current_dir() {
                expanded.push(current.join(candidate));
            }
        }
    }
    dedupe_paths(expanded)
}

fn existing_absolute_path(path: &Path) -> Option<PathBuf> {
    if let Ok(path) = fs::canonicalize(path) {
        return Some(path);
    }
    if path.is_relative() {
        if let Ok(current) = env::current_dir() {
            if let Ok(path) = fs::canonicalize(current.join(path)) {
                return Some(path);
            }
        }
    }
    None
}

fn candidate_app_root_from_exe() -> Option<PathBuf> {
    let executable = env::current_exe().ok()?;
    let directory = executable.parent()?;
    if directory.file_name().is_some_and(|name| name == "bin") {
        return directory.parent().map(Path::to_path_buf);
    }
    if directory
        .parent()
        .and_then(Path::file_name)
        .is_some_and(|name| name == "bin")
    {
        return directory
            .parent()
            .and_then(Path::parent)
            .map(Path::to_path_buf);
    }
    None
}

fn require_app_root(path: &Path) -> Result<(), String> {
    let selected_root = vapor_root()?;
    require_app_root_for_selected_root(path, &selected_root)
}

fn require_app_root_for_selected_root(path: &Path, selected_root: &Path) -> Result<(), String> {
    let selected_root = fs::canonicalize(&selected_root)
        .map_err(io("resolve selected Vapor root", &selected_root))?;
    let releases =
        vapor_core::product_layout::StandaloneProductLayout::from_vapor_root(selected_root.clone())
            .releases_root();
    let path = fs::canonicalize(path).map_err(io("resolve Vapor app release", path))?;
    if !path.starts_with(&releases) {
        return Err(format!(
            "{} is outside the selected root's Vapor release directory {}",
            path.display(),
            releases.display()
        ));
    }
    let marker = path.join("Vapor-Home.toml");
    if !marker.is_file() {
        return Err("missing Vapor-Home.toml".to_owned());
    }
    let source =
        fs::read_to_string(&marker).map_err(io("read Vapor app release marker", &marker))?;
    if has_supported_app_release_identity(&source) {
        Ok(())
    } else {
        Err(format!(
            "{} does not identify the supported Vapor app release",
            marker.display()
        ))
    }
}

fn has_supported_app_release_identity(source: &str) -> bool {
    let Ok(manifest) = toml::from_str::<toml::Value>(source) else {
        return false;
    };
    manifest.get("schema").and_then(toml::Value::as_integer) == Some(1)
        && manifest
            .get("home")
            .and_then(|home| home.get("product"))
            .and_then(toml::Value::as_str)
            == Some("ghf-studios/vapor")
}

fn dedupe_candidates(candidates: Vec<(String, PathBuf)>) -> Vec<(String, PathBuf)> {
    let mut deduped = Vec::new();
    for (source, path) in candidates {
        let key = fs::canonicalize(&path).unwrap_or_else(|_| path.clone());
        if !deduped.iter().any(|(_, existing): &(String, PathBuf)| {
            fs::canonicalize(existing).unwrap_or_else(|_| existing.clone()) == key
        }) {
            deduped.push((source, path));
        }
    }
    deduped
}

#[cfg(test)]
mod app_root_tests {
    use super::{has_supported_app_release_identity, require_app_root_for_selected_root};
    use std::{env, fs, time::SystemTime};

    #[test]
    fn app_root_accepts_the_canonical_home_manifest() {
        let unique = SystemTime::now()
            .duration_since(SystemTime::UNIX_EPOCH)
            .expect("clock should be after Unix epoch")
            .as_nanos();
        let root = env::temp_dir().join(format!("vapor-app-root-test-{unique}"));
        let release = root.join("apps/vapor/releases/test-release");
        fs::create_dir_all(&release).expect("create marked test release");
        fs::write(
            root.join(vapor_product_layout::VAPOR_ROOT_MARKER_FILE_NAME),
            vapor_product_layout::VAPOR_ROOT_MARKER_CONTENT,
        )
        .expect("write selected-root marker");
        fs::write(
            release.join("Vapor-Home.toml"),
            "schema = 1\n\n[home]\nproduct = \"ghf-studios/vapor\"\n",
        )
        .expect("write canonical release marker");

        let result = require_app_root_for_selected_root(&release, &root);
        fs::remove_dir_all(&root).expect("remove test root");

        assert!(
            result.is_ok(),
            "canonical release marker rejected: {result:?}"
        );
    }

    #[test]
    fn app_root_rejects_the_retired_release_identity_shape() {
        assert!(!has_supported_app_release_identity(
            "schema = 1\n\n[vapor]\nid = \"ghf-studios/vapor\"\n"
        ));
    }
}

fn dedupe_paths(paths: Vec<PathBuf>) -> Vec<PathBuf> {
    let mut deduped = Vec::new();
    for path in paths {
        let key = fs::canonicalize(&path).unwrap_or_else(|_| path.clone());
        if !deduped.iter().any(|existing: &PathBuf| {
            fs::canonicalize(existing).unwrap_or_else(|_| existing.clone()) == key
        }) {
            deduped.push(path);
        }
    }
    deduped
}

fn arg_path(flag: &str) -> Option<PathBuf> {
    let mut args = env::args().skip(1);
    while let Some(arg) = args.next() {
        if arg == flag {
            return args.next().map(PathBuf::from);
        }
    }
    None
}

fn arg_value(flag: &str) -> Option<String> {
    let mut args = env::args().skip(1);
    while let Some(arg) = args.next() {
        if arg == flag {
            return args.next();
        }
    }
    None
}

fn has_flag(flag: &str) -> bool {
    env::args().skip(1).any(|arg| arg == flag)
}

fn positional_path() -> Option<PathBuf> {
    positional_values().first().map(PathBuf::from)
}

fn positional_values() -> Vec<String> {
    let mut values = Vec::new();
    let mut args = env::args().skip(1);
    while let Some(arg) = args.next() {
        if arg.starts_with("--") {
            if matches!(
                arg.as_str(),
                "--path"
                    | "--app-root"
                    | "--super-workspace"
                    | "--workflow"
                    | "--workdir"
                    | "--config-name"
                    | "--open-konsole"
            ) {
                let _ = args.next();
            }
            continue;
        }
        values.push(arg);
    }
    values
}

fn prompt(label: &str) -> Result<String, String> {
    print!("{label}");
    stdout()
        .flush()
        .map_err(|error| format!("failed to flush prompt: {error}"))?;
    let mut value = String::new();
    stdin()
        .read_line(&mut value)
        .map_err(|error| format!("failed to read prompt input: {error}"))?;
    Ok(value.trim_end_matches(['\r', '\n']).to_owned())
}

fn is_yes(value: &str) -> bool {
    matches!(
        value.trim(),
        "y" | "Y" | "yes" | "YES" | "Yes" | "ye" | "YE" | "Ye"
    )
}

fn absolute_from_current(path: PathBuf) -> Result<PathBuf, String> {
    if path.is_absolute() {
        return Ok(path);
    }
    let current =
        env::current_dir().map_err(|error| format!("failed to read current dir: {error}"))?;
    Ok(current.join(path))
}

fn tool_command(relative: &str, app_root: Option<&Path>) -> String {
    let path = find_tool_script(relative, app_root)
        .unwrap_or_else(|| app_root_tool_path(app_root, relative));
    format!("rust-script --force {}", shell_arg(&path))
}

fn find_tool_script(relative: &str, app_root: Option<&Path>) -> Option<PathBuf> {
    let relative = Path::new(relative);
    tool_root_candidates(app_root)
        .into_iter()
        .map(|root| root.join(relative))
        .find(|path| path.is_file())
}

fn tool_root_candidates(app_root: Option<&Path>) -> Vec<PathBuf> {
    let mut candidates = Vec::new();
    if let Ok(vapor_root) = vapor_root() {
        candidates.push(vapor_root.join("resources/vapor/tools"));
    }
    if let Some(app_root) = app_root {
        candidates.push(app_root.join("resources/vapor/tools"));
    } else if let Some(app_root) = candidate_app_root_from_exe() {
        candidates.push(app_root.join("resources/vapor/tools"));
    }
    dedupe_paths(candidates)
}

fn app_root_tool_path(app_root: Option<&Path>, relative: &str) -> PathBuf {
    vapor_root()
        .or_else(|_| {
            app_root
                .map(Path::to_path_buf)
                .or_else(candidate_app_root_from_exe)
                .ok_or_else(|| "cannot locate Vapor tools".to_owned())
        })
        .unwrap_or_else(|_| PathBuf::from("<vapor-user-data>"))
        .join("resources/vapor/tools")
        .join(relative)
}

fn expected_rust_bin(vapor_root: &Path) -> Result<PathBuf, String> {
    Ok(vapor_root
        .join("tools/rustup/home/toolchains")
        .join(format!("{RUST_TOOLCHAIN}-{}", host_rust_target()?))
        .join("bin"))
}

fn rustup_init_url() -> Result<&'static str, String> {
    match (env::consts::ARCH, env::consts::OS) {
        ("x86_64", "linux") => Ok(RUSTUP_INIT_X86_64_LINUX),
        ("aarch64", "linux") => Ok(RUSTUP_INIT_AARCH64_LINUX),
        ("x86_64", "windows") => Ok(RUSTUP_INIT_X86_64_WINDOWS),
        _ => Err(format!(
            "rustup bootstrap is not configured for {}-{}",
            env::consts::ARCH,
            env::consts::OS
        )),
    }
}

fn host_rust_target() -> Result<&'static str, String> {
    match (env::consts::ARCH, env::consts::OS) {
        ("x86_64", "linux") => Ok("x86_64-unknown-linux-gnu"),
        ("aarch64", "linux") => Ok("aarch64-unknown-linux-gnu"),
        ("x86_64", "windows") => Ok("x86_64-pc-windows-msvc"),
        _ => Err(format!(
            "Rust host target is not configured for {}-{}",
            env::consts::ARCH,
            env::consts::OS
        )),
    }
}

/// Resolve the supported app binary target for the current operating system.
///
/// This is distinct from `host_rust_target`: Windows toolchains run on MSVC,
/// while Vapor's installed Windows app binaries use the GNU/LLVM ABI target.
fn host_runtime_target() -> Result<&'static str, String> {
    match (env::consts::ARCH, env::consts::OS) {
        ("x86_64", "linux") => Ok("x86_64-unknown-linux-gnu"),
        ("x86_64", "windows") => Ok("x86_64-pc-windows-gnullvm"),
        _ => Err(format!(
            "Vapor app runtime is not configured for {}-{}",
            env::consts::ARCH,
            env::consts::OS
        )),
    }
}
