# Medical image format conversion: DICOM → NIfTI and more

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Converting DICOM series to NIfTI is usually the first step of a research project: one compact 3D file
per scan instead of hundreds of slice files, which saves storage and is what most deep-learning and
radiomics tools expect. These two scripts use [SimpleITK](https://simpleitk.org/) (GDCM) so spacing,
origin and orientation are taken from the DICOM headers.

| Script | What it does |
|---|---|
| [`dicom_to_nifti.py`](dicom_to_nifti.py) | Finds every DICOM series under a folder (several series per folder are fine) and writes one `.nii.gz` per series, named `<PatientID>_<SeriesNumber>_<SeriesDescription>.nii.gz`, plus a `conversion_log.csv`. |
| [`convert_image.py`](convert_image.py) | Converts single files or whole folders between `.nii`, `.nii.gz`, `.nrrd`, `.mha`/`.mhd` and other SimpleITK formats. |

## Install

```bash
git clone https://github.com/sajadamiri19921400/convert-formats-of-images.git
cd convert-formats-of-images
pip install -r requirements.txt
```

## Usage

```bash
# DICOM -> NIfTI (.nii.gz); add --uncompressed for .nii
python dicom_to_nifti.py path/to/DICOM -o path/to/nifti

# skip short series such as localisers / scouts
python dicom_to_nifti.py path/to/DICOM -o path/to/nifti --min-slices 10

# NRRD (e.g. from 3D Slicer) -> NIfTI
python convert_image.py segmentation.nrrd segmentation.nii.gz

# every image in a folder -> .nrrd
python convert_image.py masks/ masks_nrrd/ --to .nrrd
```

`conversion_log.csv` lists every output file with its source folder, series UID, number of slices,
patient ID, series number and description, modality, study date, image size and spacing.

## Notes

- Series are grouped by Series Instance UID, so a folder that mixes several sequences is split correctly.
- Output files contain only the image and its geometry — no DICOM header — but the file names and the log
  can still contain patient identifiers. Anonymise before sharing.
- Diffusion, 4D and some multi-frame (enhanced) DICOM objects may need a dedicated tool such as
  [dcm2niix](https://github.com/rordenlab/dcm2niix).

## Related

- [transform-nii.gz-to-nii](https://github.com/sajadamiri19921400/transform-nii.gz-to-nii) — lossless `.nii.gz` ⇄ `.nii` for whole datasets, no dependencies.

## License

[MIT](LICENSE) © Sajad Amiri
