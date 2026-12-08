## Parallelize Independent Work

Batch independent read, search, and edit calls in a single message. Delegate work to subagents or workflows only when tasks are genuinely independent and context-isolated.

Let CI grade test suites; run suites locally only to reproduce a red CI run or check something CI does not cover. Avoid piling multiple heavy local builds or test runs onto the host at once, and do not stop, signal, suspend, or reprioritize existing sessions or processes you did not start.
