#!/bin/sh
set -eu

target="x86_64-unknown-linux-gnu"
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd || pwd)
steam_root=$(CDPATH= cd -- "$script_dir/.." 2>/dev/null && pwd || printf '%s' "$script_dir/..")

case "${VAPOR_USER_DATA_ROOT:-}" in
    /*) vapor_data_home=$VAPOR_USER_DATA_ROOT ;;
    *)
        case "${XDG_DATA_HOME:-}" in
            /*) vapor_data_home="$XDG_DATA_HOME/vapor" ;;
            *) vapor_data_home="${HOME:?HOME is required to locate Vapor User Data}/.local/share/vapor" ;;
        esac
        ;;
esac

app_root=
if [ -n "${VAPOR_HOME:-}" ] && [ -f "$VAPOR_HOME/Vapor-Home.toml" ]; then
    vapor_home_candidate=$(CDPATH= cd -- "$VAPOR_HOME" 2>/dev/null && pwd || true)
    case "$vapor_home_candidate/" in
        "$steam_root/"*) ;;
        *) app_root=$VAPOR_HOME ;;
    esac
fi

if [ -z "$app_root" ]; then
    active_version_file="$vapor_data_home/apps/vapor/active.version"
    if [ -f "$active_version_file" ]; then
        active_version=
        IFS= read -r active_version <"$active_version_file" || true
        case "$active_version" in
            ""|.|..|.*|*[!0-9A-Za-z.+-]*) active_version= ;;
        esac
        if [ -n "$active_version" ]; then
            active_release="$vapor_data_home/apps/vapor/releases/$active_version"
            if [ -f "$active_release/Vapor-Home.toml" ]; then
                app_root=$active_release
            fi
        fi
    fi
fi

if [ -z "$app_root" ]; then
    if [ -f "$steam_root/Vapor-Home.toml" ]; then
        app_root=$steam_root
    elif [ -n "${HOME:-}" ] && [ -f "$HOME/Vapor/Vapor-Home.toml" ]; then
        app_root=$HOME/Vapor
    fi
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
export VAPOR_USER_DATA_ROOT="$vapor_data_home"
log_dir="$vapor_data_home/logs"
launch_log="$log_dir/launch-wrapper.log"
mkdir -p "$log_dir" 2>/dev/null || true

log() {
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

export VAPOR_HOME="$app_root"
export PATH="$app_root/bin/$target:$app_root/bin:${PATH:-}"
cd "$app_root" 2>/dev/null || true
log "launch_target=$launch_target vapor_home=$app_root steam_root=$steam_root hold=$hold_terminal"

echo "Vapor launch wrapper"
echo "  launch target: $launch_target"
echo "  Vapor Home: $app_root"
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
    play|launcher|studio|ide|chooser)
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
            echo "error: the Vapor command is missing from Vapor Home: $vapor" >&2
            exit 127
        fi
        run_command "$vapor" "$@"
        ;;
    *)
        if [ ! -x "$vapor" ]; then
            echo "error: the Vapor command is missing from Vapor Home: $vapor" >&2
            exit 127
        fi
        run_command "$vapor" "$launch_target" "$@"
        ;;
esac
