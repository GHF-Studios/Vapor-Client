static SOURCE_CLONE_SEQUENCE: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);

pub(crate) fn sources_directory(super_root: &Path) -> PathBuf {
    super_root.join(SOURCES_DIR)
}

fn source_checkout_path(super_root: &Path, source_name: &str) -> PathBuf {
    sources_directory(super_root).join(source_name)
}

fn source_preset(name: &str) -> Result<SourcePreset, String> {
    SOURCE_PRESETS
        .iter()
        .copied()
        .find(|source| source.name.eq_ignore_ascii_case(name))
        .ok_or_else(|| {
            format!(
                "unknown source '{name}'; known: {}",
                SOURCE_PRESETS
                    .iter()
                    .map(|source| source.name)
                    .collect::<Vec<_>>()
                    .join(", ")
            )
        })
}

fn validate_commit_revision(revision: &str) -> Result<(), String> {
    if matches!(revision.len(), 40 | 64) && revision.bytes().all(|byte| byte.is_ascii_hexdigit()) {
        Ok(())
    } else {
        Err("--revision must be a full 40- or 64-character hexadecimal commit SHA".to_owned())
    }
}

fn require_success(
    status: std::process::ExitStatus,
    operation: &str,
    source: &str,
) -> Result<(), String> {
    if status.success() {
        Ok(())
    } else {
        Err(format!(
            "Vapor Git provider {operation} for {source} failed with {status}"
        ))
    }
}

fn vapor_git_command<I, S>(app_root: &Path, args: I) -> Result<Command, String>
where
    I: IntoIterator<Item = S>,
    S: AsRef<std::ffi::OsStr>,
{
    let target = host_runtime_target()?;
    let command = app_root.join("bin").join(target).join(executable("vapor"));
    if !command.is_file() {
        return Err(format!(
            "installed Vapor CLI is missing: {}",
            command.display()
        ));
    }
    let mut process = Command::new(&command);
    process.args(["provider", "git", "run", "--"]).args(args);
    Ok(process)
}

fn run_git(app_root: &Path, root: &Path, args: &[&str]) -> Result<(), String> {
    let mut command_args = vec![
        std::ffi::OsString::from("-C"),
        git_worktree_path(root).into_os_string(),
    ];
    command_args.extend(args.iter().map(|arg| std::ffi::OsString::from(*arg)));
    let status = vapor_git_command(app_root, &command_args)?
        .status()
        .map_err(|error| format!("Vapor Git provider could not start: {error}"))?;
    if status.success() {
        Ok(())
    } else {
        Err(format!(
            "Vapor Git provider {:?} failed with {status}",
            args
        ))
    }
}

fn checkout_revision(app_root: &Path, root: &Path, revision: &str) -> Result<(), String> {
    let status = vapor_git_command(
        app_root,
        [
            std::ffi::OsString::from("-C"),
            git_worktree_path(root).into_os_string(),
            "checkout".into(),
            "--detach".into(),
            revision.into(),
        ],
    )?
    .status()
    .map_err(|error| format!("Vapor Git provider could not start: {error}"))?;
    require_success(status, "checkout", revision)
}

fn fetch_revision(app_root: &Path, root: &Path, revision: &str) -> Result<(), String> {
    let status = vapor_git_command(
        app_root,
        [
            std::ffi::OsString::from("-C"),
            git_worktree_path(root).into_os_string(),
            "fetch".into(),
            "--no-tags".into(),
            "--depth=1".into(),
            "origin".into(),
            revision.into(),
        ],
    )?
    .status()
    .map_err(|error| format!("Vapor Git provider could not start: {error}"))?;
    require_success(status, "fetch", revision)
}

struct RemoveDirectoryOnDrop(PathBuf);

impl Drop for RemoveDirectoryOnDrop {
    fn drop(&mut self) {
        if self.0.exists() {
            let _ = fs::remove_dir_all(&self.0);
        }
    }
}

