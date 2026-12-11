import sublime
import sublime_plugin
import subprocess
import tempfile

settings = {}

class SendSelectionCommand(sublime_plugin.TextCommand):
    @staticmethod
    def escapeString(s):
        s = s.replace('\\', '\\\\')
        s = s.replace('"', '\\"')
        return s

    @staticmethod
    def send(selection):
        prog = settings.get('program')

        if prog == "Terminal.app":
            # Remove trailing newline
            selection = selection.rstrip('\n')
            selection = SendSelectionCommand.escapeString(selection)

            subprocess.call(['osascript', '-e',
                'tell app "Terminal" to do script "' + selection + '" in window 1'])

        elif prog == "iTerm":
            selection = selection.rstrip('\n')

            if (selection and selection[-1] == " "):
                selection = selection + "\n"

            selection = SendSelectionCommand.escapeString(selection)

            subprocess.call(['osascript', '-e', 'tell app "iTerm"',
                '-e', 'set mysession to current session of current window',
                '-e', 'tell mysession to write text "' + selection + '"',
                '-e', 'end tell'])

        elif prog == "tmux":
            progpath = settings.get('paths', {}).get('tmux')
            if not progpath:
                progpath = 'tmux'

            subprocess.call([progpath, 'set-buffer', selection])
            subprocess.call([progpath, 'paste-buffer', '-d'])

        elif prog == "screen":
            progpath = settings.get('paths', {}).get('screen')
            if not progpath:
                progpath = 'screen'

            if len(selection) < 2000:
                subprocess.call([progpath, '-X', 'stuff', selection])
            else:
                with tempfile.NamedTemporaryFile() as tmp:
                    with open(tmp.name, 'w') as file:
                        file.write(selection)
                        subprocess.call([progpath, '-X', 'stuff', ". %s\n" % (file.name)])

        elif prog == "kitty":
            """
            Uses `kitty @ send-text --stdin` remote control. Piping the text via
            stdin avoids shell escaping and kitty's Python-escape interpretation,
            preserving newlines and arbitrary text exactly as written.

            Optional settings:
              - paths.kitty      : full path to kitty binary (default: 'kitty')
              - kitty_match      : match spec to target particular window(s)/pane(s)
              - kitty_match_tab  : match spec to target particular tab(s), e.g. "title:MyKitty"
            """
            progpath = settings.get('paths', {}).get('kitty')
            if not progpath:
                progpath = 'kitty'

            # optional match spec (e.g. "title:MyKitty" or "cmdline:python")
            kitty_match = settings.get('kitty_match')
            # optional tab match spec (e.g. "title:MyKitty", "index:0", "id:14")
            kitty_match_tab = settings.get('kitty_match_tab')
            cmd = [progpath, '@', 'send-text', '--stdin']
            if kitty_match:
                cmd += ['--match', kitty_match]
            if kitty_match_tab:
                cmd += ['--match-tab', kitty_match_tab]

            # call kitty remote control
            print("SendText (kitty): Executing command: %r" % cmd)
            try:
                # Use subprocess.Popen to capture output/error for debugging
                p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                stdout, stderr = p.communicate(selection.encode('utf-8'))
                if p.returncode != 0:
                    print("SendText (kitty): Command failed with return code %d" % p.returncode)
                    print("SendText (kitty): stderr: %s" % stderr.decode('utf-8'))
                else:
                    print("SendText (kitty): Command successful.")
            except OSError as e:
                # Provide a helpful Sublime console message if kitty isn't found
                print("SendText (kitty): failed to execute '{}': {}".format(progpath, e))

    def run(self, edit):
        global settings
        settings = sublime.load_settings('SendText.sublime-settings')

        # get selection
        selection = ""
        for region in self.view.sel():
            if region.empty():
                selection += self.view.substr(self.view.line(region)) + "\n"
                self.advanceCursor(region)
            else:
                selection += self.view.substr(region) + "\n"

        # only proceed if selection is not empty
        if(selection == "" or selection == "\n"):
            print("SendText: Selection is empty, nothing to send.")
            return

        print("SendText: Sending selection: %r" % selection)
        self.send(selection)


    def advanceCursor(self, region):
        (row, col) = self.view.rowcol(region.begin())

        # Make sure not to go past end of next line
        nextline = self.view.line(self.view.text_point(row + 1, 0))
        if nextline.size() < col:
            loc = self.view.text_point(row + 1, nextline.size())
        else:
            loc = self.view.text_point(row + 1, col)

        # Remove the old region and add the new one
        self.view.sel().subtract(region)
        self.view.sel().add(sublime.Region(loc, loc))
