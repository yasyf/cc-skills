// codex-ask — the one way this plugin runs codex: print REPLY_FILE:/LOG_FILE:/
// AWAIT: lines, launch the pinned `codex exec` detached so a Bash-tool timeout
// kill can't destroy finished work, then block on a status file. Every run lands
// under a fixed registry base so --ps/--collect/--await can reach a dead caller's
// runs. See AGENTS.md; recover a killed call with `codex-ask --await <dir>`.
package main

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"time"
)

const (
	modelAstra = "gpt-6.3-astra"
	modelSol   = "gpt-6.1-sol"
	modelLuna  = "gpt-5.6-luna"

	defaultEffort = "xhigh"

	pruneAgeS = 7 * 24 * 3600

	// sweepIntervalS throttles --sweep: sessions start far more often than a
	// 7-day prune needs to walk, and every walk competes for the same execs.
	sweepIntervalS = 6 * 3600

	// registerGraceS bounds the registration window: a dispatch publishes meta, then
	// the detached worker's pid. Past it with no pid the dispatching process died
	// before recording one, so --await gives up and classify calls the lane died.
	registerGraceS = 15

	cancelGrace = 10 * time.Second
)

const (
	turnStartedMarker   = `"type":"turn.started"`
	turnCompletedMarker = `"type":"turn.completed"`
	turnFailedMarker    = `"type":"turn.failed"`
)

var efforts = []string{"low", "medium", "high", "xhigh"}

const usageStr = "usage: codex-ask [-m sol|luna|astra] [--effort low|medium|high|xhigh] [--incident] [-l [RUN/]LANE | -s ABS_DIR] [--image] [--lane CONTRACT] [--schema NAME|FILE] " +
	"[--mcp NAMES] [--dispatch] [QUESTION_FILE | - | QUESTION_TEXT] | --cancel RUN_DIR | --ps [RUN[/LANE] | ABS_DIR]..."

var appVersion = "dev"

var removedSubcommands = map[string]string{
	"daemon":       "1.16.5",
	"stop":         "1.16.5",
	"agent-start":  "1.16.5",
	"agent-inject": "1.16.5",
	"agent-stop":   "1.16.5",
	"agent-report": "1.16.5",
	"direct":       "1.16.5",
	"supervise":    "1.16.5",
}

var terminal = []string{"completed", "failed", "no-run"}

var runPrefixes = []string{"codex-ask.", "codex-root.", runDirPrefix}

var (
	selfPath     string
	invokePath   string
	resourcePath string
)

func main() {
	// The ambient OPENAI_API_KEY is billing-capped and blocks the hosted image_gen
	// tool, so every mode drops it and codex OAuth-auths. A host with no codex
	// login, such as a Sprite, has no OAuth to fall back on, so there codex exec
	// takes the key as CODEX_API_KEY.
	if key := os.Getenv("OPENAI_API_KEY"); key != "" && exec.Command("codex", "login", "status").Run() != nil {
		_ = os.Setenv("CODEX_API_KEY", key)
	}
	_ = os.Unsetenv("OPENAI_API_KEY")
	initSelf()

	args := os.Args[1:]
	switch {
	case len(args) == 4 && args[0] == "--worker":
		invokePath, resourcePath = args[2], args[3]
		runWorker(args[1])
	case len(args) == 4 && args[0] == "--detach-middle":
		invokePath, resourcePath = args[2], args[3]
		detachMiddle(args[1])
	case len(args) >= 1 && args[0] == "--cancel":
		cancelMode(argOrEmpty(args, 1))
	case len(args) >= 1 && args[0] == "--await":
		awaitMode(argOrEmpty(args, 1))
	case len(args) >= 1 && args[0] == "--collect":
		collectMode(argOrEmpty(args, 1))
	case len(args) >= 1 && args[0] == "--mint-root":
		mintRootMode(args[1:])
	case len(args) >= 1 && args[0] == "--mint-run":
		mintRunMode(args[1:])
	case len(args) >= 1 && args[0] == "--ps":
		psMode(args[1:])
	case len(args) >= 1 && args[0] == "--reap":
		reapMode(args[1:])
	case len(args) == 1 && args[0] == "--sweep":
		sweepMode()
	case len(args) >= 1 && args[0] == "--watch":
		watchMode(args[1:])
	case len(args) == 1 && args[0] == "--version":
		// install-binary.sh compares this first line against the pinned release.
		fmt.Println(appVersion)
		os.Exit(0)
	case len(args) == 1 && args[0] == "channel-check":
		// Sessions started on 1.16.0-1.16.3 keep a Stop hook running channel-check through bin/codex-ask, which execs the newest binary, so it stays a silent no-op.
		os.Exit(0)
	case len(args) >= 1 && (args[0] == "channel" || args[0] == "tools"):
		// Sessions started on 1.15.x-1.16.3 keep an MCP server running channel or tools on the newest binary, so each stays a toolless server that only answers initialize.
		idleMCPServer()
	case len(args) >= 1 && removedSubcommands[args[0]] != "":
		die(fmt.Sprintf("codex-ask %s: removed in %s", args[0], removedSubcommands[args[0]]), 1)
	default:
		askMode(args)
	}
}

func initSelf() {
	exe, err := invocationPath()
	if err != nil {
		return
	}
	if absolute, e := filepath.Abs(exe); e == nil {
		exe = absolute
	}
	invokePath = exe
	if resolved, e := filepath.EvalSymlinks(exe); e == nil {
		exe = resolved
	}
	selfPath = exe
	resourcePath = exe
}

func die(msg string, code int) {
	fmt.Fprintln(os.Stderr, msg)
	os.Exit(code)
}

func usage() { die(usageStr, 2) }

func argOrEmpty(args []string, i int) string {
	if i < len(args) {
		return args[i]
	}
	return ""
}

func join(parts ...string) string { return filepath.Join(parts...) }

func nowSec() float64 { return float64(time.Now().UnixNano()) / 1e9 }

func exists(path string) bool {
	_, err := os.Stat(path) //nolint:gosec // stats a caller-supplied dispatch path
	return err == nil
}

func isFile(path string) bool {
	fi, err := os.Stat(path) //nolint:gosec // stats a caller-supplied dispatch path
	return err == nil && fi.Mode().IsRegular()
}

// isDir reports whether path is a directory, FOLLOWING symlinks — Python's
// Path.is_dir(). os.DirEntry.IsDir() is lstat-based and would drop a
// symlink-to-a-lane-dir from --collect/--ps enumeration.
func isDir(path string) bool {
	fi, err := os.Stat(path) //nolint:gosec // stats a caller-supplied dispatch path
	return err == nil && fi.IsDir()
}

func fileSize(path string) int64 {
	fi, err := os.Stat(path) //nolint:gosec // stats a caller-supplied dispatch path
	if err != nil {
		return 0
	}
	return fi.Size()
}

func readFile(path string) string {
	b, err := os.ReadFile(path) //nolint:gosec // reads the tool's own dispatch file by path, by design
	if err != nil {
		return ""
	}
	return string(b)
}

func allDigits(s string) bool {
	if s == "" {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}

func contains(list []string, v string) bool {
	for _, x := range list {
		if x == v {
			return true
		}
	}
	return false
}
