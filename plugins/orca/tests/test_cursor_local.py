from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

DOC = Path(__file__).resolve().parents[1] / "agents/cursor-local.md"
ORCA_STATUS_TARGET = 'if [ -n "${ORCA_AGENT_HOOK_PORT-}" ] && [ -n "${ORCA_AGENT_HOOK_TOKEN-}" ]; then synthetic-orca-status; fi'
ORCA_GROK_STATUS_TARGET = 'if [ -n "${ORCA_PANE_KEY-}" ]; then synthetic-orca-grok-status; fi'
ORCA_STATUS_HANDLER = {"type": "command", "command": ORCA_STATUS_TARGET, "timeout": 10, "async": True}
ORCA_CURSOR_EVENTS = ("beforeSubmitPrompt", "stop", "preToolUse", "postToolUse", "postToolUseFailure", "beforeShellExecution", "beforeMCPExecution", "afterAgentResponse")
ORCA_CURSOR_LABELS = ("user_prompt_submit[0]", "pre_tool_use[0]", "pre_tool_use[1]", "pre_tool_use[2]", "post_tool_use[0]", "post_tool_use_failure[0]", "stop[0]", "stop[1]")

FAKE_AGENT = """#!/usr/bin/env python3
import json, os, re, subprocess, sys, time
from pathlib import Path

args = sys.argv[1:]
if args == ["inspect", "--json"]:
    Path(os.environ["FAKE_INSPECT_CWD"]).write_text(os.getcwd())
    if "FAKE_INSPECT_LOG" in os.environ:
        with open(os.environ["FAKE_INSPECT_LOG"], "a") as log_f:
            log_f.write(os.environ.get("GROK_CURSOR_HOOKS_ENABLED", "<unset>") + "\\n")
    src = Path(os.environ["FAKE_INSPECT"])
    if os.environ.get("GROK_CURSOR_HOOKS_ENABLED") == "false" and "FAKE_INSPECT_NOCURSOR" in os.environ:
        alt = Path(os.environ["FAKE_INSPECT_NOCURSOR"])
        if alt.exists():
            src = alt
    print(src.read_text())
    sys.exit(0)
prompt_file = args[args.index("--prompt-file") + 1]
cwd = args[args.index("--cwd") + 1]
effort = args[args.index("--reasoning-effort") + 1]
prompt_text = Path(prompt_file).read_text()

meta = json.loads(prompt_text.splitlines()[0])
if "record_cursor_hooks_env" in meta:
    Path(meta["record_cursor_hooks_env"]).write_text(os.environ.get("GROK_CURSOR_HOOKS_ENABLED", "<unset>"))
if "started" in meta:
    Path(meta["started"]).write_text("started\\n")
if "release" in meta:
    deadline = time.monotonic() + 10.0
    while not Path(meta["release"]).exists():
        if time.monotonic() > deadline:
            print("timeout waiting for release", file=sys.stderr)
            sys.exit(99)
        time.sleep(0.02)
if "ask" in meta:
    asked = subprocess.run(["sh", "-c", meta["ask"]], capture_output=True, text=True, check=True).stdout
    seq = re.search(r"^#(\\d+)$", asked, re.M).group(1)
    Path(meta["asked"]).write_text(seq)
    answer = subprocess.run(["sh", "-c", meta["wait"].replace("<seq>", seq)], capture_output=True, text=True, check=True).stdout
    print(f"ANSWER {answer.strip()}", flush=True)

print(f"RESULT tag={meta['tag']} cwd={cwd} effort={effort} prompt={prompt_file}", flush=True)
print(f"STDERR tag={meta['tag']}", file=sys.stderr, flush=True)
sys.exit(int(meta.get("exit_code", 0)))
"""

FAKE_CCI = """#!/usr/bin/env python3
import fcntl, json, os, sys
from pathlib import Path

log_dir = Path(os.environ["FAKE_CCI_LOG_DIR"])
args = sys.argv[1:]


def opt(name):
    return args[args.index(name) + 1] if name in args else None


with open(log_dir / "lock", "w") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    records = [json.loads(p.read_text()) for p in sorted(log_dir.glob("*.json"))]
    if args[0] == "tail":
        since = int(opt("--since").lstrip("#"))
        for r in records:
            if opt("--to") in r["to"] and r["seq"] > since:
                re_mark = f" ^{r['re']}" if r["re"] else ""
                print(f"{r['seq']} {r['kind']} {r['lane']}>{','.join(r['to'])}{re_mark} {r['text']}")
        sys.exit(0)
    seq = len(records) + 1
    re_seq = int(opt("--re")) if "--re" in args else None
    to = [opt("--to")] if "--to" in args else [r["lane"] for r in records if r["seq"] == re_seq]
    print(f"cci-posted kind={opt('--kind')} body={args[-1]}", flush=True)
    print(f"#{seq}", flush=True)
    print(f"cci-stderr kind={opt('--kind')}", file=sys.stderr, flush=True)
    record = {
        "seq": seq,
        "argv": args,
        "parent_session": os.environ.get("CCI_PARENT_SESSION"),
        "kind": opt("--kind"),
        "lane": opt("--lane"),
        "to": to,
        "re": re_seq,
        "text": args[-1],
    }
    tmp = log_dir / f"{seq:06d}.tmp"
    tmp.write_text(json.dumps(record))
    os.replace(tmp, log_dir / f"{seq:06d}.json")
"""


def extract_sh_blocks(text: str) -> list[str]:
    blocks = re.findall(r"```sh\n(.*?)\n[ \t]*```", text, flags=re.DOTALL)
    return [textwrap.dedent(block).strip() for block in blocks]


