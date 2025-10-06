# media_ops.py
import os
import shutil
from pathlib import Path
from scanner import FolderInfo
from typing import Literal

def mirror_media(root: FolderInfo, input_dir: Path, output_dir: Path, method: Literal["copy", "symlink", "none"]="copy", logger=None):
    """
    Mirror media files from input_dir into output_dir preserving folder structure.

    method:
      - 'copy'   : copy files (default)
      - 'symlink': create relative symlinks in output tree pointing to source files
      - 'none'   : do nothing (useful if media already present)
    """
    if method not in ("copy", "symlink", "none"):
        raise ValueError("method must be 'copy', 'symlink' or 'none'")

    def _process(folder: FolderInfo):
        for mf in folder.media_files:
            src = (input_dir / mf.rel_path).resolve()
            dst = (output_dir / mf.rel_path).resolve()
            dst.parent.mkdir(parents=True, exist_ok=True)

            if method == "none":
                continue

            if method == "symlink":
                # create a relative symlink
                try:
                    if dst.exists():
                        # if a correct symlink already exists, skip
                        if dst.is_symlink():
                            try:
                                current_target = os.readlink(dst)
                                expected = os.path.relpath(src, dst.parent)
                                if current_target == expected:
                                    if logger:
                                        logger.debug(f"Symlink exists: {dst} -> {current_target}")
                                    continue
                            except OSError:
                                pass
                        dst.unlink()
                    rel_target = os.path.relpath(src, dst.parent)
                    dst.symlink_to(rel_target)
                    if logger:
                        logger.info(f"Symlinked: {dst} -> {rel_target}")
                except Exception as e:
                    # fallback to copy
                    if logger:
                        logger.warning(f"Symlink failed for {dst}: {e}. Falling back to copy.")
                    shutil.copy2(src, dst)
                    if logger:
                        logger.info(f"Copied (fallback): {dst}")
            else:  # copy
                try:
                    # skip copy if destination exists and is newer or same mtime
                    if dst.exists():
                        src_mtime = src.stat().st_mtime
                        dst_mtime = dst.stat().st_mtime
                        if dst_mtime >= src_mtime:
                            if logger:
                                logger.debug(f"Skipping copy (up-to-date): {dst}")
                            continue
                    shutil.copy2(src, dst)
                    if logger:
                        logger.info(f"Copied: {src} -> {dst}")
                except Exception as e:
                    if logger:
                        logger.warning(f"Failed to copy {src} -> {dst}: {e}")

        for sub in folder.subdirs:
            _process(sub)

    _process(root)

