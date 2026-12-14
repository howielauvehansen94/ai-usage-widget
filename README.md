# AI Usage

A Plasma 6 widget for monitoring Codex, Claude Code, and Google Antigravity
allowances and reset times. It also shows local token activity and model
totals for Codex and Claude Code.

Install **AI Usage** from the [KDE Store](https://store.kde.org/p/2370275/).

## Screenshots

<p>
  <img src="docs/codex-usage.png" alt="Codex usage view" width="320">
  <img src="docs/claude-usage.png" alt="Claude Code usage view" width="320">
</p>

## Features

- Codex subscription usage windows and reset times via `codex app-server`
- Claude Code subscription windows and usage-credit spend
- Google Antigravity five-hour and weekly quotas by model group
- Seven-day local token activity with prompt and session counts
- Token totals grouped by model
- Separate provider gauges and configurable refresh interval

## Requirements

- KDE Plasma 6
- Python 3
- At least one authenticated CLI from Codex, Claude Code, or Google Antigravity

The providers are optional: enable only the tools you use. The collector uses
only Python's standard library and stores no credentials.

Local statistics are calculated from Codex session records under `CODEX_HOME`
(normally `~/.codex`) and Claude Code transcripts under `CLAUDE_CONFIG_DIR`
(normally `~/.claude`). They describe this machine, scoped to the same
seven-day window as the activity chart, while limits and account activity
come from each provider's service.

### Google Antigravity

Install [Antigravity CLI](https://antigravity.google/docs/getting-started/)
v1.5.22 or newer and sign in with your Google account. The widget calls
[`agy usage --json`](https://antigravity.google/docs/cli/commands/usage/)
and leaves authentication to the CLI. Gemini API key sign-in does not
support this command. Set `AGY_BIN` to the executable's absolute path before
starting Plasma if `agy` is outside the desktop session's `PATH` and
`~/.local/bin`.

The popup shows the percentage **used** for each model group and window,
with reset times when available. The panel defaults to the highest percentage
used. In **Configure AI Usage…**, you can pin a specific Gemini or Claude and
GPT allowance. The gauge displays a dash if that allowance is unavailable.
The widget skips count-only quotas and hides local token charts because
`agy usage` does not provide token history.

## Try the collector

```sh
./bin/ai-usage | python3 -m json.tool
./bin/ai-usage --provider antigravity --pretty
```

The collectors use only the Python standard library. Codex authentication stays
inside `codex app-server`. The Claude collector reads the existing Claude Code
OAuth token solely to request subscription limits from Anthropic; it never
prints or stores that token. Local Claude statistics work without that request.

## Install for the current user

To install the latest local checkout instead, run:

```sh
./scripts/install.sh
```

This bundles `collector/` and the collector launcher into the plasmoid package
itself before installing it with `kpackagetool6`, so the widget is
self-contained - nothing is installed outside its own applet directory, and
`./scripts/uninstall.sh` removes it in one step.

Then add **AI Usage** from Plasma's widget picker. If it does not appear
immediately, restart the Plasma shell or log out and back in. On a
systemd-managed Plasma session, you can run:

```sh
systemctl --user restart plasma-plasmashell.service
```

The collector locates Codex from the desktop session `PATH` and common per-user
install locations. If Codex is installed somewhere unusual, set `CODEX_BIN` to
its absolute path before starting Plasma.

Right-click the widget and open **Configure AI Usage…** to enable or disable
providers independently, choose panel allowances, or change the refresh interval.

For development, run:

```sh
plasmawindowed com.github.d34ndev.aiusage
```

Uninstall with `./scripts/uninstall.sh`.

## Layout

```text
bin/ai-usage             bundled all-provider collector launcher
collector/               collection and normalization logic
plasmoid/package/        Plasma 6 package (install.sh bundles bin/ and collector/ into contents/)
schemas/                 provider record contract
tests/                    collector tests
```

Provider records are intentionally display-oriented JSON. A future provider
only needs to emit the same contract and place its record in the state
directory; it does not need to know anything about QML.
