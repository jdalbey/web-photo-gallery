# scanner.py
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from PIL import Image
from PIL.ExifTags import TAGS


@dataclass
class MediaFile:
    path: Path  # absolute path to file
    rel_path: Path  # relative path from input_dir
    type: str  # "photo" or "video"
    caption: Optional[str] = None
    date_taken: Optional[datetime] = None  # EXIF date or file mtime


@dataclass
class FolderInfo:
    rel_path: Path  # folder path relative to input_dir
    media_files: List[MediaFile]  # photos/videos in this folder
    subdirs: List["FolderInfo"] = field(default_factory=list)


PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".webp", ".heic", ".heif"}
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".wmv", ".flv", ".3gp"}


def get_exif_date(image_path: Path) -> Optional[datetime]:
    """
    Extract date taken from EXIF data, return None if not available.
    """
    try:
        with Image.open(image_path) as img:
            # Try different EXIF methods for compatibility
            exif_data = None
            try:
                exif_data = img._getexif()
            except AttributeError:
                # Newer Pillow versions
                if hasattr(img, 'getexif'):
                    exif_data = img.getexif()

            if exif_data:
                # Look for date fields in order of preference
                date_tags = ["DateTimeOriginal", "DateTime", "DateTimeDigitized"]

                for tag_name in date_tags:
                    # Try to find tag by name
                    for tag_id, value in exif_data.items():
                        tag = TAGS.get(tag_id, tag_id)
                        if tag == tag_name and value:
                            try:
                                # Handle different date formats
                                if isinstance(value, str):
                                    # Standard EXIF format
                                    return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
                            except (ValueError, TypeError):
                                continue

    except Exception as e:
        # Silently handle any PIL/image reading errors
        pass
    return None


def get_file_date(file_path: Path) -> datetime:
    """
    Get file modification time as fallback date.
    """
    try:
        return datetime.fromtimestamp(file_path.stat().st_mtime)
    except OSError:
        return datetime.min


def parse_index_file(index_path: Path) -> List[tuple[str, str]]:
    """
    Parse 00index.txt, return list of (filename, caption) in file order.
    """
    entries = []
    try:
        with index_path.open("r", encoding="utf-8") as f:
            line_num = 0
            for line in f:
                line_num += 1
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(maxsplit=1)
                if len(parts) == 1:
                    entries.append((parts[0], ""))
                else:
                    entries.append((parts[0], parts[1]))
    except FileNotFoundError:
        return []
    except Exception as e:
        # Log parsing errors but don't crash
        print(f"Warning: Error parsing {index_path}: {e}")
        return []
    return entries


def scan_directory(input_dir: Path, logger=None) -> FolderInfo:
    """
    Recursively scan input_dir, collecting media files and subfolders.
    Apply ordering and captions from 00index.txt if present.
    """
    input_dir = input_dir.resolve()

    def _scan_folder(folder: Path, rel_path: Path) -> FolderInfo:
        media_files = []
        subdirs = []

        # Collect media files
        file_map = {}
        for entry in sorted(folder.iterdir()):
            if entry.is_dir():
                subdirs.append(_scan_folder(entry, rel_path / entry.name))
            elif entry.is_file():
                ext = entry.suffix.lower()
                if ext in PHOTO_EXTS:
                    # Get EXIF date for photos
                    exif_date = get_exif_date(entry)
                    file_date = exif_date if exif_date else get_file_date(entry)

                    mf = MediaFile(entry, rel_path / entry.name, "photo", date_taken=file_date)
                    media_files.append(mf)
                    file_map[entry.name] = mf
                elif ext in VIDEO_EXTS:
                    # For videos, just use file modification time
                    file_date = get_file_date(entry)

                    mf = MediaFile(entry, rel_path / entry.name, "video", date_taken=file_date)
                    media_files.append(mf)
                    file_map[entry.name] = mf

        # Apply index ordering/captions if available
        index_entries = parse_index_file(folder / "00index.txt")
        if index_entries:
            if logger:
                logger.info(f"{rel_path}: Found 00index.txt with {len(index_entries)} entries")

            ordered = []
            seen = set()

            # Process files in the EXACT order listed in index
            for fname, caption in index_entries:
                if fname in file_map:
                    mf = file_map[fname]
                    # Set caption (empty string becomes None for cleaner display)
                    mf.caption = caption if caption.strip() else None
                    ordered.append(mf)
                    seen.add(fname)
                    if logger:
                        logger.debug(f"{rel_path}: Added from index: {fname} (caption: {repr(caption)})")
                else:
                    if logger:
                        logger.warning(f"{rel_path}: '{fname}' listed in 00index.txt but file not found")

            # Add files not listed in index, sorted by date, at the end
            unindexed = [mf for mf in media_files if mf.path.name not in seen]
            if unindexed:
                unindexed.sort(key=lambda x: x.date_taken or datetime.min)
                ordered.extend(unindexed)
                if logger:
                    logger.info(
                        f"{rel_path}: Added {len(unindexed)} unlisted files at end, sorted by date: {[mf.path.name for mf in unindexed]}")

            media_files = ordered

            if logger:
                logger.info(f"{rel_path}: Final order: {[mf.path.name for mf in media_files]}")
        else:
            # No index file - sort by EXIF date (photos) or file date (videos)
            media_files.sort(key=lambda x: x.date_taken or datetime.min)
            if logger:
                logger.info(f"{rel_path}: No 00index.txt found, sorted {len(media_files)} files by date")

        return FolderInfo(rel_path=rel_path, media_files=media_files, subdirs=subdirs)

    return _scan_folder(input_dir, Path())


def log_recursive(folder: FolderInfo, logger, indent: int = 0):
    """
    Recursively log folder contents.
    """
    prefix = "  " * indent
    logger.info(f"{prefix}[DIR] {folder.rel_path or '.'}")
    for mf in folder.media_files:
        caption = f" — {mf.caption}" if mf.caption else ""
        date_str = f" ({mf.date_taken.strftime('%Y-%m-%d %H:%M:%S')})" if mf.date_taken else ""
        logger.info(f"{prefix}  {mf.type.upper()}: {mf.rel_path}{caption}{date_str}")
    for sub in folder.subdirs:
        log_recursive(sub, logger, indent + 1)