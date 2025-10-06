# htmlgen.py
import json
import os
from pathlib import Path


def relpath_for_media(media_path: Path, page_dir: Path, output_root: Path) -> str:
    """
    Compute a relative path from the gallery page directory to the media file.
    This ensures the HTML <img> and <video> src values are correct.
    """
    try:
        return os.path.relpath(media_path, start=page_dir).replace('\\', '/')
    except ValueError:
        # Fallback for when paths are on different drives (Windows)
        return media_path.as_posix()


def generate_navigation(output_root: Path, current_path: Path, depth: int, root_folder=None) -> str:
    """Generate navigation sidebar HTML using the scanned folder structure"""
    nav_html = '<h3>Navigation</h3>\n<ul class="nav-tree">\n'

    def build_nav_from_folder(folder, current_level: int = 0):
        items = []

        # Add current folder
        if folder.rel_path == current_path:
            # Current folder
            folder_name = folder.rel_path.name if folder.rel_path.name else "Home"
            items.append(f'<li class="current">📁 {folder_name}</li>')
        else:
            # Other folder - calculate link
            if folder.rel_path == Path('.'):
                # Root folder - link to root index.html
                link_parts = ['..'] * (depth + 1) + ['index.html']  # +1 for thumbs/
                link_path = '/'.join(link_parts)
                items.append(f'<li><a href="{link_path}">📁 Home</a></li>')
            else:
                # Sub folder - link to thumbs/subfolder/index.html
                # From thumbs/current_folder/ to thumbs/other_folder/
                if depth == 0:
                    # We're at root level (in thumbs/), go directly to subfolder
                    link_path = '/'.join(list(folder.rel_path.parts) + ['index.html'])
                else:
                    # We're in a subfolder, need to navigate properly
                    link_parts = ['..'] * depth + list(folder.rel_path.parts) + ['index.html']
                    link_path = '/'.join(link_parts)
                items.append(f'<li><a href="{link_path}">📁 {folder.rel_path.name}</a></li>')

        # Add subdirectories (limit depth for performance)
        if current_level < 3 and folder.subdirs:
            sub_items = []
            for sub_folder in folder.subdirs:
                sub_items.extend(build_nav_from_folder(sub_folder, current_level + 1))
            if sub_items:
                items.append(f'<ul class="nav-subtree">{"".join(sub_items)}</ul>')

        return items

    # Use the scanned folder structure if provided, otherwise fall back to filesystem scan
    if root_folder:
        nav_items = build_nav_from_folder(root_folder)
    else:
        # Fallback to basic filesystem scan
        nav_items = ['<li class="current">📁 Gallery</li>']

    nav_html += ''.join(nav_items)
    nav_html += '</ul>'

    return nav_html


def generate_breadcrumbs(rel_path: Path, depth: int) -> str:
    """Generate breadcrumb navigation HTML"""
    if rel_path == Path('.') or not rel_path.parts:
        return '<a href="#" onclick="return false;">Home</a>'

    # Link back to root index.html (which is outside thumbs/)
    breadcrumbs = ['<a href="' + '../' * (depth + 1) + 'index.html">Home</a>']

    current_path = Path('.')
    for i, part in enumerate(rel_path.parts):
        current_path = current_path / part
        levels_up = depth - i - 1
        if levels_up > 0:
            # Link to intermediate folder
            link_path = '../' * levels_up + 'index.html'
            breadcrumbs.append(f'<a href="{link_path}">{part}</a>')
        else:
            # Current folder (no link)
            breadcrumbs.append(f'<span class="current">{part}</span>')

    return ' › '.join(breadcrumbs)


