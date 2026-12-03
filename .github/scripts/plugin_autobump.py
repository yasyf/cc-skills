# /// script
# requires-python = ">=3.13"
# ///
"""Auto-bump a plugin's patch version when its content drifts from the last
version change, and tag the bump commit `<name>--v<version>`. The installed-plugin
cache only re-pulls on a version move, so content shipped without a bump goes
stale on every consumer. The bump commit also pins the plugin's marketplace
entry to that tag, so Claude Code installs the tagged tree rather than whatever
the default branch holds when it copies, and carries the version into the
plugin's Cursor manifest and Cursor marketplace entry, where they exist. A
version bumped by hand has no drift but no tag either, so it gets the same tag
and pin with no bump. Guarded plugins
(binary-pinned) get a drift warning instead of a bump. A plugin in lockstep with
a binary it builds and pins waits, unbumped, while a commit newer than the pinned
build changes both the binary's source and the rest of the plugin; the run its
pin commit starts bumps it.
A newer pin since the last bump still ships when AUTOBUMP_LOCKSTEP_CHECK passes on
the tree at HEAD, so a steady stream of such commits cannot starve the pin.
A plugin whose AUTOBUMP_RELEASE_CHECK command fails on the tree at HEAD is neither
bumped, tagged nor pinned, and the run fails, so no installer ever sees that tree.

Env contract:
  AUTOBUMP_DRY_RUN   "true"/"false" — plan only, never write/commit/push
  AUTOBUMP_GUARD     space-separated plugin `name` values to warn (not bump)
  AUTOBUMP_EXCLUDES  newline-separated repo-relative pathspecs to ignore
  AUTOBUMP_STRICT    "true"/"false" — guarded drift becomes an error + exit 1
  AUTOBUMP_LOCKSTEP  newline-separated `<descriptor> <source dir>` pairs: a binrun
                     descriptor whose release tag names the commit it was built
                     from, and the directory that binary is built from
  AUTOBUMP_LOCKSTEP_CHECK  command that exits 0 when the plugin at HEAD asks nothing
                     the pinned binary lacks; run only when a newer pin would wait
  AUTOBUMP_BATCH_SECONDS  a drifted plugin whose last release is younger than this waits,
                     so one release carries every commit of the window; 0 or unset bumps at once
  AUTOBUMP_RELEASE_CHECK  newline-separated `<plugin root> <command>` pairs: a command
                     that exits 0 when the plugin's tree at HEAD may be released
  AUTOBUMP_FORCE     "1" to allow mutation outside CI (deliberate local use)
  GITHUB_ACTIONS     "true" in CI; mutation needs this or AUTOBUMP_FORCE
  GITHUB_STEP_SUMMARY  optional path to append the summary table
  GITHUB_REF_NAME    push branch (default "main")
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

BOT_NAME = "github-actions[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
ROOT_EXCLUDES = (".claude-plugin", ".cursor-plugin", ".github", ".claude", ".gitignore")
MARKETPLACE = Path(".claude-plugin") / "marketplace.json"
CURSOR_MARKETPLACE = Path(".cursor-plugin") / "marketplace.json"


def _git(repo: Path, *args: str, text: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=text, encoding="utf-8" if text else None
    )


def _git_out(repo: Path, *args: str) -> str:
    proc = _git(repo, *args)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def discover_manifests(repo: Path) -> list[str]:
    proc = _git(repo, "ls-files", "-z", "--", "*/.claude-plugin/plugin.json", ".claude-plugin/plugin.json", text=False)
    return [p.decode() for p in proc.stdout.split(b"\0") if p]


def plugin_root(manifest: str) -> str:
    parent = str(Path(manifest).parent.parent)
    return "." if parent in ("", ".") else parent


def manifest_raw_at(repo: Path, ref: str, manifest: str) -> str | None:
    proc = _git(repo, "show", f"{ref}:{manifest}")
    return proc.stdout if proc.returncode == 0 else None


def manifest_json_at(repo: Path, ref: str, manifest: str) -> dict | None:
    raw = manifest_raw_at(repo, ref, manifest)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def version_at(repo: Path, ref: str, manifest: str) -> str | None:
    data = manifest_json_at(repo, ref, manifest)
    return data.get("version") if data else None


def first_parent(repo: Path, sha: str) -> str | None:
    parts = _git_out(repo, "rev-list", "--parents", "-n", "1", sha).split()
    return parts[1] if len(parts) > 1 else None


def find_baseline(repo: Path, manifest: str) -> str:
    """Newest first-parent commit whose top-level version value differs from its
    first parent's (file-absent counts as different). No version change ever ⇒
    the manifest's creation commit."""
    shas = _git_out(repo, "log", "--first-parent", "--format=%H", "HEAD", "--", manifest).split()
    for sha in shas:
        parent = first_parent(repo, sha)
        v_parent = version_at(repo, parent, manifest) if parent else None
        if version_at(repo, sha, manifest) != v_parent:
            return sha
    return shas[-1]


