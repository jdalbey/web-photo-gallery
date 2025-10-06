from PIL import Image, ImageOps
import shutil
from pathlib import Path


def generate_thumbnails_and_large(root, output_dir, thumb_size, large_size, logger=None):
    thumbs_dir = output_dir / "thumbs"
    large_dir = output_dir / "large"
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    large_dir.mkdir(parents=True, exist_ok=True)

    def _process_file(mf):
        if mf.type == "photo":
            thumb_path = thumbs_dir / mf.rel_path
            large_path = large_dir / mf.rel_path
            # Skip processing if both output files already exist
            if thumb_path.exists() and large_path.exists():
                if logger:
                    logger.debug(f"Skipping {mf.path} — thumbnail and large already exist.")
            else:
                try:
                    with Image.open(mf.path) as img:
                        # CRITICAL: Apply EXIF orientation to correct rotated images
                        img = ImageOps.exif_transpose(img)

                        # thumbnail
                        thumb_path = thumbs_dir / mf.rel_path
                        thumb_path.parent.mkdir(parents=True, exist_ok=True)
                        img_thumb = img.copy()
                        img_thumb.thumbnail((thumb_size, thumb_size), Image.Resampling.LANCZOS)
                        img_thumb.save(thumb_path, quality=85, optimize=True)
                        if logger:
                            logger.debug(f"Generated thumbnail: {thumb_path}")

                        # large
                        large_path = large_dir / mf.rel_path
                        large_path.parent.mkdir(parents=True, exist_ok=True)
                        img_large = img.copy()
                        img_large.thumbnail((large_size, large_size), Image.Resampling.LANCZOS)
                        img_large.save(large_path, quality=90, optimize=True)
                        if logger:
                            logger.debug(f"Generated large version: {large_path}")

                except Exception as e:
                    if logger:
                        logger.error(f"Thumbnail/Large gen failed for {mf.path}: {e}")
        else:
            # For videos, copy to thumbs and large dirs
            # In the future, could generate video thumbnails with ffmpeg
            thumb_path = thumbs_dir / mf.rel_path
            thumb_path.parent.mkdir(parents=True, exist_ok=True)
            if not thumb_path.exists():
                shutil.copy2(mf.path, thumb_path)
                if logger:
                    logger.debug(f"Copied video thumbnail: {thumb_path}")

            large_path = large_dir / mf.rel_path
            large_path.parent.mkdir(parents=True, exist_ok=True)
            if not large_path.exists():
                shutil.copy2(mf.path, large_path)
                if logger:
                    logger.debug(f"Copied video large: {large_path}")

    def _walk(folder):
        for mf in folder.media_files:
            _process_file(mf)
        for sub in folder.subdirs:
            _walk(sub)

    _walk(root)