def build_gallery(media_files, output_path: Path, rel_root: Path, output_root: Path, root_folder=None):
    """
    Generate an index.html page for the given folder with thumbnails and lightbox.
    - media_files: list of MediaFile objects (with .rel_path, .caption, .type)
    - output_path: directory where index.html will be written (inside thumbs/)
    - rel_root: relative path of this folder (used for breadcrumbs if added later)
    - output_root: root of the output gallery (to compute relative paths)
    """
    print(f"[  ] Building gallery in: {output_path} {rel_root}")

    # Prepare media list for JSON injection
    media_list = []
    for mf in media_files:
        # Use large version for lightbox display
        # Path from thumbs/subfolder/ to large/subfolder/
        large_media_path = output_root / "large" / mf.rel_path
        media_rel_path = os.path.relpath(large_media_path, start=output_path).replace('\\', '/')

        # Determine media type based on file extension
        video_extensions = {'.mp4', '.webm', '.mov', '.avi', '.mkv'}
        is_video = mf.rel_path.suffix.lower() in video_extensions

        media_list.append({
            "path": media_rel_path,
            "caption": mf.caption or "",
            "type": "video" if is_video else "image",
            "filename": mf.rel_path.name
        })

    media_list_json = json.dumps(media_list)

    index_file = output_path / "index.html"
    with open(index_file, "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html>\n<html>\n<head>\n")
        f.write('<meta charset="UTF-8">\n')
        f.write('<meta name="viewport" content="width=device-width, initial-scale=1.0">\n')
        f.write(f"<title>Gallery - {rel_root if rel_root != Path('.') else 'Home'}</title>\n")

        # Calculate the correct path to style.css
        # From thumbs/subfolder/ we need to go up to gallery root
        depth = len(rel_root.parts) if rel_root != Path('.') else 0
        css_path = '../' * (depth + 1) + 'style.css'  # +1 because we're inside thumbs/
        f.write(f'<link rel="stylesheet" href="{css_path}">\n')
        f.write("</head>\n<body>\n")

        # Generate breadcrumbs
        breadcrumbs = generate_breadcrumbs(rel_root, depth)
        f.write(f'<nav class="breadcrumbs">{breadcrumbs}</nav>\n')

        # Generate navigation sidebar
        nav_html = generate_navigation(output_root, rel_root, depth, root_folder)
        f.write(f'<div class="container">\n')
        f.write(f'<aside class="sidebar">\n{nav_html}\n</aside>\n')
        f.write(f'<main class="content">\n')

        # Page title
        f.write(f'<h1>Gallery: {rel_root if rel_root != Path(".") else "Home"}</h1>\n')

        # --- Gallery grid ---
        f.write('<div class="gallery">\n')
        for idx, mf in enumerate(media_files):
            # Thumbnails are in the same directory as index.html
            thumb_path = mf.rel_path.name  # Just the filename

            # Add video indicator for video files
            video_indicator = ''
            if mf.type == "video":
                video_indicator = '<div class="video-indicator">▶</div>'

            f.write(
                f'<div class="gallery-item">'
                f'<img src="{thumb_path}" '
                f'onclick="openLightbox({idx})" '
                f'alt="{mf.rel_path.name}" '
                f'title="{mf.caption or mf.rel_path.name}">'
                f'{video_indicator}'
                f'</div>\n'
            )
        f.write("</div>\n")

        # --- Media list JSON ---
        f.write(f"<script>window.mediaList = {media_list_json};</script>\n")

        # --- Lightbox markup and scripts ---
        add_lightbox_html_and_scripts(f)

        f.write("</div>\n")

        f.write('</main>\n</div>\n')  # Close content and container

        f.write("</body>\n</html>\n")

    print(f"[OK] Generated gallery page: {index_file}")


