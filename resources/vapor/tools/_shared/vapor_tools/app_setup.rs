fn setup_player(vapor_home: &Path) -> Result<(), String> {
    require_vapor_home(vapor_home)?;
    println!("Setup Player");
    println!();
    println!("Vapor home: {}", vapor_home.display());
    let user_data = user_data_root()?;
    for relative in PLAYER_DIRS {
        let path = user_data.join(relative);
        fs::create_dir_all(&path).map_err(io("create Vapor User Data directory", &path))?;
        println!("ensured {relative}");
    }
    let installer_state = vapor_core::product_layout::state_root_for(&user_data)
        .map_err(|error| error.to_string())?
        .join("installer");
    fs::create_dir_all(&installer_state)
        .map_err(io("create Vapor installer state directory", &installer_state))?;
    println!("ensured {}", installer_state.display());
    write_vapor_home_anchor(vapor_home)?;
    write_receipt(vapor_home, "player", "ready")?;
    println!();
    println!("Status: player setup ready");
    Ok(())
}
/// Prepare the standalone Vapor home for Player use.
pub fn setup_player_for(vapor_home: &Path) -> Result<(), String> {
    setup_player(vapor_home)
}

fn setup_development(vapor_home: &Path) -> Result<(), String> {
    let installer = app_control_runner(vapor_home);
    let mut command = Command::new(installer);
    command.args(["dev-env", "install", "--app-root"]).arg(vapor_home);
    run(&mut command)
}

fn teardown_player(vapor_home: &Path) -> Result<(), String> {
    require_vapor_home(vapor_home)?;
    println!("Teardown Player");
    println!();
    println!("Vapor home: {}", vapor_home.display());
    println!();
    println!("Player-mode state");
    for relative in PLAYER_TEARDOWN_PATHS {
        let path = vapor_home.join(relative);
        ensure_contained(vapor_home, &path)?;
        if path.exists() || fs::symlink_metadata(&path).is_ok() {
            remove_path(&path).map_err(io("remove player path", &path))?;
            println!("removed {relative}");
        } else {
            println!("skipped absent {relative}");
        }
    }
    for relative in PLAYER_EMPTY_PARENT_DIRS {
        let path = vapor_home.join(relative);
        remove_empty_dir(vapor_home, &path)?;
    }
    println!();
    println!("Status: legacy app-root state removed; Vapor User Data retained");
    Ok(())
}

fn teardown_development(vapor_home: &Path) -> Result<(), String> {
    require_vapor_home(vapor_home)?;
    let tools_root = user_data_root()?;
    fs::create_dir_all(&tools_root).map_err(io("create Vapor developer home", &tools_root))?;
    println!("Teardown Development");
    println!();
    for relative in [
        "tools/rustup",
        "tools/cargo",
        "rustup",
        "rustup-home",
        "cargo-home",
        "tools/git",
        "tools/steamcmd",
        "tools/zig",
        "tools/llvm-mingw",
        "tools/cross",
    ] {
        let path = tools_root.join(relative);
        ensure_contained(&tools_root, &path)?;
        if path.exists() {
            remove_path(&path).map_err(io("remove developer tool path", &path))?;
            println!("removed {relative}");
        } else {
            println!("skipped absent {relative}");
        }
    }
    let dev_env_receipt = vapor_core::product_layout::state_root_for(&tools_root)
        .map_err(|error| error.to_string())?
        .join("installer/dev-env.toml");
    ensure_contained(&tools_root, &dev_env_receipt)?;
    if dev_env_receipt.exists() {
        remove_path(&dev_env_receipt).map_err(io("remove Developer setup receipt", &dev_env_receipt))?;
        println!("removed {}", dev_env_receipt.display());
    } else {
        println!("skipped absent {}", dev_env_receipt.display());
    }
    println!();
    println!("Status: Vapor developer toolchain removed");
    Ok(())
}

pub fn teardown_development_for(vapor_home: &Path) -> Result<(), String> {
    teardown_development(vapor_home)
}

fn directories_status() -> ComponentStatus {
    let user_data = match user_data_root() {
        Ok(root) => root,
        Err(error) => return ComponentStatus { label: "Generated directories", ready: false, path: PathBuf::new(), missing: vec![error] },
    };
    let missing = PLAYER_DIRS
        .iter()
        .filter(|relative| !user_data.join(relative).is_dir())
        .map(|relative| (*relative).to_owned())
        .collect::<Vec<_>>();
    ComponentStatus {
        label: "Generated directories",
        ready: missing.is_empty(),
        path: user_data,
        missing,
    }
}

fn rust_status(user_data_root: &Path) -> ComponentStatus {
    let rustup = user_data_root.join("tools/rustup/bin").join(executable("rustup"));
    let required = [
        "cargo",
        "rustc",
        "rustfmt",
        "cargo-clippy",
        "rustdoc",
        "rust-analyzer",
    ];
    let (path, mut missing) = match expected_rust_bin(user_data_root) {
        Ok(bin) => {
            let missing = required
                .iter()
                .filter(|name| !is_executable(&bin.join(executable(name))))
                .map(|name| format!("{} at {}", name, bin.join(executable(name)).display()))
                .collect::<Vec<_>>();
            (bin, missing)
        }
        Err(error) => (user_data_root.join("tools/rustup/home/toolchains"), vec![error]),
    };
    if !is_executable(&rustup) {
        missing.push(format!("rustup at {}", rustup.display()));
    }
    ComponentStatus {
        label: "Rust/Cargo",
        ready: missing.is_empty(),
        path,
        missing,
    }
}
