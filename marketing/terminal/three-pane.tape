# Two scripted agent sessions and `langspan live`, side by side.
# Render from the site root: vhs marketing/terminal/three-pane.tape
# The sessions send real hook events through LangSpan's real hook command;
# no model runs. Say so wherever the recording is shown.

Output marketing/terminal/out/three-pane.mp4
Output marketing/terminal/out/three-pane.gif

Require tmux
Require python3

Set Shell bash
Set FontFamily "Menlo"
Set FontSize 17
Set Width 1920
Set Height 1080
Set Padding 24
Set Framerate 24
Set TypingSpeed 0ms
Set Theme { "name": "LangSpan", "black": "#151513", "red": "#E06C5B", "green": "#7FBF8F", "yellow": "#D9A74A", "blue": "#7AA2D6", "magenta": "#C3A6DD", "cyan": "#8FC9BB", "white": "#D5D4CE", "brightBlack": "#77766F", "brightRed": "#E06C5B", "brightGreen": "#7FBF8F", "brightYellow": "#D9A74A", "brightBlue": "#7AA2D6", "brightMagenta": "#C3A6DD", "brightCyan": "#8FC9BB", "brightWhite": "#F4F3EF", "background": "#151513", "foreground": "#E8E6E0", "selection": "#3F3E44", "cursor": "#D87859" }

Hide
Type "export COLORTERM=truecolor LANGSPAN=${LANGSPAN:-langspan} PS1='' && clear && bash marketing/terminal/three-pane.sh"
Enter
Sleep 4s
Show

# The agents start 4 seconds after launch; Live opens on the Overview.
Sleep 7s
# Watch the held write arrive, then open Lanes until both sessions saved.
Type "5"
Sleep 14s
# The held session's steps, in words.
Type "j"
Enter
Sleep 4s
Escape
Type "1"
Sleep 3s
Enter
Sleep 4s
Escape

