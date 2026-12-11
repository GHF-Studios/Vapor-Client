#!/usr/bin/env bash
set -euo pipefail

# Temporary source bootstrap: the first release cannot depend on Vapor's own
# unpublished stable download feed. Compile only the two Vapor entrypoints,
# then hand dependency setup, source management, builds, and staging to Vapor.

source_root="${1:?usage: bootstrap-vapor-ci.sh CLIENT_SOURCE_ROOT}"
if command -v cygpath >/dev/null 2>&1; then
  if [[ "$source_root" =~ ^[A-Za-z]:[\\/].* ]]; then
    source_root="$(cygpath -u "$source_root")"
  fi
  runner_temp="$(cygpath -u "${RUNNER_TEMP:?RUNNER_TEMP is required}")"
  root_windows="$(cygpath -w "$runner_temp/vapor-root")"
else
  runner_temp="${RUNNER_TEMP:?RUNNER_TEMP is required}"
  root_windows="$runner_temp/vapor-root"
fi

[[ -f "$source_root/Vapor-CLI/Cargo.toml" ]]
[[ -f "$source_root/Vapor-Installer/Cargo.toml" ]]
[[ -f "$source_root/Vapor/crates/vapor_product_layout/Cargo.toml" ]]
[[ "${VAPOR_BOOTSTRAP_BASE_VERSION:-}" =~ ^0\.5\.0-pre-alpha-(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]]

rust_toolchain="${VAPOR_BOOTSTRAP_RUST_TOOLCHAIN:-1.97.0}"
host_target="$(rustup run "$rust_toolchain" rustc -vV | sed -n 's/^host: //p')"
[[ "$host_target" =~ ^[A-Za-z0-9_-]+$ ]]

root="$runner_temp/vapor-root"
home="$root/apps/vapor/releases/ci-bootstrap"
bin="$home/bin/$host_target"
target_dir="$runner_temp/vapor-bootstrap-target"
[[ ! -e "$root" ]] || { echo "Refusing to reuse a bootstrap root: $root" >&2; exit 1; }
mkdir -p "$bin" "$target_dir"
printf 'schema = 1\n\n[vapor]\nid = "ghf-studios/vapor-root"\n' > "$root/Vapor-Root.toml"
printf 'schema = 1\n\n[vapor]\nid = "ghf-studios/vapor"\n' > "$home/Vapor-Home.toml"

export CARGO_TARGET_DIR="$target_dir"
cargo +"$rust_toolchain" build --locked --release --manifest-path "$source_root/Vapor-CLI/Cargo.toml" -p vapor_cli --bin vapor
cargo +"$rust_toolchain" build --locked --release --manifest-path "$source_root/Vapor-Installer/Cargo.toml" -p vapor_installer --bin vapor-installer

suffix=""
if [[ "$host_target" == *windows* ]]; then suffix=".exe"; fi
install -m 0755 "$target_dir/release/vapor$suffix" "$bin/vapor$suffix"
install -m 0755 "$target_dir/release/vapor-installer$suffix" "$bin/vapor-installer$suffix"

if command -v cygpath >/dev/null 2>&1; then
  root_value="$root_windows"
  home_value="$(cygpath -w "$home")"
  bin_path="$(cygpath -w "$bin")"
  vapor_cli="$bin/vapor.exe"
else
  root_value="$root"
  home_value="$home"
  bin_path="$bin"
  vapor_cli="$bin/vapor"
fi
{
  printf 'VAPOR_ROOT=%s\n' "$root_value"
  printf 'VAPOR_HOME=%s\n' "$home_value"
  printf 'VAPOR_RELEASE_CLI=%s\n' "$vapor_cli"
  printf 'VAPOR_BOOTSTRAP_VERSION=%s\n' "$VAPOR_BOOTSTRAP_BASE_VERSION"
} >> "$GITHUB_ENV"
printf '%s\n' "$bin_path" >> "$GITHUB_PATH"
printf 'version=%s\n' "$VAPOR_BOOTSTRAP_BASE_VERSION" >> "$GITHUB_OUTPUT"
printf 'Bootstrapped Vapor CLI and Installer from source %s using Rust %s (%s).\n' \
  "$(git -C "$source_root" rev-parse HEAD)" "$rust_toolchain" "$host_target"
