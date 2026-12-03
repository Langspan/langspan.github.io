# Two real Claude Code sessions and `langspan live`, side by side.
# Render from the site root: vhs marketing/terminal/three-pane.tape
# The sessions are real headless Claude Code runs (`three-pane.sh --real`);
# their outcome is not scripted. Each left pane shows its session's stream.

Output marketing/terminal/out/real.mp4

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
Type "export COLORTERM=truecolor LANGSPAN=${LANGSPAN:-langspan} PS1='' && clear && bash marketing/terminal/three-pane.sh --real"
Enter
Sleep 4s
Show

# The agents start 4 seconds after launch and take about 15 seconds.
Sleep 17s
Type "5"
Sleep 5s
Type "j"
Sleep 4s
Type "1"
Sleep 5s
