# CollateLights

A Python utility to organize astrophotography subframes (light frames) by filter type.

## Overview

When processing astrophotography data, subframes are often organized in complex directory structures by date, exposure, and filter. This tool simplifies the workflow by collating all subframes into filter-specific directories.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python collate_lights.py <source_dir> <dest_dir> [--dry-run]
```

### Arguments

- `source_dir`: Path to the source directory containing subdirectories of light frames
- `dest_dir`: Path to the destination directory where organized files will be copied
- `--dry-run`: Optional flag to simulate the operation without copying files

### Example

```bash
# Organize subframes from a WBPP output directory
python collate_lights.py /path/to/wbpp/cosmetized /path/to/output

# Preview what would be copied without actually copying
python collate_lights.py /path/to/wbpp/cosmetized /path/to/output --dry-run
```

## Input Structure

The tool expects a source directory with subdirectories named in the WBPP format:

```
cosmetized/
├── Light_BIN-1_6248x4176_EXPOSURE-1200.00s_FILTER-O_mono_DATE-2025-11-10/
│   ├── image1.xisf
│   └── image2.xisf
├── Light_BIN-1_6248x4176_EXPOSURE-1800.00s_FILTER-H_mono_DATE-2025-10-30/
│   └── image3.xisf
└── Light_BIN-1_6248x4176_EXPOSURE-600.00s_FILTER-S_mono_DATE-2025-11-08/
    └── image4.xisf
```

## Output Structure

Files are organized into filter-specific directories:

```
output/
├── FILTER_O/
│   ├── image1.xisf
│   └── image2.xisf
├── FILTER_H/
│   └── image3.xisf
└── FILTER_S/
    └── image4.xisf
```

## Running Tests

```bash
pytest tests/ -v
```

## License

MIT License

