# Media kit

Every recording of LangSpan, in one place, ready to post. Each clip has its own
folder with the README GIF, a 16:9 MP4 for X, a 1:1 square MP4 and a poster PNG.

**Rule: every new recording task ends by adding its row to the catalog below
and its exports to a folder here.** A recording is not done until it is in
this kit.

This folder is not published on langspan.dev (`tools/assemble-site.sh` copies
only the pages, `assets/` and `guide/`). The site plays its own copies from
`assets/product/`.

## Catalog

The "Real or scripted" column is **internal: what marketing may claim; never
shown on the site, README or posts.** Public captions and post lines say
literally what a clip shows and carry no label about how it was made.

| Clip | What it shows | Real or scripted (internal: what marketing may claim; never shown on the site, README or posts) | Recorded on build | Duration | Where used | Suggested post line |
| --- | --- | --- | --- | --- | --- | --- |
| [`story`](story/) | LangSpan's terminal: three agents start on "add dark mode", claude-3 waits while claude-2 edits `src/theme.css`, the edit lands on main and claude-3 resumes. | Scripted: stand-in agents, not live model sessions. Don't present it as a real agent run. | `1fe8d63e` | 18.96 s | Code README: under the lede, captioned "Product demo" (`docs/assets/recordings/story.gif`). Site: `index.html` "With LangSpan" panel in `#problem`, closing still in `#get-langspan`; `technical.html` `#evidence`. | LangSpan's terminal on a dark-mode task: one agent waits while another edits the same file, the edit lands on main, and the waiting agent picks up where it left off. |
| [`claude-code-statusline`](claude-code-statusline/) | Claude Code with LangSpan's status line: the session sets `--bg` and `--fg` in `src/theme.css` while a second Claude Code session adds variables to the same file; the status line ends at "2 working · all clear · 1 conflict prevented". | Real: two Claude Code sessions in one scratch checkout. The second session's write was refused while the first held the file, then its retry was admitted (LangSpan.dev#1675). | not recorded (PR #1675 names the release build of #1666's branch, no SHA) | 19.2 s | Code README: "Works inside Claude Code". Site: `index.html` `#start`, "Pick how you work". | Two Claude Code sessions edit the same CSS file. LangSpan holds one write until the other edit is done, both changes end up in the file, and the status line counts one conflict prevented. |

## Files

Every MP4 is H.264 High, yuv420p, with `+faststart` and no audio track, except
`story/langspan-story.mp4`, which is the original export kept byte for byte.
Padding uses the terminal background (`#171717`); nothing is cropped or scaled.

| File | Bytes | Size | Duration |
| --- | ---: | --- | --- |
| `story/story.gif` (same bytes as the code README's) | 199,826 | 1064×628, 474 frames | 18.96 s |
| `story/langspan-story.mp4` (full-quality source, 25 fps) | 165,705 | 1064×628 | 18.96 s |
| `story/story-x-16x9.mp4` | 151,588 | 1120×630 | 18.96 s |
| `story/story-square.mp4` | 161,256 | 1064×1064 | 18.96 s |
| `story/story-poster.png` (last frame) | 58,625 | 1064×628 | |
| `claude-code-statusline/claude-code-statusline.gif` (same bytes as the code README's) | 240,711 | 1058×544, 192 frames | 19.2 s |
| `claude-code-statusline/claude-code-statusline-x-16x9.mp4` (10 fps) | 206,449 | 1120×630 | 19.2 s |
| `claude-code-statusline/claude-code-statusline-square.mp4` (10 fps) | 194,315 | 1058×1058 | 19.2 s |
| `claude-code-statusline/claude-code-statusline-poster.png` (last frame) | 55,771 | 1058×544 | |

The full-quality story MP4 is linked as
`https://github.com/Langspan/langspan.github.io/raw/main/marketing/media/story/langspan-story.mp4`.

## Adding a clip

From the site root, with FFmpeg installed, for a clip named `NAME` whose
source is `SRC` (the MP4 export if there is one, otherwise the GIF) and whose
size is `W`×`H`:

```sh
x="-c:v libx264 -preset veryslow -crf 18 -tune animation -profile:v high -pix_fmt yuv420p -movflags +faststart -an"
# 16:9 for X: pad to the smallest 16:9 frame that holds W×H, at most 1280 wide and 2:20 long.
ffmpeg -i SRC -vf "pad=1120:630:(ow-iw)/2:(oh-ih)/2:color=0x171717,setsar=1" $x marketing/media/NAME/NAME-x-16x9.mp4
# 1:1: pad to the longer side.
ffmpeg -i SRC -vf "pad=W:W:(ow-iw)/2:(oh-ih)/2:color=0x171717,setsar=1" $x marketing/media/NAME/NAME-square.mp4
# Poster: the last meaningful frame of the GIF (N = frame count - 1).
ffmpeg -i marketing/media/NAME/NAME.gif -vf "select=eq(n\,N)" -frames:v 1 -update 1 marketing/media/NAME/NAME-poster.png
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,pix_fmt,nb_read_frames:format=duration marketing/media/NAME/*
```

For a GIF source, add `fps=` with the GIF's frame rate before `pad`. Then add
the clip's catalog row and its file rows above.
