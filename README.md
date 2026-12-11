# SendText for Sublime Text — kitty tabs

A modified version of the classic **SendText** plugin for Sublime Text, extended
to send text to the [kitty](https://sw.kovidgoyal.net/kitty/) terminal and, in
particular, to target a **specific kitty tab by its tab title**.

Upstream project: <https://github.com/wch/SendText>

## What it does

- **Selection** → sends the selected text to kitty.
- **No selection** → sends the current line and moves the cursor to the next
  line (preserving the column where possible).
- **Multiple selections** → sends each selection/line, concatenated.
- A trailing newline is added to each sent region, so shell commands execute.
- Text is sent through `kitty @ send-text --stdin`, which means it is delivered
  **raw**: backslashes, quotes, newlines and other special characters are not
  pre-processed by a shell or by kitty's escape parser.

Default key bindings:

- **Linux / Windows:** `Ctrl+Enter`
- **macOS:** `Cmd+Enter`

The command is also available from the Command Palette as
**“Send Selection to kitty”**.

## Requirements

- Sublime Text 3 or 4 (the plugin uses the Python 3 plugin host).
- kitty with remote control enabled.
- The `kitty` executable available to Sublime Text, either on `PATH` or via
  `paths.kitty` in the plugin settings.
- `KITTY_LISTEN_ON` visible to Sublime Text, or a wrapper that sets it. See
  [Socket configuration](#3-make-sublime-text-able-to-reach-kitty).

## Installation

This package is not published to Package Control. Install it manually:

```bash
cd ~/.config/sublime-text/Packages
git clone https://github.com/moisestohias/Sublime-Text-SendText-Kitty.git SendText
```

The destination folder name `SendText` matches the paths in
`Main.sublime-menu`, so **Preferences → Package Settings → SendText** works.
If you clone into a different folder name, open `SendText.sublime-settings`
directly instead of using that menu entry.

Restart Sublime Text, or disable and re-enable the package, after installing or
editing the plugin.

## Kitty terminology: which “title” is which?

This is the part that causes most confusion. Kitty has three different title
levels:

| Level | Set with | Used for |
| --- | --- | --- |
| **OS window title** | `kitty --title MyKitty`, `kitten @ set-os-window-title` | Window manager/title bar only. **Not** used by the plugin's matching. |
| **Tab title** | Right-click tab → **Set Tab Title…**, `kitten @ set-tab-title` | Used by `kitty_match_tab` / `send-text --match-tab`. |
| **Pane/window title** | Set by the shell or program running in the pane; `kitten @ set-window-title` | Used by `kitty_match` / `send-text --match`. Very dynamic: `cd`, vim, ssh, etc. change it. |

In kitty terminology, a **window** is a pane/split inside a tab. A tab contains
one or more windows, and an OS window contains one or more tabs.

Consequences:

- `kitty --title MyKitty` only sets the **OS window** title. It does **not**
  make `title:MyKitty` match a tab or pane.
- Renaming a tab to `MyKitty` sets the **tab** title and marks it overridden, so
  shell/program title changes do not replace it during that session.
- Without renaming, a tab's title normally follows the active pane's title,
  which changes as you run commands.

## Target selection

The plugin can pass either or both of these kitty filters:

| Plugin setting | Kitty flag | Selects |
| --- | --- | --- |
| `kitty_match_tab` | `--match-tab` | **Tabs** |
| `kitty_match` | `--match` | **Panes/windows** inside tabs |

Behavior:

- **One matching tab** → text goes to that tab's **active pane**, even if the
  tab is in the background or in another OS window.
- **Multiple matching tabs** → kitty sends the text to the active pane of
  **every** matching tab.
- **No matching tab/pane** → nothing is sent. `send-text` does not report an
  error in this case, so check the match first.
- **Neither setting present** → neither filter is passed, and kitty sends to its
  currently active/last-focused pane. This is often the most convenient mode if
  you only have one REPL pane.
- The tab you are currently looking at in kitty does **not** matter when a match
  is configured. Only the matching criteria matter.

`title:` values are regular expressions. Use anchors for an exact match:

```json
"kitty_match_tab": "title:^MyKitty$"
```

Without anchors, `title:MyKitty` matches any tab title containing that pattern.

Useful `kitty_match_tab` examples:

- `title:^MyKitty$` — stable tab title you set yourself.
- `id:14` — a specific tab id; stable for the current kitty session.
- `index:1` — position in the current OS window; changes if tabs are reordered.
- `var:TARGET=repl` — a kitty user variable, if you set one on the target
  pane (run this inside that pane):
  `kitten @ set-user-vars TARGET=repl`.

Note the flag asymmetry in kitty's own CLI:

- For `send-text`, `--match` selects panes and `--match-tab` selects tabs.
- For `set-tab-title`, `--match` selects **tabs**.

## Setup

### 1. Start kitty with remote control enabled

```bash
kitty -o allow_remote_control=yes --listen-on unix:/tmp/mykitty
```

Or put this in `kitty.conf`:

```conf
allow_remote_control yes
listen_on unix:/tmp/mykitty
```

If you use `listen_on` in `kitty.conf`, kitty appends its PID to the socket path
unless the path contains `{kitty_pid}`. For example, `listen_on
unix:/tmp/kitty-$USER` becomes something like `/tmp/kitty-moises-6078`. Use the
actual value of `KITTY_LISTEN_ON`, not the template.

### 2. Give the target tab a stable title

Right-click the target tab and choose **Set Tab Title…**, then enter
`MyKitty`. Or run this from inside the target tab:

```bash
kitten @ set-tab-title MyKitty
```

To rename a tab from elsewhere, remember that `set-tab-title` uses `--match` for
tabs:

```bash
kitten @ set-tab-title --match index:1 MyKitty
```

Verify that kitty sees the tab:

```bash
kitten @ ls --match-tab 'title:^MyKitty$'
```

### 3. Make Sublime Text able to reach kitty

Sublime Text runs as a separate process, so `kitten @` must know which kitty
instance to contact. kitty normally exports `KITTY_LISTEN_ON` to programs it
launches. The easiest setup is therefore to start Sublime from a kitty shell:

```bash
echo "$KITTY_LISTEN_ON"   # should print the socket address
subl
```

If Sublime was started from a desktop launcher and does not have
`KITTY_LISTEN_ON`, use one of these options:

**Option A — launch Sublime from a shell with the variable set:**

```bash
export KITTY_LISTEN_ON=unix:/tmp/mykitty
subl
```

**Option B — wrapper script for the kitty command:**

Create `/path/to/kitty-wrapper.sh`:

```bash
#!/bin/bash
export KITTY_LISTEN_ON=unix:/tmp/mykitty
exec /path/to/real/kitty "$@"
```

Then point the plugin at the wrapper:

```json
"paths": { "kitty": "/path/to/kitty-wrapper.sh" }
```

The wrapper only needs to be used by the plugin; it does not need to be the
wrapper you use to launch kitty itself. Make sure the socket path in
`KITTY_LISTEN_ON` exactly matches the one kitty is listening on.

### 4. Configure the plugin

Open `Preferences → Package Settings → SendText → Settings`, or edit
`SendText.sublime-settings` in the package folder:

```json
{
    "program": "kitty",
    "paths": {
        "kitty": "/path/to/kitty"
    },
    "kitty_match_tab": "title:^MyKitty$"
}
```

- `program` must be `"kitty"` for this mode.
- `paths.kitty` is optional if `kitty` is on the `PATH` that Sublime sees.
- `kitty_match_tab` is the recommended way to pin a target.
- To target a pane instead, use `"kitty_match": "title:..."`; remember that pane
  titles are usually changed by the shell and are less stable.
- If both match settings are present, both flags are passed to kitty.

### 5. Reload the plugin

Sublime Text usually hot-reloads a plugin when its `.py` file changes. If
Ctrl+Enter still behaves like the old version, disable and re-enable the
package, or restart Sublime.

## Usage

1. Select text, or put the cursor on a line.
2. Press `Ctrl+Enter` (Linux/Windows) or `Cmd+Enter` (macOS).
3. The text is sent to the active pane of the matching tab.

For example, with a tab titled `MyKitty`, selecting `echo hello world` and
pressing Ctrl+Enter executes:

```bash
echo hello world
```

in that tab's shell. If no text is selected, the current line is sent and the
cursor advances to the next line.

The sent text is raw (`--stdin`), so a selection containing backslashes or
quotes arrives exactly as written. Newlines are preserved; the shell decides
how to interpret them.

## Settings reference

| Setting | Default | Purpose |
| --- | --- | --- |
| `program` | — | Terminal backend. Use `"kitty"` for this fork. |
| `paths.kitty` | `kitty` from `PATH` | Full path to the kitty executable. |
| `kitty_match_tab` | unset | Passed as `--match-tab`; selects tabs. |
| `kitty_match` | unset | Passed as `--match`; selects panes/windows. |

## Troubleshooting

### Text is typed literally as `base64:...`

That was a bug in an earlier revision of this fork. `kitty @ send-text` does
**not** decode a `base64:` prefix. Current versions use `--stdin` instead. Clear
the stray text from the shell prompt, reload the plugin, and retry.

### Nothing happens

1. Check that there is a matching tab:

   ```bash
   kitten @ ls --match-tab 'title:^MyKitty$'
   ```

   If this prints an error or an empty result, fix the tab title or the
   `kitty_match_tab` setting.

2. Check that Sublime can reach kitty:

   ```bash
   echo "$KITTY_LISTEN_ON"
   ```

   Run this in the environment Sublime inherited, not just a fresh terminal.
   If it is empty, start Sublime from kitty or use the wrapper approach.

3. Look at the Sublime console (`Ctrl+\``). The plugin logs:

   ```text
   SendText (kitty): Executing command: [...]
   SendText (kitty): Command successful.
   ```

   On failure it also logs the return code and `stderr`. Note that kitty's
   `send-text` deliberately reports success even when **zero** windows matched,
   so “Command successful” does not prove that text reached a tab.

### It sends to the wrong tab

- `kitty_match_tab` matches **tab** titles, not OS window titles and not pane
  titles. Rename the tab itself.
- If multiple tabs match, kitty broadcasts to all of them. Make the match more
  specific, for example `id:14` or `title:^MyKitty$`.
- If no match setting is configured, the text goes to kitty's active/last-used
  pane, which may not be the tab you expected.

### `failed to execute '...': No such file or directory`

`paths.kitty` is wrong, or `kitty` is not on Sublime's `PATH`. Use an absolute
path to the kitty executable.

### The command runs, but in the wrong pane of a split tab

`send-text` targets the **active pane** of the matched tab. Focus the pane you
want before sending, or target a specific pane with `kitty_match` instead.

## Notes

- The original Terminal.app, iTerm, tmux and screen backends are still present
  in `SendText.py`; this README focuses on the kitty fork.
- The original upstream README is kept as `Original-README.md`.
- Remote control is powerful: any process that can access the kitty socket can
  send text to and control kitty. Keep the socket permissions appropriate for
  your machine.
