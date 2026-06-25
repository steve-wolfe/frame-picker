"""Frame Picker — Extract specific frames from video files."""

import argparse
import os
import sys
from pathlib import Path

import cv2
import numpy as np


def format_time(seconds):
    m = int(seconds // 60)
    s = seconds % 60
    return f"{m:02d}:{s:06.3f}"


def open_file_dialog(current_path=None):
    """Pop a file-selection dialog and return the chosen path (or None on cancel)."""
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError:
        print("tkinter is not available — cannot open file dialog.")
        return None

    root = tk.Tk()
    root.withdraw()
    try:
        root.attributes("-topmost", True)
    except Exception:
        pass

    initial_dir = str(Path(current_path).parent) if current_path else os.getcwd()
    path = filedialog.askopenfilename(
        title="Open video",
        initialdir=initial_dir,
        filetypes=[
            ("Video files", "*.mp4 *.mov *.avi *.mkv *.webm *.ogv *.m4v"),
            ("All files", "*.*"),
        ],
    )
    root.destroy()
    return path or None


def extract_at_time(video_path, t, output_path):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_num = int(t * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        print(f"ERROR: Could not read frame at {t}s")
        return False
    cv2.imwrite(output_path, frame)
    print(f"Saved: {output_path} (frame {frame_num}, t={t:.3f}s)")
    return True


def extract_at_frame(video_path, frame_num, output_path):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        print(f"ERROR: Could not read frame {frame_num}")
        return False
    t = frame_num / fps
    cv2.imwrite(output_path, frame)
    print(f"Saved: {output_path} (frame {frame_num}, t={t:.3f}s)")
    return True


def extract_every(video_path, interval, output_dir):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    stem = Path(video_path).stem
    os.makedirs(output_dir, exist_ok=True)
    step = max(1, int(fps * interval))
    saved = 0
    for fn in range(0, total, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fn)
        ret, frame = cap.read()
        if not ret:
            break
        t = fn / fps
        out = os.path.join(output_dir, f"{stem}_f{fn:05d}_t{t:.1f}s.png")
        cv2.imwrite(out, frame)
        saved += 1
    cap.release()
    print(f"Saved {saved} frames to {output_dir}/")


def contact_sheet(video_path, output_path, cols=6):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    n_frames = min(24, total)
    indices = [int(i * total / n_frames) for i in range(n_frames)]

    thumb_w = 320
    thumb_h = int(h * thumb_w / w)
    rows = (n_frames + cols - 1) // cols
    sheet = np.zeros((rows * (thumb_h + 30), cols * thumb_w, 3), dtype="uint8")

    for i, fn in enumerate(indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fn)
        ret, frame = cap.read()
        if not ret:
            continue
        thumb = cv2.resize(frame, (thumb_w, thumb_h))
        r = i // cols
        c = i % cols
        y = r * (thumb_h + 30)
        x = c * thumb_w
        sheet[y:y + thumb_h, x:x + thumb_w] = thumb
        t = fn / fps
        cv2.putText(
            sheet,
            f"f{fn} {t:.1f}s",
            (x + 4, y + thumb_h + 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (180, 180, 180),
            1,
        )

    cap.release()
    cv2.imwrite(output_path, sheet)
    print(f"Contact sheet saved: {output_path}")


def interactive(video_path, output_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"ERROR: Cannot open {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cur = 0
    playing = False
    saved_frames = []

    print(f"\nVideo: {Path(video_path).name}")
    print(f"  {total} frames @ {fps:.1f}fps  |  {w}x{h}  |  {total / fps:.1f}s")
    print("\nControls:")
    print("  ← →       prev/next frame")
    print("  , .       -10/+10 frames")
    print("  [ ]       -1s/+1s")
    print("  SPACE     play/pause")
    print("  S         save current frame")
    print("  O         open a different video")
    print("  Q/ESC     quit\n")

    def read_frame(n):
        n = max(0, min(n, total - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, n)
        ret, f = cap.read()
        return n, f if ret else None

    cur, frame = read_frame(0)

    while True:
        if frame is not None:
            display = frame.copy()
            t = cur / fps
            label = f"Frame {cur}/{total - 1}  |  {format_time(t)}  |  {fps:.0f}fps"
            if saved_frames:
                label += f"  |  Saved: {len(saved_frames)}"
            cv2.putText(display, label, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 3)
            cv2.putText(
                display, label, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 200), 1
            )
            cv2.imshow("Frame Picker — S=save  O=open  Q=quit", display)

        delay = max(1, int(1000 / fps)) if playing else 30
        key = cv2.waitKey(delay) & 0xFF

        if playing:
            next_f = cur + 1
            if next_f >= total:
                playing = False
            else:
                cur, frame = read_frame(next_f)
            continue

        if key == ord("q") or key == 27:
            break
        elif key == ord(" "):
            playing = True
        elif key == 81 or key == 2:
            cur, frame = read_frame(cur - 1)
        elif key == 83 or key == 3:
            cur, frame = read_frame(cur + 1)
        elif key == ord(","):
            cur, frame = read_frame(cur - 10)
        elif key == ord("."):
            cur, frame = read_frame(cur + 10)
        elif key == ord("["):
            cur, frame = read_frame(cur - int(fps))
        elif key == ord("]"):
            cur, frame = read_frame(cur + int(fps))
        elif key == ord("s") or key == ord("S"):
            if frame is not None:
                if len(saved_frames) == 0:
                    out = output_path
                else:
                    stem = Path(output_path).stem
                    ext = Path(output_path).suffix
                    out = str(Path(output_path).parent / f"{stem}_{len(saved_frames) + 1}{ext}")
                cv2.imwrite(out, frame)
                saved_frames.append(out)
                t = cur / fps
                print(f"  → Saved frame {cur} ({t:.3f}s): {out}")
        elif key == ord("o") or key == ord("O"):
            cv2.destroyAllWindows()
            new_path = open_file_dialog(video_path)
            if not new_path:
                print("  → Open cancelled.")
                continue
            if new_path == video_path:
                print("  → Same file selected — keeping current video.")
                continue
            if not os.path.exists(new_path):
                print(f"ERROR: {new_path} not found")
                continue

            new_cap = cv2.VideoCapture(new_path)
            if not new_cap.isOpened():
                print(f"ERROR: Cannot open {new_path}")
                new_cap.release()
                continue

            cap.release()
            cap = new_cap
            video_path = new_path
            fps = cap.get(cv2.CAP_PROP_FPS) or 24
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            saved_frames = []
            playing = False

            new_stem = Path(video_path).stem
            out_ext = Path(output_path).suffix or ".png"
            output_path = str(Path(output_path).parent / f"{new_stem}_frame{out_ext}")

            cur, frame = read_frame(0)
            print(f"\nLoaded: {Path(video_path).name}")
            print(f"  {total} frames @ {fps:.1f}fps  |  {w}x{h}  |  {total / fps:.1f}s")
            print(f"  Output will save to: {output_path}\n")

    cap.release()
    cv2.destroyAllWindows()

    if saved_frames:
        print(f"\nSaved {len(saved_frames)} frame(s):")
        for f in saved_frames:
            print(f"  {f}")
    else:
        print("\nNo frames saved.")


def main():
    parser = argparse.ArgumentParser(description="Extract frames from video")
    parser.add_argument("video", help="Input video file")
    parser.add_argument(
        "--output",
        "-o",
        default=None,
        help="Output PNG path (default: <video_stem>_frame.png)",
    )
    parser.add_argument(
        "--time",
        "-t",
        type=float,
        default=None,
        help="Extract frame at this time in seconds",
    )
    parser.add_argument(
        "--frame",
        "-f",
        type=int,
        default=None,
        help="Extract specific frame number",
    )
    parser.add_argument(
        "--every",
        "-e",
        type=float,
        default=None,
        help="Extract one frame every N seconds",
    )
    parser.add_argument(
        "--contact-sheet",
        action="store_true",
        help="Save contact sheet of all frames",
    )
    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(f"ERROR: {args.video} not found")
        sys.exit(1)

    stem = Path(args.video).stem
    default_out = args.output or f"{stem}_frame.png"

    if args.time is not None:
        extract_at_time(args.video, args.time, default_out)
    elif args.frame is not None:
        extract_at_frame(args.video, args.frame, default_out)
    elif args.every is not None:
        out_dir = args.output or f"{stem}_frames"
        extract_every(args.video, args.every, out_dir)
    elif args.contact_sheet:
        out = args.output or f"{stem}_contact.png"
        contact_sheet(args.video, out)
    else:
        interactive(args.video, default_out)


if __name__ == "__main__":
    main()
