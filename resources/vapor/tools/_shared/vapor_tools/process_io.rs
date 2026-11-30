fn run(command: &mut Command) -> Result<(), String> {
    let rendered = format!("{command:?}");
    let status = command
        .stdin(Stdio::null())
        .status()
        .map_err(|error| format!("failed to start {rendered}: {error}"))?;
    if status.success() {
        Ok(())
    } else {
        Err(format!("{rendered} exited with {status}"))
    }
}

fn run_status(command: &mut Command) -> Result<(), String> {
    let rendered = format!("{command:?}");
    let status = command
        .status()
        .map_err(|error| format!("failed to start {rendered}: {error}"))?;
    if status.success() {
        Ok(())
    } else {
        Err(format!("{rendered} exited with {status}"))
    }
}

fn require_executable(path: &Path, label: &str) -> Result<(), String> {
    if is_executable(path) {
        Ok(())
    } else {
        Err(format!(
            "missing {label}: {}\nrun the app build/publish-local workflow to refresh installed binaries",
            path.display()
        ))
    }
}

fn command_exists(name: &str) -> bool {
    env::var_os("PATH").is_some_and(|paths| {
        env::split_paths(&paths).any(|path| is_executable(&path.join(executable(name))))
    })
}

fn prepend_path(paths: &[PathBuf]) {
    let mut all = paths
        .iter()
        .filter(|path| path.exists())
        .cloned()
        .collect::<Vec<_>>();
    if let Some(existing) = env::var_os("PATH") {
        all.extend(env::split_paths(&existing));
    }
    if let Ok(joined) = env::join_paths(all) {
        set_env_var("PATH", joined);
    }
}

fn set_env_var<K, V>(key: K, value: V)
where
    K: AsRef<std::ffi::OsStr>,
    V: AsRef<std::ffi::OsStr>,
{
    // These tools are single-threaded command-line entrypoints. Environment
    // mutation happens before child commands are spawned so Vapor-home tools and
    // toolchains are resolved consistently.
    unsafe {
        env::set_var(key, value);
    }
}

fn command_stdout(command: &mut Command) -> Result<String, String> {
    let rendered = format!("{command:?}");
    let output = command
        .stdin(Stdio::null())
        .output()
        .map_err(|error| format!("failed to start {rendered}: {error}"))?;
    if output.status.success() {
        Ok(String::from_utf8_lossy(&output.stdout).into_owned())
    } else {
        let stdout = String::from_utf8_lossy(&output.stdout);
        let stderr = String::from_utf8_lossy(&output.stderr);
        Err(format!(
            "{rendered} exited with {}\nstdout:\n{}\nstderr:\n{}",
            output.status, stdout, stderr
        ))
    }
}
