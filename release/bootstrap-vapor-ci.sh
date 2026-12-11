#!/usr/bin/env bash
set -euo pipefail

# Break the first-release cycle with source-built Vapor entrypoints. This is a
# small bootstrap only; Vapor owns toolchain provisioning, source sync, builds,
# and staging after this script returns.

source_root="${1:?usage: bootstrap-vapor-ci.sh CLIENT_SOURCE_ROOT}"
if command -v cygpath >/dev/null 2>&1; then
  source_root="$(cygpath -u "$source_root")"
  runner_temp="$(cygpath -u "${RUNNER_TEMP:?RUNNER_TEMP is required}")"
else
  runner_temp="${RUNNER_TEMP:?RUNNER_TEMP is required}"
fi

[[ -f "$source_root/Vapor-CLI/Cargo.toml" ]]
[[ -f "$source_root/Vapor-Installer/Cargo.toml" ]]
[[ -f "$source_root/Vapor/crates/vapor_product_layout/Cargo.toml" ]]
case "${VAPOR_BOOTSTRAP_BASE_VERSION:-}" in
  0.5.0-pre-alpha-*) ;;
  *) echo "Unsupported bootstrap version: ${VAPOR_BOOTSTRAP_BASE_VERSION:-unset}" >&2; exit 1 ;;
esac
rust_toolchain="${VAPOR_BOOTSTRAP_RUST_TOOLCHAIN:-1.97.0}"
host_target="$(rustup run "$rust_toolchain" rustc -vV | sed -n 's/^host: //p')"
[[ "$host_target" =~ ^[A-Za-z0-9_-]+$ ]]

root="${VAPOR_CI_USER_DATA_ROOT:-$runner_temp/vapor-root}"
home="$root/apps/vapor/releases/ci-bootstrap"
bin="$home/bin/$host_target"
target_dir="$runner_temp/vapor-bootstrap-target"
if [[ -e "$root" && ( ! -d "$root" || -n "$(ls -A "$root")" ) ]]; then
  echo "Refusing to initialize a non-empty Vapor root: $root" >&2
  exit 1
fi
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

export VAPOR_HOME="$home"
export VAPOR_USER_DATA_ROOT="$root"
unset VAPOR_ROOT || true
"$bin/vapor-installer$suffix" superworkspace create --path "$root" --app-root "$home"

if command -v cygpath >/dev/null 2>&1; then
  root_value="$(cygpath -w "$root")"
  home_value="$(cygpath -w "$home")"
  bin_path="$(cygpath -w "$bin")"
else
  root_value="$root"
  home_value="$home"
  bin_path="$bin"
fi
{
  printf 'VAPOR_USER_DATA_ROOT=%s\n' "$root_value"
  printf 'VAPOR_HOME=%s\n' "$home_value"
  printf 'VAPOR_RELEASE_CLI=%s\n' "$bin/vapor$suffix"
  printf 'VAPOR_RELEASE_INSTALLER=%s\n' "$bin/vapor-installer$suffix"
  printf 'VAPOR_BOOTSTRAP_VERSION=%s\n' "$VAPOR_BOOTSTRAP_BASE_VERSION"
} >> "$GITHUB_ENV"
printf '%s\n' "$bin_path" >> "$GITHUB_PATH"
printf 'version=%s\n' "$VAPOR_BOOTSTRAP_BASE_VERSION" >> "$GITHUB_OUTPUT"
printf 'Bootstrapped Vapor CLI and Installer from source %s using Rust %s (%s).\n' "$(git -C "$source_root" rev-parse HEAD)" "$rust_toolchain" "$host_target"
