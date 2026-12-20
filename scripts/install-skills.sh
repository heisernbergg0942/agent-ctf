#!/usr/bin/env bash
# install-skills.sh — vendor external CTF skill packs into ./.opencode/skills/
#
# Sources:
#   ljagiello/ctf-skills             (skills at repo root)
#   NUSGreyhats/ctf-agent-workstation (skills under skills/)
#
# Guarantees:
#   * Never modifies or deletes a skill that this installer does not own.
#     Ownership is tracked in .opencode/skills/.install-manifest.tsv.
#   * Name collisions are resolved by prefixing the target directory with the
#     source slug (e.g. ctf-crypto -> ljagiello-ctf-crypto) instead of
#     overwriting whatever is already there.
#   * Hardcoded /home/kali paths in newly copied skills are rewritten to this
#     repository root.
#   * Pre-existing skill directories are hashed before and after the run; the
#     script fails loudly if any of them changed.
#
# Usage:
#   scripts/install-skills.sh [options]
#
# Options:
#   -n, --dry-run             show what would happen, copy nothing
#   -o, --on-collision MODE   prefix (default) | skip | fail
#       --no-update           keep already-installed (owned) skills as-is
#       --offline             use the cache, never touch the network
#       --source SLUG         only install this source (repeatable)
#       --cache-dir DIR       clone cache (default: $XDG_CACHE_HOME/ctf-repo-skills)
#       --dest DIR            skills destination (default: <repo>/.opencode/skills)
#   -v, --verbose
#   -h, --help

set -euo pipefail

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(dirname "$SCRIPT_PATH")"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

DEST="$REPO_ROOT/.opencode/skills"
CACHE_DIR="${CTF_SKILLS_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/ctf-repo-skills}"
MANIFEST_NAME=".install-manifest.tsv"
ON_COLLISION="prefix"
DO_UPDATE=1
DRY_RUN=0
OFFLINE=0
VERBOSE=0
SELECTED=()

# slug|clone-url|subdirectory holding skills
SOURCES=(
  "ljagiello|https://github.com/ljagiello/ctf-skills.git|."
  "nusgreyhats|https://github.com/NUSGreyhats/ctf-agent-workstation.git|skills"
)

log()  { printf '%s\n' "$*"; }
warn() { printf 'WARN: %s\n' "$*" >&2; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
vlog() { [ "$VERBOSE" -eq 1 ] && printf '  . %s\n' "$*" || true; }

usage() {
  sed -n '2,33p' "$SCRIPT_PATH" | sed 's/^# \{0,1\}//'
  exit 0
}

while [ $# -gt 0 ]; do
  case "$1" in
    -n|--dry-run)      DRY_RUN=1 ;;
    -o|--on-collision) ON_COLLISION="${2:-}"; shift ;;
    --no-update)       DO_UPDATE=0 ;;
    --offline)         OFFLINE=1 ;;
    --source)          SELECTED+=("${2:-}"); shift ;;
    --cache-dir)       CACHE_DIR="${2:-}"; shift ;;
    --dest)            DEST="${2:-}"; shift ;;
    -v|--verbose)      VERBOSE=1 ;;
    -h|--help)         usage ;;
    *)                 die "unknown argument: $1 (try --help)" ;;
  esac
  shift
done

case "$ON_COLLISION" in
  prefix|skip|fail) ;;
  *) die "--on-collision must be one of: prefix, skip, fail" ;;
esac

[ -d "$DEST" ] || die "skills destination does not exist: $DEST"
MANIFEST="$DEST/$MANIFEST_NAME"

command -v git >/dev/null || die "git not found"
command -v find >/dev/null || die "find not found"

# ---------------------------------------------------------------- ownership --
# manifest lines: <dir>\t<slug>\t<upstream-rel-path>\t<commit>\t<installed-at>
manifest_lookup() { # name -> "slug\tpath" or empty
  [ -f "$MANIFEST" ] || return 0
  awk -F'\t' -v n="$1" '$1==n {print $2 "\t" $3; exit}' "$MANIFEST"
}

is_owned() { # name slug upstream_rel
  local entry
  entry="$(manifest_lookup "$1")"
  [ -n "$entry" ] || return 1
  [ "$entry" = "$2"$'\t'"$3" ]
}

manifest_put() { # name slug rel commit
  local tmp
  tmp="$(mktemp "${MANIFEST}.XXXXXX")"
  if [ -f "$MANIFEST" ]; then
    awk -F'\t' -v n="$1" '$1!=n' "$MANIFEST" > "$tmp"
  fi
  printf '%s\t%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$tmp"
  sort -o "$tmp" "$tmp"
  mv "$tmp" "$MANIFEST"
}

