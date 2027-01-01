#!/bin/sh
# Vapor managed launcher
set -eu

target="x86_64-unknown-linux-gnu"
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd || pwd)
steam_root=$(CDPATH= cd -- "$script_dir/.." 2>/dev/null && pwd || printf '%s' "$script_dir/..")

vapor_root=${VAPOR_ROOT:-}
valid_vapor_root() {
    root_to_check=$1
    case "$root_to_check" in
        /*) ;;
        *) return 1 ;;
    esac
    [ -d "$root_to_check" ] && [ ! -L "$root_to_check" ] || return 1
    marker="$root_to_check/Vapor-Root.toml"
    [ -f "$marker" ] && [ ! -L "$marker" ] || return 1
    [ -d "$root_to_check/tmp" ] && [ ! -L "$root_to_check/tmp" ] || return 1
    marker_contents=$(cat -- "$marker" 2>/dev/null) || return 1
    [ "$marker_contents" = 'schema = 1

[vapor]
id = "ghf-studios/vapor-root"' ]
}
root_file_valid() {
    candidate=$1
    case "$candidate" in
        "$vapor_root"/*) ;;
        *) return 1 ;;
    esac
    [ -f "$candidate" ] && [ ! -L "$candidate" ]
}
root_directory_chain_valid() {
    candidate=$1
    case "$candidate" in
        "$vapor_root"/*) ;;
        *) return 1 ;;
    esac
    relative=${candidate#"$vapor_root"/}
    current=$vapor_root
    while [ -n "$relative" ]; do
        part=${relative%%/*}
        if [ "$relative" = "$part" ]; then relative=; else relative=${relative#*/}; fi
        current=$current/$part
        if [ -e "$current" ] || [ -L "$current" ]; then
            [ -d "$current" ] && [ ! -L "$current" ] || return 1
        else
            return 0
        fi
    done
}
if [ -n "$vapor_root" ]; then
    valid_vapor_root "$vapor_root" || vapor_root=
fi
if [ -z "$vapor_root" ] && [ -z "${VAPOR_ROOT:-}" ]; then
    candidate=$script_dir
    while [ -n "$candidate" ] && [ "$candidate" != "/" ]; do
        if valid_vapor_root "$candidate"; then
            vapor_root=$candidate
            break
        fi
        parent=$(dirname -- "$candidate")
        [ "$parent" = "$candidate" ] && break
        candidate=$parent
    done
