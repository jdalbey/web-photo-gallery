# main.py
from pathlib import Path

from config import load_config
from logger import get_logger
from scanner import scan_directory, log_recursive
from thumbnails import generate_thumbnails_and_large
from htmlgen import build_gallery, build_root_index
import shutil


def main():
    # Load configuration
    cfg = load_config("config.ini")

    # Setup logger
    logger = get_logger(cfg.log_file)
    logger.info("==== New run started ====")

    input_root = cfg.input_dir
    output_root = cfg.output_dir

    logger.info(f"Input root: {input_root}")
    logger.info(f"Output root: {output_root}")

    # Stage 1: Scan input directory
    root_folder = scan_directory(input_root, logger)
    logger.info("Directory scan complete:")
    log_recursive(root_folder, logger)

    # Stage 2: Generate thumbnails and large versions
    logger.info("Generating thumbnails and large versions...")
    generate_thumbnails_and_large(root_folder, output_root, cfg.thumbnail_size, 1000, logger)

    # Stage 3: Copy CSS file
    logger.info("Copying CSS file...")
    css_source = Path(__file__).parent / "style.css"
    css_dest = output_root / "style.css"
    if css_source.exists():
        shutil.copy2(css_source, css_dest)
        logger.info(f"Copied CSS: {css_dest}")
    else:
        logger.warning("style.css not found - you'll need to create it manually")

    # Stage 5: Build root index page
    logger.info("Building root index page...")
    build_root_index(output_root, root_folder)

    # Stage 6: Build gallery HTML pages
    logger.info("Building gallery pages...")

    def build_galleries(folder, output_root, root_folder):
        """Recursively build galleries for all folders"""
        if folder.media_files:  # Only build gallery if there are media files
            out_dir = output_root / "thumbs" / str(folder.rel_path)
            out_dir.mkdir(parents=True, exist_ok=True)

            build_gallery(
                media_files=folder.media_files,
                output_path=out_dir,
                rel_root=folder.rel_path,
                output_root=output_root,
                root_folder=root_folder,
            )

        # Process subdirectories
        for subdir in folder.subdirs:
            build_galleries(subdir, output_root, root_folder)

    build_galleries(root_folder, output_root, root_folder)

    logger.info("Gallery build complete.")


if __name__ == "__main__":
    main()