# SendText (Kitty Support)

This is a modified version of the **SendText** Sublime Text package, adapted to support the **Kitty** terminal.

It allows you to send selected text (or the current line) from Sublime Text directly to a running Kitty instance using Kitty's remote control features.

## How it Works

The plugin uses the `kitty @ send-text --stdin` command to transmit text. The selection is piped to Kitty's stdin, so special characters, backslashes, and newlines are sent exactly as written, without shell escaping or kitty's Python-escape processing.

The command executed by the plugin is effectively:
```bash
kitty @ send-text --match-tab <kitty_match_tab> --stdin < selection.txt
```

## Setup & Configuration

For this plugin to function, both Kitty and Sublime Text must be configured correctly to allow them to communicate.

### 1. Launching Kitty

You must start Kitty with remote control enabled and, crucially, it must be listening on a socket that the Sublime Text plugin can address.

Run Kitty with the following flags:

```bash
kitty -o allow_remote_control=yes --listen-on unix:/tmp/mykitty
```

*   `-o allow_remote_control=yes`: Enables remote control.
*   `--listen-on unix:/tmp/mykitty`: Tells Kitty to listen for commands on this Unix socket.

Matching is done against **tab titles**, not the OS window title. Rename the target tab to `MyKitty` (right-click the tab and choose **Set Tab Title...**). The plugin uses `--match-tab title:MyKitty`.

Note that `kitty --title MyKitty` only sets the **OS window** title and does not make the tab match `title:MyKitty`.

### 2. Configuring the Plugin

Open `Preferences > Package Settings > SendText > Settings` (or edit `SendText.sublime-settings`) and configure the following:

```json
{
    "program": "kitty",
    "paths": {
        // Path to your kitty executable
        "kitty": "/home/moises/.local/kitty.app/bin/kitty"
    },
    // Match the tab title you set earlier
    "kitty_match_tab": "title:MyKitty"
}
```

### 3. Environment Configuration (Critical)

Since Sublime Text is running as a separate process, the `kitty` command spawned by the plugin needs to know *where* to send the commands (i.e., the socket address).

The current implementation does not allow specifying the socket in the settings. Therefore, you must ensure the `KITTY_LISTEN_ON` environment variable is set in the environment where Sublime Text is running.

**Option A: Launch Sublime with the variable**
```bash
export KITTY_LISTEN_ON=unix:/tmp/mykitty
subl
```

**Option B: Wrapper Script**
Create a wrapper script for kitty and point the `paths.kitty` setting to it. This is often more reliable for GUI launchers.

Wrapper script (`/path/to/kitty-wrapper.sh`):
```bash
#!/bin/bash
export KITTY_LISTEN_ON=unix:/tmp/mykitty
/home/moises/.local/kitty.app/bin/kitty "$@"
```
Then update `SendText.sublime-settings`:
```json
"paths": { "kitty": "/path/to/kitty-wrapper.sh" }
```

## Usage

1.  Open a file in Sublime Text.
2.  Select some text (or place cursor on a line).
3.  Press `Ctrl+Enter` (Linux/Windows) or `Cmd+Enter` (Mac).
4.  The text should appear in the active pane of the tab titled "MyKitty", even if that tab is not currently focused.

## Troubleshooting

*   **"SendText (kitty): failed to execute..."**: Check the Sublime Text console (`Ctrl+` `) for error messages. Ensure the `kitty` path is correct.
*   **Nothing happens**:
    *   Ensure Kitty is running with `--listen-on`.
    *   Ensure `KITTY_LISTEN_ON` is visible to Sublime Text (or use the wrapper script method).
    *   Verify the target tab is titled `MyKitty` and `kitty_match_tab` is set to `title:MyKitty`.
    *   Remember that `kitty_match_tab` matches **tab** titles via `--match-tab`. To match a pane/window instead, use the separate `kitty_match` setting, which passes `--match`.
