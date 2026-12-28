# Commands

| Command | Does |
|---|---|
| `init --dir D --preset NAME [--title T]` | Copies a preset into `D/layout.yaml`; refuses when one exists |
| `check --dir D [--only ID] [--static]` | Parses, binds, and runs every card once in a child process; prints one line per defect, exit 1 on any |
| `new NAME --dir D --payload KIND` | Writes `components/<name>.py` returning `KIND.example()` and appends a `local.<name>` card |
| `start --dir D` | Serves the dir, retiring a server another plugin version or pack set started; prints the link |
| `url --dir D` | Prints the running server's link; exit 1 when none runs |
| `status --dir D [--json \| --changes]` | Each card's status and error; `--changes` prints only transitions, forever, for a Monitor |
| `card --dir D ID [--json]` | One card from the running server, as markdown with its cites, or its JSON envelope |
| `snapshot --dir D [--card ID] [--md]` | Runs cards inline without a server and prints them |
| `stop --dir D`, `open --dir D` | Stops the server; opens the page in a browser |
| `catalog [--check]` | Regenerates `reference/catalog.md` from the code |
