import itertools
import json
import marshal
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
from collections.abc import Callable, Iterator, MutableMapping
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest
from drive import (
    agents,
    answer,
    brief,
    card,
    cli,
    dashboard,
    github,
    install,
    land,
    launchd,
    limits,
    orca,
    page,
    picture,
    place,
    providers,
    public_check,
    reads,
    receiver,
    restack,
    served,
    settled,
    slack,
    stage,
    state,
    story,
    talk,
    view,
    watch,
)

SESSION = "session-under-test"
STANDING_FREEZE = {
    "freeze": {"id": "45ab54019c"},
    "text": "freeze 45ab54019c: everything until Nov 13, 5:00 PM for incident, set by Yasyf Mohamedali (to end it sooner, ask Yasyf Mohamedali, its owner, to lift it from its #releases post). Staging still ships.",
}
HELD_RELEASES = {
    "id": "15c4de1" + "0" * 33,
    "title": "Are releases frozen now that a teammate set a freeze in #releases?",
    "body": "no releases until I say we can again",
    "tags": ["scope:durable", "release-hold"],
    "created_at": "2026-11-13T19:09:39Z",
}
WRITTEN_AT = datetime(2026, 11, 10, 5, 0).astimezone()
LEAD = (
    "--headline",
    "His cards say why a change is made",
    "--because",
    "He could not tell from a card whether to merge its change",
    "--does",
    "Every card he taps opens with why, what and downstream",
    "--downstream",
    "Builders write four short lines for each PR they open",
)
DRIVE_TERMINAL = "term_drive"
BINDER_TERMINAL = "term_binder"
REAL_BINDER_TERMINAL = orca.binder_terminal
REAL_DRIVE_TERMINAL = orca.drive_terminal
REAL_DRIVE_CHECKOUT = state.drive_checkout
REAL_KEEP_LOGS = orca.keep_logs
REAL_SAVED_BRANCHES = github.saved_branches
REAL_SESSION_OF = orca.session_of
REAL_SESSION_TERMINALS = orca.session_terminals
REAL_SPRITES = orca.sprites
REAL_MARK_READ = orca.mark_read
REAL_UNREAD_RUNS = orca.unread_runs
SILENT_SPRITE = "ssh exited 255: Connection timed out during banner exchange"
REAL_KEEP_TRANSCRIPTS = orca.keep_transcripts
REAL_SPRITE_API = orca.sprite_api
SPRITE_HOME = Path("/home/sprite")
UNLISTED = "the Sprites API exited 56: curl: (56) The requested URL returned error: 404"
REAL_REGISTER = agents.register
REAL_CHECKOUT = orca.checkout
REAL_SPRITE_CONFIG = orca.sprite_config
REAL_MAILBOX = orca.mailbox
REAL_PLUGIN_COPIES_FIRST = install.plugin_copies_first
REAL_DOWN_MAC_BOXES = state.down_mac_boxes
REAL_SCRATCH = state.scratch
REAL_MACHINE = place.machine
SPRITE_CONFIG = "4b925c205080" + "0" * 52
LANE_SPEC = Path(__file__).resolve().parents[2] / "orca" / "lib" / "lane.json"
INSTALLED_PLUGINS = ("cc-review@cc-review", "datadog@claude-plugins-official", "long-running@skills", "captain-hook@captain-hook", "open-pr@skills")
SETTLED_NOTE = cli.settled_note
POST_ASK = cli.post_ask
SETTLED_MATCHED = settled.matched
SETTLED_RECORDED = settled.recorded
SETTLED_LISTED = settled.listed
SETTLED_LINE_ANSWERS = settled.line_answers
CAP_RULING = {"id": "be7bf2e", "asked": "Should a cloud agent's tree be capped at its team's agent limit?", "said": "1 but make that team default 300 not 30", "link": None}
TEAM = [
    {"name": "rowan", "real_name": "Rowan Vale", "email": "rowan@example.com"},
    {"name": "juniper.cole", "real_name": "Juniper Cole", "email": "juniper.cole@example.com"},
    {"name": "mac.ivers", "real_name": "Mac Ivers", "email": "mac.ivers@example.com"},
]
LIVE_WORKER = {
    "worker": {"state": "ready", "agentTerminalHandle": "term_live", "startOptions": {"worktree": "path:/work/live"}},
    "dispatch": {"runId": "run_live", "taskId": "task_live"},
    "projection": {"liveness": {"verdict": "live"}, "outcome": "in_progress", "attention": {"categories": []}},
    "terminal": {"handle": "term_live", "lastOutputAt": None},
}
CARD_BODY = """## Summary
`land.py` lands the PR once your tap comes in.

## What you'll hate most
It lands without a second look.

## His words, step by step
- "land it" beside `land.py:1`
"""

SEEDED_READER = "j0"
SEEDED_AT = "2026-01-01T00:00:00+00:00"
WORK_JOBS = ("builder", "codex", "design", "designer")

SEEDED_RESEARCH = """DONE researched the order
Researched:
rulings: none on the area
exists: none
open: none
"""

RESEARCH = """DONE researched the store copy
Researched:
rulings: none on the copy path
exists: supervisor/copies.rs store_copy_at copies one store
open: none
build: one store_copy_at call per stalled store
"""

LOCK_STALL = (
    "Drive tooling: one long drive command, a break-glass that ran 14 minutes on the previous release, held its release's lock the whole"
    " time, so every drive command that writes on the newer release waited with no output for up to 11 minutes, about 60 of them across every session"
)
LOCK_STALL_AGAIN = (
    "Drive tooling: one long command of a break-glass job on an older install held every newer verb, so for about ten minutes no session"
    " could add a job, post a record or start a handler"
)

SHORT_ASK = """ASK How should a finished run's files be laid out so its page opens without guessing?
Drive tooling: your pick decides how a finished run's files are laid out; a run is about 180 small files, each with its page map at the end, so the browser guesses where each map starts.
Recommended: one snapshot file per finished run, so any finished run opens in 3 requests.
Meanwhile nothing is built on either layout.
Show me:
1 · One snapshot file per finished run, the requests its page makes:
```http
GET snapshot.ltx      map at a fixed place
GET 2 page ranges
```

2 · A map file beside each journal file, the requests its page makes:
```http
GET journal/0001.map  the map, no guessing
GET journal/0001.ltx  one page range
... 180 files, two requests each
```
- One snapshot file per finished run, written when it ends, old runs backfilled: opens in 3 requests (recommended)
  When a run finishes, the uploader in `journal/snapshot.go` writes one snapshot.ltx to the team's bucket with its page map at a fixed place, and the run page's reader in `site/journal.js` reads that map, then 2 page ranges; a backfill writes one for each old run.
- A map file beside each journal file: no guessing, but one request per file and twice the objects
  Each journal upload in `journal/upload.go` also writes a map object beside its file in the team's bucket, and `site/journal.js` reads each map, then its page range; every journal upload pays one more object write.
- Map at the start of each file: changes the shared file format and still needs a length read first
  The shared LTX format in `journal/ltx.go` moves each file's page map to its start, so every reader and writer of journal files changes, and the run page still reads the map's length before the map and the range.

Findings:
Root cause: none: a design choice, with no defect behind it
Simplest: One snapshot file per finished run, written when it ends, old runs backfilled
Holds: none: no option changes code any job builds
(1) What a journal file is: a run's journal is a SQLite database, copied to the team's bucket as LTX files.
(2) Each LTX file ends with a page map; its length sits in the last 24 bytes.
"""
DESCRIPTION = "  The drive runs it once he picks it and keeps nothing past the run; it changes `lib/drive/cli.py` only.\n"
ANSWERED_CUT = """ASK Which cut ships the api hotfix: api alone everywhere but Acme's cluster, or the full release?
Drive tooling: your pick decides which cut ships the api hotfix.
- Api alone everywhere but Acme's cluster (recommended)
  Starts `release start --hotfix 101 --only api --without tnt-usw2-acme`, the hotfix's api change on every place but Acme's cluster.
- The full release
  Starts `release start`, every merged change on every place.

Findings:
Root cause: none: a pick of which cut ships
Simplest: Api alone everywhere but Acme's cluster
Holds: none: no option changes code any job builds
"""
CUT_LINK = "https://acme.slack.com/archives/D123/p1794400000000141"
CUT_PICK = {
    "id": "5d17d9c" + "0" * 33,
    "title": "Which cut ships the api hotfix: api alone everywhere but Acme's cluster, or the full release?",
    "body": "1 and then get Acme to the same the others are",
    "tags": ["scope:durable"],
    "created_at": "2026-11-14T06:11:19Z",
}
CUT_TAP = CUT_PICK | {"id": "7ab1e20" + "0" * 33, "body": "The full release"}
SANDSQL_NOTE = {
    "id": "3e6822d" + "0" * 33,
    "title": "Release-order constraint: no SandSQL cut carries #55980 (catalog schema change at the cut) before its branch has run on frozen staging",
    "body": "Constraint for whoever starts production cuts: no `tools/ci release start` whose targets include sandsql ships a commit holding #55980 to plat-usw2-prod until a record shows its branch ran on frozen staging.\n",
    "tags": ["drive:demo", "release-order"],
}
SAND_NEXT_NOTE = {
    "id": "1510272" + "0" * 33,
    "title": "Release-order hazard: no sand-next cut from dev before the AskSmallModel reply-trim fix is in it (untitled Iris chats since #53949)",
    "body": "No sand-next cut from dev before the trim fix.\n",
    "tags": ["drive:demo", "release-order"],
}
ACME_CUT = "tools/ci release start --hotfix 101 --only api --from releases/2026-11-13/29 --without plat-usw2-staging,plat-usw2-prod,tnt-usw2-north --order {}"
KEPT_BRIEFS = itertools.count(1)


def explained(block: str) -> str:
    """The block with the plain-text description `drive job ask` asks of every option under each option above its findings."""
    lines, fenced, findings = [], False, False
    for line in block.splitlines(keepends=True):
        lines.append(line)
        fenced ^= line.lstrip().startswith("```")
        findings = findings or line.startswith("Findings:")
        if line.startswith("- ") and not (fenced or findings):
            lines.append(("" if line.endswith("\n") else "\n") + DESCRIPTION)
    return "".join(lines)


def unheld(text: str) -> str:
    """The text a worker got, less the Holds now block stage.holds_now ends it with."""
    return text.split(f"\n{state.HOLDS_NOW}")[0].rstrip()


@dataclass(eq=False)
class Unheld:
    """Equal to a text sent to a worker whose words before its Holds now block are these."""

    words: str

    def __eq__(self, sent: object) -> bool:
        return isinstance(sent, str) and unheld(sent) == self.words


def kept_brief(text: str, name: str = "demo") -> str:
    """The `Read your brief first:` line of the text kept as a brief in the drive's jobs folder, where the drive writes every brief, its Drive line naming a job the drive holds none of when the text names none."""
    path = state.drive_dir(name) / "jobs" / f"typed-{next(KEPT_BRIEFS)}.brief.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if brief.BRIEF_JOB.search(text) else f"{text}\nDrive: {name}, order o0, job j99999\n")
    return f"Read your brief first: {path}"


