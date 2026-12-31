"""Finds ffmpeg wherever it is: on the system, or inside the imageio-ffmpeg wheel."""
import shutil
def _find():
    p=shutil.which('ffmpeg')
    if p: return p
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: raise SystemExit('ffmpeg not found. Run: python -m pip install imageio-ffmpeg')
FFMPEG=_find()
