#!/usr/bin/env python3
"""Convert medical images between formats that SimpleITK can read and write.

Supported examples: .nii, .nii.gz, .nrrd, .nhdr, .mha, .mhd, .dcm (single file).
The output format is chosen from the extension you ask for. Spacing, origin and direction are kept.

Examples
--------
    python convert_image.py scan.nrrd scan.nii.gz                 # one file
    python convert_image.py masks/ masks_nrrd/ --to .nrrd         # every image in a folder
"""
import argparse
import os
import sys

import SimpleITK as sitk

KNOWN = (".nii.gz", ".nii", ".nrrd", ".nhdr", ".mha", ".mhd", ".dcm")


def split_ext(path):
    low = path.lower()
    for ext in KNOWN:
        if low.endswith(ext):
            return path[: -len(ext)], ext
    return os.path.splitext(path)


def convert_one(src, dst):
    image = sitk.ReadImage(src)
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    sitk.WriteImage(image, dst, useCompression=dst.lower().endswith((".nii.gz", ".nrrd", ".mha")))
    print(f"{src} -> {dst}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="image file or folder")
    p.add_argument("output", help="output file (single input) or folder")
    p.add_argument("--to", help="target extension when converting a folder, e.g. .nii.gz or .nrrd")
    args = p.parse_args(argv)

    if os.path.isfile(args.input):
        convert_one(args.input, args.output)
        return 0
    if not args.to:
        p.error("--to is required when the input is a folder")
    failed = 0
    for root, _, files in os.walk(args.input):
        for f in sorted(files):
            stem, ext = split_ext(f)
            if ext.lower() not in KNOWN or ext.lower() == args.to.lower():
                continue
            rel = os.path.relpath(root, args.input)
            dst = os.path.normpath(os.path.join(args.output, rel, stem + args.to))
            try:
                convert_one(os.path.join(root, f), dst)
            except RuntimeError as exc:
                failed += 1
                print(f"error: {f}: {exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
