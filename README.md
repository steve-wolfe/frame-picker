# Frame Picker

Extract specific frames from video files. Open a video, scrub frame-by-frame, and save PNG snapshots — or batch-extract by time, frame number, or interval from the command line.

Built with OpenCV. Interactive mode opens a preview window; non-interactive flags work on headless systems too.

## Install

### Standalone binary (no Python required)

Download the build for your platform from [GitHub Releases](https://github.com/steve-wolfe/frame-picker/releases).

```bash
# macOS (Apple Silicon)
chmod +x frame-picker-macos-arm64
./frame-picker-macos-arm64 video.mp4

# Windows
frame-picker-windows-x64.exe video.mp4

# Linux
chmod +x frame-picker-linux-x64
./frame-picker-linux-x64 video.mp4
```

Binaries are large (~100 MB) because they bundle OpenCV and NumPy.

### pip / pipx (Python 3.9+)

```bash
pip install frame-picker
# or, recommended for CLI tools:
pipx install frame-picker
```

From a clone:

```bash
git clone https://github.com/steve-wolfe/frame-picker.git
cd frame-picker
pip install -e .
```

On Linux, install tkinter for the file-open dialog (`python3-tk` or your distro's equivalent).

## Usage

```bash
frame-picker video.mp4                          # interactive scrubber
frame-picker video.mp4 -o my_frame.png          # custom output path
frame-picker video.mp4 --time 3.5               # frame at 3.5 seconds
frame-picker video.mp4 --frame 42               # frame number 42
frame-picker video.mp4 --every 1.0              # one frame every second
frame-picker video.mp4 --contact-sheet          # thumbnail grid (~24 frames)
```

You can also run as a module:

```bash
python -m frame_picker video.mp4
```

### Interactive controls

When no `--time`, `--frame`, `--every`, or `--contact-sheet` flag is given:

| Key | Action |
|-----|--------|
| `←` `→` | Previous / next frame |
| `,` `.` | Jump −10 / +10 frames |
| `[` `]` | Jump −1s / +1s |
| `Space` | Play / pause preview |
| `S` | Save current frame |
| `O` | Open a different video (file dialog) |
| `Q` or `Esc` | Quit |

Saved frames default to `<video_stem>_frame.png`. Additional saves append `_2`, `_3`, etc.

## Building a standalone binary locally

```bash
pip install -e ".[build]"
pyinstaller frame_picker.spec --noconfirm
# Output: dist/frame-picker (or dist/frame-picker.exe on Windows)
```

On Linux, install `python3-tk` before building if you want the file dialog bundled.

## Releasing

Push a version tag to trigger the GitHub Actions release workflow:

```bash
git tag v1.0.0
git push origin v1.0.0
```

The workflow builds macOS, Windows, and Linux binaries and attaches them to a GitHub Release.

## License

MIT — see [LICENSE](LICENSE).