def build_root_index(output_root: Path, root_folder):
    """Generate the main index.html page at the root of the gallery"""
    index_file = output_root / "index.html"

    # Update navigation for root - links go into thumbs/
    def build_root_nav_from_folder(folder, current_level: int = 0):
        items = []

        # Add root folder
        if folder.rel_path == Path('.'):
            items.append(f'<li class="current">📁 Home</li>')
        else:
            # Sub folder - link into thumbs/subfolder/index.html
            link_path = 'thumbs/' + '/'.join(list(folder.rel_path.parts) + ['index.html'])
            items.append(f'<li><a href="{link_path}">📁 {folder.rel_path.name}</a></li>')

        # Add subdirectories (limit depth for performance)
        if current_level < 3 and folder.subdirs:
            sub_items = []
            for sub_folder in folder.subdirs:
                sub_items.extend(build_root_nav_from_folder(sub_folder, current_level + 1))
            if sub_items:
                items.append(f'<ul class="nav-subtree">{"".join(sub_items)}</ul>')

        return items

    nav_items = build_root_nav_from_folder(root_folder)
    nav_html = '<h3>Navigation</h3>\n<ul class="nav-tree">\n' + ''.join(nav_items) + '</ul>'

    with open(index_file, "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html>\n<html>\n<head>\n")
        f.write('<meta charset="UTF-8">\n')
        f.write('<meta name="viewport" content="width=device-width, initial-scale=1.0">\n')
        f.write('<title>Photo Gallery - Home</title>\n')
        f.write('<link rel="stylesheet" href="style.css">\n')
        f.write("</head>\n<body>\n")

        # Breadcrumbs (just Home for root)
        f.write('<nav class="breadcrumbs"><span class="current">Home</span></nav>\n')

        # Navigation sidebar
        f.write('<div class="container">\n')
        f.write(f'<aside class="sidebar">\n{nav_html}\n</aside>\n')
        f.write('<main class="content">\n')

        # Page title
        f.write('<h1>Photo Gallery</h1>\n')

        # Root level media files (if any)
        if root_folder.media_files:
            # Prepare media list for JSON injection
            media_list = []
            for mf in root_folder.media_files:
                # Paths from root to large/ and thumbs/
                large_media_path = 'large/' + str(mf.rel_path).replace('\\', '/')

                video_extensions = {'.mp4', '.webm', '.mov', '.avi', '.mkv'}
                is_video = mf.rel_path.suffix.lower() in video_extensions

                media_list.append({
                    "path": large_media_path,
                    "caption": mf.caption or "",
                    "type": "video" if is_video else "image",
                    "filename": mf.rel_path.name
                })

            media_list_json = json.dumps(media_list)

            # Gallery grid
            f.write('<div class="gallery">\n')
            for idx, mf in enumerate(root_folder.media_files):
                thumb_path = 'thumbs/' + str(mf.rel_path).replace('\\', '/')

                video_indicator = ''
                if mf.type == "video":
                    video_indicator = '<div class="video-indicator">▶</div>'

                f.write(
                    f'<div class="gallery-item">'
                    f'<img src="{thumb_path}" '
                    f'onclick="openLightbox({idx})" '
                    f'alt="{mf.rel_path.name}" '
                    f'title="{mf.caption or mf.rel_path.name}">'
                    f'{video_indicator}'
                    f'</div>\n'
                )
            f.write("</div>\n")

            # Media list JSON and lightbox
            f.write(f"<script>window.mediaList = {media_list_json};</script>\n")
            add_lightbox_html_and_scripts(f)
        else:
            f.write('<p>Welcome to the photo gallery! Use the navigation on the left to browse folders.</p>\n')

        f.write('</main>\n</div>\n')
        f.write("</body>\n</html>\n")

    print(f"[OK] Generated root index page: {index_file}")


def add_lightbox_html_and_scripts(f):
    """Add lightbox HTML and JavaScript to a file"""
    f.write('''<div id="lightbox" style="display:none">
        <span class="close" onclick="closeLightbox()">&times;</span>
        <span class="prev" onclick="prevMedia()">&#8249;</span>
        <div id="lightbox-content">
            <img id="lightbox-img" src="" style="display:none">
            <video id="lightbox-video" controls style="display:none"></video>
        </div>
        <div id="lightbox-caption"></div>
        <span class="next" onclick="nextMedia()">&#8250;</span>
    </div>\n''')

    f.write("""<script>
    let currentIndex = 0;

    function openLightbox(idx) {
        currentIndex = idx;
        const item = window.mediaList[idx];
        const img = document.getElementById("lightbox-img");
        const vid = document.getElementById("lightbox-video");

        if (item.type === "image") {
            img.style.display = "block";
            vid.style.display = "none";
            vid.pause();
            img.src = item.path;
        } else {
            img.style.display = "none";
            vid.style.display = "block";
            vid.src = item.path;
        }

                    document.getElementById("lightbox-caption").innerText = item.caption || item.filename || "";
        document.getElementById("lightbox").style.display = "block";
        document.body.style.overflow = "hidden";
    }

    function closeLightbox() {
        document.getElementById("lightbox").style.display = "none";
        document.body.style.overflow = "";

        const vid = document.getElementById("lightbox-video");
        vid.pause();
        vid.src = "";
    }

    function nextMedia() {
        if (window.mediaList && window.mediaList.length > 0) {
            openLightbox((currentIndex + 1) % window.mediaList.length);
        }
    }

    function prevMedia() {
        if (window.mediaList && window.mediaList.length > 0) {
            openLightbox((currentIndex - 1 + window.mediaList.length) % window.mediaList.length);
        }
    }

    document.addEventListener('keydown', function(e) {
        if (document.getElementById("lightbox").style.display === "block") {
            if (e.key === 'Escape') {
                closeLightbox();
            } else if (e.key === 'ArrowRight') {
                nextMedia();
            } else if (e.key === 'ArrowLeft') {
                prevMedia();
            }
        }
    });

    document.getElementById("lightbox").onclick = function(e) {
        if (e.target === this) closeLightbox();
    };

    document.getElementById("lightbox").onclick = function(e) {
        if (e.target === this) closeLightbox();
    };
    </script>\n""")