def git_in(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    return subprocess.run(["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True).stdout.strip()


def own_time(monkeypatch: pytest.MonkeyPatch, module: ModuleType, **calls: Callable) -> None:
    monkeypatch.setattr(module, "time", SimpleNamespace(**vars(time) | calls))


def staged(stage: Callable[[watch.Watcher, datetime], list[str]], watching: watch.Watcher, moment: datetime) -> list[str]:
    """A watch stage's lines as its pass takes them: those it joined to the watcher's made lines at its save, then those it returned."""
    returned = stage(watching, moment)
    made, watching.made = watching.made, []
    return [*made, *returned]


def said_lines(stage: Callable[[watch.Watcher, datetime], list[str]], watching: watch.Watcher, moment: datetime) -> list[str]:
    """A watch stage's lines as its coordinator hears them: its staged lines, then those of the returned events it wrote."""
    return [*staged(stage, watching, moment), *watch.event_lines(watching)]


def commit_files(repo: Path, message: str, files: dict[str, str]) -> str:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    git_in(repo, "add", "-A")
    git_in(repo, "commit", "-q", "-m", message)
    return git_in(repo, "rev-parse", "HEAD")


def cloned(tmp_path: Path, name: str, files: dict[str, str] | None = None) -> str:
    """Commit files, by default an .orca.json, on main of an origin that the drive's coordinator checkout is a clone of, both made on the first call, as the drive's checkout is moved to before a launch; main's head."""
    origin, clone = tmp_path / "origin", tmp_path / "clone"
    if not origin.exists():
        origin.mkdir()
        git_in(origin, "init", "-q", "-b", "main")
    head = commit_files(origin, "the launch files", files or {".orca.json": "{}"})
    if not clone.exists():
        git_in(tmp_path, "clone", "-q", str(origin), str(clone))
        with edit(name) as data:
            data["roles"]["coordinator"]["cwd"] = str(clone)
    return head


FAKE_CCX = """#!/bin/sh
[ "$1 $2 $3 $5 $6" = "vcs worktree add --jj none" ] || exit 64
echo "$4" >>"{made}"
git show-ref -q --verify "refs/heads/$4" && exec git worktree add -q "{root}/$4" "$4"
git fetch -q --no-tags --no-write-fetch-head origin +refs/heads/main:refs/remotes/origin/main || exit 1
exec git worktree add -q -b "$4" "{root}/$4" origin/main
"""


@pytest.fixture
def ccx_worktrees(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A ccx first on PATH whose vcs worktree add makes a git worktree under the folder it returns, as ccx does under its worktree root, on the local branch it names as that branch stands, or else on a new branch cut from origin/main once it fetched origin's main into it, as ccx fetches the trunk, naming each branch it made in that folder's made file."""
    root, bin_dir = tmp_path / "worktrees", tmp_path / "ccx-bin"
    root.mkdir()
    bin_dir.mkdir()
    monkeypatch.setattr(orca, "CHECKOUT_FRESH", 0)
    (bin_dir / "ccx").write_text(FAKE_CCX.format(made=root / "made", root=root))
    (bin_dir / "ccx").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    return root


@pytest.fixture
def state_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "long-running"
    monkeypatch.delenv("LONG_RUNNING_STATE", raising=False)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", SESSION)
    monkeypatch.delenv(state.DRIVE_ENV, raising=False)
    monkeypatch.setenv("ORCA_TERMINAL_HANDLE", "term_outer")
    monkeypatch.setenv("TMUX", "/private/tmp/tmux-501/default,1,0")
    monkeypatch.chdir(tmp_path)
    return root


@pytest.fixture
def held_port(monkeypatch: pytest.MonkeyPatch) -> Iterator[int]:
    """A loopback port held listening for the whole test and handed to each socket.create_server asking for it, so no other xdist worker can take the port between picking it and the code under test binding it."""
    held = socket.create_server((dashboard.LOOPBACK, 0))
    port = held.getsockname()[1]
    create_server = socket.create_server
    monkeypatch.setattr(socket, "create_server", lambda address, **kwargs: held if address == (dashboard.LOOPBACK, port) else create_server(address, **kwargs))
    with held:
        yield port


def kept_research(name: str, order_id: str, parts: list[str]) -> None:
    """Keep reader j0's research on these parts of the order, numbered below and stamped before every job a test adds, as a build order's reader keeps it before its builder starts."""
    with edit(name) as data:
        order = data["orders"][order_id]
        reader = data["jobs"].setdefault(SEEDED_READER, state.new_job(order_id, "reader", "research: the order", [], SEEDED_AT) | {"state": "done", "said": None})
        held = reader["parts"] if reader["order"] == order_id else reader["carries"].setdefault(order_id, [])
        held.extend(part for part in parts if part not in held)
        if SEEDED_READER not in order["jobs"]:
            order["jobs"].insert(0, SEEDED_READER)
    if not state.returns(name, SEEDED_READER):
        state.keep_report(name, SEEDED_READER, state.opening(SEEDED_RESEARCH), SEEDED_RESEARCH)


def started(name: str, *job_ids: str) -> None:
    """Start each job as its worker's start does, by state.start, so a job drive job add recorded not started runs."""
    with edit(name) as data:
        for job_id in job_ids:
            state.start(data["jobs"][job_id])


def flag_values(argv: tuple[str, ...], flag: str) -> list[str]:
    return [value for given, value in itertools.pairwise(argv) if given == flag]


@pytest.fixture
def run(state_root: Path, capsys: pytest.CaptureFixture[str]) -> Callable[..., tuple[int, str]]:
    """Run a drive verb as its command line does, an order added with no --kind being a build whose reader j0 kept research on each part a builder, codex or design job that waits on research is then added on, as its reader does before the coordinator adds any builder."""
    unkinded: set[tuple[str, str]] = set()

    def invoke(*argv: str) -> tuple[int, str]:
        if argv[:2] == ("job", "add") and set(argv[2:3]) & set(WORK_JOBS):
            name = state.resolve(next(iter(flag_values(argv, "--drive")), None))
            if (name, order_id := next(iter(flag_values(argv, "--order")), "")) in unkinded:
                order = state.load(name)["orders"][order_id]
                parts = flag_values(argv, "--part") or list(order["parts"])
                at_once = bool({"--lands", "--release", "--builds-nothing"} & set(argv)) or argv[2] == "builder" and "--branch" in argv
                if not at_once and brief.waits_on_research(order, "design" if argv[2] == "designer" else argv[2], parts):
                    kept_research(name, order_id, parts)
        code = cli.main(list(argv))
        out = capsys.readouterr().out.strip()
        if code == 0 and argv[:2] == ("order", "add") and "--kind" not in argv:
            unkinded.add((state.resolve(next(iter(flag_values(argv, "--drive")), None)), json.loads(out)["id"] if "--json" in argv else out.splitlines()[0]))
        return code, out

    return invoke


@pytest.fixture
def demo(run: Callable[..., tuple[int, str]]) -> str:
    run("start", "demo", "--role", "coordinator")
    return "demo"


@pytest.fixture
def communicator(run: Callable[..., tuple[int, str]], demo: str) -> str:
    run("start", demo, "--role", "communicator")
    with edit(demo) as data:
        data["roles"]["coordinator"]["session"] = "elsewhere"
    return demo


@pytest.fixture
def meta(run: Callable[..., tuple[int, str]], demo: str) -> str:
    run("start", demo, "--role", "meta")
    with edit(demo) as data:
        data["roles"]["coordinator"]["session"] = "elsewhere"
    return demo


RESTACK = restack.restack


@pytest.fixture(autouse=True)
def seats_end_in_memory(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    """No test ends a real cci alias, Claude session or tmux session when the watch retires a priority seat; each end is kept for a test to read."""
    ended: list[tuple[str, str]] = []
    monkeypatch.setattr(watch, "seat_ended", lambda alias, session: ended.append((alias, session)))
    return ended


@pytest.fixture(autouse=True)
def live_read_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every test's release live read runs in its own call, never in the watch process's shared background copy."""
    monkeypatch.setattr(watch, "LIVE_SHARED", False)


@pytest.fixture(autouse=True)
def hands_off_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every watch ends for a newer install at its first pass boundary, never waiting out HAND_OFF_EVERY, outside the test of that wait."""
    monkeypatch.setattr(watch, "HAND_OFF_EVERY", timedelta(0))


@pytest.fixture(autouse=True)
def restacks(monkeypatch: pytest.MonkeyPatch) -> None:
    """No watch pass restacks a stack outside the tests that call RESTACK, since each would fetch its branches from GitHub."""
    monkeypatch.setattr(restack, "restack", lambda name, keys, seen: [])


@pytest.fixture(autouse=True)
def written_at(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every write the typed-time check reads is stamped WRITTEN_AT, so a clock time in a test's words is past or to come by the test, never by when it runs."""
    monkeypatch.setattr(limits, "now", lambda: WRITTEN_AT)


@pytest.fixture(autouse=True)
def judged_pictures(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every test keeps the verdicts on which fences illustrate something under its own state root, never the real one or another test's."""
    monkeypatch.delenv("LONG_RUNNING_STATE", raising=False)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))


@pytest.fixture(autouse=True)
def real_drive(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every test's drive takes a real drive's paths, its sessions, watch, webhooks and dashboard each stubbed, though its state root is the test's own folder, which state.scratch reads as a script's drive; each launch agent it would load reads as loaded already, so none is; a test of a scratch drive puts back REAL_SCRATCH."""
    monkeypatch.setattr(state, "scratch", lambda: False)
    monkeypatch.setattr(launchd, "kept", lambda label: True)
    monkeypatch.setattr(launchd, "launchctl", lambda *args: None)


@pytest.fixture(autouse=True)
def session_clone_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every test's repository settings come from the session's own clone, as they do while no drive checkout exists, so no settings read runs git to list a test folder's worktrees."""
    monkeypatch.setattr(state, "drive_checkout", lambda name, clone: Path(clone))


@pytest.fixture(autouse=True)
def drive_interpreter(tmp_path: Path) -> None:
    """Every test's state root records the interpreter running the tests as the drive's own, as hooks/installed.py records the drive's, so each proof file a test keeps has that interpreter's folder pinned first on its PATH."""
    record = tmp_path / "long-running" / "interpreter"
    record.parent.mkdir(exist_ok=True)
    record.write_text(f"{sys.executable}\n")


@pytest.fixture(autouse=True)
def lane_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every session the drive starts reads the lane settings this tree's orca plugin ships, never an install of this Mac's."""
    monkeypatch.setattr(agents, "lane_spec", lambda: json.loads(LANE_SPEC.read_text()))


@pytest.fixture(autouse=True)
def plugins_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every leaf session the drive starts reads INSTALLED_PLUGINS as the plugins installed, never this Mac's."""
    monkeypatch.setattr(agents, "plugin_keys", lambda: list(INSTALLED_PLUGINS))


@pytest.fixture(autouse=True)
def drive_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every drive speaks to Orca as the terminals of its own it already keeps, never ones Orca opens for the test."""
    monkeypatch.setattr(orca, "drive_terminal", lambda drive: DRIVE_TERMINAL)
    monkeypatch.setattr(orca, "binder_terminal", lambda drive: BINDER_TERMINAL)
    monkeypatch.setattr(orca, "FENCED_RUNS", set())
    monkeypatch.setattr(orca, "MAIL_READ", {})
    monkeypatch.setattr(orca, "MAIL_SHARED_SECONDS", 0)
    monkeypatch.setattr(brief, "RECORD_KEPT_SECONDS", 0)
    monkeypatch.setattr(github, "signatures", lambda keys: ({}, github.GithubError("no signatures read in tests")))
    for kept in (restack.trunk_subjects, restack.subjects, restack.changed):
        kept.cache_clear()


@pytest.fixture(autouse=True)
def marked_read(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each Run whose lane mail the watch marked read, in turn; a test of the mark itself calls REAL_MARK_READ."""
    marked: list[str] = []
    monkeypatch.setattr(orca, "mark_read", lambda drive, run: marked.append(run))
    monkeypatch.setattr(orca, "unread_runs", list)
    return marked


@pytest.fixture(autouse=True)
def sprites_listed(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    """The Sprites every `sprite list` names, none until a test adds one; a test of the list itself calls REAL_SPRITES."""
    listed: set[str] = set()
    monkeypatch.setattr(orca, "sprites", lambda: listed)
    return listed


@pytest.fixture(autouse=True)
def runs_in(monkeypatch: pytest.MonkeyPatch) -> dict[str, list[dict]]:
    """The Orca terminals each session runs in, as every read of them finds them, none for a session it holds none for; a test of the read itself calls REAL_SESSION_TERMINALS."""
    terminals: dict[str, list[dict]] = {}
    monkeypatch.setattr(orca, "session_terminals", lambda sessions: {session: terminals.get(session, []) for session in sessions})
    return terminals


@pytest.fixture(autouse=True)
def cards_drawn(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """Each card drive job ask or the watch draws, at a link of its own recorded on its question as talk.posted records it, under waits ids minted 7, 8, … in turn; a test of the draw itself puts back POST_ASK."""
    drawn: list[dict] = []
    minted = itertools.count(7)

    def post(name: str, job_id: str, file: Path, card: dict, read: tuple[str, str | None] | None = None) -> str:
        drawn.append({"job": job_id, "file": str(file)} | card)
        link = drawn_card(len(drawn))
        cli.follow_card(name, card["waits"], set(), link)
        return f"his card {link} asks it under {card['waits']}"

    monkeypatch.setattr(cli, "post_ask", post)
    monkeypatch.setattr(state, "new_waits", lambda name, job_id: f"{name}:{job_id}-{next(minted)}")
    return drawn


def drawn_card(n: int) -> str:
    return f"https://acme.slack.com/archives/D123/p{1794400000000100 + n}"


def answered_cut(run: Callable[..., tuple[int, str]], demo: str, answers: list[dict], card: str = ANSWERED_CUT) -> None:
    """His answers to a kept card, by default one whose first option names the api hotfix everywhere but Acme's cluster, each kept by `drive answer` at that card's link, Acme's env file in the drive's checkout naming its team, and the env files of two staging places, a sandbox and a production one giving their stages."""
    run("order", "add", "--title", "Short title", "--project", "The drive", "--workstream", "Drive tooling", "ship the api hotfix")
    run("job", "add", "builder", "--order", "o1", "--goal", "pick the cut")
    data = state.load(demo)
    envs = Path(data["roles"]["coordinator"]["cwd"]) / "infra" / "envs"
    envs.mkdir(parents=True, exist_ok=True)
    (envs / "tnt-usw2-acme.yaml").write_text("env: tnt-usw2-acme\ntenants:\n- stage: acme\n  name: acme\n  displayName: Acme\nsandsql:\n  name: northwind\n")
    for place, marked in (("plat-usw2-staging", "staging"), ("plat-gbl-staging", "staging"), ("plat-usw2-sandbox", "sandbox"), ("plat-usw2-prod", "prod\nprod: true")):
        (envs / f"{place}.yaml").write_text(f"id: {place}\ntier: plat\nstage: {marked}\ncloud:\n  kind: aws\n")
    kept = state.drive_dir(demo) / "asks" / "j1-cut.md"
    kept.parent.mkdir(exist_ok=True)
    kept.write_text(card)
    with edit(demo) as data:
        said = state.stamp()
        closed = state.new_close("answered", answers[0]["body"], CUT_LINK, seq="7")
        data["jobs"]["j1"]["questions"].append(state.new_question(str(kept), answers[0]["title"], said, card=CUT_LINK, closed=closed))
        data["answers"] |= {answer["id"]: {"words": answer["body"], "link": CUT_LINK, "at": said, "said": said, "cards": {}, "jobs": {}} for answer in answers}


@pytest.fixture(autouse=True)
def closed(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    urls: list[str] = []
    monkeypatch.setattr(github, "close", urls.append)
    return urls


@pytest.fixture(autouse=True)
def drawn(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    pages: list[str] = []
    monkeypatch.setattr(view, "cards", lambda name: view.NO_CARDS)
    monkeypatch.setattr(dashboard, "tailnet", lambda: None)
    monkeypatch.setattr(page, "draw", lambda name, seat, title, markdown: pages.append(markdown) or page.Drawn("https://slack.example/docs/T1/F1", False))
    return pages


@pytest.fixture(autouse=True)
def landers(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, ...]]:
    started: list[tuple[str, ...]] = []
    monkeypatch.setattr(land, "spawn", lambda name, keys, token: started.append(keys) or os.getpid())
    monkeypatch.setattr(land, "unqueue", lambda name, keys, why, token: started.append(("--dequeue", *keys)) or os.getpid())
    monkeypatch.setattr(github, "default_branch", lambda repo: "main")
    monkeypatch.setattr(github, "below", lambda key: [])
    return started


@contextmanager
def edit(name: str) -> Iterator[dict]:
    """Load a test's drive whole, yield it for changes and save it whole on exit, as a fixture sets a drive up, telling each session the save took open orders from; inside a batch, keep the changes on its copy for its one save; inside a write's change of the same drive it raises, as a nested write does."""
    state.unnested(name)
    if name in state.BATCHED:
        data = state.load(name)
        yield data
        state.BATCHED[name] = marshal.dumps(data)
        return
    state.moved(name)
    with state.editing(name):
        data = state.load(name)
        before = state.holding_lanes(data)
        yield data
        state.save(name, data)
        state.tell_moved(name, data, before)


def unreserved(args: list[str]) -> list[str]:
    """A drive verb's argv as a launch started it, less the --reserved token, which is new on every reservation."""
    return [arg for at, arg in enumerate(args) if arg != "--reserved" and (at == 0 or args[at - 1] != "--reserved")]


def claim_of(record: dict) -> dict:
    """What a reservation record keeps beside its token, starter, child and members: its state and the fields its site merged in, the same on every run."""
    return {field: value for field, value in record.items() if field not in ("token", "members", "starter", "child", "launched_at")}


GONE_PID = 999_999_999


def lander_exited(name: str, *keys: str) -> None:
    """End the try a lander holds on each of keys as its `drive pr land` exiting does: adopted by a child that no longer runs, so state.holder reads no one holding it and the next lander may take its PRs."""
    with edit(name) as data:
        for key in keys:
            data["prs"][key]["lander"] |= {"state": "adopted", "child": state.born(GONE_PID)}


def dequeuer_exited(name: str, *keys: str) -> None:
    """End the dequeue a halt reserved on each of keys as its `drive pr land --dequeue` exiting does: adopted by a child that no longer runs, so dequeuing() reads it done and the next lander may take its PRs."""
    with edit(name) as data:
        for key in keys:
            data["prs"][key]["lander"]["dequeue"] |= {"state": "adopted", "child": state.born(GONE_PID)}


def adopted_as(name: str, args: list[str], pid: int) -> int:
    """Adopt, as the child the launch args start would on its first step, the reservation they name by --reserved, wherever the drive holds it, naming pid as that child, so a test reads the child's liveness by pid as a real launch's; pid."""
    if "--reserved" not in args:
        return pid
    token = args[args.index("--reserved") + 1]

    def found(value: object) -> None:
        if isinstance(value, MutableMapping):
            if value.get("token") == token:
                value |= {"state": "adopted", "child": state.born(pid)}
            for each in value.values():
                found(each)
        elif isinstance(value, list):
            for each in value:
                found(each)

    state.write(name, found)
    return pid


@pytest.fixture(autouse=True)
def provers(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    started: list[str] = []
    monkeypatch.setattr(watch, "prove", lambda name, job_id, token: started.append(job_id) or os.getpid())
    return started


@pytest.fixture(autouse=True)
def base_providers(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every drive's providers, and every hook's, the HOME fakes for the roles HOME names and the base classes, which do nothing, for the rest, unless a test names its own by provide()."""
    provide(monkeypatch, Path())


def provide(monkeypatch: pytest.MonkeyPatch, checkout: Path, **roles: type[providers.Provider]) -> None:
    """Give every drive and every hook the providers roles names over HOME, each running its commands in checkout, the base class for each role neither names."""
    built = {role: made(checkout, checkout, {}) for role, made in (HOME | roles).items()}
    monkeypatch.setattr(providers, "of", lambda data: providers.Providers(None, {}, **built))
    monkeypatch.setattr(providers, "at", lambda clone, checkout=None: providers.Providers(None, {}, **built))
    monkeypatch.setattr(providers, "default_head", lambda clone: "0" * 40)


QUEUE_REASON = (
    "Refused on purpose: {key} lands only through the Trunk merge queue, since every other way into Forge-AI/monorepo"
    " skips the checks it runs. Enqueue it with `.agents/skills/submit-pr/scripts/stack-enqueue <PR>...`, naming every"
    ' PR of its stack. An incident fix skips the queue only once `drive pr set <url> --exempt "incident fix"` records it'
)


class GuardedRepo(providers.RepoProvider):
    guarded_owner = "forge-ai"
    review_ask = "@forge-pr-reviewer review"
    research_tools = frozenset({"bk", "tools/ci"})


class NamedRepo(GuardedRepo):
    name = "Forge-AI/monorepo"


class HomeRepo(NamedRepo):

    def queue(self) -> providers.Queue:
        commands = ((("ci", "trunk", "submit"), frozenset({"priority"}), ()), (("stack-enqueue",), frozenset(), ("check", "status", "dequeue")))
        return providers.Queue(".agents/skills/submit-pr/scripts/stack-enqueue", commands, QUEUE_REASON)


class HomeStaging(providers.StagingProvider):
    env = "plat-usw2-staging"


class HomeMacBox(providers.MacBoxProvider):
    builds = frozenset({"iris-desktop", "sand-next"})
    signed_in_step = "mac-box-approve"


class HomeBuild(providers.BuildProvider):
    build_url = re.compile(r"https://buildkite\.com/(?P<pipeline>[\w-]+/[\w-]+)/builds/(?P<number>\d+)")
    receiver_path = "/buildkite"
    graders = "Buildkite and forge-pr-reviewer"

    def read(self, build: re.Match) -> dict:
        return json.loads(github.run(["bk", "build", "view", build["number"], "-p", build["pipeline"], "-o", "json"]) or "{}")

    def builds(self, links: list[str], fields: str) -> dict[str, dict | None]:
        slugs = [f"{found['pipeline']}/{found['number']}" for found in map(self.build_url.fullmatch, links)]
        query = "{ " + " ".join(f"b{at}: build(slug: {json.dumps(slug)}) {{ {fields} }}" for at, slug in enumerate(slugs)) + " }"
        read = json.loads(reads.run([str(self.checkout / "tools" / "ci"), "bk", "graphql", query], self.checkout))
        return {link: read[f"b{at}"] for at, link in enumerate(links)}

    def log_tip(self, job_url: str) -> str:
        return f"`tools/ci bk log '{job_url}'`"

    def retried(self, words: list[str]) -> dict | None:
        if Path(words[0]).name not in CI_BINARIES or {"-h", "--help", "-help"} & set(words):
            return None
        for path, valued in (("bk", "rerun"), frozenset({"--unit", "-unit", "--count", "-count"})), (("bk", "api"), frozenset({"-X", "--X", "-d", "--d"})):
            positionals, values = operands(words[1:], valued)
            if tuple(positionals[: len(path)]) != path:
                continue
            args, step = positionals[len(path) :], f"ci {' '.join(path)}"
            if path == ("bk", "rerun"):
                if len(args) != 2:
                    return None
                dev = args[1] == "dev"
                return {"step": step, "pipeline": f"forge/{args[0]}", "build": None if dev else args[1], "job": None, "branch": args[1] if dev else None}
            method = values.get("-X") or values.get("--X") or "GET"
            if method.upper() == "GET" or not (found := RETRY_PATH.search(next(iter(args), ""))):
                return None
            return {"step": step, "pipeline": f"{found['org'] or 'forge'}/{found['pipeline']}", "build": found["number"], "job": found["job"], "branch": None}
        return None


CI_BINARIES = frozenset({"ci", "ci.dev"})
RELEASE_VALUED = frozenset({"groups", "targets", "hotfix", "landed", "exclude", "only", "without", "env", "from", "order", "stack", "commit"})
PULL_WORDS = re.compile(r"(?:#?\d+,?)+")
RELEASE_NAMES = re.compile(r"[,\s]+")
RELEASE_BUILDS = re.compile(r"(?:^|/)pipelines/release/builds(?:/([^/\s?]+))?(?:[/?]|$)")
RETRY_PATH = re.compile(r"(?:^|/)(?:organizations/(?P<org>[\w-]+)/)?pipelines/(?P<pipeline>[\w.-]+)/builds/(?P<number>\d+)/(?:jobs/(?P<job>[\w-]+)/retry|rebuild)/?$")


def operands(words: list[str], valued: frozenset[str]) -> tuple[list[str], dict[str, str]]:
    positionals, values, rest = [], {}, iter(words)
    for word in rest:
        flag, given, value = word.partition("=")
        if not word.startswith("-"):
            positionals.append(word)
        elif given:
            values[flag] = value
        else:
            values[word] = next(rest, "") if word in valued else ""
    return positionals, values


class HomeRelease(providers.ReleaseProvider):
    """The monorepo's release starts and writes as its provider reads them: `ci release start` and `hotfix` words, `ci release`, `ci bk rerun|cancel release`, `ci bk api` writes to release builds and `ci cluster-job`, its reads through github.build, and its rehearsal envs."""

    rehearsal_envs = frozenset({"plat-usw2-staging", "plat-usw2-sandbox"})

    def gives_way(self, words: list[str]) -> bool:
        return "--for-production" in words

    def start(self, words: list[str]) -> dict[str, tuple[str, ...]] | None:
        if Path(words[0]).name not in CI_BINARIES or words[1:2] != ["release"] or words[2:3] not in (["start"], ["hotfix"]):
            return None
        flags: dict[str, list[str]] = {}
        rest = iter(words[3:])
        for word in rest:
            name, given, value = word.removeprefix("--").partition("=")
            if not word.startswith("--"):
                name, value = "hotfix" if words[2] == "hotfix" and PULL_WORDS.fullmatch(word) else "targets", word
            elif not given:
                value = next(rest, "") if name in RELEASE_VALUED else "true"
            flags.setdefault("targets" if name == "groups" else name, []).extend(filter(None, RELEASE_NAMES.split(value.replace("#", ""))))
        release = {name: tuple(sorted(values)) for name, values in flags.items() if name != "json"}
        stacks = [stack.partition("/") for stack in release.get("stack", ())]
        read = {name: values for name, values in release.items() if name not in ("stack", "commit")}
        for name, values in (("targets", [project for project, _, _ in stacks]), ("env", [env for _, _, env in stacks]), ("from", release.get("commit", ()))):
            if values:
                read[name] = tuple(sorted({*read.get(name, ()), *values}))
        return read

    def mutation(self, words: list[str]) -> dict | None:
        if Path(words[0]).name not in CI_BINARIES:
            return None
        if words[1:2] == ["release"]:
            return {"kind": "release", "verb": next(iter(words[2:3]), None)}
        if words[1:2] == ["cluster-job"]:
            flags, rest = {}, iter(words[2:])
            for word in rest:
                flag, given, value = word.partition("=")
                if flag in ("--cluster", "--cronjob", "--reason"):
                    flags[{"--cluster": "cluster", "--cronjob": "cronJob", "--reason": "reason"}[flag]] = value if given else next(rest, "")
            return {"kind": "job", "job": {"cronJob": "", "reason": ""} | flags if "cluster" in flags else None}
        if words[1:2] == ["bk"] and words[2:3] in (["rerun"], ["cancel"]) and words[3:4] == ["release"]:
            return {"kind": "write", "verb": words[2], "build": next(iter(words[4:5]), None), "job": None}
        if words[1:3] != ["bk", "api"] or not (named := next(filter(None, map(RELEASE_BUILDS.search, words[3:])), None)):
            return None
        flags, rest = {"method": "GET", "body": ""}, iter(words[3:])
        for word in rest:
            flag, given, value = word.partition("=")
            if flag in ("-X", "--X", "-d", "--d"):
                flags["method" if flag.endswith("X") else "body"] = value if given else next(rest, "")
        if flags["method"].upper() == "GET":
            return None
        return {"kind": "write", "verb": "api", "build": named[1], "job": None if named[1] else created_job(flags["body"])}

    def cut(self, build: str) -> bool:
        return bool(github.build("forge/release", build)["env"].get("RELEASE_START"))

    def build_job(self, build: str) -> dict | None:
        job = json.loads(github.build("forge/release", build)["env"].get("CLUSTER_JOB") or "{}")
        return job if job.get("cluster") else None


def created_job(body: str) -> dict | None:
    with suppress(json.JSONDecodeError):
        match json.loads(body):
            case {"env": {"CLUSTER_JOB": str(said)} as env} if len(env) == 1:
                match json.loads(said):
                    case {"cluster": str(cluster)} as job if cluster and all(isinstance(job.get(key, ""), str) for key in ("cronJob", "reason")):
                        return {"cronJob": "", "reason": ""} | job
    return None


HOME: dict[str, type[providers.Provider]] = {"repo": GuardedRepo, "release": HomeRelease, "staging": HomeStaging, "mac_box": HomeMacBox, "build": HomeBuild}


@pytest.fixture
def home_repo(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """The drive's repository the HomeRepo fake, whose PRs are its own and land through its merge queue, over the HOME fakes, with no PR reaching any release unless the test reads its reach itself."""
    provide(monkeypatch, tmp_path, repo=HomeRepo)
    monkeypatch.setattr(cli, "release_reach", lambda name, data, keys: {})


@pytest.fixture
def named_repo(monkeypatch: pytest.MonkeyPatch) -> None:
    """The drive's repository the HOME fakes under the monorepo's name, with no merge queue, so its PRs' staging rows and commit links name it."""
    provide(monkeypatch, Path(), repo=NamedRepo)


class SelectRelease(HomeRelease):
    def components(self, pr: str, paths: list[str], head: str | None) -> dict:
        request = {"body": "", "paths": paths} | ({"head": head} if head else {})
        return self.json("tools/ci release select --pr {pr}", stdin=json.dumps(request), pr=pr)


MONOREPO_DANGEROUS = re.compile(
    r"migrations?/|backfill|bucketdelete/|sandsql|sanddb|^go/sand/(?:next/)?internal/(?:builtin|irisbuiltins|parser|checker|compiler|vm\w*|runtime-api)/"
    r"|^api/src/modules/runtimeApi/|^common/src/iris/appShell/",
    re.IGNORECASE,
)
ENV_STAGE = re.compile(r"^stage: *(\S+) *$", re.MULTILINE)
ENV_PROD = re.compile(r"^prod: *true *$", re.MULTILINE)
ENV_TENANTS = re.compile(r"^tenants:\n((?:[ -].*(?:\n|$))*)", re.MULTILINE)
ENV_TEAM_NAME = re.compile(r"^[ -] (?:name|displayName): *(.+?) *$", re.MULTILINE)
TARGETS = re.compile(r"^targets:\n((?:[ -].*(?:\n|$))*)", re.MULTILINE)
TARGET = re.compile(r"^  ([a-z0-9][a-z0-9-]*):\n((?:    .*(?:\n|$))*)", re.MULTILINE)
INLINE_PARTS = re.compile(r"^    components: \[([^\]]*)\]", re.MULTILINE)
LISTED_PARTS = re.compile(r"^    components:\n((?:    - .*(?:\n|$))+)", re.MULTILINE)
LIVE_SAND_NEXT = re.compile(r"^#\d+\s+passed\s+(?:manual )?(?:release|hotfix|rollback)\s.*?\s(?P<commit>[0-9a-f]{7,40})\s+(?:not )?started\b", re.MULTILINE)
DRY_RUN = "start the release dry run of each component staging has no copy of: `tools/ci release start <each target holding them> --only <those components> --emergency --dry-run`"
MAC_BOX_CASES = "; {tested} changes the dashboard, so run its cases on a Mac box too: `tools/ci mac-box prove <box> --commit {live}`"
MAC_BOX_OWN_HEAD = "; {tested} changes iris-desktop or sand-next too, so run them again after `tools/ci mac-box prove <box> --commit <its head's full sha>`"
LIVE_UNREAD = "; the drive could not read that commit ({error}), so read it first"


class MonorepoPaths(GuardedRepo):
    """The monorepo's path reads, as its own providers make them, naming no repository."""

    def ci_config(self, path: str) -> bool:
        return bool(re.match(r"^\.(?:buildkite|github)/", path))

    def checkout_tools(self, path: str) -> bool:
        return bool(re.search(r"^(?:go|infra)/ci/|^tools/ci(?:-ts)?(?:/|$)", path))

    def dangerous_paths(self, paths: list[str]) -> list[str]:
        return [path for path in paths if MONOREPO_DANGEROUS.search(path)]


class MonorepoRepo(MonorepoPaths, HomeRepo):
    """The monorepo's path reads under its name."""


class EnvsRelease(HomeRelease):
    """The monorepo's release reads run through reads.run in the checkout, so a test's argv intercepts answer them, and its places read from the checkout's infra/envs files."""

    def live(self) -> list[dict]:
        return json.loads(reads.run([str(self.checkout / "tools" / "ci"), "release", "live", "--json"], self.checkout))

    def place(self, env: str) -> providers.Place:
        path = self.checkout / "infra" / "envs" / f"{env}.yaml"
        text = path.read_text() if path.is_file() else ""
        stage, block = ENV_STAGE.search(text), ENV_TENANTS.search(text)
        return providers.Place(stage[1] if stage else None, bool(ENV_PROD.search(text)), tuple(ENV_TEAM_NAME.findall(block[1])) if block else ())

    def parts(self) -> dict[str, tuple[str, ...]]:
        path = self.checkout / "release" / "targets.yaml"
        section = TARGETS.search(path.read_text()) if path.is_file() else None
        parts = {}
        for target, block in TARGET.findall(section[1] if section else ""):
            if inline := INLINE_PARTS.search(block):
                parts[target] = tuple(filter(None, (part.strip() for part in inline[1].split(","))))
            elif listed := LISTED_PARTS.search(block):
                parts[target] = tuple(line.strip().removeprefix("- ").strip() for line in listed[1].splitlines())
        return parts

    def freeze(self, components: list[str], why: str, until: str) -> str:
        argv = [str(self.checkout / "tools" / "ci"), "release", "freeze", *components, "--reason", why, "--until", until, "--json"]
        return json.loads(reads.run(argv, self.checkout))["freeze"]["id"]

    def unfreeze(self, freeze: str) -> str:
        return f"tools/ci release unfreeze {freeze}"


class SlotStaging(HomeStaging):
    def exception_steps(self) -> str:
        return DRY_RUN

    def unread(self, error: str) -> str:
        return LIVE_UNREAD.format(error=error)


class DashboardBoxes(HomeMacBox):
    def affected(self, components: list[str]) -> bool:
        return "dashboard" in components

    def live_commit(self) -> str:
        listed = github.run([str(self.checkout / "tools" / "ci"), "release", "status", "--manual", "sand-next", "--env", "core-usw2-auto"], cwd=str(self.checkout), timeout=60)
        if not (found := LIVE_SAND_NEXT.search(listed)):
            raise providers.ProviderError("lists no passed sand-next release among its newest builds, so no live sand-next commit was read")
        return github.run(["git", "-C", str(self.checkout), "rev-parse", "--verify", f"{found['commit']}^{{commit}}"]).strip()

    def case_steps(self, tested: str, live: str) -> str:
        return MAC_BOX_CASES.format(tested=tested, live=live)

    def rebuild_steps(self, tested: str) -> str:
        return MAC_BOX_OWN_HEAD.format(tested=tested)


def monorepo(monkeypatch: pytest.MonkeyPatch, checkout: Path) -> None:
    """Give every drive the monorepo's fixture providers, each running its commands in checkout."""
    provide(monkeypatch, checkout, repo=MonorepoRepo, release=EnvsRelease, staging=SlotStaging, mac_box=DashboardBoxes)


@pytest.fixture
def envs_release(monkeypatch: pytest.MonkeyPatch, demo: str) -> None:
    """Give the demo drive a release provider reading its places from the infra/envs files of the coordinator's checkout."""
    provide(monkeypatch, Path(state.load(demo)["roles"]["coordinator"]["cwd"]), release=EnvsRelease)


@pytest.fixture(autouse=True)
def mac_boxes_downed(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each holder whose Mac boxes a save takes down, as `<drive>/<job>`, never a `tools/ci mac-box down` run."""
    downed: list[str] = []
    monkeypatch.setattr(state, "down_mac_boxes", lambda name, data, finished: downed.extend(f"{name}/{job_id}" for job_id in finished))
    return downed


@pytest.fixture(autouse=True)
def plugin_copies(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every process the drive detaches keeps the test's own PATH, never one led by this Mac's plugin installs."""
    monkeypatch.setattr(install, "plugin_copies_first", lambda: os.environ["PATH"])


@pytest.fixture(autouse=True)
def checkers(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    started: list[str] = []
    monkeypatch.setattr(served, "spawn", lambda name, key: started.append(key) or os.getpid())
    return started


@pytest.fixture(autouse=True)
def native_stacks(monkeypatch: pytest.MonkeyPatch) -> dict[str, list[tuple[str, str]]]:
    stacks: dict[str, list[tuple[str, str]]] = {}
    monkeypatch.setattr(github, "stacks", lambda keys: {key: stacks[key] for key in keys if key in stacks})
    return stacks


@dataclass
class Thread:
    messages: list[dict] = field(default_factory=list)
    reads: list[tuple[str, ...]] = field(default_factory=list)

    def post(self, moment: datetime, **fields: object) -> str:
        ts = f"{moment.timestamp():.6f}"
        self.messages.append({"ts": ts, "thread_ts": "1794200000.000100", **fields})
        return f"https://acme.slack.com/archives/D123/p{ts.replace('.', '')}?thread_ts=1794200000.000100"


@pytest.fixture(autouse=True)
def records(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    shown: dict[str, str] = {}
    monkeypatch.setattr(agents, "record", lambda seq: shown.get(seq, f"m{seq}"))
    return shown


@pytest.fixture(autouse=True)
def cci_records(monkeypatch: pytest.MonkeyPatch) -> dict[str, dict]:
    kept: dict[str, dict] = {}
    monkeypatch.setattr(agents, "shown", lambda seq: kept.get(seq, {"seq": int(seq), "kind": "report", "lane": "root", "fields": {"attrs": {}}}))
    return kept


@pytest.fixture(autouse=True)
def cci_amendments(monkeypatch: pytest.MonkeyPatch) -> dict[str, dict[str, list[str]]]:
    kept: dict[str, dict[str, list[str]]] = {kind: {} for kind in agents.AMENDING}
    monkeypatch.setattr(agents, "amendments", lambda name, seqs, lane=None: {kind: {seq: found[seq] for seq in seqs if seq in found} for kind, found in kept.items()})
    return kept


@pytest.fixture(autouse=True)
def trunk_queue(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    kept: list[dict] = []
    monkeypatch.setattr(agents, "trunk_failures", lambda keys, since: list(kept))
    return kept


@pytest.fixture(autouse=True)
def ended_sessions(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    ended: set[str] = set()
    monkeypatch.setattr(agents, "gone", lambda entry: entry["session"] in ended)
    return ended


@pytest.fixture(autouse=True)
def launched_sessions(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The session each `claude --bg` a test runs names, one of its own for each launch."""
    named: list[str] = []
    monkeypatch.setattr(agents, "launched", lambda out: named.append(f"launched-{len(named) + 1}") or named[-1])
    return named


@pytest.fixture
def bg_starts(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, dict, Path]]:
    """Each lane a launch started on this Mac as its own `claude --bg` session, by job, Agent call and cwd, the nth naming session bg-n."""
    started: list[tuple[str, dict, Path]] = []
    monkeypatch.setattr(agents, "start_job", lambda name, job_id, agent, call, held, cwd: started.append((job_id, call, cwd)) or f"bg-{len(started)}")
    return started


@dataclass
class Judge:
    against: list[dict] = field(default_factory=list)
    asked: list[tuple[str, dict]] = field(default_factory=list)


@pytest.fixture(autouse=True)
def judge(monkeypatch: pytest.MonkeyPatch) -> Judge:
    judging = Judge()
    monkeypatch.setattr(
        served,
        "change",
        lambda key: {
            "title": f"Fix: {key}",
            "body": "",
            "head": card.drive_prs().get(key, ("", {"head": None}))[1]["head"],
            "diff": b"".join(b"diff --git a/%s b/%s\n+changed\n" % (item["file"].encode(), item["file"].encode()) for item in judging.against if item["file"]),
        },
    )
    monkeypatch.setattr(
        served,
        "judged",
        lambda name, said, changes: judging.asked.append((said, changes)) or {"against": list(judging.against)},
    )
    return judging


@pytest.fixture(autouse=True)
def unwritten_stories(monkeypatch: pytest.MonkeyPatch) -> None:
    """No dashboard writes a card's story with Claude: a test writes one with Writer.write."""
    monkeypatch.setattr(story.Writer, "loop", lambda self: None)


@pytest.fixture(autouse=True)
def his_dm(monkeypatch: pytest.MonkeyPatch) -> str:
    """Every drive reads his DM as cc-slack whoami names it, D123, and no operator channel, never this Mac's."""
    monkeypatch.setattr(slack, "dm", lambda: "D123")
    monkeypatch.setattr(slack, "operator_channels", lambda: [])
    monkeypatch.setattr(slack, "handle", lambda: "him")
    return "D123"


@pytest.fixture(autouse=True)
def unopened_links(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Every proof link opens unless a test says why it does not, so no test reads Slack, GitHub or Buildkite for one."""
    shut: dict[str, str] = {}
    monkeypatch.setattr(brief, "unopened", lambda link, build: shut.get(link))
    return shut


REAL_ANSWER = answer.answer


@pytest.fixture(autouse=True)
def unanswered(monkeypatch: pytest.MonkeyPatch) -> None:
    """The drive's own answer of his message escalates and the watch reads each owed message as claimed, unless a test says otherwise, so no test calls a model, adds eyes in Slack or detaches an answer."""
    monkeypatch.setattr(answer, "answer", lambda name, link, words, dry_run=False: {"answered": None, "why": "escalated in tests"})
    monkeypatch.setattr(answer, "claim_path", lambda name, ts: Path(__file__))


@pytest.fixture(autouse=True)
def slack_thread(monkeypatch: pytest.MonkeyPatch) -> Thread:
    thread = Thread()
    monkeypatch.setattr(slack, "launcher", lambda: "cc-slack")
    monkeypatch.setattr(slack, "thread", lambda *where: thread.reads.append(where) or list(thread.messages))
    return thread


@dataclass
class Checked:
    findings: list[str] = field(default_factory=list)
    texts: list[str] = field(default_factory=list)
    asked: list[list[str]] = field(default_factory=list)


@pytest.fixture(autouse=True)
def checked(monkeypatch: pytest.MonkeyPatch) -> Checked:
    check = Checked()
    monkeypatch.setattr(slack, "check_post", lambda text, asked: check.texts.append(text) or check.asked.append(asked) or list(check.findings))
    return check


@dataclass
class Drawing:
    refusal: str | None = None
    cards: list[dict] = field(default_factory=list)


@pytest.fixture(autouse=True)
def drawing(monkeypatch: pytest.MonkeyPatch) -> Drawing:
    draw = Drawing()
    monkeypatch.setattr(slack, "draw_refusal", lambda card: draw.cards.append(card) or draw.refusal)
    return draw


@dataclass
class Chrome:
    refusal: str | None = None
    drawn: list[tuple[str, str]] = field(default_factory=list)


@pytest.fixture(autouse=True)
def chrome(monkeypatch: pytest.MonkeyPatch) -> Chrome:
    shots = Chrome()

    def visual_png(kind: str, source: str, out: Path) -> None:
        if shots.refusal:
            raise picture.PictureError(shots.refusal)
        shots.drawn.append((kind, source))
        out.write_bytes(b"\x89PNG\r\n")

    monkeypatch.setattr(picture, "visual_png", visual_png)
    return shots


@dataclass
class Images:
    refusals: dict[str, str] = field(default_factory=dict)
    fetched: list[str] = field(default_factory=list)


@pytest.fixture
def images(monkeypatch: pytest.MonkeyPatch) -> Images:
    hosted = Images()

    def fetched(url: str) -> bytes:
        if url in hosted.refusals:
            raise OSError(hosted.refusals[url])
        hosted.fetched.append(url)
        return b"\x89PNG\r\n"

    monkeypatch.setattr(picture, "fetched", fetched)
    return hosted


@dataclass
class Cci:
    """cci post as cci answers it: each batch sent, refused whole while refusal is set or when an answer names no re, resolves or topic, as cci refuses one, else a seq for each record from next_seq on."""

    posted: list[list[dict]] = field(default_factory=list)
    refusal: str | None = None
    next_seq: int = 51

    def run(self, argv: list[str], **kwargs: object) -> subprocess.CompletedProcess:
        records = json.loads(str(kwargs["input"]))
        self.posted.append(records)
        unreferenced = any(record["kind"] == "answer" and not (record.get("re") or record.get("resolves") or record.get("topic")) for record in records)
        if why := self.refusal or (unreferenced and "cci: kind answer requires --re, --resolves or --topic"):
            return subprocess.CompletedProcess(argv, 1, "", why)
        seqs = range(self.next_seq, self.next_seq + len(records))
        self.next_seq += len(records)
        return subprocess.CompletedProcess(argv, 0, "".join(json.dumps({"seq": seq}) + "\n" for seq in seqs), "")


@dataclass
class Withdrawals:
    cards: list[str] = field(default_factory=list)
    asked: list[tuple[str, str]] = field(default_factory=list)
    vias: list[str] = field(default_factory=list)


@pytest.fixture(autouse=True)
def withdrawals(monkeypatch: pytest.MonkeyPatch) -> Withdrawals:
    withdrawn = Withdrawals()
    monkeypatch.setattr(slack, "withdraw_pr_card", lambda url, reason, via="": withdrawn.asked.append((url, reason)) or withdrawn.vias.append(via) or list(withdrawn.cards))
    return withdrawn


@dataclass
class Redraws:
    asked: list[str] = field(default_factory=list)
    drawn: list[str] = field(default_factory=list)
    failure: str | None = None
    rows: dict[str, dict[str, str]] = field(default_factory=dict)


@pytest.fixture(autouse=True)
def redraws(monkeypatch: pytest.MonkeyPatch) -> Redraws:
    redrawn = Redraws()
    stored = view.stored_cards

    def redraw(url: str) -> int:
        redrawn.asked.append(url)
        if redrawn.failure:
            raise slack.SlackError(redrawn.failure)
        key = state.pr_key(url)
        if (known := card.drive_prs().get(key)) and known[1]["head"]:
            redrawn.rows[url] = card.drawn_lines(state.load(known[0]), key, view.live_cards(known[0]))
        return 1

    def draw(lines: dict[str, dict[str, str]]) -> int:
        redrawn.drawn.extend(lines)
        if redrawn.failure:
            raise slack.SlackError(redrawn.failure)
        redrawn.rows |= lines
        return len(lines)

    def redrawn_cards(name: str) -> tuple[dict, str]:
        found, source = stored(name)
        for shown in [*found["pr_cards"], *found["closed"]]:
            for row in shown.get("card", {}).get("prs", []):
                row.update(redrawn.rows.get(row["url"], {}))
        return found, source

    monkeypatch.setattr(slack, "redraw_pr_cards", redraw)
    monkeypatch.setattr(slack, "draw_pr_lines", draw)
    monkeypatch.setattr(view, "stored_cards", redrawn_cards)
    return redrawn


@dataclass
class Draws:
    keys: list[list[str]] = field(default_factory=list)
    failure: str | None = None
    link: str = "https://forge.slack.com/archives/D123/p1794379200123456"


@pytest.fixture(autouse=True)
def draws(monkeypatch: pytest.MonkeyPatch) -> Draws:
    drew = Draws()

    def draw(name: str, keys: list[str]) -> str:
        drew.keys.append(list(keys))
        if drew.failure:
            raise slack.SlackError(drew.failure)
        data = state.load(name)
        rows = [{"url": data["prs"][key]["url"], **(card.drawn_lines(data, key, view.live_cards(name)) if data["prs"][key]["head"] else {"head": None})} for key in keys]
        posted = {"prs": [row["url"] for row in rows], "asked": state.stamp(), "url": drew.link, "card": {"title": "Fix: approve it?", "waits": f"merge:{keys[0]}", "prs": rows}}
        listed = view.cards
        monkeypatch.setattr(view, "cards", lambda name: (shown := listed(name)) | {"pr_cards": [*shown["pr_cards"], posted]})
        view.refresh_cards(name)
        return drew.link

    monkeypatch.setattr(talk, "draw", draw)
    return drew


@pytest.fixture(autouse=True)
def unposted_waits(monkeypatch: pytest.MonkeyPatch) -> Callable[..., dict[str, str]]:
    """No watch pass posts what waits on him; a test of that post puts back talk.waiting_posts, which this returns."""
    real = talk.waiting_posts
    monkeypatch.setattr(talk, "waiting_posts", lambda name, data, found, moment: {})
    return real


@pytest.fixture(autouse=True)
def woken(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    sent: list[tuple[str, str]] = []
    monkeypatch.setattr(stage, "wake", lambda name, key, text, job_id=None, marks=(), at=None: sent.append((key, text)) or (marks and stage.mark_woken(name, list(marks), at)))
    return sent


@pytest.fixture(autouse=True)
def live_sessions(monkeypatch: pytest.MonkeyPatch) -> dict[str, int | None]:
    pids: dict[str, int | None] = {}
    monkeypatch.setattr(orca, "live_pid", lambda session: pids.get(session, 4242))
    return pids


@pytest.fixture(autouse=True)
def unstrained(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every test's Mac reads idle with its memory free, by an injected machine read in place of the kernel's, so no test reads the load of the machine running it; a test of the gate itself sets machine or strained."""
    monkeypatch.setattr(place, "machine", lambda: (0.0, 4, 100))


@pytest.fixture(autouse=True)
def tooled(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    placed: list[str] = []
    monkeypatch.setattr(orca, "place_tools", placed.append)
    return placed


@pytest.fixture(autouse=True)
def unread_mail(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    mail: list[dict] = []
    monkeypatch.setattr(orca, "mailbox", lambda job, dispatch: mail)
    return mail


@pytest.fixture(autouse=True)
def configured(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every checkout holds the cc-remote config whose SHA-256 is SPRITE_CONFIG, which the drive's checkout in a test holds no file of."""
    monkeypatch.setattr(orca, "sprite_config", lambda checkout: SPRITE_CONFIG)


@pytest.fixture(autouse=True)
def saved_on_github(monkeypatch: pytest.MonkeyPatch) -> dict[str, list[str]]:
    """The branches GitHub holds under saved/<lane>/, by lane, or with every under saved/<lane>-<n>/ of each later attempt of that lane too, as its one matching-refs read names them; none until a test saves some."""
    held: dict[str, list[str]] = {}

    def saved_branches(repo: str, lane: str, every: bool = False) -> list[str]:
        return [branch for saved, branches in held.items() if saved == lane or every and re.fullmatch(rf"{re.escape(lane)}-\d+", saved) for branch in branches]

    monkeypatch.setattr(github, "saved_branches", saved_branches)
    return held


@pytest.fixture
def causes() -> dict[str, str]:
    """The cause line keep_logs reads off the Sprite of each dead lane, by its dispatch; none unless a test puts one."""
    return {}


@pytest.fixture(autouse=True)
def kept_logs(monkeypatch: pytest.MonkeyPatch, causes: dict[str, str]) -> list[tuple[str, str]]:
    """Each lane whose Sprite's logs a resume or an end copied to the drive's folder, by job and dispatch, each giving the cause line causes holds for it from a Sprite that never faulted."""
    kept: list[tuple[str, str]] = []
    monkeypatch.setattr(orca, "keep_logs", lambda drive, job_id, job, dispatch: kept.append((job_id, dispatch)) or (causes.get(dispatch), False, False, True))
    return kept


@pytest.fixture(autouse=True)
def runtimes_listening(monkeypatch: pytest.MonkeyPatch) -> dict[str, bool]:
    """Whether anything listens where Orca's runtime serves on each workspace's Sprite, as that Sprite answers over ssh, by workspace; else why ssh got no answer, as from a Sprite whose sshd sends no banner, unless a test puts one."""
    answers: dict[str, bool] = {}
    monkeypatch.setattr(orca, "runtime_listening", lambda drive, workspace: answers.get(workspace, SILENT_SPRITE))
    return answers


@pytest.fixture(autouse=True)
def sessions(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """The Claude session each Sprite answers with for a dead lane's dispatch, by workspace, which a resume of that lane resumes there; none unless a test puts one."""
    held: dict[str, str] = {}
    monkeypatch.setattr(orca, "session_of", lambda drive, job_id, workspace, dispatch: held.get(workspace))
    return held


@pytest.fixture(autouse=True)
def kept_transcripts(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    """Each lane whose Sprite's transcripts an end or a relaunch copied to the drive's folder, by job and dispatch."""
    kept: list[tuple[str, str]] = []
    monkeypatch.setattr(orca, "keep_transcripts", lambda drive, job_id, job, dispatch, root: kept.append((job_id, dispatch)))
    return kept


@pytest.fixture(autouse=True)
def sprite_homes(monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    """The folder each workspace's Sprite answers the Sprites file API from as its home, by workspace, as orca.sprite_api reads it: a recursive fs/list names each file and folder under a path with its mtime as its modTime, and fs/read copies a file to curl's -o; a workspace with none, or a path its home lacks, gets the 404 that API gives, unless a test puts one."""
    homes: dict[str, Path] = {}

    def answer(root: Path, workspace: str, call: str, *curl: str) -> str:
        verb, _, query = call.partition("?")
        asked = SPRITE_HOME / urllib.parse.parse_qs(query)["path"][0]
        if workspace not in homes or not (held := homes[workspace] / asked.relative_to(SPRITE_HOME)).exists():
            raise orca.OrcaError(UNLISTED)
        if verb == "fs/read":
            shutil.copyfile(held, curl[curl.index("-o") + 1])
            return ""
        entries = [
            {
                "path": str(SPRITE_HOME / found.relative_to(homes[workspace])),
                "type": "directory" if found.is_dir() else "file",
                "size": found.stat().st_size,
                "modTime": datetime.fromtimestamp(found.stat().st_mtime, UTC).isoformat().replace("+00:00", "Z"),
            }
            for found in sorted(held.rglob("*"))
        ]
        return json.dumps({"path": str(asked), "entries": entries or None, "count": len(entries)})

    monkeypatch.setattr(orca, "sprite_api", answer)
    return homes


@pytest.fixture
def send_message(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Write a coordinator SendMessage into a local job's agent transcript as Claude Code does: a queued command while the agent works, a meta user row once it waits."""
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))

    def send(name: str, job_id: str, text: str, waiting: bool = False) -> None:
        data = state.load(name)
        job = data["jobs"][job_id]
        path = watch.agent_transcript(watch.session_of(job, data), job, data)
        path.parent.mkdir(parents=True, exist_ok=True)
        origin = {"kind": agents.MESSAGE_ORIGIN}
        written = datetime.now(UTC).isoformat()
        row = (
            {"type": "user", "isMeta": True, "origin": origin, "timestamp": written, "message": {"role": "user", "content": [{"type": "text", "text": text}]}}
            if waiting
            else {"type": "attachment", "attachment": {"type": "queued_command", "prompt": text, "origin": origin}, "timestamp": written}
        )
        with path.open("a") as handle:
            handle.write(json.dumps(row) + "\n")

    return send


@pytest.fixture(autouse=True)
def unswept(monkeypatch: pytest.MonkeyPatch) -> None:
    """No watch pass runs the daily Slack sweep, whose bars a drive dated days before the run would cross: a test of the sweep calls the real one."""
    monkeypatch.setattr(watch, "sweep_lines", lambda watcher, moment: [])


@pytest.fixture(autouse=True)
def unowed(monkeypatch: pytest.MonkeyPatch) -> None:
    """No watch pass reads cc-slack dm-owed for the messages of his it owes an answer: a test of that stage calls the real one."""
    monkeypatch.setattr(watch, "owed_lines", lambda watcher, moment: [])


@pytest.fixture(autouse=True)
def agents_at_work(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(watch, "local_gap", lambda job_id, job, data, moment: None)
    monkeypatch.setattr(watch, "codex_gap", lambda job_id, job: None)
    wrote = state.now()
    monkeypatch.setattr(watch, "last_write", lambda job, data: (wrote, None))
    monkeypatch.setattr(orca, "worker", lambda dispatch: LIVE_WORKER)
    monkeypatch.setattr(orca, "task_title", lambda run, task: f"lane-of-{task}")
    monkeypatch.setattr(orca, "tasks", lambda run: [])
    monkeypatch.setattr(github, "open_on", lambda heads: {})


@pytest.fixture(autouse=True)
def relaunches(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each job whose dead lane the watch relaunched, as a drive job resume that still runs."""
    started: list[str] = []
    monkeypatch.setattr(watch, "relaunch", lambda watcher, job_id, moment, token: started.append(job_id) or os.getpid())
    return started


@pytest.fixture
def ended_lanes(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each waiting job whose dead lane on a Sprite the watch ended, as a drive job end that still runs."""
    ended: list[str] = []
    monkeypatch.setattr(watch, "end_lane", lambda name, job_id, token: ended.append(job_id) or os.getpid())
    return ended


@dataclass
class SessionLaunches:
    started: list[tuple[str, str, str | None, str]] = field(default_factory=list)
    open: set[str] = field(default_factory=set)


@pytest.fixture(autouse=True)
def channels_opened(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """No drive start makes a Slack channel: each drive it would make its own channel for is listed."""
    opened: list[str] = []
    monkeypatch.setattr(cli, "channel_opened", lambda name, data: opened.append(name) or "")
    return opened


@pytest.fixture(autouse=True)
def session_launches(monkeypatch: pytest.MonkeyPatch) -> SessionLaunches:
    launches = SessionLaunches()

    def start_session(drive: str, role: str, project: str | None, worktree: str, earlier: str | None) -> str | None:
        if earlier in launches.open:
            return None
        launches.started.append((drive, role, project, worktree))
        launches.open.add(handle := f"term_{state.project_lane(project) if project else role}{len(launches.started)}")
        return handle

    monkeypatch.setattr(orca, "start_session", start_session)
    return launches


@dataclass
class WatchProcess:
    ensured: list[str] = field(default_factory=list)
    relays: list[subprocess.Popen] = field(default_factory=list)


@pytest.fixture(autouse=True)
def posted_lanes(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    lanes: set[str] = set()
    monkeypatch.setattr(cli, "lane_posted", lambda name, lane: lane in lanes)
    return lanes


@pytest.fixture(autouse=True)
def watch_process(monkeypatch: pytest.MonkeyPatch) -> WatchProcess:
    process = WatchProcess()

    def ensure(name: str) -> str:
        process.ensured.append(name)
        return f"the watch runs for {name}"

    def spawn(watcher: watch.Watcher, flag: str, lines: int, project: str | None = None) -> subprocess.Popen:
        child = subprocess.Popen(["sleep", "3600"], pass_fds=(lines,))
        process.relays.append(child)
        return child

    monkeypatch.setattr(watch, "ensure", ensure)
    monkeypatch.setattr(watch, "spawn", spawn)
    monkeypatch.setattr(launchd, "session_env", dict)
    return process


@dataclass
class Receiver:
    unhooked: set[str] = field(default_factory=set)
    hooked: list[str] = field(default_factory=list)
    answering: bool = True
    unadministered: set[str] = field(default_factory=set)
    refused: dict[str, Exception] = field(default_factory=dict)
    tried: list[str] = field(default_factory=list)


@pytest.fixture(autouse=True)
def checkout(monkeypatch: pytest.MonkeyPatch) -> None:
    """A drive whose coordinator runs in a folder no git repository holds keeps that folder as its checkout, as a test's drive started in its own tmp folder does; a clone's drive moves its checkout as a real one does."""
    monkeypatch.setattr(orca, "checkout", lambda drive, clone, wait=orca.CHECKOUT_WAIT: REAL_CHECKOUT(drive, clone, wait) if (Path(clone) / ".git").exists() else Path(clone))


@pytest.fixture(autouse=True)
def registered(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str, str]]:
    sessions: list[tuple[str, str, str]] = []

    def register(name: str, role: str, project: str | None, worktree: str, session: str) -> str:
        sessions.append((state.alias(name, role, project), worktree, session))
        return f"{state.alias(name, role, project)} registered: cci session run keeps session {session} running in tmux"

    monkeypatch.setattr(agents, "register", register)
    return sessions


@pytest.fixture(autouse=True)
def tmux_shown(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    shown: dict[str, str] = {}
    monkeypatch.setattr(orca, "tmux", lambda *args: shown.get(args[0], ""))
    return shown


@pytest.fixture(autouse=True)
def receiving(monkeypatch: pytest.MonkeyPatch) -> Receiver:
    taking = Receiver()

    def hook(repo: str) -> bool:
        taking.tried.append(repo)
        if repo in taking.refused:
            raise taking.refused[repo]
        if repo in taking.unadministered:
            return False
        taking.hooked.append(repo)
        taking.unhooked.discard(repo)
        return True

    monkeypatch.setattr(receiver, "keep", lambda: None)
    monkeypatch.setattr(receiver, "unhooked", lambda repos: sorted(taking.unhooked & repos))
    monkeypatch.setattr(receiver, "hook", hook)
    monkeypatch.setattr(receiver, "answering", lambda: taking.answering)
    return taking


@pytest.fixture(autouse=True)
def delivered_each_minute(monkeypatch: pytest.MonkeyPatch) -> None:
    """GitHub delivering a change of every PR the watch hears before each pass that runs its 60-second block, so a test reads them all there; a test of what deliveries owe runs the real pass."""
    passed = watch.run_pass

    def run_pass(watching: watch.Watcher, moment: datetime) -> list[str]:
        if watching.read_at is None or moment - watching.read_at >= watch.READ_EVERY:
            watching.owed = None
        return passed(watching, moment)

    monkeypatch.setattr(watch, "run_pass", run_pass)


@pytest.fixture(autouse=True)
def rests(monkeypatch: pytest.MonkeyPatch) -> None:
    """The watch's rest between passes as a sleep of POLL_SECONDS, since the kqueue that wakes it on an event exists on macOS alone."""

    def slept(*paths: Path) -> Iterator[None]:
        while True:
            yield
            watch.time.sleep(watch.POLL_SECONDS)

    monkeypatch.setattr(watch, "rests", slept)


@pytest.fixture(autouse=True)
def teammates(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    team = [dict(user) for user in TEAM]
    monkeypatch.setattr(public_check, "roster", lambda: public_check.Roster.of(team, "me@example.com"))
    return team


@pytest.fixture(autouse=True)
def visibilities(monkeypatch: pytest.MonkeyPatch) -> dict[str, str | None]:
    seen: dict[str, str | None] = {}
    monkeypatch.setattr(github, "visibility", lambda repo: seen.get(repo, "private"))
    return seen


@pytest.fixture(autouse=True)
def release_noted(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """The drive's release notes `brief.kept_notes` reads from cc-notes: none until a test adds one."""
    notes: list[dict] = []
    monkeypatch.setattr(brief, "kept_notes", lambda data: notes)
    return notes


@pytest.fixture(autouse=True)
def pr_reads(monkeypatch: pytest.MonkeyPatch) -> dict[str, dict]:
    reads: dict[str, dict] = {}
    monkeypatch.setattr(github, "fetch", lambda keys, into=None: ({key: reads[key] for key in keys if key in reads}, None))
    monkeypatch.setattr(github, "mergeability", lambda keys: ({key: {field: reads[key][field] for field in ("state", "headRefOid", "mergeable")} for key in keys if key in reads}, None))
    return reads


@dataclass
class Answers:
    shown: dict[str, dict] = field(default_factory=dict)
    unrecorded: set[str] = field(default_factory=set)
    matched: list[dict] = field(default_factory=list)
    listed: list[dict] = field(default_factory=list)
    lined: list[dict] = field(default_factory=list)


@dataclass
class Heard:
    refusal: str | None = None
    checked: list[tuple[str, list[str]]] = field(default_factory=list)


@pytest.fixture(autouse=True)
def heard(monkeypatch: pytest.MonkeyPatch) -> Heard:
    hearing = Heard()

    def unsaid(kept: list[str], links: list[str], found: dict | None, data: dict) -> str | None:
        for words in kept:
            hearing.checked.append((words, links))
            if hearing.refusal:
                return hearing.refusal
        return None

    monkeypatch.setattr(settled, "unsaid", unsaid)
    return hearing


@pytest.fixture(autouse=True)
def backfilled(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    checkouts: list[str] = []
    monkeypatch.setattr(settled, "backfill", checkouts.append)
    return checkouts


@pytest.fixture(autouse=True)
def noted(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str, str]]:
    records: list[tuple[str, str, str]] = []
    monkeypatch.setattr(settled, "recorded", lambda name, title, words, labels, where, cwd, lifts=(): records.append((name, title, words)) or f"{len(records)}c0ffee{'0' * 33}")
    return records


@pytest.fixture(autouse=True)
def freezes(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """The release freezes `tools/ci release freezes --json` reads as standing: none until a test adds one."""
    standing: list[dict] = []
    monkeypatch.setattr(brief, "freezes", lambda name, data: standing)
    return standing


@pytest.fixture(autouse=True)
def recorded(monkeypatch: pytest.MonkeyPatch) -> Answers:
    answers = Answers()

    def shown(answer_id: str, cwd: str) -> dict:
        if answer_id in answers.unrecorded:
            raise settled.NotFound(f'could not read his answer {answer_id}: not-found: entity not found: no answer matches "{answer_id}"')
        return {"created_at": "2026-11-12T11:33:00Z"} | (
            answers.shown.get(answer_id)
            or next((answer for answer in answers.shown.values() if answer["id"].startswith(answer_id)), {"id": answer_id, "title": "", "body": "", "tags": []})
        )

    monkeypatch.setattr(settled, "shown", shown)
    monkeypatch.setattr(settled, "replaced", lambda cwd: {answer["id"] for answer in answers.shown.values() if "superseded_by" in answer})
    monkeypatch.setattr(settled, "matched", lambda texts, data: answers.matched)
    monkeypatch.setattr(settled, "line_answers", lambda lines, data, besides=frozenset(), floored=False: [(line, [{"area": [], **answer} for answer in answers.lined if answer["id"] not in besides]) for line in lines])
    monkeypatch.setattr(settled, "listed", lambda label, cwd: sorted((answer for answer in answers.listed if label in answer["tags"]), key=lambda answer: answer["created_at"], reverse=True))
    return answers


@dataclass
class Jev:
    """settled.jev for tests: each request it was asked, and the probability of yes it gives each Noul by its key, a clear no unless a test says otherwise, a names Noul reading yes for a part named holds and a plain Noul the probability unexplained gives its name, the whole card's Noul whole, its architectures Noul architectures, and the page Noul paged, its order's words kept in read_for_pages apart from asked, a same Noul yes for open work holding a text in same, its request kept in same_asked apart from asked, the restart Noul restarts, its words kept in restarted apart from asked, and each Pick the option picked names for its key, else its first, the fail-safe one; answer None makes every request Unheard."""

    asked: list[dict] = field(default_factory=list)
    answer: float | None = 0.05
    chosen: tuple[str, float] | None = None
    ruled: dict[str, tuple[str, float]] = field(default_factory=dict)
    supersedes: dict[str, float] = field(default_factory=dict)
    plain: set[str] = field(default_factory=set)
    illustrated: list[str] = field(default_factory=list)
    unexplained: dict[str, float] = field(default_factory=dict)
    terms: list[str] = field(default_factory=list)
    looks: float = 0.05
    architectures: float = 0.05
    whole: float = 0.05
    looked: list[dict] = field(default_factory=list)
    cards: list[dict] = field(default_factory=list)
    paged: float = 0.05
    read_for_pages: list[str] = field(default_factory=list)
    speaks: dict[str, float] = field(default_factory=dict)
    asks: set[str] = field(default_factory=set)
    beside: set[str] = field(default_factory=set)
    weighed: list[str] = field(default_factory=list)
    preference: float = 0.95
    details: list[dict] = field(default_factory=list)
    restarts: float = 0.05
    restarted: list[str] = field(default_factory=list)
    picked: dict[str, str] = field(default_factory=dict)
    same: set[str] = field(default_factory=set)
    same_asked: list[dict] = field(default_factory=list)

    def picks(self, choice: str, probability: float = 0.9) -> None:
        """Jev answers again, and every Noul whose key holds choice as one of its dotted parts reads yes at probability."""
        self.answer = 0.05
        self.chosen = None if choice == "none" else (choice, probability)

    def breaks(self, part: str, about: str, probability: float = 0.9) -> None:
        """The Noul keyed part.about reads yes at probability."""
        self.ruled[part] = (about, probability)

    def sure(self, key: str, state: dict) -> float:
        question, _, about = key.partition(".")
        if (ruled := self.ruled.get(question)) and ruled[0] == about:
            return ruled[1]
        if key == "illustrates":
            return 0.05 if state["code"] in {code_lines(code) for code in self.plain} else 0.95
        if key == "looks":
            return self.looks
        if key == limits.ARCHED:
            return self.architectures
        if key == limits.WHOLE:
            return self.whole
        if key == "answers_nothing":
            return 0.95 if state["his_words"] in self.asks else 0.05
        if key == "beside":
            return 0.95 if state["his_words"] in self.beside else 0.05
        if question == "supersedes":
            return self.supersedes.get(about, 0.05)
        if question.startswith(limits.PLAIN) and question.removeprefix(limits.PLAIN).isdigit():
            return self.unexplained.get(state["names"][f"n{question.removeprefix(limits.PLAIN)}"], 0.05)
        if question == "speaks":
            return self.speaks.get(state["note"]["title"], 0.05)
        if key == "preference":
            return self.preference
        if question == "same":
            return 0.9 if any(text in state["open"][about] for text in self.same) else 0.05
        if key == "restarts":
            return self.restarts
        if self.chosen and self.chosen[0] in key.split("."):
            return self.chosen[1]
        return self.answer


def code_lines(code: str) -> str:
    """A fence's code as picture.illustrative hands it Jev: its lines that hold words."""
    return "\n".join(line for line in code.splitlines() if line.strip())


@pytest.fixture(autouse=True)
def jev(monkeypatch: pytest.MonkeyPatch) -> Jev:
    judged = Jev()

    def answered(state: dict, questions: dict[str, settled.Noul | settled.Pick], seconds: float = settled.DECIDE_SECONDS, caller: str | None = None) -> dict[str, float | str]:
        if settled.ASKS_PAGE in questions.values():
            judged.read_for_pages.append(state["order"])
            return {key: judged.paged for key in questions}
        if "illustrates" in questions:
            judged.illustrated.append(state["code"])
        elif "looks" in questions or limits.ARCHED in questions or limits.WHOLE in questions or any(key.startswith(limits.PLAIN) for key in questions):
            judged.looked += [state] if "looks" in questions else []
            judged.cards += [state] if limits.WHOLE in questions else []
            judged.terms += list(state.get("names", {}).values()) if limits.WHOLE in questions else []
        elif "answers_nothing" in questions:
            judged.weighed.append(state["his_words"])
        elif "preference" in questions:
            judged.details.append({"state": state, "questions": questions})
        elif all(key.startswith("same.") for key in questions):
            judged.same_asked.append({"state": state, "questions": questions})
        elif "restarts" in questions:
            judged.restarted.append(state["words"])
        else:
            judged.asked.append({"state": state, "questions": questions})
        if judged.answer is None:
            raise settled.Unheard("no jev decision within 20s")
        return {key: judged.picked.get(key, next(iter(question.options))) if isinstance(question, settled.Pick) else judged.sure(key, state) for key, question in questions.items()}

    monkeypatch.setattr(settled, "jev", answered)
    monkeypatch.setattr(settled, "opus", answered)
    return judged


@pytest.fixture(autouse=True)
def settled_notes(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    told: list[tuple[str, str]] = []
    monkeypatch.setattr(cli, "settled_note", lambda name, data, job_id, title, answer: told.append((job_id, cli.answered_at(answer))))
    return told


CARD_READ = re.compile(r"p(\d+): pullRequest\(")


def card_node(pr: dict) -> dict:
    """A PR given in `gh pr view --json`'s shape as GitHub's node answering card.FIELDS."""
    return pr | {"author": pr.get("author"), "labels": {"nodes": pr["labels"]}, "files": {"nodes": pr["files"]}, "comments": {"nodes": pr.get("comments") or []}}


def card_reads(pr_of: Callable[[int], dict | None]) -> Callable[..., str]:
    """A stand-in for gh answering card.github_reads: each PR its GraphQL query names, as pr_of gives it for its number in `gh pr view --json`'s shape, or none for None."""
    return lambda cmd, **_: json.dumps({"data": {"r0": {f"p{number}": (pr := pr_of(int(number))) and card_node(pr) for number in CARD_READ.findall(cmd[-1])}}})


def changed_reads(gh: Callable[..., str], change: Callable[[int, dict], dict]) -> Callable[..., str]:
    """gh's answer to card.github_reads with each PR's node as change gives it from its number and node."""

    def changed(cmd: list[str], **kwargs: str) -> str:
        reply = json.loads(gh(cmd, **kwargs))
        return json.dumps({"data": {"r0": {alias: node and change(int(alias[1:]), node) for alias, node in reply["data"]["r0"].items()}}})

    return changed


@pytest.fixture(autouse=True)
def on_github(monkeypatch: pytest.MonkeyPatch) -> dict:
    pr = {
        "title": "Fix: land it",
        "body": CARD_BODY,
        "author": {"login": "yasyf", "is_bot": False},
        "comments": [],
        "state": "OPEN",
        "isDraft": False,
        "headRefOid": "abc",
        "baseRefName": "main",
        "headRefName": "land-it",
        "reviewDecision": "REVIEW_REQUIRED",
        "labels": [],
        "url": "https://github.com/Forge-AI/monorepo/pull/42",
        "changedFiles": 0,
        "files": [],
    }
    monkeypatch.setattr(card, "run", card_reads(lambda number: pr))
    return pr


FAKE_CODEX_ASK = """#!/bin/sh
run="$2"
if [ "$1" = --dispatch ]; then
  run="$3"
  if [ "$(cat "$run/state" 2>/dev/null)" = running ]; then
    echo "codex-ask: lane $run is busy" >&2
    exit 1
  fi
  mkdir -p "$run"
  rm -f "$run/status"
  printf '%s' "$PPID" > "$run/pid"
  printf '%s\\n' "$@" > "$run/argv"
  printf '%s %s\\n' "$LONG_RUNNING_OWN_JOB" "$CLAUDE_LONG_RUNNING_DRIVE" > "$run/env"
  cat > "$run/question"
  printf running > "$run/state"
  : > "$run/codex-r-1"
  printf '%s\\n%s\\n{}\\n' "$run/codex-r-1" "$run/codex-q-1.log" > "$run/meta"
  exit
fi
printf '{"lane":".","state":"%s","reply_file":"%s","reply_size":1,"log_file":"%s","question":"q","question_files":1}\\n' \\
  "$(cat "$run/state")" "$(sed -n 1p "$run/meta")" "$(sed -n 2p "$run/meta")"
"""


STATUSES = {"completed": "0", "failed": "1", "died": "75"}


@dataclass
class CodexAsk:
    """Run folders shaped as codex-ask writes them, made by a codex-ask whose `--dispatch` starts a run going, its pid file naming this test's process, and whose `--collect` prints the state each folder's `state` file holds; an ended run holds the status file its worker writes, a died one codex-ask's lost-worker status."""

    runs: Path
    made: int = 0

    def run(self, state: str, reply: str = "", log: str = "") -> Path:
        self.made += 1
        folder = self.runs / f"codex-ask.{self.made}"
        folder.mkdir()
        (folder / f"codex-r-{self.made}").write_text(reply)
        (folder / f"codex-q-{self.made}.log").write_text(log)
        (folder / "meta").write_text(f"{folder / f'codex-r-{self.made}'}\n{folder / f'codex-q-{self.made}.log'}\n{{}}\n")
        (folder / "state").write_text(state)
        (folder / "pid").write_text(str(os.getpid()))
        if state in STATUSES:
            (folder / "status").write_text(STATUSES[state])
        return folder

    def end(self, folder: Path, state: str, reply: str = "", log: str = "") -> None:
        reply_file, log_file = (folder / "meta").read_text().splitlines()[:2]
        Path(reply_file).write_text(reply)
        Path(log_file).write_text(log)
        (folder / "state").write_text(state)
        if state in STATUSES:
            (folder / "status").write_text(STATUSES[state])


def codex_reply(state: str, line: str, report: str = "") -> str:
    return json.dumps({"state": state, "line": line, "report": report})


@pytest.fixture
def codex_ask(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CodexAsk:
    plugin = tmp_path / "codex-plugin"
    (plugin / "bin").mkdir(parents=True)
    (plugin / "bin" / "codex-ask").write_text(FAKE_CODEX_ASK)
    (plugin / "bin" / "codex-ask").chmod(0o755)
    config = tmp_path / "config"
    (config / "plugins").mkdir(parents=True)
    (config / "plugins" / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {"codex@skills": [{"installPath": str(plugin)}]}}))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
    (tmp_path / "codex-home").mkdir()
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex-home"))
    (tmp_path / "runs").mkdir()
    return CodexAsk(tmp_path / "runs")


@pytest.fixture(autouse=True)
def unrecorded(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The defects say sends the meta session for posts it could not record on their orders."""
    sent: list[str] = []
    monkeypatch.setattr(talk, "unrecorded", lambda name, text: sent.append(text))
    return sent


@pytest.fixture(autouse=True)
def seat_records(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each line a priority seat's detached start posts as a record, kept here in place of cci."""
    sent: list[str] = []
    monkeypatch.setattr(cli, "seat_record", lambda name, seat, order_id, line: sent.append(line))
    return sent


@pytest.fixture(autouse=True)
def detached_in_the_call(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Run the order record `say` detaches in the test's own process, the record with no session as state.detach runs it, so say's line carries its record, and start no `drive job start` the watch's start_jobs detaches, which a test runs itself where it reads one, and records in transcripts_kept the job of each transcript copy the watch detaches at a Sprite lane's turn end; every other detached verb is detached as before."""
    detached, transcripts_kept = state.detach, []

    def detach(name: str, args: list[str], log: str) -> int:
        if args[:2] == ["job", "start"]:
            return 0
        if args[:1] == ["transcripts-keep"]:
            transcripts_kept.append(args[1])
            return 0
        if args[:1] == ["seat-start"]:
            cli.seat_lines(name, args[1])
            return 0
        if args[:1] == ["card-record"]:
            card.record_kept(name, Path(args[1]))
            return 0
        if args[:1] == ["say-record"]:
            with pytest.MonkeyPatch.context() as sessionless:
                sessionless.delenv("CLAUDE_CODE_SESSION_ID", raising=False)
                talk.record_kept(name, Path(args[1]))
            return 0
        return detached(name, args, log)

    monkeypatch.setattr(state, "detach", detach)
    return transcripts_kept


@pytest.fixture(autouse=True)
def stack_quiet(monkeypatch: pytest.MonkeyPatch) -> Callable[[timedelta], None]:
    """No watch pass holds his first card for its stack to settle; a test of that hold sets stage.STACK_QUIET back through this."""
    monkeypatch.setattr(stage, "STACK_QUIET", timedelta(0))
    return lambda quiet: monkeypatch.setattr(stage, "STACK_QUIET", quiet)


@pytest.fixture(autouse=True)
def no_shown_terminals(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each test reads its kept terminals from its own fake Orca, never from a show an earlier test cached."""
    monkeypatch.setattr(orca, "SHOWN_CONNECTED", {})