def _strip_version(data: dict) -> dict:
    out = dict(data)
    out.pop("version", None)
    return out


def tree_drift(repo: Path, baseline: str, root: str, excludes: list[str], nested_roots: list[str]) -> bool:
    prefix = "" if root == "." else f"{root}/"
    pathspecs = ["." if root == "." else root]
    pathspecs += [f":(exclude){prefix}{name}" for name in ROOT_EXCLUDES]
    pathspecs += [f":(exclude){e}" for e in excludes]
    pathspecs += [f":(exclude){nested}" for nested in nested_roots]  # a nested plugin's drift is its own
    rc = _git(repo, "diff", "--quiet", baseline, "HEAD", "--", *pathspecs).returncode
    if rc not in (0, 1):
        raise RuntimeError(f"git diff --quiet exited {rc} for {root}")
    return rc == 1


def structural_drift(repo: Path, baseline: str, manifest: str, head: dict) -> bool:
    base = manifest_json_at(repo, baseline, manifest)
    return base is None or _strip_version(base) != _strip_version(head)


def bump_patch(version: str) -> str:
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    if not m:
        raise ValueError(f"non-semver version {version!r}")
    major, minor, patch = m.groups()
    return f"{major}.{minor}.{int(patch) + 1}"


def bump_manifest_text(raw: str, old: str, new: str) -> str:
    """Surgical: rewrite only the first (top-level) `"version"` key on the raw
    text — json.dumps would reflow inline objects, and a nested dependency
    `"version"` must stay untouched."""
    pattern = r'("version"\s*:\s*")' + re.escape(old) + r'(")'
    out, n = re.subn(pattern, lambda m: m.group(1) + new + m.group(2), raw, count=1)
    assert n == 1, f"expected one version match for {old!r}, got {n}"
    parsed = json.loads(out)
    assert parsed["version"] == new, "top-level version unchanged after edit (wrong key matched?)"
    assert _strip_version(json.loads(raw)) == _strip_version(parsed), "edit altered fields beyond the top-level version"
    return out


@dataclass
class Result:
    name: str
    root: str
    manifest: str
    version: str | None
    baseline: str | None
    verdict: str  # clean | exempt | bump | publish | guarded | waiting | error
    new_version: str | None = None
    message: str | None = None
    new_text: str | None = None


def has_version_tag(repo: Path, name: str, version: str) -> bool:
    return bool(_git_out(repo, "tag", "--list", f"{name}--v{version}").strip())


def _nested_roots(root: str, roots: list[str]) -> list[str]:
    """Other plugin roots that lie inside `root` — their drift is theirs, not ours."""
    return [r for r in roots if r != root and (root == "." or r.startswith(f"{root}/"))]


def release_commit(repo: Path, descriptor: str) -> str:
    data = json.loads(_git_out(repo, "show", f"HEAD:{descriptor}").partition("\n")[2])
    (tag,) = {provider["tag"] for platform in data["platforms"].values() for provider in platform["providers"]}
    return _git_out(repo, "rev-list", "-n", "1", tag).strip()


def pin_serves_head(repo: Path, descriptor: str, baseline: str) -> bool:
    check = os.environ.get("AUTOBUMP_LOCKSTEP_CHECK", "")
    if not check or not _git_out(repo, "log", "--format=%H", f"{baseline}..HEAD", "--", descriptor).strip():
        return False
    return subprocess.run(shlex.split(check), cwd=repo).returncode == 0


