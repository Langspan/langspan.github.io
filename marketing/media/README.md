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
| [`story`](story/) | LangSpan's terminal, 100×30: Claude Code is connected and a swarm starts on "add dark mode"; claude-1, claude-2 and claude-3 join; claude-2 works on `src/theme.css` and claude-3 waits because claude-2 is editing it; `/why claude-3` explains that claude-3 resumes when that edit finishes; the change lands on main and claude-3 resumes on `src/theme.css`. Footer at the end: "~/app (main) · 3 agents · 1 conflict prevented". | Scripted: stand-in agents on a real coordinator, langspan 0.66.0. Don't present it as a real agent run. | langspan 0.66.0 (npm); `story.gif` sha256 `0efc8b570cacb59c56ef022968366e5b48af256ecd304f5ab46c01eb8b517622` | 20.36 s | Code README: under the lede, captioned "Product demo" (`docs/assets/recordings/story.gif`). Site: `index.html` "With LangSpan" panel in `#problem`, closing still in `#get-langspan`; `technical.html` `#evidence`. | Three agents start on dark mode in LangSpan's terminal. One waits while another edits the same file, `/why` says why it's waiting, and once the change lands on main it picks up where it left off. |
| [`claude-code-statusline`](claude-code-statusline/) | Claude Code with LangSpan's status line: the session sets `--bg` and `--fg` in `src/theme.css` while a second Claude Code session adds variables to the same file; the status line ends at "2 working · all clear · 1 conflict prevented". | Real: two Claude Code sessions in one scratch checkout. The second session's write was refused while the first held the file, then its retry was admitted (LangSpan.dev#1675). | main, 16 Dec (pre-0.63.0) | 19.2 s | Code README: "Works inside Claude Code". Site: `index.html` `#start`, "Pick how you work". | Two Claude Code sessions edit the same CSS file. LangSpan holds one write until the other edit is done, both changes end up in the file, and the status line counts one conflict prevented. |

## Files

Every MP4 is H.264 High, yuv420p, with `+faststart` and no audio track, except
`story/langspan-story.mp4`, which is the original export kept byte for byte.
Padding uses the terminal background (`#171717`); nothing is cropped or scaled.
For the story clip the pad colour was sampled from its poster's background
pixel (`#171717`). The site's copies in `assets/product/` (`story.webm`,
`story.mp4`, `story-poster.png`) are encoded from `story/langspan-story.mp4`
at the same size, frame rate and frame count; the poster is the same file.

| File | Bytes | Size | Duration |
| --- | ---: | --- | --- |
| `story/story.gif` (same bytes as the code README's) | 114,134 | 1064×628, 509 frames | 20.36 s |
| `story/langspan-story.mp4` (full-quality source, 25 fps) | 151,213 | 1064×628, 509 frames | 20.36 s |
| `story/story-x-16x9.mp4` | 141,136 | 1120×630, 509 frames | 20.36 s |
| `story/story-square.mp4` | 152,461 | 1064×1064, 509 frames | 20.36 s |
| `story/story-poster.png` (last frame) | 56,278 | 1064×628 | |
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
