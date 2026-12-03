#!/usr/bin/env bash
set -euo pipefail

if [ $# -ne 4 ]; then
  echo "usage: WORKER_RUN=<run_id> $0 <lane> <model> <effort> <brief-file>" >&2
  exit 2
fi

lane=$1 model=$2 effort=$3 brief=$4
run=${WORKER_RUN:?set WORKER_RUN to the Orca Run id}
ref=${WORKER_REF:-}
expect=${WORKER_EXPECT_BASE:-}
continued=${WORKER_WORKSPACE:-}
session=${WORKER_SESSION:-}
transcript=${WORKER_TRANSCRIPT:-}
tier=${WORKER_SERVICE_TIER:-}
lane_spec=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../lib/lane.json
lane_env=$(jq -r '.env | to_entries | map("\(.key)=\(.value)") | join(" ")' "$lane_spec")
read -ra lane_pairs <<<"$lane_env"
read -ra sprite_pairs <<<"$(jq -r '.spriteEnv | to_entries | map("\(.key)=\(.value)") | join(" ")' "$lane_spec")"
lane_settings=$(jq -c .settings "$lane_spec")
lane_denied_tools=$(jq -r '.deniedTools | join(",")' "$lane_spec")

die() {
  echo "$*" >&2
  exit 1
}

matches() {
  jq -ne --arg value "$1" --arg pattern "$2" '$value | test($pattern)' >/dev/null
}

read -ra worker_env <<<"${WORKER_ENV:-}"
if [ ${#worker_env[@]} -gt 0 ]; then
  for pair in "${worker_env[@]}"; do
    matches "$pair" '\A[A-Z_][A-Z0-9_]*=\S*\z' ||
      die "WORKER_ENV holds $pair, and each of its words is NAME=VALUE with no spaces; nothing launched"
  done
  lane_env="$lane_env ${worker_env[*]}"
fi

read -ra bind <<<"${WORKER_BIND:-}"
bind_unstarted=75
sprite_unfit=76
busy_seconds=1200

repo_value() {
  [ ! -f .orca.json ] || jq -r --arg key "$1" '.[$key] // empty | if type == "array" then join(" ") else . end' .orca.json
}

[ -f "$brief" ] || die "no brief at $brief"
dir=$(cd "$(dirname "$brief")" && pwd) name=$(basename "$brief")
brief=$dir/$name
attempt=$dir/${name%.*}.worker

case $model in
  opus) model_id="claude-opus-5-5" ;;
  sonnet) model_id="claude-sonnet-5-5" ;;
  fable) model_id="claude-fable-5-2" ;;
  *) model_id=$model ;;
esac
case $model_id in
  claude-*) kind=claude ;;
  gpt-*) kind=codex ;;
  *) die "model $model_id is neither a claude- nor a gpt- model, so neither claude nor codex runs it; nothing launched" ;;
esac
[ -z "$tier" ] || [ "$kind" = codex ] || die "WORKER_SERVICE_TIER is a codex setting, and claude runs $model_id; nothing launched"
[ "$tier" != fast ] || [ "${WORKER_INCIDENT:-}" = 1 ] || die "WORKER_SERVICE_TIER=fast is for incident lanes only; set WORKER_INCIDENT=1 for an incident lane; nothing launched"

case ${WORKER_LOCAL:-} in
  "") route=sprite ;;
  1) route=local ;;
  *) die "WORKER_LOCAL is 1 for the explicit local route or unset for a Sprite; nothing launched" ;;
esac

