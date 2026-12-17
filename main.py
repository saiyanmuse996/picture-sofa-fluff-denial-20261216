"""Sofa Fluff Denial: paw raised in oath, heart covered, never seen it."""

import os
import shutil
import struct

DENIAL_DIR = os.path.dirname(os.path.abspath(__file__))
DEFENDANT_PICTURE = os.path.join(DENIAL_DIR, "sofa.png")


def verify_defendant(path):
    """A valid entry is a 1024x1024 PNG no larger than one mebibyte."""
    byte_count = os.path.getsize(path)
    if not 0 < byte_count <= 1_048_576:
        raise ValueError(f"picture is {byte_count} bytes, outside the gate")
    with open(path, "rb") as picture:
        header = picture.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("bundled picture is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"picture is {width}x{height}, not 1024x1024")
    return byte_count


def courtroom():
    """Use /output when the sandbox offers it, else a local folder."""
    try:
        os.makedirs("/output", exist_ok=True)
        probe = "/output/.sofa-probe"
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("innocent")
        os.remove(probe)
        return "/output"
    except OSError:
        os.makedirs("output", exist_ok=True)
        return "output"


def testify():
    expected = verify_defendant(DEFENDANT_PICTURE)
    destination = os.path.join(courtroom(), "entry.png")
    shutil.copyfile(DEFENDANT_PICTURE, destination)
    served = verify_defendant(destination)
    assert served == expected
    return destination, served


if __name__ == "__main__":
    where, size = testify()
    # Fluff wig, sideways eyes, paw on heart: the sofa did it itself.
    print(where, size, "bytes: never seen it, not guilty")