def wait_reason(repo: Path, root: str, lockstep: tuple[tuple[str, str], ...], baseline: str) -> str | None:
    prefix = "" if root == "." else f"{root}/"
    for descriptor, source in lockstep:
        if not descriptor.startswith(prefix):
            continue
        built = release_commit(repo, descriptor)
        for sha in _git_out(repo, "log", "--format=%H", f"{built}..HEAD", "--", source).split():
            changed = _git_out(repo, "show", "--format=", "--name-only", sha, "--", root).split()
            if any(not path.startswith(f"{source}/") for path in changed):
                if pin_serves_head(repo, descriptor, baseline):
                    break
                return f"{sha[:7]} changes {source} and the rest of the plugin after {built[:7]}, the build {descriptor} pins"
    return None


def batch_reason(repo: Path, baseline: str) -> str | None:
    window = int(os.environ.get("AUTOBUMP_BATCH_SECONDS") or 0)
    released = int(_git_out(repo, "show", "-s", "--format=%ct", baseline).strip())
    if (left := released + window - int(time.time())) > 0:
        return f"its last release {baseline[:7]} is under {window // 60} minutes old, so this drift ships with the next run past {time.strftime("%H:%M UTC", time.gmtime(released + window))}, {left} seconds from now"
    return None


def release_check_failure(repo: Path, root: str) -> str | None:
    checks = dict(line.split(maxsplit=1) for line in os.environ.get("AUTOBUMP_RELEASE_CHECK", "").splitlines() if line.strip())
    if not (command := checks.get(root)):
        return None
    code = subprocess.run(shlex.split(command), cwd=repo).returncode
    return f"its release check {command} exited {code}, so this tree is not released" if code else None


def analyze(repo: Path, guard: set[str], excludes: list[str], lockstep: tuple[tuple[str, str], ...] = ()) -> list[Result]:
    manifests = discover_manifests(repo)
    roots = [plugin_root(m) for m in manifests]
    results = []
    for manifest, root in zip(manifests, roots, strict=True):
        head_raw = manifest_raw_at(repo, "HEAD", manifest)
        if head_raw is None:
            results.append(Result(root, root, manifest, None, None, "exempt"))
            continue
        try:
            head = json.loads(head_raw)
        except json.JSONDecodeError:
            results.append(Result(root, root, manifest, None, None, "error", message="plugin.json at HEAD is not valid JSON"))
            continue
        name = head.get("name") or root
        version = head.get("version")
        if version is None:
            results.append(Result(name, root, manifest, None, None, "exempt"))
            continue
        baseline = find_baseline(repo, manifest)
        drifted = tree_drift(repo, baseline, root, excludes, _nested_roots(root, roots)) or structural_drift(
            repo, baseline, manifest, head
        )
        if not drifted and (name in guard or has_version_tag(repo, name, version)):
            results.append(Result(name, root, manifest, version, baseline, "clean"))
        elif name in guard:
            results.append(Result(name, root, manifest, version, baseline, "guarded"))
        elif reason := wait_reason(repo, root, lockstep, baseline):
            results.append(Result(name, root, manifest, version, baseline, "waiting", message=reason))
        elif drifted and (reason := batch_reason(repo, baseline)):
            results.append(Result(name, root, manifest, version, baseline, "waiting", message=reason))
        elif failure := release_check_failure(repo, root):
            results.append(Result(name, root, manifest, version, baseline, "error", message=failure))
        elif not drifted:
            results.append(Result(name, root, manifest, version, baseline, "publish", new_version=version, new_text=head_raw))
        else:
            try:
                new = bump_patch(version)
                new_text = bump_manifest_text(head_raw, version, new)
            except (ValueError, AssertionError, json.JSONDecodeError) as exc:
                results.append(Result(name, root, manifest, version, baseline, "error", message=str(exc) or type(exc).__name__))
            else:
                results.append(Result(name, root, manifest, version, baseline, "bump", new_version=new, new_text=new_text))
    return results


def _verdict_cell(r: Result) -> str:
    return {
        "clean": "clean",
        "exempt": "exempt (no version)",
        "guarded": "guarded drift",
        "waiting": f"waits: {r.message}",
        "bump": f"bump → {r.new_version}",
        "publish": f"tag and pin {r.new_version}",
        "error": f"ERROR: {r.message}",
    }[r.verdict]


