"""Render two procedural scenes with no private footage, sound or API calls."""
from pathlib import Path
import subprocess

from scroll import mapshot
from tableau import battle
from fx import W, H, shade


def main():
    dst = Path("exports") / "demo.mp4"
    dst.parent.mkdir(exist_ok=True)
    if dst.exists():
        raise SystemExit(f"{dst} 已存在，请先移动旧版")
    cmd = ["ffmpeg", "-loglevel", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-an", "-vf", "scale=1280:720",
           "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(dst)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for render, start, count in ((battle, 18.45, 240), (mapshot, 64.35, 255)):
            for frame in range(count):
                image = render(start + frame / 30)
                shade(image)
                proc.stdin.write(memoryview(image))
    if proc.returncode:
        raise SystemExit(proc.returncode)
    print(dst)


if __name__ == "__main__":
    main()