fn clone_source(
    app_root: &Path,
    sources_root: &Path,
    source: SourcePreset,
    revision: Option<&str>,
) -> Result<(), String> {
    if let Some(revision) = revision {
        validate_commit_revision(revision)?;
    }
    let target = sources_root.join(source.name);
    if fs::symlink_metadata(&target).is_ok() {
        return Err(format!(
            "source clone already exists: {}\nremove it deliberately before cloning again",
            target.display()
        ));
    }
    println!("Cloning {}", source.name);
    println!("  remote: {}", source.remote);
    println!("  branch: {}", source.branch);
    println!("  target: {}", target.display());
    let stage = reserve_clone_stage(sources_root, source.name)?;
    let _cleanup = RemoveDirectoryOnDrop(stage.clone());
    let mut clone_args = vec![
        "clone".into(),
        "--branch".into(),
        source.branch.into(),
        "--single-branch".into(),
    ];
    if revision.is_some() {
        clone_args.push("--no-checkout".into());
    } else {
        clone_args.push("--recurse-submodules".into());
    }
    clone_args.extend([
        source.remote.into(),
        git_worktree_path(&stage).into_os_string(),
    ]);
    let status = vapor_git_command(app_root, &clone_args)?
        .status()
        .map_err(|error| format!("failed to run Vapor Git provider for source clone: {error}"))?;
    require_success(status, "clone", source.name)?;

    if let Some(revision) = revision {
        fetch_revision(app_root, &stage, revision).map_err(|error| {
            format!("could not fetch pinned source revision {revision}: {error}")
        })?;
        checkout_revision(app_root, &stage, revision)
            .map_err(|error| format!("could not select source revision {revision}: {error}"))?;
        run_git(
            app_root,
            &stage,
            &["submodule", "update", "--init", "--recursive"],
        )
        .map_err(|error| format!("could not initialize pinned source submodules: {error}"))?;
    }

    fs::rename(&stage, &target).map_err(io("commit source checkout", &target))?;
    Ok(())
}

fn reserve_clone_stage(sources_root: &Path, name: &str) -> Result<PathBuf, String> {
    for _ in 0..64 {
        let sequence = SOURCE_CLONE_SEQUENCE.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        let stage = sources_root.join(format!(".{name}.clone.{}.{}", std::process::id(), sequence));
        match fs::create_dir(&stage) {
            Ok(()) => return Ok(stage),
            Err(error) if error.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(error) => {
                return Err(format!(
                    "could not reserve temporary source checkout {}: {error}",
                    stage.display()
                ));
            }
        }
    }
    Err(format!(
        "could not reserve a unique temporary checkout for {name}"
    ))
}

fn git_worktree_path(path: &Path) -> PathBuf {
    #[cfg(windows)]
    {
        use std::os::windows::ffi::{OsStrExt, OsStringExt};

        let wide = path.as_os_str().encode_wide().collect::<Vec<_>>();
        let extended_unc = r"\\?\UNC\".encode_utf16().collect::<Vec<_>>();
        if wide.starts_with(&extended_unc) {
            let mut compatible = r"\\".encode_utf16().collect::<Vec<_>>();
            compatible.extend_from_slice(&wide[extended_unc.len()..]);
            return PathBuf::from(std::ffi::OsString::from_wide(&compatible));
        }
        let extended = r"\\?\".encode_utf16().collect::<Vec<_>>();
        if wide.starts_with(&extended) {
            return PathBuf::from(std::ffi::OsString::from_wide(&wide[extended.len()..]));
        }
    }

    path.to_path_buf()
}

fn record_source_clone(
    super_root: &Path,
    app_root: &Path,
    source: SourcePreset,
) -> Result<(), String> {
    let manifest = super_root.join(SUPER_MANIFEST);
    let source_path = format!("{SOURCES_DIR}/{}", source.name);
    let mut mounted = mounted_sources(&manifest)?;
    if !mounted.iter().any(|name| name == source.name) {
        mounted.push(source.name.to_owned());
    }
    write(
        &manifest,
        &superworkspace_manifest(
            &superworkspace_name(super_root),
            app_root,
            &mounted
                .iter()
                .map(|name| source_preset(name))
                .collect::<Result<Vec<_>, _>>()?,
        ),
    )?;
    println!("  recorded: {source_path}");
    Ok(())
}

fn mounted_sources(manifest: &Path) -> Result<Vec<String>, String> {
    let source =
        fs::read_to_string(manifest).map_err(io("read super-workspace manifest", manifest))?;
    let mut names = Vec::new();
    let mut in_source = false;
    for line in source.lines() {
        let trimmed = line.trim();
        if trimmed == "[[sources]]" {
            in_source = true;
            continue;
        }
        if trimmed.starts_with('[') {
            in_source = false;
        }
        if in_source {
            if let Some(value) = trimmed.strip_prefix("name = ") {
                if let Some(name) = parse_toml_string(value) {
                    names.push(name);
                }
            }
        }
    }
    Ok(names)
}