def render_summary(results: list[Result]) -> str:
    lines = ["| Plugin | Version | Baseline | Verdict |", "| --- | --- | --- | --- |"]
    for r in results:
        baseline = r.baseline[:7] if r.baseline else "—"
        lines.append(f"| {r.name} | {r.version or '—'} | {baseline} | {_verdict_cell(r)} |")
    return "\n".join(lines)


def tagged_source(url: str, root: str, tag: str) -> dict:
    if root == ".":
        return {"source": "url", "url": url, "ref": tag}
    return {"source": "git-subdir", "url": url, "path": root, "ref": tag}


def pin_marketplace(repo: Path, bumps: list[Result]) -> list[str]:
    """Point each bumped plugin's marketplace entry at its new tag; the marketplace file when it changed, else nothing."""
    path = repo / MARKETPLACE
    if not path.is_file():
        return []
    marketplace = json.loads(path.read_text(encoding="utf-8"))
    bumped = {r.name: r for r in bumps}
    url = _git_out(repo, "remote", "get-url", "origin").strip()
    pinned = False
    for entry in marketplace["plugins"]:
        if r := bumped.get(entry["name"]):
            entry["source"] = tagged_source(url, r.root, f"{r.name}--v{r.new_version}")
            entry["version"] = r.new_version
            pinned = True
    if not pinned:
        return []
    path.write_text(json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return [str(MARKETPLACE)]


def level_cursor(repo: Path, bumps: list[Result]) -> list[str]:
    """Write each bumped plugin's new version into its Cursor manifest and Cursor marketplace entry; the Cursor files it wrote."""
    written = []
    for r in bumps:
        manifest = Path(r.root) / ".cursor-plugin" / "plugin.json"
        if (path := repo / manifest).is_file():
            raw = path.read_text(encoding="utf-8")
            path.write_text(bump_manifest_text(raw, json.loads(raw)["version"], r.new_version), encoding="utf-8")
            written.append(str(manifest))
    path = repo / CURSOR_MARKETPLACE
    if not path.is_file():
        return written
    marketplace = json.loads(path.read_text(encoding="utf-8"))
    versions = {r.name: r.new_version for r in bumps}
    entries = [entry for entry in marketplace["plugins"] if entry["name"] in versions]
    if not entries:
        return written
    for entry in entries:
        entry["version"] = versions[entry["name"]]
    path.write_text(json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return [*written, str(CURSOR_MARKETPLACE)]


def _version_move(r: Result) -> str:
    return r.version if r.verdict == "publish" else f"{r.version}→{r.new_version}"


def commit_and_push(repo: Path, bumps: list[Result], branch: str, lockstep: tuple[tuple[str, str], ...] = ()) -> bool:
    analyzed = _git_out(repo, "rev-parse", "HEAD").strip()
    for r in bumps:
        (repo / r.manifest).write_text(r.new_text, encoding="utf-8")  # precomputed + validated in analyze
    _git_out(repo, "add", *(r.manifest for r in bumps), *pin_marketplace(repo, bumps), *level_cursor(repo, bumps))
    if len(bumps) == 1:
        r = bumps[0]
        message = [f"chore(plugins): autobump {r.name} {_version_move(r)} [skip ci]"]
    else:
        body = "\n".join(f"{r.name} {_version_move(r)}" for r in bumps)
        message = [f"chore(plugins): autobump {len(bumps)} plugins [skip ci]", body]
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": BOT_NAME,
        "GIT_AUTHOR_EMAIL": BOT_EMAIL,
        "GIT_COMMITTER_NAME": BOT_NAME,
        "GIT_COMMITTER_EMAIL": BOT_EMAIL,
    }
    args = ["commit"]
    for m in message:
        args += ["-m", m]
    if _git(repo, "diff", "--cached", "--quiet").returncode:
        subprocess.run(["git", *args], cwd=repo, env=env, check=True)
    for _ in range(8):
        # env carries the bot identity: rebase creates commits too, and a bare
        # runner has none — without it every retry dies on "empty ident name".
        pull = subprocess.run(["git", "pull", "--rebase", "--tags", "origin", branch], cwd=repo, env=env)
        if pull.returncode == 0:
            if waits := [f"{r.name}: {reason}" for r in bumps if (reason := wait_reason(repo, r.root, lockstep, r.baseline))]:
                print(f"::error::a commit its pin does not carry yet landed under this run, so nothing is pushed; that commit's own run bumps: {'; '.join(waits)}")
                return False
            if failures := [f"{r.name}: {failure}" for r in bumps if tree_drift(repo, analyzed, r.root, [], []) and (failure := release_check_failure(repo, r.root))]:
                print(f"::error::a commit that landed under this run fails a release check, so nothing is pushed: {'; '.join(failures)}")
                return False
            push = subprocess.run(["git", "push", "origin", f"HEAD:{branch}"], cwd=repo, env=env)
            if push.returncode == 0:
                return True
    return False


TAG_PUSH_PAUSES = (0, 5, 15, 30, 60)


def tag_bumps(repo: Path, bumps: list[Result]) -> bool:
    targets = {}
    for result in bumps:
        if version_at(repo, "HEAD", result.manifest) != result.new_version:
            return False
        targets[f"refs/tags/{result.name}--v{result.new_version}"] = find_baseline(repo, result.manifest)
    refs = list(targets)
    local = {ref: target for target, ref in (line.split() for line in _git_out(repo, "for-each-ref", "--format=%(objectname) %(refname)", *refs).splitlines())}
    remote = {ref: target for target, ref in (line.split() for line in _git_out(repo, "ls-remote", "--refs", "origin", *refs).splitlines())}
    if any(known[ref] != targets[ref] for known in (local, remote) for ref in refs if ref in known):
        return False
    missing = [ref for ref in refs if ref not in remote]
    for ref in missing:
        if ref not in local:
            _git_out(repo, "tag", ref.removeprefix("refs/tags/"), targets[ref])
    return not missing or pushed(repo, missing)


def pushed(repo: Path, refs: list[str]) -> bool:
    for pause in TAG_PUSH_PAUSES:
        time.sleep(pause)
        if _git(repo, "push", "origin", *refs).returncode == 0:
            return True
    return False


def main() -> int:
    repo = Path.cwd()
    dry_run = os.environ.get("AUTOBUMP_DRY_RUN", "false").strip().lower() == "true"
    strict = os.environ.get("AUTOBUMP_STRICT", "false").strip().lower() == "true"
    guard = set(os.environ.get("AUTOBUMP_GUARD", "").split())
    excludes = [line.strip() for line in os.environ.get("AUTOBUMP_EXCLUDES", "").splitlines() if line.strip()]
    lockstep = tuple(tuple(line.split()) for line in os.environ.get("AUTOBUMP_LOCKSTEP", "").splitlines() if line.strip())
    branch = os.environ.get("GITHUB_REF_NAME") or "main"
    in_ci = os.environ.get("GITHUB_ACTIONS", "").strip().lower() == "true"
    forced = os.environ.get("AUTOBUMP_FORCE", "").strip() == "1"

    results = analyze(repo, guard, excludes, lockstep)

    for r in results:
        if r.verdict == "guarded":
            print(f"::warning::plugin {r.name} drifted but is guarded (binary-pinned); not bumping")
            if strict:
                print(f"::error::guarded plugin {r.name} drifted (strict)")
        elif r.verdict == "waiting":
            print(f"::notice::plugin {r.name} waits: {r.message}")
        elif r.verdict == "error":
            print(f"::error::plugin {r.name}: {r.message}")

    # A stray non-dry local run must never mutate a shared branch: mutation needs
    # CI, or a deliberate AUTOBUMP_FORCE=1. Otherwise a non-dry run reports only.
    report_only = not dry_run and not (in_ci or forced)
    bumps = [r for r in results if r.verdict in ("bump", "publish")]
    push_failed = False
    if bumps and not dry_run and not report_only:
        push_failed = not commit_and_push(repo, bumps, branch, lockstep)
        if push_failed:
            print("::error::autobump commit was not pushed")
        elif not tag_bumps(repo, bumps):
            push_failed = True
            print("::error::autobump tag push failed")

    note = "local run: report-only (set AUTOBUMP_FORCE=1 to mutate)" if report_only else None
    summary = "\n".join(([note] if note else []) + [render_summary(results)])
    print(summary)
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write(summary + "\n")

    guarded_fail = strict and any(r.verdict == "guarded" for r in results)
    nonsemver = any(r.verdict == "error" for r in results)
    return 1 if (guarded_fail or nonsemver or push_failed) else 0


if __name__ == "__main__":
    sys.exit(main())