fi
case "$vapor_root" in
    /*) ;;
    *)
        launch_target=${1:-shell}
        if [ "$#" -gt 0 ]; then shift; fi
        if [ "$launch_target" = "installer" ] || [ "$launch_target" = "vapor-installer" ]; then
            bootstrap_installer="$steam_root/bin/$target/vapor-installer"
            if [ -x "$bootstrap_installer" ]; then
                if [ "$#" -eq 0 ]; then set -- install; fi
                exec "$bootstrap_installer" "$@"
            fi
        fi
        bootstrap_entrypoint="$steam_root/bin/$target/vapor-entrypoint"
        if [ -x "$bootstrap_entrypoint" ]; then
            exec "$bootstrap_entrypoint" chooser
        fi
        echo "error: no Vapor root is selected; choose a root during setup or set VAPOR_ROOT" >&2
        exit 1
        ;;
esac
while [ "$vapor_root" != "/" ] && [ "${vapor_root%/}" != "$vapor_root" ]; do
    vapor_root=${vapor_root%/}
done
vapor_data_home=$vapor_root
export TMPDIR="$vapor_root/tmp" TEMP="$vapor_root/tmp" TMP="$vapor_root/tmp"

app_root=
active_version_file="$vapor_data_home/apps/vapor/active.version"
if [ -e "$active_version_file" ] || [ -L "$active_version_file" ]; then
    root_directory_chain_valid "$(dirname -- "$active_version_file")" \
        && root_file_valid "$active_version_file" || {
        echo "error: selected Vapor active-version path escapes the root or contains a symlink" >&2
        exit 1
    }
    active_version=
    IFS= read -r active_version <"$active_version_file" || true
    case "$active_version" in
        ""|.|..|.*|*[!0-9A-Za-z.+-]*)
            echo "error: selected Vapor active-version file is malformed" >&2
            exit 1
            ;;
    esac
    active_release="$vapor_data_home/apps/vapor/releases/$active_version"
    root_directory_chain_valid "$active_release" \
        && root_file_valid "$active_release/Vapor-Home.toml" || {
        echo "error: selected Vapor release escapes the root or contains a symlink" >&2
        exit 1
    }
    app_root=$active_release
    root_directory_chain_valid "$app_root/bin/$target" || {
        echo "error: selected Vapor binary path escapes the root or contains a symlink" >&2
        exit 1
    }
fi

steam_entrypoint="$steam_root/bin/$target/vapor-entrypoint"
if [ -x "$steam_entrypoint" ]; then
    entrypoint=$steam_entrypoint
else
    entrypoint="${app_root:-}/bin/$target/vapor-entrypoint"
fi

if [ -z "$app_root" ]; then
    message="Vapor is not installed for this user. Download Vapor from https://vapor.ghf-studios.site/ and then launch this app again."
    if [ -x "$entrypoint" ]; then
        "$entrypoint" chooser
        exit $?
    fi
    for program in zenity kdialog; do
        if command -v "$program" >/dev/null 2>&1; then
            if [ "$program" = zenity ]; then
                "$program" --error --title "Vapor is not installed" --text "$message" || true
            else
                "$program" --title "Vapor is not installed" --error "$message" || true
            fi
            exit 1
        fi
    done
    printf 'error: %s\n' "$message" >&2
    exit 1
fi

vapor="$app_root/bin/$target/vapor"
installer="$app_root/bin/$target/vapor-installer"
entrypoint="$app_root/bin/$target/vapor-entrypoint"
for executable in "$vapor" "$installer" "$entrypoint"; do
    if [ -e "$executable" ] || [ -L "$executable" ]; then
        root_file_valid "$executable" || {
            echo "error: selected Vapor executable escapes the root or is a symlink: $executable" >&2
            exit 1
        }
    fi
done
export VAPOR_ROOT="$vapor_root"
log_dir="$vapor_data_home/logs"
launch_log="$log_dir/launch-wrapper.log"
root_directory_chain_valid "$log_dir" || {
    echo "error: selected Vapor logs path escapes the root or contains a symlink" >&2
    exit 1
}
mkdir -p "$log_dir" 2>/dev/null || true
if [ -e "$launch_log" ] || [ -L "$launch_log" ]; then
    root_file_valid "$launch_log" || {
        echo "error: selected Vapor launch log escapes the root or is a symlink" >&2
        exit 1
    }
fi

log() {
    if [ -e "$launch_log" ] || [ -L "$launch_log" ]; then
        root_file_valid "$launch_log" || return 0
    fi
    timestamp=$(date '+%Y-%m-%dT%H:%M:%S%z' 2>/dev/null || date 2>/dev/null || echo "unknown-time")
    printf '%s vapor-launch[%s]: %s\n' "$timestamp" "$$" "$*" >>"$launch_log" 2>/dev/null || true
}

run_command() {
    command_label=${1:-"<command>"}
    set +e
    "$@"
    status=$?
    set -e
    log "command exited with status $status: $command_label"
    if [ "$hold_terminal" = "1" ]; then
        echo
        echo "Vapor exited with status $status."
        echo "Log: $launch_log"
        echo "Starting an interactive shell. Close this window when you are done."
        log "keeping terminal open after command status $status"
        exec "${SHELL:-/bin/sh}" -i
    fi
    exit "$status"
}

hold_terminal=0
if [ "${1:-}" = "--hold" ]; then
    hold_terminal=1
    shift
fi

launch_target=${1:-shell}
if [ "$#" -gt 0 ]; then
    shift
fi

export VAPOR_INSTALL_ROOT="$app_root"
export PATH="$app_root/bin/$target:$app_root/bin:${PATH:-}"
cd "$app_root" 2>/dev/null || true
log "launch_target=$launch_target app_root=$app_root steam_root=$steam_root hold=$hold_terminal"

echo "Vapor launch wrapper"
echo "  launch target: $launch_target"
echo "  Vapor app release: $app_root"
echo "  log: $launch_log"
echo

case "$launch_target" in
    installer|vapor-installer)
        if [ ! -x "$installer" ]; then
            echo "error: expected Vapor Installer executable is missing"
            echo "  target:  $target"
            echo "  checked: $installer"
            echo
            echo "This Steam install is missing the platform installer for this launch option."
            echo "Update or reinstall the app on the selected Steam branch, then try again."
            exit 127
        fi
        if [ "$#" -eq 0 ]; then
            run_command "$installer" install
        fi
        run_command "$installer" "$@"
        ;;
    ide)
        case "${1:-}" in
            status|repair|sync|run)
                run_command "$vapor" "$launch_target" "$@"
                ;;
            *)
                if [ ! -x "$entrypoint" ]; then
                    echo "error: the Vapor launch helper is missing: $entrypoint" >&2
                    exit 127
                fi
                run_command "$entrypoint" "$launch_target" "$@"
                ;;
        esac
        ;;
    play|launcher|studio|chooser)
        if [ ! -x "$entrypoint" ]; then
            echo "error: the Vapor launch helper is missing: $entrypoint" >&2
            exit 127
        fi
        run_command "$entrypoint" "$launch_target" "$@"
        ;;
esac

if [ ! -x "$vapor" ]; then
    echo "error: expected Vapor executable is missing"
    echo "  target:  $target"
    echo "  checked: $vapor"
    echo
    echo "This Steam install is missing the platform binary for this launch option."
    echo "Update or reinstall the app on the selected Steam branch, then try again."
    exit 127
fi

case "$launch_target" in
    shell|vapor-shell)
        if [ ! -x "$vapor" ]; then
            echo "error: the Vapor command is missing from Vapor app release: $vapor" >&2
            exit 127
        fi
        run_command "$vapor" "$@"
        ;;
    *)
        if [ ! -x "$vapor" ]; then
            echo "error: the Vapor command is missing from Vapor app release: $vapor" >&2
            exit 127
        fi
        run_command "$vapor" "$launch_target" "$@"
        ;;
esac