if [ "$route" = sprite ]; then
  matches "$lane" '\A[a-z0-9][a-z0-9-]{0,54}\z' ||
    die "a Sprite lane takes up to 55 lowercase letters, digits, and dashes, starting with a letter or digit; nothing was prepared"
  if grep -qiE '(^|[-_.])fable([-_.0-9]|$)' <<<"$model_id"; then
    die "$model_id is Fable, which runs only on the explicit local route, WORKER_LOCAL=1; nothing was prepared, and nothing launched locally instead"
  fi
  if grep -q '^Draw: every visual deliverable' "$brief"; then
    die "$brief is a design lane's brief, and its codex design pass needs the ChatGPT login only this Mac has, since a Sprite carries an API key that mounts no image tools; launch it with WORKER_LOCAL=1; nothing was prepared"
  fi
  [ -z "${WORKER_REPO:-}" ] ||
    die "WORKER_REPO picks a local Orca repository; a Sprite checks out the repository its cc-remote config names, chosen with CC_REMOTE_CONFIG; nothing was prepared"
  [ -z "${WORKER_BASE_BRANCH:-}" ] ||
    die "WORKER_BASE_BRANCH picks a local worktree's base; a Sprite checks out WORKER_REF, a branch or tag, or the cc-remote config's ref; nothing was prepared"
  [ -z "$continued" ] || [ -z "$ref" ] ||
    die "WORKER_WORKSPACE continues that Sprite's checkout as it is, so it takes no WORKER_REF; nothing was prepared"
  [ -z "$expect" ] || matches "$expect" '\A[0-9a-f]{40}([0-9a-f]{24})?\z' ||
    die "WORKER_EXPECT_BASE is a full 40- or 64-character lowercase commit; nothing was prepared"
  cc_remote=${WORKER_CC_REMOTE:-$(repo_value ccRemote)}
  cc_remote=${cc_remote:-cc-remote}
  command -v "$cc_remote" >/dev/null ||
    die "WORKER_CC_REMOTE names no cc-remote command at $cc_remote; nothing was prepared"
  config=${CC_REMOTE_CONFIG:-$(repo_value ccRemoteConfig)}
  [ -n "$config" ] ||
    die "set CC_REMOTE_CONFIG, or ccRemoteConfig in .orca.json, to the cc-remote config that names the repository a Sprite checks out; nothing was prepared"
  [[ $config == /* ]] || config=$PWD/$config
  export CC_REMOTE_CONFIG=$config
  config_sha=$(shasum -a 256 "$config" | cut -d' ' -f1)
  provider=$(repo_value provider)
  if [ -z "$provider" ]; then
    provider=$(awk '
      /^provider:[[:space:]]*/ {
        v = substr($0, index($0, ":") + 1)
        sub(/[[:space:]]*#.*/, "", v)
        gsub(/^[[:space:]]+|[[:space:]]+$/, "", v)
        if ((v ~ /^".*"$/) || (v ~ /^'\''.*'\''$/)) v = substr(v, 2, length(v) - 2)
        print v
        exit
      }
    ' "$config")
  fi
  [ -n "$provider" ] ||
    die "set provider in .orca.json, or provider: in $config; nothing was prepared"
  payload=$(dirname "$(readlink -f "$config")")/agents-payload.json
  if [ -e "$payload" ]; then
    pin=$(jq -er '.bootstrapHelper.version' "$payload") ||
      die "$payload pins no bootstrap helper version; nothing was prepared"
    printed=$("$cc_remote" version 2>&1) || die "$cc_remote version failed: $printed; nothing was prepared"
    version=${printed##*$'\n'}
    [ "$version" = "$pin" ] ||
      die "$cc_remote version printed ${version:-nothing}, and $CC_REMOTE_CONFIG pins bootstrap helper $pin; a Sprite needs the CLI at exactly its helper's release; nothing was prepared"
  fi
else
  [ "$kind" = claude ] || die "the local route starts only claude, and codex runs $model_id; nothing launched"
  [ -z "$ref$expect$session$transcript" ] || die "WORKER_REF, WORKER_EXPECT_BASE, WORKER_SESSION and WORKER_TRANSCRIPT pick a Sprite's checkout or session; the local route takes WORKER_BASE_BRANCH, or WORKER_WORKSPACE to continue in a worktree; nothing launched"
  [ -z "$continued" ] || [[ $continued == /* ]] ||
    die "WORKER_WORKSPACE on the local route is the absolute path of the worktree to continue in, not $continued; nothing launched"
  repo=${WORKER_REPO:-$(repo_value repo)} base=${WORKER_BASE_BRANCH:-$(repo_value baseBranch)}
  [ -n "$repo" ] || die "set WORKER_REPO, or repo in .orca.json, to the Orca repository the local route adds its worktree to; nothing launched"
  [ -n "$base" ] || die "set WORKER_BASE_BRANCH, or baseBranch in .orca.json, to the branch a local worktree starts from; nothing launched"
  worktree=$lane-$(printf '%s' "$run" | shasum -a 256 | cut -c1-8)
fi

orchestration() {
  orca orchestration "$@" --full --json
}
if [ ${#bind[@]} -eq 0 ]; then
  bound=$(orchestration run-current |
    jq -rs 'select(length == 1) | .[0] | select(.ok == true and .error == null) | .result.run.id // empty' 2>/dev/null) || bound=
  [ "$bound" = "$run" ] ||
    die "terminal ${ORCA_TERMINAL_HANDLE:-unset} coordinates ${bound:-no Run}, not $run, so nothing launched; launch from the coordinator that already owns Run $run"
fi

legacy=$dir/${name%.*}.dispatch.json
[ ! -e "$legacy" ] && [ ! -L "$legacy" ] ||
  die "$legacy holds an earlier launch of this brief, and a brief gets one attempt; inspect it instead"
sha=$(shasum -a 256 "$brief" | cut -d' ' -f1)
bytes=$(wc -c <"$brief" | tr -d ' ')
discard() {
  local error
  if [ "$1" = "$continued" ]; then
    echo "its Sprite $1 is kept, since this launch continues the lane on it"
  elif error=$("$cc_remote" destroy "$1" 2>&1 >/dev/null); then
    echo "its Sprite $1 is destroyed"
  else
    echo "destroying its Sprite $1 failed too: ${error##*$'\n'}"
  fi
}
retire() {
  local retired=$attempt.1
  while [ -e "$retired" ] || [ -L "$retired" ]; do retired=$attempt.$((${retired##*.} + 1)); done
  mv "$attempt" "$retired"
  echo "$retired keeps the earlier attempt, $1; ${2:-preparing again}" >&2
}
unreached() {
  local tasks
  [ ! -s "$attempt/worker-start.json" ] &&
    tasks=$(orca orchestration task-list --run "$1" --json 2>/dev/null) &&
    jq -e --arg lane "$lane" '.ok == true and all(.result.tasks[]; .title != $lane)' <<<"$tasks" >/dev/null 2>&1
}
forgotten() {
  local environment shown
  environment=$(jq -er '.environmentId | strings' "$attempt/prepared.json" 2>/dev/null) || return 1
  ! shown=$(orca environment show --environment "$environment" --json 2>/dev/null) &&
    jq -e '.ok == false and (.error.message | startswith("Unknown environment"))' <<<"$shown" >/dev/null 2>&1
}
unstarted() {
  local earlier
  [ -f "$attempt/worker-start.unsent" ] ||
    [ "$(jq -r '.error.code // empty' "$attempt/worker-start.json" 2>/dev/null)" = consumer_fenced ] ||
    { [ -f "$attempt/tools.err" ] && [ ! -e "$attempt/worker-start.status" ]; } ||
    { [ -e "$attempt/worker-start.status" ] && earlier=$(jq -er .run "$attempt/request.json" 2>/dev/null) && unreached "$earlier"; }
}
ready() {
  local status
  read -r status 2>/dev/null <"$attempt/worker-start.status" && [ "$status" = 0 ] &&
    jq -se --arg run "$1" '
      def ident: type == "string" and test("\\A[A-Za-z0-9][A-Za-z0-9._:-]{0,127}\\z");
      length == 1 and .[0].ok == true and .[0].error == null and .[0].result.state == "ready" and .[0].result.runId == $run
        and (.[0].result.taskId | ident) and (.[0].result.dispatchId | ident)' "$attempt/worker-start.json" >/dev/null 2>&1
}
spent() {
  [ -d "$attempt" ] && [ ! -L "$attempt" ] && [ -f "$attempt/prepared.json" ] && [ -e "$attempt/worker-start.status" ] &&
    ! ready "$(jq -r .run "$attempt/request.json" 2>/dev/null)"
}
halt() {
  local dispatches dispatch stopped
  dispatches=$(jq -se 'if length == 1 and (.[0] | type) == "object" then [.[0] | .result.dispatchId, .result.lastError, .error.message | strings | scan("ctx_[A-Za-z0-9]+")] | unique else empty end' "$attempt/worker-start.json" 2>/dev/null) ||
    { echo "Orca left no answer naming what it started"; return 1; }
  for dispatch in $(jq -r '.[]' <<<"$dispatches"); do
    stopped=$(orca orchestration worker-stop --dispatch "$dispatch" --full --json 2>/dev/null) ||
      jq -e '.error.code == "dispatch_inactive"' <<<"$stopped" >/dev/null 2>&1 ||
      { echo "orca orchestration worker-stop --dispatch $dispatch answered $(jq -r '"\(.error.code): \(.error.message)"' <<<"$stopped" 2>/dev/null || echo nothing)"; return 1; }
  done
  jq -r 'select(length > 0) | "each worker Orca'\''s answer names is stopped: \(join(", "))"' <<<"$dispatches"
}
if [ -d "$attempt" ] && [ ! -L "$attempt" ] && { [ "$route" = sprite ] || [ -e "$attempt/prepare.err" ]; }; then
  if [ ! -e "$attempt/worker-start.status" ] && [ ! -e "$attempt/prepared.json" ]; then
    if [ "$route" = sprite ]; then
      stopped=$("$cc_remote" orca stop "$lane" --provider "$provider" --profile agents 2>&1 >/dev/null) ||
        die "cc-remote orca stop $lane failed: ${stopped##*$'\n'}, so the Sprite the earlier prepare claimed still holds the lane; $attempt keeps that attempt, and nothing was prepared"
    fi
    read -r failed 2>/dev/null <"$attempt/prepare.status" || failed=
    if [ "$failed" = 0 ]; then
      said=$(tail -n 1 "$attempt/prepare.err" 2>/dev/null) || said=
      retire "whose prepare exited 0 with no Sprite to attach${said:+: $said}"
    else
      retire "whose prepare ${failed:+exited }${failed:-never finished} before any worker started"
    fi
  elif [ "$route" = local ] && [ ! -e "$attempt/worker-start.status" ]; then
    retire "whose Sprite was prepared but started no worker"
  elif [ -n "$continued" ] && unstarted && held=$(jq -r .workspace "$attempt/prepared.json") && [ "$held" != "$continued" ]; then
    retire "which prepared Sprite $held while this launch continues on Sprite $continued, and $(discard "$held")"
  elif [ "$route" = sprite ] && forgotten; then
    held=$(jq -r .workspace "$attempt/prepared.json")
    retire "whose Sprite $held Orca answers Unknown environment for, so nothing it started can run, and $(discard "$held")"
  fi
fi
reused= unsent= terminal=
if [ "$route" = local ] && [ ! -L "$attempt" ] && [ ! -e "$attempt/worker-start.json" ] &&
  kept=$(jq -er '.worktree | strings' "$attempt/request.json" 2>/dev/null); then
  worktree=$kept reused=1
elif [ "$route" = local ] && [ -f "$attempt/worker-start.unsent" ] && read -r terminal 2>/dev/null <"$attempt/terminal"; then
  worktree=$(jq -r .worktree "$attempt/request.json") reused=1
  read -r unsent <"$attempt/worker-start.unsent"
elif [ "$route" = sprite ] && { [ -e "$attempt" ] || [ -L "$attempt" ]; } && unstarted; then
  reused=1
  [ ! -f "$attempt/worker-start.unsent" ] || read -r unsent <"$attempt/worker-start.unsent"
  IFS=$'\t' read -r host ssh_config path workspace <<<"$(jq -r '[.forward.host, .forward.config, .brief.path, .workspace] | @tsv' "$attempt/prepared.json")"
  printf -v target %q "$path"
  copied=0
  error=$(ssh -F "$ssh_config" -o BatchMode=yes -o ConnectTimeout=30 "$host" "cat >$target" <"$brief" 2>&1) || copied=$?
  case $copied in
    0)
      jq --arg sha "$sha" --argjson bytes "$bytes" '.task.brief += {sha256: $sha, bytes: $bytes}' "$attempt/allocation.json" >"$attempt/allocation.json.new"
      mv "$attempt/allocation.json.new" "$attempt/allocation.json"
      ;;
    255)
      retire "whose Sprite $workspace answered no ssh connection before any worker started: ${error##*$'\n'}, and $(discard "$workspace")"
      reused= unsent=
      ;;
    *) die "the Sprite $workspace did not take the brief at $path: ${error##*$'\n'}; the prepared worker stays idle and unattached, and launching this brief again copies it again" ;;
  esac
elif [ "$route" = sprite ] && spent; then
  held=$(jq -r .workspace "$attempt/prepared.json")
  read -r failed 2>/dev/null <"$attempt/worker-start.status" || failed=
  why="whose worker-start ${failed:+exited $failed and }left no ready receipt"
  if [ "${continued:-$held}" != "$held" ]; then
    retire "$why, while this launch continues on Sprite $continued, and $(discard "$held")"
  elif [ -z "$continued" ] && { [ "$(cat "$attempt/config.sha256" 2>/dev/null)" != "$config_sha" ] || [ "$(jq -r '.provider // empty' "$attempt/prepared.json")" != "$provider" ]; }; then
    retire "$why, on Sprite $held, which was not prepared from the cc-remote config at $CC_REMOTE_CONFIG, and $(discard "$held")"
  elif ! halted=$(halt); then
    retire "$why, and $halted, so $(discard "$held")"
  else
    continued=$held ref=
    retire "$why${halted:+, and $halted}" "preparing again on its Sprite $held"
  fi
elif [ -e "$attempt" ] || [ -L "$attempt" ]; then
  die "$attempt holds an earlier attempt of this brief, and a brief gets one attempt; inspect it instead"
fi
[ -n "$reused" ] || mkdir "$attempt"
jq -n --arg lane "$lane" --arg run "$run" --arg route "$route" --arg kind "$kind" --arg model "$model_id" --arg effort "$effort" \
  --arg tier "$tier" --arg ref "$ref" --arg expect "$expect" --arg path "$brief" --arg sha "$sha" --argjson bytes "$bytes" \
  --arg worktree "${worktree:-}" '
  def given: if . == "" then null else . end;
  {lane: $lane, run: $run, route: $route, worktree: ($worktree | given),
    agent: {kind: $kind, model: $model, effort: $effort, serviceTier: ($tier | given)},
    ref: ($ref | given), expectBase: ($expect | given),
    brief: {path: $path, sha256: $sha, bytes: $bytes}}' >"$attempt/request.json"

worker_start() {
  local spec=$1
  shift
  ${bind[@]+"${bind[@]}"} orca orchestration worker-start --run "$run" --spec "$spec" --task-title "$lane" "$@" \
    --timeout-ms 600000 --full --json >"$attempt/worker-start.json" 2>"$attempt/worker-start.err"
}

unrecorded_request() {
  local request
  request=$(jq -er '.error.data.orchestrationRequestId | strings' "$attempt/worker-start.json" 2>/dev/null) || return 1
  ${bind[@]+"${bind[@]}"} orca orchestration request-show --request "$request" --json 2>/dev/null |
    jq -e '.result.state == "absent"' >/dev/null 2>&1 || return 1
  echo "$request"
}

# Orca answers runtime_busy before it dispatches anything, so a call it refused that way runs again; its CLI's own backoff sleeps 1 s doubling to 15 s.
busy() {
  jq -e '.error.code == "runtime_busy"' >/dev/null 2>&1
}

backoff() {
  [ $((SECONDS + $1)) -le "$busy_seconds" ] || return 1
  sleep "$1"
}

busy_request() {
  busy <"$attempt/worker-start.json" && jq -er '.error.data.orchestrationRequestId | strings' "$attempt/worker-start.json"
}

start_worker() {
  local spec=$1 status=0 error request= crowded= pause=1
  shift
  rm -f "$attempt/worker-start.unsent"
  worker_start "$spec" "$@" ${unsent:+--retry-request "$unsent"} || status=$?
  while [ "$status" -ne 0 ] && crowded=$(busy_request) && backoff "$pause"; do
    pause=$((pause < 8 ? pause * 2 : 15)) status=0
    worker_start "$spec" "$@" --retry-request "$crowded" || status=$?
  done
  if [ "$status" -ne 0 ] && [ -z "$crowded" ] && [ "$route" = sprite ] && request=$(unrecorded_request); then
    status=0
    worker_start "$spec" "$@" --retry-request "$request" || status=$?
    if [ "$status" -ne 0 ]; then request=$(unrecorded_request) || request=; fi
  fi
  echo "$status" >"$attempt/worker-start.status"
  if [ "$status" -ne 0 ]; then
    if [ "$route" = sprite ] && [ ${#bind[@]} -gt 0 ] && [ "$status" -eq "$bind_unstarted" ]; then
      echo >"$attempt/worker-start.unsent"
      error=$(tail -n 1 "$attempt/worker-start.err")
      die "no worker started on Sprite $workspace: WORKER_BIND refused before worker-start ran${error:+: $error}; its terminal $terminal waits idle, and launching this brief again retries worker-start in it"
    fi
    if [ -n "$crowded" ]; then
      echo "$crowded" >"$attempt/worker-start.unsent"
      error=$(jq -r '"\(.error.code): \(.error.message | sub("\\s*Orchestration mutation request ID: .*"; ""))"' "$attempt/worker-start.json")
      die "no worker started in $wt${workspace:+ on Sprite $workspace}: Orca answered each orca orchestration worker-start with $error until this launch's $busy_seconds s ran out; its terminal $terminal waits idle, and launching this brief again retries worker-start in it"
    fi
    if [ -n "$request" ]; then
      echo "$request" >"$attempt/worker-start.unsent"
      error=$(jq -r '"\(.error.code): \(.error.message | split(". ")[0] | rtrimstr("."))"' "$attempt/worker-start.json" 2>/dev/null) || error=
      die "no worker started on Sprite $workspace: orca orchestration worker-start failed twice before Orca recorded it${error:+, with $error}; its terminal $terminal waits idle, and launching this brief again retries worker-start in it"
    fi
    if [ "$route" = sprite ] && unreached "$run"; then
      echo >"$attempt/worker-start.unsent"
      error=$(tail -n 1 "$attempt/worker-start.err")
      die "no worker started on Sprite $workspace: worker-start exited $status before Orca answered${error:+: $error}, and Run $run holds no task for $lane; its terminal $terminal waits idle, and launching this brief again retries worker-start in it"
    fi
    error=$(jq -r 'select(.ok == false) | "\(.error.code): \(.error.message)"' "$attempt/worker-start.json" 2>/dev/null) || error=
    die "orca orchestration worker-start exited $status${error:+: $error}; kept terminal $terminal, worktree $wt, and the receipt in $attempt"
  fi
  ready "$run" ||
    die "orca orchestration worker-start exited 0 without a ready receipt for Run $run; kept terminal $terminal, worktree $wt, and the receipt in $attempt"
}

if [ "$route" = sprite ]; then
  opening=("$lane" --warm)
  [ -z "$continued" ] || opening=("$continued" --existing)
  prepare=(orca prepare "${opening[@]}" --provider "$provider" --profile agents --agent "$kind" --model "$model_id" --effort "$effort" --brief-file "$brief")
  if [ "$kind" = claude ]; then
    for pair in "${lane_pairs[@]}"; do prepare+=(--env "$pair"); done
    prepare+=(--settings "$(jq -c --arg provider "$provider" --argjson lane "${CLAUDE_LANE_SETTINGS:-{\}}" '.settings + (if $provider == "sprites" then .spriteSettings else {} end) + $lane + {permissions: {deny: (.deniedTools + .spriteDeniedTools)}}' "$lane_spec")")
  fi
  for pair in "${sprite_pairs[@]}"; do prepare+=(--env "$pair"); done
  [ -z "$ref" ] || prepare+=(--ref "$ref")
  if [ -n "$transcript" ]; then
    prepare+=(--resume-transcript "$transcript")
  elif [ -n "$session" ]; then
    prepare+=(--resume "$session")
  fi
  [ -z "$tier" ] || prepare+=(--service-tier "$tier")
  if [ "$kind" = claude ]; then
    prepare+=(--mcp-config "$(jq -c --argjson extra "${WORKER_MCP_CONFIG:-{\}}" '{mcpServers: (.spriteMcpServers + ($extra.mcpServers // {}))}' "$lane_spec")")
  elif [ -n "${WORKER_MCP_CONFIG:-}" ]; then
    prepare+=(--mcp-config "$WORKER_MCP_CONFIG")
  fi
  [ ${#worker_env[@]} -eq 0 ] || for pair in "${worker_env[@]}"; do prepare+=(--env "$pair"); done
  status=0
  if [ -z "$reused" ] && [ -n "$continued" ]; then
    "$cc_remote" "${prepare[@]}" 2>"$attempt/prepare.err" |
      jq --arg lane "$lane" '{schemaVersion: 1, lane: $lane, workspace, allocation: "existing", ref: null, head: .baseCommit, task: .}' >"$attempt/allocation.json" || status=$?
  elif [ -z "$reused" ]; then
    "$cc_remote" "${prepare[@]}" >"$attempt/allocation.json" 2>"$attempt/prepare.err" || status=$?
  fi
  [ -n "$reused" ] || { echo "$status" >"$attempt/prepare.status" && echo "$config_sha" >"$attempt/config.sha256"; }
  [ "$status" -eq 0 ] || die "cc-remote orca prepare exited $status; $attempt keeps its output, nothing was attached, and launching this brief again prepares afresh"

  verdict=$(jq -rs --arg lane "$lane" --arg provider "$provider" --arg ref "$ref" --arg continued "$continued" --arg kind "$kind" --arg model "$model_id" --arg effort "$effort" --arg tier "$tier" \
    --arg sha "$sha" --argjson bytes "$bytes" '
    if length != 1 or (.[0] | type) != "object" then "not one JSON object"
    else .[0]
      | if .schemaVersion != 1 or .lane != $lane then "an allocation other than schema 1 for lane \($lane)"
        elif (.workspace | type) != "string" or (.workspace | test("\\A[a-z0-9][a-z0-9-]{0,54}\\z") | not) then "an invalid allocated workspace"
        elif (.allocation | IN("warm", "created", "existing") | not) or (.allocation == "created" and .workspace != $lane) or (.allocation == "warm" and .workspace == $lane) or (.allocation == "existing" and $continued == "") or ($continued != "" and .workspace != $continued) then "an allocation kind inconsistent with its workspace"
        elif .allocation != "existing" and ((.ref | type) != "string" or .ref == "" or ($ref != "" and .ref != $ref)) then "a ref other than the requested branch or tag"
        elif (.task | type) != "object" or .task.workspace != .workspace or .task.provider != $provider or .task.profile != "agents" then "a task other than the allocated Sprite agents workspace"
        elif .task.prepared != true then "prepared is not true"
        elif (.task.managedServer | type) != "string" or .task.managedServer == "" then "an Orca runtime serving on Electron, not its managed server"
        elif .head != .task.baseCommit then "an allocation HEAD inconsistent with its task"
        elif .task.agent.kind != $kind or .task.agent.model != $model or .task.agent.effort != $effort or (.task.agent.serviceTier // "") != $tier then "an agent other than \($kind) \($model) at \($effort) effort"
        elif .task.brief.sha256 != $sha or .task.brief.bytes != $bytes then "a brief other than \($bytes) bytes with SHA-256 \($sha)"
        elif ([.task.environment, .task.terminal, .task.projectRoot, .task.brief.path] | all(type == "string" and length > 0) | not) or .task.worktreeId != "\(.task.repoId)::\(.task.projectRoot)" then "a task without its environment, terminal, repoId::projectRoot worktree, and brief path"
        else "ok \(.task.baseCommit)"
        end
    end' "$attempt/allocation.json" 2>/dev/null) || verdict="not readable as JSON"
  if [[ $verdict != "ok "* ]]; then
    owned=$(jq -r --arg lane "$lane" 'select(.lane == $lane and (.allocation == "warm" or .allocation == "created") and .task.workspace == .workspace and (.workspace | test("\\A[a-z0-9][a-z0-9-]{0,54}\\z"))) | .workspace' "$attempt/allocation.json" 2>/dev/null) || owned=
    [ -n "$owned" ] || die "$attempt/allocation.json holds $verdict, so the prepared worker stays idle and unattached"
    die "$attempt/allocation.json holds $verdict, so nothing was attached, and $(discard "$owned")"
  fi
  jq '.task' "$attempt/allocation.json" >"$attempt/prepared.json"
  base=${verdict#ok }
  [ -z "$expect" ] || [ "$base" = "$expect" ] ||
    die "the Sprite checked out $base, not WORKER_EXPECT_BASE $expect, so nothing was attached, $(discard "$(jq -r .workspace "$attempt/allocation.json")"), and nothing is prepared again"
  status=0
  "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/orca-sprite-tools.sh" "$attempt/prepared.json" "$provider" >"$attempt/tools.out" 2>"$attempt/tools.err" || status=$?
  if [ "$status" -eq "$sprite_unfit" ]; then
    held=$(jq -r .workspace "$attempt/prepared.json")
    retire "whose Sprite $held refused the tools a worker needs: $(tail -n 1 "$attempt/tools.err"), and $(discard "$held")" "launching this brief again prepares a fresh Sprite${continued:+ once WORKER_WORKSPACE is unset}"
    exit "$sprite_unfit"
  fi
  [ "$status" -eq 0 ] ||
    die "the Sprite did not take the released ccx and cc-notes, the tools WORKER_TOOLS names, or the wasm toolchain: $(tail -n 1 "$attempt/tools.err"); the prepared worker stays idle and unattached, $attempt keeps tools.err, and launching this brief again reruns the tool check on that Sprite"

  terminal=$(jq -r .terminal "$attempt/prepared.json")
  wt=$(jq -r .projectRoot "$attempt/prepared.json")
  workspace=$(jq -r .workspace "$attempt/prepared.json")
  start_worker "Lane $lane: read the whole brief at $(jq -r .brief.path "$attempt/prepared.json"), verify its SHA-256 is $sha and its size is $bytes bytes, then follow it exactly." \
    --on "$(jq -r .environment "$attempt/prepared.json")" --worktree "id:$(jq -r .worktreeId "$attempt/prepared.json")" --terminal "$terminal"
  jq -c --arg terminal "$terminal" --arg worktree "$wt" --slurpfile allocation "$attempt/allocation.json" \
    '{state: .result.state, task: .result.taskId, dispatch: .result.dispatchId, $terminal, $worktree,
      lane: $allocation[0].lane, workspace: $allocation[0].workspace, allocation: $allocation[0].allocation}' "$attempt/worker-start.json"
  exit 0
fi

orca_json() {
  local out said pause=1
  until out=$(orca "$@" --json); do
    if busy <<<"$out" && backoff "$pause"; then
      pause=$((pause < 8 ? pause * 2 : 15))
      continue
    fi
    said=$(jq -er '.error | select(.) | "\(.code): \(.message | gsub("\\s*\\n\\s*"; " "))"' <<<"$out" 2>/dev/null) || said=${out//$'\n'/ }
    ! busy <<<"$out" || said+=" on each try until this launch's $busy_seconds s ran out"
    echo "orca $1 $2 failed: $said" >&2
    return 1
  done
  echo "$out"
}

worktree_path() {
  orca_json worktree list --repo "id:$repo" --limit 10000 |
    jq -r --arg name "$worktree" '.result.worktrees[] | select(.displayName == $name) | .path'
}

cutting() {
  git -C "$main" worktree list --porcelain |
    jq -Rne --arg tail "/$worktree" 'any(inputs; startswith("worktree ") and endswith($tail))' >/dev/null
}

existing=$continued
[ -n "$existing" ] || existing=$(worktree_path)
if [ -z "$existing" ]; then
  for cut in "$dir"/*.worker/worktree; do
    name=
    { read -r name <"$cut"; } 2>/dev/null || true
    [ "$name" != "$worktree" ] ||
      die "worktree $worktree was cut for ${cut%/worktree} and is gone, and a name is never cut twice; launch under a new lane name; nothing launched"
  done
fi
made=
# orca worktree create stops waiting for its reply at 60 s while Orca's git worktree add still runs; Orca lists the worktree once the add ends.
[ -n "$existing" ] ||
  made=$(orca worktree create --name "$worktree" --repo "id:$repo" --base-branch "$base" --setup run --json) ||
  true
created=$(jq -r '.result.worktree.path // empty' <<<"$made" 2>/dev/null) || created=

wt=${created:-$existing}
[ -n "$wt" ] || wt=$(worktree_path)
[ -n "$wt" ] || main=$(orca_json repo show --repo "id:$repo" | jq -r .result.repo.path)
until [ -n "$wt" ] || ! cutting; do
  sleep 1
  wt=$(worktree_path)
done
if [ -z "$wt" ]; then
  said=$(jq -r 'select(.ok == false) | "\(.error.code): \(.error.message | rtrimstr("."))"' <<<"$made" 2>/dev/null) || said=${made##*$'\n'}
  die "orca worktree create made no worktree named $worktree${said:+ and answered $said}, and git lists none under $main; launching this brief again creates it under that name"
fi
[ -n "$continued" ] || printf '%s\n' "$worktree" >"$attempt/worktree"
sparse=
read -ra cone <<<"$(repo_value sparse) ${WORKER_SPARSE:-}"
if [ -z "$existing" ] && [ ${#cone[@]} -gt 0 ]; then
  git -C "$wt" sparse-checkout set --cone "${cone[@]}"
  widen="git -C $wt sparse-checkout add <dir>"
  echo "$wt is sparse: widen with $widen" >&2
  sparse=" This lane is sparse: widen with \`$widen\` before reading outside it."
fi

if [ -z "$terminal" ]; then
  # worktree create opens a login shell in the new worktree without returning its handle; claude runs in that shell.
  [ -n "$existing" ] || terminal=$(orca_json terminal list --worktree "path:$wt" |
    jq -r 'first(.result.terminals[] | select((.agentIdentity // "") == "") | .handle) // empty')
  # terminal create --command times out waiting for the handle while claude boots in a fresh worktree.
  [ -n "$terminal" ] || terminal=$(orca_json terminal create --worktree "path:$wt" --title "$lane" | jq -er '.result.terminal.handle')
  printf '%s\n' "$terminal" >"$attempt/terminal"
  printf -v claude 'env %s claude --allow-dangerously-skip-permissions --permission-mode bypassPermissions --disallowedTools %s --strict-mcp-config --no-chrome --model %q --effort %q' "$lane_env" "$lane_denied_tools" "$model_id" "$effort"
  [ -z "${WORKER_MCP_CONFIG:-}" ] || printf -v claude '%s --mcp-config %q' "$claude" "$WORKER_MCP_CONFIG"
  [ -z "${WORKER_ADD_DIR:-}" ] || printf -v claude '%s --add-dir %q' "$claude" "$WORKER_ADD_DIR"
  [ -z "${CLAUDE_LANE_SETTINGS:-}" ] || lane_settings=$(jq -c --argjson local "$CLAUDE_LANE_SETTINGS" '. + $local' <<<"$lane_settings")
  printf -v claude "%s --settings '%s'" "$claude" "$lane_settings"
  orca_json terminal send --terminal "$terminal" --enter --text "$claude" >/dev/null

  for _ in $(seq 120); do
    agent=$(orca_json terminal show --terminal "$terminal" | jq -r '.result.terminal.agentIdentity')
    [ "$agent" = claude ] && break
    sleep 1
  done
  [ "$agent" = claude ] || die "claude never started in $terminal; kept it and worktree $wt"
  orca_json terminal wait --terminal "$terminal" --for tui-idle --timeout-ms 120000 >/dev/null ||
    die "claude in $terminal never went idle; kept it and worktree $wt"
fi

start_worker "Lane '$lane'. Your full brief is the file $brief: read it in full with the Read tool before anything else and execute it exactly (Orca truncates pasted specs). Your Orca worktree is $wt.$sparse You run in bypass-permissions mode; the brief's Escalate rules still hold." \
  --worktree "path:$wt" --terminal "$terminal"
jq -c --arg terminal "$terminal" --arg worktree "$wt" \
  '{state: .result.state, task: .result.taskId, dispatch: .result.dispatchId, $terminal, $worktree}' "$attempt/worker-start.json"
