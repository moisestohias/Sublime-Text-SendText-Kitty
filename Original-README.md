# SendText - Sublime

This package sends text to a terminal (kitty). If text is selected, it will send the selection, if no text is selected, it will send the current line to the terminal and move the cursor to the next line.


## Program configuration

First, choose which terminal program you want to use, and uncomment the appropriate line. For example, this tells SendText to use Terminal.app:

```
    "program": "Terminal.app",
    // "program": "iTerm",
    // "program": "tmux",
    // "program": "screen",
```

If you're using Terminal.app or iTerm, that's all you need to do.
If you use tmux or screen, you may need to explicitly set the path to make it work.
(This seems to be necessary for me on Mac OS X and with tmux installed in `/usr/local/bin`, but YMMV.)
In the `paths`, set the value for tmux or screen to the full path to the executable. For example:

```
    "paths":
    {
        "tmux": "/usr/local/bin/tmux"
        "screen": "/usr/local/bin/screen"
    }
```