fn superworkspace_name(root: &Path) -> String {
    root.file_name()
        .map(|name| name.to_string_lossy().into_owned())
        .filter(|name| !name.trim().is_empty())
        .unwrap_or_else(|| "vapor-superworkspace".to_owned())
}

fn superworkspace_manifest(name: &str, app_root: &Path, mounted: &[SourcePreset]) -> String {
    let release = app_root
        .file_name()
        .map(|name| name.to_string_lossy())
        .filter(|name| !name.trim().is_empty())
        .unwrap_or_else(|| "active".into());
    let active_app = format!("apps/vapor/releases/{}", toml_escape(&release));
    let mut source = String::new();
    source.push_str("schema = 2\n\n");
    source.push_str("[super-workspace]\n");
    source.push_str(&format!("name = \"{}\"\n", toml_escape(name)));
    source.push_str("sources-directory = \"sources\"\n");
    source.push_str("tools = \"tools\"\n\n");
    source.push_str("[app-root]\n");
    source.push_str("name = \"Vapor app release\"\n");
    source.push_str(&format!("env-var = \"{}\"\n", VAPOR_INSTALL_ROOT_ENV));
    source.push_str(&format!("path = \"{active_app}\"\n\n"));
    source.push_str("[tooling]\n");
    source.push_str(&format!(
        "location = \"{active_app}/resources/vapor/tools\"\n"
    ));
    source.push_str("rust-toolchain-owner = \"tools\"\n\n");
    for source_clone in mounted {
        source.push_str("[[sources]]\n");
        source.push_str(&format!("name = \"{}\"\n", source_clone.name));
        source.push_str(&format!("role = \"{}\"\n", source_clone.role));
        source.push_str(&format!("path = \"{SOURCES_DIR}/{}\"\n", source_clone.name));
        source.push_str(&format!("remote = \"{}\"\n", source_clone.remote));
        source.push_str(&format!("branch = \"{}\"\n\n", source_clone.branch));
    }
    source.push_str("[source-presets]\n");
    source.push_str("operation = \"source-clone\"\n");
    source
}

fn parse_toml_string(value: &str) -> Option<String> {
    let value = value.trim();
    let value = value.strip_prefix('"')?.strip_suffix('"')?;
    Some(value.replace("\\\"", "\"").replace("\\\\", "\\"))
}

fn toml_escape(value: &str) -> String {
    value.replace('\\', "\\\\").replace('"', "\\\"")
}

#[cfg(test)]
mod root_layout_tests {
    use super::{SourcePreset, source_checkout_path, sources_directory, superworkspace_manifest};
    use std::path::Path;

    #[test]
    fn generated_superworkspace_uses_the_selected_root_layout() {
        let selected_root = Path::new("/mnt/vapor");
        let manifest = superworkspace_manifest(
            "sources",
            Path::new("/mnt/vapor/apps/vapor/releases/0.5.0-pre-alpha-0.1.6"),
            &[SourcePreset {
                name: "Vapor-Client",
                role: "product",
                remote: "https://example.invalid/Vapor-Client.git",
                branch: "dev",
            }],
        );

        assert!(manifest.contains("tools = \"tools\""));
        assert!(manifest.contains("path = \"apps/vapor/releases/0.5.0-pre-alpha-0.1.6\""));
        assert!(manifest.contains(
            "location = \"apps/vapor/releases/0.5.0-pre-alpha-0.1.6/resources/vapor/tools\""
        ));
        assert!(manifest.contains("rust-toolchain-owner = \"tools\""));
        assert!(!manifest.contains("user-data"));
        assert!(!manifest.contains("/mnt/vapor"));

        let declared_sources = manifest
            .lines()
            .find_map(|line| line.strip_prefix("sources-directory = \""))
            .and_then(|line| line.strip_suffix('"'))
            .expect("generated manifest declares its source directory");
        let declared_checkout = manifest
            .lines()
            .filter_map(|line| {
                line.strip_prefix("path = \"")
                    .and_then(|path| path.strip_suffix('"'))
                    .filter(|path| path.starts_with("sources/"))
            })
            .next()
            .expect("generated manifest declares its checkout");
        let manifest_resolved_path = selected_root.join(declared_checkout);
        assert_eq!(
            manifest_resolved_path,
            selected_root.join("sources/Vapor-Client")
        );
        assert_eq!(
            source_checkout_path(selected_root, "Vapor-Client"),
            manifest_resolved_path
        );
        assert_eq!(declared_sources, "sources");
        assert_eq!(
            sources_directory(selected_root),
            selected_root.join("sources")
        );
    }
}
