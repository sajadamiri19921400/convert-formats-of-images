#!/usr/bin/env python3
"""Convert DICOM series to NIfTI (.nii.gz or .nii).

The input folder is searched recursively. Every DICOM series found (a folder may hold several)
is written as one 3D NIfTI volume named  <PatientID>_<SeriesNumber>_<SeriesDescription>.nii.gz
Spacing, origin and orientation are taken from the DICOM headers by SimpleITK/GDCM.

Examples
--------
    python dicom_to_nifti.py path/to/DICOM -o path/to/nifti
    python dicom_to_nifti.py path/to/DICOM -o path/to/nifti --uncompressed      # .nii instead of .nii.gz
"""
import argparse
import csv
import os
import re
import sys

import SimpleITK as sitk

TAGS = {
    "patient_id": "0010|0020",
    "series_number": "0020|0011",
    "series_description": "0008|103e",
    "modality": "0008|0060",
    "study_date": "0008|0020",
}


def safe(text, fallback):
    text = re.sub(r"[^A-Za-z0-9._-]+", "_", (text or "").strip()).strip("_")
    return text or fallback


def read_series(folder, series_id):
    files = sitk.ImageSeriesReader.GetGDCMSeriesFileNames(folder, series_id)
    reader = sitk.ImageSeriesReader()
    reader.SetFileNames(files)
    reader.MetaDataDictionaryArrayUpdateOn()
    reader.LoadPrivateTagsOn()
    image = reader.Execute()
    meta = {key: (reader.GetMetaData(0, tag).strip() if reader.HasMetaDataKey(0, tag) else "")
            for key, tag in TAGS.items()}
    return image, meta, len(files)


def unique_path(path):
    if not os.path.exists(path):
        return path
    n = 2
    ext = ".nii.gz" if path.endswith(".nii.gz") else ".nii"
    stem = path[: -len(ext)]
    while os.path.exists(f"{stem}_{n}{ext}"):
        n += 1
    return f"{stem}_{n}{ext}"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="folder containing DICOM files (searched recursively)")
    p.add_argument("-o", "--output", required=True, help="output folder")
    p.add_argument("--uncompressed", action="store_true", help="write .nii instead of .nii.gz")
    p.add_argument("--min-slices", type=int, default=1, help="skip series with fewer files (e.g. scouts); default 1")
    args = p.parse_args(argv)

    os.makedirs(args.output, exist_ok=True)
    ext = ".nii" if args.uncompressed else ".nii.gz"
    log_rows, converted, failed = [], 0, 0

    for folder, _, files in os.walk(args.input):
        if not files:
            continue
        series_ids = sitk.ImageSeriesReader.GetGDCMSeriesIDs(folder)
        for sid in series_ids:
            try:
                image, meta, n_files = read_series(folder, sid)
                if n_files < args.min_slices:
                    continue
                name = "_".join([
                    safe(meta["patient_id"], "patient"),
                    safe(meta["series_number"], "S"),
                    safe(meta["series_description"], meta["modality"] or "series"),
                ])
                out_path = unique_path(os.path.join(args.output, name + ext))
                sitk.WriteImage(image, out_path, useCompression=not args.uncompressed)
                converted += 1
                print(f"{n_files:4d} files -> {out_path}  size={image.GetSize()} spacing={tuple(round(s, 3) for s in image.GetSpacing())}")
                log_rows.append({"output": out_path, "source_folder": folder, "series_uid": sid,
                                 "files": n_files, **meta,
                                 "size": "x".join(map(str, image.GetSize())),
                                 "spacing": "x".join(f"{s:.4g}" for s in image.GetSpacing())})
            except RuntimeError as exc:
                failed += 1
                print(f"error: series {sid} in {folder}: {exc}", file=sys.stderr)

    if log_rows:
        log_path = os.path.join(args.output, "conversion_log.csv")
        with open(log_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(log_rows[0].keys()))
            writer.writeheader()
            writer.writerows(log_rows)
        print(f"\nlog: {log_path}")
    print(f"{converted} series converted, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
