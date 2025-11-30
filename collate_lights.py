#!/usr/bin/env python3
"""
CollateLights - Organize astrophotography subframes by filter type.

This script traverses a source directory containing subdirectories of light frames
(organized by WBPP or similar tools) and copies them to a destination directory
organized by filter type.
"""

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

from tqdm import tqdm


def extract_filter_name(directory_name: str) -> str | None:
    """
    Extract the filter name from a directory name.
    
    Looks for pattern like 'FILTER-O', 'FILTER-H', 'FILTER-S', etc.
    
    Args:
        directory_name: Name of the directory to parse
        
    Returns:
        The filter letter/name if found, None otherwise
    """
    match = re.search(r'FILTER-([A-Za-z0-9]+)', directory_name)
    if match:
        return match.group(1)
    return None


def get_files_to_copy(source_dir: Path) -> list[tuple[Path, str, Path]]:
    """
    Scan source directory and build list of files to copy.
    
    Args:
        source_dir: Path to the source directory
        
    Returns:
        List of tuples: (source_file_path, filter_name, relative_filename)
    """
    files_to_copy = []
    
    # Iterate through immediate subdirectories only
    for subdir in source_dir.iterdir():
        if not subdir.is_dir():
            continue
            
        filter_name = extract_filter_name(subdir.name)
        if filter_name is None:
            continue
            
        # Get all files in this subdirectory (not recursive)
        for file_path in subdir.iterdir():
            if file_path.is_file():
                files_to_copy.append((file_path, filter_name, file_path.name))
    
    return files_to_copy


def collate_lights(
    source_dir: Path,
    dest_dir: Path,
    dry_run: bool = False
) -> dict[str, int]:
    """
    Copy light frames from source to destination, organized by filter.
    
    Args:
        source_dir: Path to source directory containing subdirectories
        dest_dir: Path to destination directory
        dry_run: If True, simulate without copying
        
    Returns:
        Dictionary mapping filter names to file counts
    """
    if not source_dir.exists():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")
    
    if not source_dir.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_dir}")
    
    # Build list of files to copy
    files_to_copy = get_files_to_copy(source_dir)
    
    if not files_to_copy:
        print("No files found to copy.")
        return {}
    
    # Track counts per filter
    filter_counts: dict[str, int] = {}
    
    # Create destination directory if needed
    if not dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)
    
    # Process files with progress bar
    for source_file, filter_name, filename in tqdm(files_to_copy, desc="Copying files"):
        # Create filter directory name
        filter_dir_name = f"FILTER_{filter_name}"
        filter_dir = dest_dir / filter_dir_name
        
        # Create filter directory if needed
        if not dry_run:
            filter_dir.mkdir(exist_ok=True)
        
        # Destination file path
        dest_file = filter_dir / filename
        
        # Copy the file
        if not dry_run:
            shutil.copy2(source_file, dest_file)
        
        # Update count
        filter_counts[filter_name] = filter_counts.get(filter_name, 0) + 1
    
    return filter_counts


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Organize astrophotography subframes by filter type.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
    python collate_lights.py /path/to/wbpp/cosmetized /path/to/output
    python collate_lights.py /path/to/wbpp/cosmetized /path/to/output --dry-run
        """
    )
    
    parser.add_argument(
        "source_dir",
        type=Path,
        help="Path to source directory containing subdirectories of light frames"
    )
    
    parser.add_argument(
        "dest_dir",
        type=Path,
        help="Path to destination directory for organized files"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the operation without copying files"
    )
    
    args = parser.parse_args()
    
    if args.dry_run:
        print("DRY RUN - No files will be copied\n")
    
    print(f"Source: {args.source_dir}")
    print(f"Destination: {args.dest_dir}\n")
    
    try:
        filter_counts = collate_lights(
            args.source_dir,
            args.dest_dir,
            dry_run=args.dry_run
        )
        
        if filter_counts:
            print("\n--- Summary ---")
            total = 0
            for filter_name, count in sorted(filter_counts.items()):
                print(f"  FILTER_{filter_name}: {count} files")
                total += count
            print(f"  Total: {total} files")
            
            if args.dry_run:
                print("\n(Dry run - no files were actually copied)")
        
    except (FileNotFoundError, NotADirectoryError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

