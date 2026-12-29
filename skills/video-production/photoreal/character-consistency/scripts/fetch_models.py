#!/usr/bin/env python3
"""Download the two OpenCV Zoo face models used by check_characters.py and verify their checksums.

  python fetch_models.py [DIR]        default: $YAS_FACE_MODELS or ~/.cache/yunvari-agent-skills/face
"""
import hashlib
import os
import sys
import urllib.request
from pathlib import Path

BASE = "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
MODELS = {   # file: (path, sha256, licence)
    "face_detection_yunet_2023mar.onnx": ("face_detection_yunet/", "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4", "MIT"),
    "face_recognition_sface_2021dec.onnx": ("face_recognition_sface/", "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79", "Apache-2.0"),
}


def model_dir():
    return Path(os.environ.get("YAS_FACE_MODELS") or Path.home() / ".cache" / "yunvari-agent-skills" / "face")


def good(f, sha):
    return f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == sha


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else model_dir()
    d.mkdir(parents=True, exist_ok=True)
    for name, (path, sha, lic) in MODELS.items():
        f = d / name
        if not good(f, sha):
            tmp = f.with_suffix(".part")
            print(f"Downloading {name} ({lic}) from the OpenCV Zoo ...")
            urllib.request.urlretrieve(BASE + path + name, tmp)
            if not good(tmp, sha):
                tmp.unlink()
                sys.exit(f"ERROR: checksum mismatch for {name}; the file was deleted")
            tmp.replace(f)
        print("OK", f)


if __name__ == "__main__":
    main()