# ------------------------------------------------------------------ helpers --
read_skill_name() { # dir -> skill name from frontmatter, else basename
  local dir="$1" name
  name="$(awk '
    NR==1 && $0 !~ /^---[[:space:]]*$/ { exit }
    NR>1  && $0 ~  /^---[[:space:]]*$/ { exit }
    /^name:[[:space:]]*/ {
      sub(/^name:[[:space:]]*/, "")
      sub(/[[:space:]]+#.*$/, "")
      gsub(/^[[:space:]]+|[[:space:]]+$/, "")
      gsub(/^"|"$/, "")
      print
      exit
    }
  ' "$dir/SKILL.md")"
  [ -n "$name" ] || name="$(basename "$dir")"
  printf '%s\n' "$name"
}

hash_dir() { # dir -> sha256 over sorted file hashes
  [ -d "$1" ] || { printf 'missing\n'; return; }
  find -P "$1" -type f -print0 \
    | sort -z \
    | xargs -0 -r sha256sum \
    | sha256sum \
    | cut -d' ' -f1
}

fix_paths() { # dir -> number of files rewritten
  local dir="$1" count=0 f
  while IFS= read -r -d '' f; do
    grep -qI --binary-files=without-match '/home/kali' "$f" 2>/dev/null || continue
    sed -i \
      -e "s|/home/kali/Documents/CTF-SanBox|$REPO_ROOT|g" \
      -e "s|/home/kali|$REPO_ROOT|g" \
      "$f"
    count=$((count + 1))
  done < <(find -P "$dir" -type f -print0)
  printf '%s\n' "$count"
}

source_spec() { # slug -> "url\tsubdir"
  local spec
  for spec in "${SOURCES[@]}"; do
    [ "${spec%%|*}" = "$1" ] || continue
    local rest="${spec#*|}"
    printf '%s\t%s\n' "${rest%%|*}" "${rest#*|}"
    return 0
  done
  return 1
}

sync_source() { # slug -> prints "dir\tcommit"
  local slug="$1" url sub dir commit
  IFS=$'\t' read -r url sub <<< "$(source_spec "$slug")" || die "unknown source: $slug"
  dir="$CACHE_DIR/$slug"

  if [ -d "$dir/.git" ]; then
    if [ "$OFFLINE" -eq 0 ]; then
      vlog "updating cache $dir"
      git -C "$dir" fetch --depth 1 -q origin
      git -C "$dir" reset --hard -q FETCH_HEAD
    fi
  else
    [ "$OFFLINE" -eq 0 ] || die "--offline set but no cached clone at $dir"
    vlog "cloning $url -> $dir"
    mkdir -p "$CACHE_DIR"
    git clone --depth 1 -q "$url" "$dir"
  fi

  commit="$(git -C "$dir" rev-parse --short HEAD)"
  printf '%s\t%s\n' "$dir" "$commit"
}

# ------------------------------------------------------- untouched baseline --
declare -A BEFORE=()
BASELINE_DIRS=()

snapshot_existing() {
  local skill_md d
  while IFS= read -r -d '' skill_md; do
    d="$(dirname "$skill_md")"
    d="${d#"$DEST"/}"
    # only top-level skill dirs, and never follow symlinks
    case "$d" in */*) continue ;; esac
    [ -L "$DEST/$d" ] && continue
    BEFORE["$d"]="$(hash_dir "$DEST/$d")"
    BASELINE_DIRS+=("$d")
  done < <(find -P "$DEST" -mindepth 1 -maxdepth 2 -name SKILL.md -print0 | sort -z)
}

verify_untouched() { # args: names installed/updated this run
  local installed=" $* " name changed=0
  for name in "${BASELINE_DIRS[@]}"; do
    case "$installed" in *" $name "*) continue ;; esac
    if [ "$(hash_dir "$DEST/$name")" != "${BEFORE[$name]}" ]; then
      warn "pre-existing skill was modified: $name"
      changed=1
    fi
  done
  return "$changed"
}

# -------------------------------------------------------------------- main --
[ "${#SELECTED[@]}" -gt 0 ] || SELECTED=(ljagiello nusgreyhats)

log "repo root : $REPO_ROOT"
log "skills dir: $DEST"
log "cache     : $CACHE_DIR"
log "collision : $ON_COLLISION$([ "$DO_UPDATE" -eq 1 ] || printf ' (no-update)')$([ "$DRY_RUN" -eq 1 ] && printf ' (dry-run)')"
log ""

snapshot_existing

INSTALLED=()   # "name<TAB>action<TAB>source"
for slug in "${SELECTED[@]}"; do
  IFS=$'\t' read -r src_dir commit <<< "$(sync_source "$slug")"
  IFS=$'\t' read -r _ sub <<< "$(source_spec "$slug")"
  log "source $slug @ $commit"

  found=0
  while IFS= read -r -d '' skill_md; do
    found=$((found + 1))
    src="${skill_md%/SKILL.md}"
    rel="${src#"$src_dir"/}"
    name="$(read_skill_name "$src")"

    if ! [[ "$name" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then
      warn "skipping invalid skill name '$name' ($rel)"
      continue
    fi

    target="$name"
    action="new"

    if [ -e "$DEST/$target" ] || [ -L "$DEST/$target" ]; then
      if is_owned "$target" "$slug" "$rel"; then
        if [ "$DO_UPDATE" -eq 1 ]; then
          action="updated"
        else
          log "  = $target (owned, kept: --no-update)"
          INSTALLED+=("$target"$'\t'"kept"$'\t'"$slug")
          continue
        fi
      else
        case "$ON_COLLISION" in
          fail) die "collision on '$target' (from $slug:$rel); use --on-collision prefix|skip" ;;
          skip) log "  ! $target exists, skipped (from $slug:$rel)"; INSTALLED+=("$target"$'\t'"skipped"$'\t'"$slug"); continue ;;
          prefix)
            target="$slug-$name"
            action="new (prefixed)"
            if [ -e "$DEST/$target" ] || [ -L "$DEST/$target" ]; then
              if is_owned "$target" "$slug" "$rel"; then
                [ "$DO_UPDATE" -eq 1 ] && action="updated (prefixed)" || {
                  log "  = $target (owned, kept: --no-update)"
                  INSTALLED+=("$target"$'\t'"kept"$'\t'"$slug"); continue; }
              else
                warn "'$target' also exists and is not owned by $slug; skipping $rel"
                INSTALLED+=("$target"$'\t'"skipped"$'\t'"$slug")
                continue
              fi
            fi
            ;;
        esac
      fi
    fi

    if [ "$DRY_RUN" -eq 1 ]; then
      log "  + $target <- $slug:$rel ($action)"
      INSTALLED+=("$target"$'\t'"dry-run"$'\t'"$slug")
      continue
    fi

    [ -L "$DEST/$target" ] && { warn "refusing to replace symlink $DEST/$target"; continue; }
    rm -rf "${DEST:?}/${target:?}"
    mkdir -p "$DEST/$target"
    cp -a "$src/." "$DEST/$target/"
    rm -rf "$DEST/$target/.git"

    fixed="$(fix_paths "$DEST/$target")"
    manifest_put "$target" "$slug" "$rel" "$commit"

    msg="  + $target <- $slug:$rel ($action)"
    [ "$fixed" -gt 0 ] && msg="$msg [rewrote /home/kali in $fixed file(s)]"
    log "$msg"
    INSTALLED+=("$target"$'\t'"$action"$'\t'"$slug")
  done < <(find -P "$src_dir/$sub" -name SKILL.md -not -path '*/.git/*' -not -path '*/node_modules/*' -print0 | sort -z)

  [ "$found" -gt 0 ] || warn "no SKILL.md found for source $slug under $src_dir/$sub"
  log ""
done

# ------------------------------------------------------------------ report --
printf '%-28s %-8s %s\n' "SKILL DIR" "STATUS" "SOURCE"
printf '%-28s %-8s %s\n' "----------------------------" "--------" "------"
for row in "${INSTALLED[@]}"; do
  IFS=$'\t' read -r n a s <<< "$row"
  printf '%-28s %-8s %s\n' "$n" "$a" "$s"
done

if [ "$DRY_RUN" -eq 0 ]; then
  names=()
  for row in "${INSTALLED[@]}"; do
    IFS=$'\t' read -r n a _ <<< "$row"
    [ "$a" = "skipped" ] || [ "$a" = "kept" ] || names+=("$n")
  done
  if ! verify_untouched "${names[@]:-}"; then
    die "existing skills changed during install — inspect git status"
  fi
  log ""
  log "pre-existing skills verified untouched: ${#BASELINE_DIRS[@]}"
fi

log ""
if [ -f "$DEST/solve-challenge/SKILL.md" ]; then
  log "OK: solve-challenge present at .opencode/skills/solve-challenge/SKILL.md"
else
  die "solve-challenge missing from $DEST"
fi