def make_executable(path: Path, content: str) -> None:
    path.write_text(content)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def init_repo(path: Path, branch: str, remote_url: str | None = None, worktree: Path | None = None) -> tuple[Path, str]:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-b", "main", str(path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["git", "-C", str(path), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "Test User"], check=True)
    (path / "README.txt").write_text(f"synthetic repo {path.name}\n")
    subprocess.run(["git", "-C", str(path), "add", "README.txt"], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "-m", f"init {path.name}"], check=True, stdout=subprocess.DEVNULL)
    if remote_url is not None:
        subprocess.run(["git", "-C", str(path), "remote", "add", "origin", remote_url], check=True)
    if worktree is not None:
        subprocess.run(
            ["git", "-C", str(path), "worktree", "add", "-b", branch, str(worktree)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        checkout = worktree
    else:
        if branch != "main":
            subprocess.run(["git", "-C", str(path), "checkout", "-b", branch], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        checkout = path
    head = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "--short", "HEAD"], text=True).strip()
    return checkout, head


def parse_exit_record(body: str) -> dict[str, str]:
    tokens = body.split()
    assert tokens and tokens[0] == "cursor-local", f"unexpected record prefix: {body!r}"
    fields: dict[str, str] = {}
    for token in tokens[1:]:
        key, sep, value = token.partition("=")
        assert sep == "=", f"expected key=value token in {body!r}, got {token!r}"
        fields[key] = value
    return fields


class CursorLocalLauncherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.fake_bin = self.root / "bin"
        self.fake_bin.mkdir()
        self.cci_log_dir = self.root / "cci-logs"
        self.cci_log_dir.mkdir()

        make_executable(self.fake_bin / "agent", FAKE_AGENT)
        make_executable(self.fake_bin / "cci", FAKE_CCI)
        make_executable(self.fake_bin / "sleep", "#!/bin/sh\nexec /bin/sleep 0.5\n")
        if shutil.which("zsh") is None:
            make_executable(self.fake_bin / "zsh", "#!/bin/sh\nexec /bin/sh \"$@\"\n")

        self.env = {
            **os.environ,
            "HOME": str(self.home),
            "PATH": f"{self.fake_bin}:{os.environ['PATH']}",
            "FAKE_CCI_LOG_DIR": str(self.cci_log_dir),
            "FAKE_INSPECT": str(self.root / "inspect.json"),
            "FAKE_INSPECT_NOCURSOR": str(self.root / "inspect-nocursor.json"),
            "FAKE_INSPECT_LOG": str(self.root / "inspect-log"),
            "FAKE_INSPECT_CWD": str(self.root / "inspect-cwd"),
        }
        self.write_inspect(None, [])

        blocks = extract_sh_blocks(DOC.read_text())
        self.assertEqual(len(blocks), 2, "cursor-local.md should have step 3 setup and step 4 launch sh blocks")
        self.setup_block, self.launch_block = blocks

    def write_orca_home_cursor_hooks(self, overrides: dict[str, list[dict]] | None = None) -> Path:
        script = str(self.home / ".orca/agent-hooks/cursor-hook.sh")
        hooks = {
            event: [{"command": f"/bin/sh -c 'ORCA_CURSOR_HOOK_RESPONSE={{}} /bin/sh {script}'", "timeout": 10}]
            for event in ORCA_CURSOR_EVENTS
        }
        if overrides:
            hooks.update(overrides)
        path = self.home / ".cursor/hooks.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"version": 1, "hooks": hooks}))
        return path

    def orca_cursor_errors(self, hooks_path: Path | None = None) -> list[str]:
        target = hooks_path or (self.home / ".cursor/hooks.json")
        return [
            f"hook hooks:{label} in {target}: this Cursor hook won't run, because `[features] cursor_hook_entries` is off, so Grok runs none of this file's own entries"
            for label in ORCA_CURSOR_LABELS
        ]

    def write_claude_settings(self, prompt_groups: list[list[dict]]) -> None:
        path = self.home / ".claude/settings.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"hooks": {"UserPromptSubmit": [{"hooks": handlers} for handlers in prompt_groups]}}))

    def orca_async_error(self) -> str:
        return f"hook settings:user_prompt_submit[0].hooks[0] in {self.home / '.claude/settings.json'}: field 'async' is not supported, so the hook runs without it"

    def write_inspect(
        self,
        load_errors: list[str] | None,
        plugin_hooks: list[dict],
        prompt_targets: tuple[str, ...] = (),
        prompt_hook_type: str = "command",
        extra_hooks: list[dict] = (),
        path: Path | None = None,
        inline_plugins: list[dict[str, dict]] = (),
    ) -> None:
        claude_source = {"type": "user", "path": str(self.home / ".claude")}
        hooks = []
        for i, plugin in enumerate(plugin_hooks):
            plugin_root = self.root / f"plugin-{i}"
            target = plugin_root / "hooks/hooks.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps({"hooks": plugin}))
            hooks.append({"event": "(plugin)", "hookType": "file", "target": str(target), "source": {"type": "plugin", "plugin_name": f"synthetic-{i}", "path": str(plugin_root)}, "matcher": None})
        for i, manifests in enumerate(inline_plugins):
            plugin_root = self.root / f"plugin-inline-{i}"
            for name, manifest in manifests.items():
                (plugin_root / name).parent.mkdir(parents=True, exist_ok=True)
                (plugin_root / name).write_text(json.dumps(manifest))
            hooks.append({"event": "(plugin)", "hookType": "inline", "target": "", "source": {"type": "plugin", "plugin_name": f"synthetic-inline-{i}", "path": str(plugin_root)}, "matcher": None})
        prompt_hooks = [
            {"event": "user_prompt_submit", "hookType": prompt_hook_type, "target": target, "source": claude_source, "matcher": None, "vendor": "claude", "compatibilityStatus": "enabled"}
            for target in prompt_targets
        ]
        report: dict[str, object] = {"hooks": [{"event": "pre_tool_use", "hookType": "command", "target": "true", "source": claude_source, "matcher": None, "vendor": "claude", "compatibilityStatus": "enabled"}, *prompt_hooks, *extra_hooks, *hooks]}
        if load_errors is not None:
            report["hookLoadErrors"] = load_errors
        (path or (self.root / "inspect.json")).write_text(json.dumps(report))

    def run_setup(self, worktree: Path, branch: str) -> tuple[Path, str]:
        script = (
            self.setup_block
            .replace('"<worktree>"', json.dumps(str(worktree)))
            .replace('"<branch>"', json.dumps(branch))
        )
        out = subprocess.check_output(["bash", "-euo", "pipefail", "-c", script], env=self.env, text=True)
        parsed = dict(line.split("=", 1) for line in out.strip().splitlines())
        self.lane = parsed["LANE"]
        return Path(parsed["R"]), parsed["REPO"]

    def start_launch(
        self,
        run_dir: Path,
        repo: str,
        effort: str,
        worktree: Path,
        session_id: str,
        branch: str,
        check: str = "hook-errors=0",
    ) -> int:
        script = (
            self.launch_block
            .replace('"<run directory from step 3>"', json.dumps(str(run_dir)))
            .replace('"<repo from step 3>"', json.dumps(repo))
            .replace('"<effort>"', json.dumps(effort))
            .replace('"<worktree>"', json.dumps(str(worktree)))
            .replace('"<id>"', json.dumps(session_id))
            .replace('"<branch>"', json.dumps(branch))
        )
        out = subprocess.check_output(["bash", "-euo", "pipefail", "-c", script], env=self.env, text=True)
        printed, pid = out.strip().splitlines()
        self.assertEqual(printed, check)
        self.assertEqual((self.root / "inspect-cwd").read_text(), str(Path(worktree).resolve()))
        return int(pid)

    def wait_for_cci_records(self, count: int, timeout: float = 10.0) -> list[dict]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            files = sorted(self.cci_log_dir.glob("*.json"))
            if len(files) >= count:
                return [json.loads(p.read_text()) for p in files]
            time.sleep(0.02)
        self.fail(f"timed out waiting for {count} cci records; saw {len(list(self.cci_log_dir.glob('*.json')))}")

    def wait_for_file(self, path: Path, timeout: float = 10.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if path.exists():
                return
            time.sleep(0.02)
        self.fail(f"timed out waiting for {path}")

    def test_overlapping_launches_same_branch_across_repositories(self) -> None:
        branch = "feat/shared-branch"
        wt_a, head_a = init_repo(
            self.root / "repos/alpha",
            branch=branch,
            remote_url="https://github.com/example/alpha.git",
            worktree=self.root / "wt/alpha-shared",
        )
        wt_b, head_b = init_repo(
            self.root / "repos/beta",
            branch=branch,
            remote_url="git@github.com:example/beta.git",
            worktree=self.root / "wt/beta-shared",
        )

        run_a, repo_a = self.run_setup(wt_a, branch)
        run_b, repo_b = self.run_setup(wt_b, branch)

        self.assertEqual(repo_a, "example/alpha")
        self.assertEqual(repo_b, "example/beta")
        self.assertNotEqual(run_a, run_b)
        self.assertEqual(run_a.parent, self.home / ".vcache/scratch/cursor-local")
        self.assertEqual(run_b.parent, self.home / ".vcache/scratch/cursor-local")

        started_a = self.root / "started-a"
        release_a = self.root / "release-a"
        started_b = self.root / "started-b"
        release_b = self.root / "release-b"

        prompt_a = json.dumps({"tag": "alpha-task", "exit_code": 0, "started": str(started_a), "release": str(release_a)}) + "\nDummy instructions for alpha.\n"
        prompt_b = json.dumps({"tag": "beta-task", "exit_code": 2, "started": str(started_b), "release": str(release_b)}) + "\nDummy instructions for beta.\n"
        (run_a / "prompt.md").write_text(prompt_a)
        (run_b / "prompt.md").write_text(prompt_b)

        self.start_launch(run_a, repo_a, "high", wt_a, "sess-1", branch)
        self.wait_for_file(started_a)

        self.start_launch(run_b, repo_b, "xhigh", wt_b, "sess-1", branch)
        self.wait_for_file(started_b)

        release_b.write_text("go\n")
        self.wait_for_cci_records(1)
        release_a.write_text("go\n")
        records = self.wait_for_cci_records(2)

        by_repo: dict[str, dict] = {}
        for rec in records:
            self.assertEqual(rec["parent_session"], "sess-1")
            body = rec["argv"][-1]
            fields = parse_exit_record(body)
            by_repo[fields["repo"]] = {"rec": rec, "fields": fields, "body": body}

        self.assertEqual(set(by_repo), {"example/alpha", "example/beta"})

        a = by_repo["example/alpha"]
        self.assertEqual(a["rec"]["argv"][:6], ["post", "--lane", "cursor-local", "--kind", "done", "--to"])
        self.assertEqual(a["rec"]["argv"][6], "peer:sess-1")
        self.assertEqual(a["fields"]["branch"], branch)
        self.assertEqual(a["fields"]["worktree"], str(wt_a))
        self.assertEqual(a["fields"]["exit"], "0")
        self.assertEqual(a["fields"]["head"], head_a)
        self.assertEqual(a["fields"]["out"], str(run_a / "agent.out"))

        b = by_repo["example/beta"]
        self.assertEqual(b["rec"]["argv"][:6], ["post", "--lane", "cursor-local", "--kind", "blocked", "--to"])
        self.assertEqual(b["rec"]["argv"][6], "peer:sess-1")
        self.assertEqual(b["fields"]["branch"], branch)
        self.assertEqual(b["fields"]["worktree"], str(wt_b))
        self.assertEqual(b["fields"]["exit"], "2")
        self.assertEqual(b["fields"]["head"], head_b)
        self.assertEqual(b["fields"]["out"], str(run_b / "agent.out"))

        self.assertEqual((run_a / "prompt.md").read_text(), prompt_a)
        self.assertEqual((run_b / "prompt.md").read_text(), prompt_b)
        self.assertEqual(
            (run_a / "agent.out").read_text().splitlines(),
            [
                f"RESULT tag=alpha-task cwd={wt_a} effort=high prompt={run_a / 'prompt.md'}",
                "STDERR tag=alpha-task",
            ],
        )
        self.assertEqual(
            (run_b / "agent.out").read_text().splitlines(),
            [
                f"RESULT tag=beta-task cwd={wt_b} effort=xhigh prompt={run_b / 'prompt.md'}",
                "STDERR tag=beta-task",
            ],
        )
        self.assertEqual(
            (run_a / "exit.out").read_text().splitlines(),
            [
                f"cci-posted kind=done body={a['body']}",
                f"#{a['rec']['seq']}",
                "cci-stderr kind=done",
            ],
        )
        self.assertEqual(
            (run_b / "exit.out").read_text().splitlines(),
            [
                f"cci-posted kind=blocked body={b['body']}",
                f"#{b['rec']['seq']}",
                "cci-stderr kind=blocked",
            ],
        )

    def test_concurrent_launches_same_repo_and_branch(self) -> None:
        branch = "fix/concurrent"
        wt, head = init_repo(
            self.root / "repos/gamma",
            branch=branch,
            remote_url="ssh://git@github.com:22/example/gamma.git",
        )

        run_1, repo_1 = self.run_setup(wt, branch)
        run_2, repo_2 = self.run_setup(wt, branch)

        self.assertEqual(repo_1, "example/gamma")
        self.assertEqual(repo_2, "example/gamma")
        self.assertNotEqual(run_1, run_2)

        started_1 = self.root / "c-started-1"
        release_1 = self.root / "c-release-1"
        started_2 = self.root / "c-started-2"
        release_2 = self.root / "c-release-2"

        prompt_1 = json.dumps({"tag": "run-one", "exit_code": 0, "started": str(started_1), "release": str(release_1)}) + "\nFirst concurrent task.\n"
        prompt_2 = json.dumps({"tag": "run-two", "exit_code": 7, "started": str(started_2), "release": str(release_2)}) + "\nSecond concurrent task.\n"
        (run_1 / "prompt.md").write_text(prompt_1)
        (run_2 / "prompt.md").write_text(prompt_2)

        self.start_launch(run_1, repo_1, "high", wt, "sess-c", branch)
        self.start_launch(run_2, repo_2, "high", wt, "sess-c", branch)
        self.wait_for_file(started_1)
        self.wait_for_file(started_2)

        release_1.write_text("go\n")
        release_2.write_text("go\n")
        records = self.wait_for_cci_records(2)

        by_out = {parse_exit_record(rec["argv"][-1])["out"]: rec for rec in records}
        self.assertEqual(set(by_out), {str(run_1 / "agent.out"), str(run_2 / "agent.out")})

        rec_1 = by_out[str(run_1 / "agent.out")]
        rec_2 = by_out[str(run_2 / "agent.out")]
        fields_1 = parse_exit_record(rec_1["argv"][-1])
        fields_2 = parse_exit_record(rec_2["argv"][-1])

        self.assertEqual(fields_1, {"repo": "example/gamma", "branch": branch, "worktree": str(wt), "exit": "0", "head": head, "out": str(run_1 / "agent.out")})
        self.assertEqual(fields_2, {"repo": "example/gamma", "branch": branch, "worktree": str(wt), "exit": "7", "head": head, "out": str(run_2 / "agent.out")})
        self.assertEqual(rec_1["argv"][rec_1["argv"].index("--kind") + 1], "done")
        self.assertEqual(rec_2["argv"][rec_2["argv"].index("--kind") + 1], "blocked")

        self.assertIn("tag=run-one", (run_1 / "agent.out").read_text())
        self.assertNotIn("tag=run-two", (run_1 / "agent.out").read_text())
        self.assertIn("tag=run-two", (run_2 / "agent.out").read_text())
        self.assertNotIn("tag=run-one", (run_2 / "agent.out").read_text())

        self.assertIn(str(run_1 / "agent.out"), (run_1 / "exit.out").read_text())
        self.assertNotIn(str(run_2 / "agent.out"), (run_1 / "exit.out").read_text())
        self.assertIn(str(run_2 / "agent.out"), (run_2 / "exit.out").read_text())
        self.assertNotIn(str(run_1 / "agent.out"), (run_2 / "exit.out").read_text())

    def test_repo_resolution_without_remote_and_local_remote_in_worktree(self) -> None:
        wt_no_remote, _ = init_repo(
            self.root / "repos/local-only",
            branch="topic/v1.2",
            remote_url=None,
            worktree=self.root / "wt/unrelated-dir-name",
        )
        run_local, repo_local = self.run_setup(wt_no_remote, "topic/v1.2")
        self.assertEqual(repo_local, "local-only")
        self.assertTrue(run_local.is_dir())
        self.assertTrue(run_local.name.startswith("local-only-topic-v1-2-"))

        wt_file_remote, _ = init_repo(
            self.root / "repos/file-backed",
            branch="main",
            remote_url="file:///tmp/synthetic-origin/file-backed.git",
        )
        run_file, repo_file = self.run_setup(wt_file_remote, "main")
        self.assertEqual(repo_file, "file-backed")
        self.assertTrue(run_file.is_dir())

        long_branch = "feat/" + ("segment-" * 20) + "end"
        run_long, repo_long = self.run_setup(wt_file_remote, long_branch)
        self.assertEqual(repo_long, "file-backed")
        self.assertTrue(run_long.is_dir())
        self.assertLessEqual(len(run_long.name), 130)

    def test_ask_then_reply_continues_the_same_run(self) -> None:
        branch = "fix/asks"
        wt, _ = init_repo(self.root / "repos/delta", branch=branch, remote_url="https://github.com/example/delta.git")
        run_dir, repo = self.run_setup(wt, branch)
        lane = self.lane
        self.assertRegex(lane, r"^cursor-local-r[a-z0-9]{8}$")

        text = DOC.read_text()
        ask = re.search(r"^\s*(cci post --lane <lane> --kind ask .*)$", text, re.M).group(1)
        wait = re.search(r"^\s*(for i in .*)$", text, re.M).group(1)
        fill = {"<lane>": lane, "<id>": "sess-q", "<question>": "Which scope?"}
        for key, value in fill.items():
            ask = ask.replace(key, value)
            wait = wait.replace(key, value)

        asked = self.root / "asked"
        meta = {"tag": "asker", "ask": ask, "wait": wait, "asked": str(asked)}
        (run_dir / "prompt.md").write_text(json.dumps(meta) + "\nAsk, then continue.\n")
        self.start_launch(run_dir, repo, "high", wt, "sess-q", branch)
        self.wait_for_file(asked)
        ask_seq = int(asked.read_text())

        self.assertEqual([r["kind"] for r in self.wait_for_cci_records(1)], ["ask"])
        subprocess.run(["cci", "post", "--lane", "operator", "--kind", "answer", "--re", str(ask_seq), "Take option 1."], env=self.env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        records = self.wait_for_cci_records(3)

        self.assertEqual([(r["kind"], r["lane"], r["to"]) for r in records], [
            ("ask", lane, ["peer:sess-q"]),
            ("answer", "operator", [lane]),
            ("done", "cursor-local", ["peer:sess-q"]),
        ])
        self.assertEqual(parse_exit_record(records[2]["text"])["exit"], "0")
        out = (run_dir / "agent.out").read_text().splitlines()
        self.assertEqual(out[0], f"ANSWER {ask_seq + 1} answer operator>{lane} ^{ask_seq} Take option 1.")
        self.assertEqual(out[1], f"RESULT tag=asker cwd={wt} effort=high prompt={run_dir / 'prompt.md'}")

    def test_plugin_hook_errors_stop_launch_before_agent_starts(self) -> None:
        branch = "fix/hooks"
        wt, _ = init_repo(self.root / "repos/epsilon", branch=branch, remote_url="https://github.com/example/epsilon.git")
        run_dir, repo = self.run_setup(wt, branch)
        (run_dir / "prompt.md").write_text(json.dumps({"tag": "never"}) + "\n")
        self.write_inspect(None, [
            {"SessionStart": [{"hooks": [{"type": "command", "command": "synthetic-start", "async": True}]}]},
            {
                "PostToolUse": [{"matcher": "*", "hooks": [{"type": "http", "url": "http://127.0.0.1:9/synthetic", "headers": {"X-Synthetic": "secret-value"}}]}],
                "Setup": [{"hooks": [{"type": "command", "command": "synthetic-setup"}]}],
                "PreToolUse": [{"hooks": [{"type": "command", "command": "synthetic-guard", "timeout": 5}]}],
            },
        ], inline_plugins=[{
            ".grok-plugin/plugin.json": {"name": "synthetic-inline", "hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "synthetic-inline-guard", "if": "Bash(git *)"}]}]}},
            ".claude-plugin/plugin.json": {"name": "synthetic-inline", "hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "synthetic-inline-guard"}]}]}},
        }])

        with self.assertRaises(subprocess.CalledProcessError) as caught:
            self.start_launch(run_dir, repo, "high", wt, "sess-h", branch)

        self.assertEqual(caught.exception.output.strip(), "hook-errors=4")
        self.assertNotIn("secret-value", caught.exception.output)
        self.assertNotIn("synthetic", caught.exception.output)
        self.assertFalse((run_dir / "agent.out").exists())
        self.assertFalse((run_dir / "exit.out").exists())
        self.assertEqual(list(self.cci_log_dir.glob("*.json")), [])

    def test_inspect_hook_load_errors_stop_launch(self) -> None:
        branch = "fix/inspect"
        wt, _ = init_repo(self.root / "repos/zeta", branch=branch, remote_url="https://github.com/example/zeta.git")
        run_dir, repo = self.run_setup(wt, branch)
        self.write_inspect(["synthetic load error one", "synthetic load error two"], [])

        with self.assertRaises(subprocess.CalledProcessError) as caught:
            self.start_launch(run_dir, repo, "high", wt, "sess-i", branch)

        self.assertEqual(caught.exception.output.strip(), "hook-errors=2")
        self.assertFalse((run_dir / "agent.out").exists())

    def test_orca_agent_status_async_is_the_one_exempt_error(self) -> None:
        branch = "fix/orca"
        wt, head = init_repo(self.root / "repos/theta", branch=branch, remote_url="https://github.com/example/theta.git")
        run_dir, repo = self.run_setup(wt, branch)
        (run_dir / "prompt.md").write_text(json.dumps({"tag": "orca"}) + "\n")
        plain = {"type": "command", "command": "synthetic-prompt-hook"}
        self.write_claude_settings([[plain], [plain], [plain, ORCA_STATUS_HANDLER]])
        self.write_inspect([self.orca_async_error().replace("[0].hooks[0]", "[2].hooks[1]")], [], ("synthetic-prompt-hook", ORCA_STATUS_TARGET))

        self.start_launch(run_dir, repo, "high", wt, "sess-o", branch, check="hook-errors=0 exempt=orca-agent-status-async")

        (record,) = self.wait_for_cci_records(1)
        self.assertEqual(record["kind"], "done")
        self.assertEqual(parse_exit_record(record["text"])["head"], head)

    def test_mixed_orca_async_cases_stop_launch(self) -> None:
        branch = "fix/mixed"
        wt, _ = init_repo(self.root / "repos/iota", branch=branch, remote_url="https://github.com/example/iota.git")
        port_only = 'if [ -n "${ORCA_AGENT_HOOK_PORT-}" ]; then synthetic-orca-status; fi'
        guard = {"type": "command", "command": "synthetic-prompt-guard", "async": True}
        without_async = {key: value for key, value in ORCA_STATUS_HANDLER.items() if key != "async"}
        error = self.orca_async_error()
        cases = {
            "token reference missing": ([[{**ORCA_STATUS_HANDLER, "command": port_only}]], [error], (port_only,), "command", "hook-errors=1"),
            "error names another handler": ([[guard, without_async]], [error], ("synthetic-prompt-guard", ORCA_STATUS_TARGET), "command", "hook-errors=1"),
            "named handler sets no async": ([[without_async]], [error], (ORCA_STATUS_TARGET,), "command", "hook-errors=1"),
            "no handler at the named index": ([], [error], (ORCA_STATUS_TARGET,), "command", "hook-errors=1"),
            "non-command prompt hook": ([[ORCA_STATUS_HANDLER]], [error], (ORCA_STATUS_TARGET,), "http", "hook-errors=1"),
            "arbitrary mixed fields": ([[ORCA_STATUS_HANDLER]], [error.replace("'async'", "'async', 'custom'")], (ORCA_STATUS_TARGET,), "command", "hook-errors=1"),
            "async on another event": ([[ORCA_STATUS_HANDLER]], [error.replace("user_prompt_submit", "session_start")], (ORCA_STATUS_TARGET,), "command", "hook-errors=1"),
            "pascalcase event name": ([[ORCA_STATUS_HANDLER]], [error.replace("user_prompt_submit", "UserPromptSubmit")], (ORCA_STATUS_TARGET,), "command", "hook-errors=1"),
            "two async errors": ([[ORCA_STATUS_HANDLER], [ORCA_STATUS_HANDLER]], [error, error.replace("[0].hooks[0]", "[1].hooks[0]")], (ORCA_STATUS_TARGET,), "command", "hook-errors=2"),
            "another error alongside": ([[ORCA_STATUS_HANDLER]], [error, "hook settings:setup[0].hooks[0] in /synthetic/settings.json: unknown hook event"], (ORCA_STATUS_TARGET,), "command", "hook-errors=1 exempt=orca-agent-status-async"),
        }
        for name, (prompt_groups, load_errors, prompt_targets, hook_type, printed) in cases.items():
            with self.subTest(name):
                run_dir, repo = self.run_setup(wt, branch)
                self.write_claude_settings(prompt_groups)
                self.write_inspect(load_errors, [], prompt_targets, prompt_hook_type=hook_type)

                with self.assertRaises(subprocess.CalledProcessError) as caught:
                    self.start_launch(run_dir, repo, "high", wt, "sess-m", branch)

                self.assertEqual(caught.exception.output.strip(), printed)
                self.assertFalse((run_dir / "agent.out").exists())
        self.assertEqual(list(self.cci_log_dir.glob("*.json")), [])

    def test_malformed_inspect_reports_fail_closed(self) -> None:
        branch = "fix/malformed"
        wt, _ = init_repo(self.root / "repos/lambda", branch=branch, remote_url="https://github.com/example/lambda.git")
        cursor_hooks = self.root / "plugin-cursor-flat/.cursor-plugin/hooks.json"
        cursor_hooks.parent.mkdir(parents=True, exist_ok=True)
        cursor_hooks.write_text(json.dumps({"version": 1, "hooks": {"sessionStart": [{"command": "synthetic-start"}]}}))
        no_manifest = self.root / "plugin-no-manifest"
        no_manifest.mkdir()
        path_first = self.root / "plugin-path-first"
        for name, hooks in ((".grok-plugin/plugin.json", "./hooks/hooks.json"), (".claude-plugin/plugin.json", {"SessionStart": [{"hooks": [{"type": "command", "command": "synthetic-start"}]}]})):
            (path_first / name).parent.mkdir(parents=True)
            (path_first / name).write_text(json.dumps({"name": "synthetic", "hooks": hooks}))
        inline = {"event": "(plugin)", "hookType": "inline", "target": ""}
        cases = {
            "invalid json": "{not-json",
            "non-object root": json.dumps([]),
            "missing hooks": json.dumps({}),
            "null hookLoadErrors": json.dumps({"hookLoadErrors": None, "hooks": []}),
            "non-string load error": json.dumps({"hookLoadErrors": [123], "hooks": []}),
            "malformed hook entry": json.dumps({"hooks": [{"event": "user_prompt_submit", "hookType": "command"}]}),
            "inline plugin hook without a plugin path": json.dumps({"hooks": [inline]}),
            "inline plugin hook without a manifest": json.dumps({"hooks": [{**inline, "source": {"type": "plugin", "plugin_name": "synthetic", "path": str(no_manifest)}}]}),
            "inline plugin hook whose first manifest declares a path": json.dumps({"hooks": [{**inline, "source": {"type": "plugin", "plugin_name": "synthetic", "path": str(path_first)}}]}),
            "cursor-format plugin file": json.dumps({"hooks": [{"event": "(plugin)", "hookType": "file", "target": str(cursor_hooks)}]}),
        }
        for name, raw in cases.items():
            with self.subTest(name):
                run_dir, repo = self.run_setup(wt, branch)
                (self.root / "inspect.json").write_text(raw)
                with self.assertRaises(subprocess.CalledProcessError) as caught:
                    self.start_launch(run_dir, repo, "high", wt, "sess-x", branch)
                self.assertEqual(caught.exception.output.strip(), "")
                self.assertFalse((run_dir / "agent.out").exists())
        self.assertEqual(list(self.cci_log_dir.glob("*.json")), [])

    def test_proven_orca_cursor_status_imports_apply_override_while_clean_needs_none(self) -> None:
        branch = "fix/cursor-override"
        wt, head = init_repo(self.root / "repos/mu", branch=branch, remote_url="https://github.com/example/mu.git")
        inspect_log = self.root / "inspect-log"

        run_clean, repo = self.run_setup(wt, branch)
        env_clean = self.root / "env-clean"
        (run_clean / "prompt.md").write_text(json.dumps({"tag": "clean", "record_cursor_hooks_env": str(env_clean)}) + "\n")
        inspect_log.unlink(missing_ok=True)
        self.write_inspect(None, [])
        self.start_launch(run_clean, repo, "high", wt, "sess-co1", branch)
        self.wait_for_cci_records(1)
        self.assertEqual(inspect_log.read_text().splitlines(), ["<unset>"])
        self.assertEqual(env_clean.read_text(), "<unset>")

        home_cursor = self.write_orca_home_cursor_hooks()
        before = home_cursor.read_text()
        self.write_claude_settings([[ORCA_STATUS_HANDLER]])
        self.write_inspect([*self.orca_cursor_errors(), self.orca_async_error()], [], (ORCA_STATUS_TARGET,))
        self.write_inspect([self.orca_async_error()], [], (ORCA_STATUS_TARGET,), path=self.root / "inspect-nocursor.json")
        run_orca, repo = self.run_setup(wt, branch)
        env_orca = self.root / "env-orca"
        (run_orca / "prompt.md").write_text(json.dumps({"tag": "orca-cursor", "record_cursor_hooks_env": str(env_orca)}) + "\n")
        inspect_log.unlink(missing_ok=True)
        self.start_launch(run_orca, repo, "high", wt, "sess-co2", branch, check="hook-errors=0 exempt=orca-agent-status-async override=cursor-hooks-disabled")
        records = self.wait_for_cci_records(2)
        self.assertEqual(records[1]["kind"], "done")
        self.assertEqual(parse_exit_record(records[1]["text"])["head"], head)
        self.assertEqual(inspect_log.read_text().splitlines(), ["<unset>", "false"])
        self.assertEqual(env_orca.read_text(), "false")
        self.assertEqual(home_cursor.read_text(), before)

    def test_cursor_override_refused_without_proof_including_project_guard(self) -> None:
        branch = "fix/cursor-guard"
        wt, _ = init_repo(self.root / "repos/nu", branch=branch, remote_url="https://github.com/example/nu.git")
        inspect_log = self.root / "inspect-log"
        home_cursor = self.home / ".cursor/hooks.json"
        proj_cursor = wt / ".cursor/hooks.json"
        nocursor = self.root / "inspect-nocursor.json"
        home_errors = self.orca_cursor_errors()
        substituted_errors = [*home_errors[:-1], self.orca_cursor_errors(proj_cursor)[-1]]

        def reset() -> None:
            home_cursor.unlink(missing_ok=True)
            proj_cursor.unlink(missing_ok=True)
            nocursor.unlink(missing_ok=True)
            inspect_log.unlink(missing_ok=True)

        cases = [
            ("missing home cursor hooks", lambda: (self.write_inspect(home_errors, []), self.write_inspect(None, [], path=nocursor)), "hook-errors=8", ["<unset>"]),
            ("project cursor hooks guard", lambda: (self.write_orca_home_cursor_hooks(), proj_cursor.parent.mkdir(parents=True, exist_ok=True), proj_cursor.write_text(json.dumps({"version": 1, "hooks": {"preToolUse": [{"command": "synthetic-guard"}]}})), self.write_inspect(home_errors, []), self.write_inspect(None, [], path=nocursor)), "hook-errors=8", ["<unset>"]),
            ("extra non-orca home entry", lambda: (self.write_orca_home_cursor_hooks({"stop": [{"command": f"/bin/sh {self.home / '.orca/agent-hooks/cursor-hook.sh'}", "timeout": 10}, {"command": "synthetic-extra"}]}), self.write_inspect(home_errors, []), self.write_inspect(None, [], path=nocursor)), "hook-errors=8", ["<unset>"]),
            ("enabled cursor hook present", lambda: (self.write_orca_home_cursor_hooks(), self.write_inspect(home_errors, [], extra_hooks=[{"event": "pre_tool_use", "hookType": "command", "target": "synthetic-cursor", "vendor": "cursor", "source": {"type": "user", "path": str(self.home / ".cursor")}, "matcher": None}]), self.write_inspect(None, [], path=nocursor)), "hook-errors=8", ["<unset>"]),
            ("substituted project path among eight", lambda: (self.write_orca_home_cursor_hooks(), self.write_inspect(substituted_errors, []), self.write_inspect(None, [], path=nocursor)), "hook-errors=8", ["<unset>", "false"]),
            ("different error remains after override", lambda: (self.write_orca_home_cursor_hooks(), self.write_inspect([*home_errors, "hook settings:setup[0].hooks[0] in /synthetic/settings.json: unknown hook event"], []), self.write_inspect(["hook settings:setup[0].hooks[0] in /synthetic/settings.json: unknown hook event"], [], path=nocursor)), "hook-errors=1", ["<unset>", "false"]),
            ("unexpected extra cursor error hidden", lambda: (self.write_orca_home_cursor_hooks(), self.write_inspect([*home_errors, f"hook hooks:session_start[0] in {home_cursor}: this Cursor hook won't run, because `[features] cursor_hook_entries` is off, so Grok runs none of this file's own entries"], []), self.write_inspect(None, [], path=nocursor)), "hook-errors=9", ["<unset>", "false"]),
        ]
        for name, setup, expected_out, expected_log in cases:
            with self.subTest(name):
                reset()
                setup()
                run_dir, repo = self.run_setup(wt, branch)
                with self.assertRaises(subprocess.CalledProcessError) as caught:
                    self.start_launch(run_dir, repo, "high", wt, "sess-cg", branch)
                self.assertEqual(caught.exception.output.strip(), expected_out)
                self.assertEqual(inspect_log.read_text().splitlines(), expected_log)
                self.assertFalse((run_dir / "agent.out").exists())
                self.assertFalse((run_dir / "cursor-hooks-disabled").exists())
        self.assertEqual(list(self.cci_log_dir.glob("*.json")), [])

    def test_inline_plugin_hooks_beside_orca_status_hooks_from_grok_and_claude_launch(self) -> None:
        branch = "fix/observed"
        wt, head = init_repo(self.root / "repos/xi", branch=branch, remote_url="https://github.com/example/xi.git")
        self.write_orca_home_cursor_hooks()
        self.write_claude_settings([[ORCA_STATUS_HANDLER]])
        grok_status = {"event": "user_prompt_submit", "hookType": "command", "target": ORCA_GROK_STATUS_TARGET, "source": {"type": "user", "path": str(self.home / ".grok/hooks")}, "matcher": None}
        file_plugin = {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "synthetic-guard", "timeout": 30}]}]}
        inline_plugin = {
            ".claude-plugin/plugin.json": {"name": "synthetic-inline", "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "synthetic-warm"}]}]}},
            ".cursor-plugin/plugin.json": {"name": "synthetic-inline", "hooks": "./.cursor-plugin/hooks.json"},
        }
        self.write_inspect([self.orca_async_error(), *self.orca_cursor_errors()], [file_plugin], (ORCA_STATUS_TARGET,), extra_hooks=[grok_status], inline_plugins=[inline_plugin])
        self.write_inspect([self.orca_async_error()], [file_plugin], (ORCA_STATUS_TARGET,), extra_hooks=[grok_status], inline_plugins=[inline_plugin], path=self.root / "inspect-nocursor.json")
        run_dir, repo = self.run_setup(wt, branch)
        cursor_hooks_env = self.root / "env-observed"
        (run_dir / "prompt.md").write_text(json.dumps({"tag": "observed", "record_cursor_hooks_env": str(cursor_hooks_env)}) + "\n")

        self.start_launch(run_dir, repo, "high", wt, "sess-ob", branch, check="hook-errors=0 exempt=orca-agent-status-async override=cursor-hooks-disabled")

        (record,) = self.wait_for_cci_records(1)
        self.assertEqual(record["kind"], "done")
        self.assertEqual(parse_exit_record(record["text"])["head"], head)
        self.assertEqual(cursor_hooks_env.read_text(), "false")

    def test_clean_plugin_hooks_launch(self) -> None:
        branch = "fix/clean"
        wt, head = init_repo(self.root / "repos/eta", branch=branch, remote_url="https://github.com/example/eta.git")
        run_dir, repo = self.run_setup(wt, branch)
        (run_dir / "prompt.md").write_text(json.dumps({"tag": "clean"}) + "\n")
        self.write_inspect(None, [{"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "synthetic-guard", "timeout": 30, "failClosed": True}]}]}])

        self.start_launch(run_dir, repo, "high", wt, "sess-k", branch)

        (record,) = self.wait_for_cci_records(1)
        self.assertEqual(record["kind"], "done")
        self.assertEqual(parse_exit_record(record["text"])["head"], head)

    def test_doc_removes_branch_only_path_and_routes_land_via_out(self) -> None:
        text = DOC.read_text()
        self.assertNotIn("<branch with / as ->", text)
        self.assertIn("mktemp -d", text)
        self.assertIn("terminal record's `out=` path", text)

    def test_doc_has_no_drive_requirement_or_refusal(self) -> None:
        text = DOC.read_text()
        self.assertNotIn("--drive", text)
        self.assertNotIn("cci me", text)
        self.assertNotIn("refused:", text)
        self.assertNotIn("drive", text.lower())
        self.assertIn("$CLAUDE_CODE_SESSION_ID", text)


if __name__ == "__main__":
    unittest.main()
