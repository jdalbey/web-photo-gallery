# Photo Gallery Generator

A Python-based static photo gallery generator that creates beautiful, responsive HTML galleries from your photo and video collections.

## Features

- 📸 **Automatic Photo Organization**: Recursively scans directories and organizes photos/videos
- 🎨 **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices
- 🔍 **Lightbox Viewer**: Click thumbnails to view full-size images with navigation
- 📝 **Custom Captions**: Add captions to photos using simple text files
- 📅 **EXIF Date Sorting**: Automatically sorts photos by date taken (or file modification date)
- 🎬 **Video Support**: Handles common video formats with inline playback
- 🗂️ **Hierarchical Navigation**: Sidebar navigation for browsing folder structure
- 🍞 **Breadcrumb Navigation**: Always know where you are in the gallery
- ⚡ **Thumbnail Generation**: Automatically creates optimized thumbnails
- 🔗 **Multiple Media Modes**: Copy or symlink source files

## Demo

View the [demonstration gallery](https://jdalbey.github.io/web-photo-gallery/).

## Requirements

- Python 3.7+
- Pillow (PIL) library

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install Pillow
```

## Project Structure

```
gallery/
├── main.py              # Main entry point
├── config.py            # Configuration loader
├── scanner.py           # Directory scanner and EXIF reader
├── thumbnails.py        # Thumbnail generation
├── htmlgen.py           # HTML page generator
├── media_ops.py         # Media file operations
├── logger.py            # Logging setup
├── style.css            # Gallery stylesheet
└── config.ini           # Configuration file
```

## Configuration

Edit `config.ini` to customize your gallery:

```ini
[gallery]
input_dir = ./gallery_pictures      # Source directory with photos
output_dir = ./gallery_output        # Output directory for generated gallery
log_file = gallery.log               # Log file location
media_mode = copy                    # "copy" or "symlink"

[thumbnails]
width = 150                          # Thumbnail width in pixels
height = 150                         # Thumbnail height in pixels
```

### Configuration Options

- **input_dir**: Directory containing your photos and videos (originals stay here)
- **output_dir**: Where the generated gallery will be saved (only thumbs/large versions)
- **log_file**: Path to log file for debugging
- **media_mode**:  Copy files (default), or create relative symlinks in output tree pointing to source files
- **width/height**: Thumbnail dimensions (maintains aspect ratio)

## Usage

### Basic Usage

1. Place your photos in the input directory specified in `config.ini`
2. Run the generator:

```bash
python main.py
```

3. Open `gallery_output/index.html` in your web browser

### Directory Organization

Organize your photos in subdirectories for automatic folder-based galleries:

```
gallery_pictures/
├── Vacation 2024/
│   ├── Day 1/
│   │   ├── photo1.jpg
│   │   ├── photo2.jpg
│   │   └── 00index.txt
│   └── Day 2/
│       └── photo3.jpg
└── Birthday Party/
    ├── video1.mp4
    └── photo4.jpg
```

Each subdirectory will get its own gallery page with navigation.

### Custom Ordering and Captions

Create a file named `00index.txt` in any photo directory to:
1. Specify the display order of photos
2. Add custom captions

**Format:**
```
filename.jpg Optional caption text here
another_photo.png
video.mp4 This is a video caption
# Lines starting with # are comments
```

**Ordering Rules:**
- **With `00index.txt`**: Photos display in the order listed, with specified captions
- **Without `00index.txt`**: Photos are sorted by EXIF date (or file modification date)
- **Mixed**: Files in index appear first (in order), then unlisted files sorted by date
- **Missing files**: Files listed in index but not found generate warning messages

### Supported File Formats

**Photos:**
- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)
- TIFF (.tiff, .tif)
- WebP (.webp)
- HEIC/HEIF (.heic, .heif)

**Videos:**
- MP4 (.mp4)
- MOV (.mov)
- AVI (.avi)
- MKV (.mkv)
- WebM (.webm)
- M4V (.m4v)
- WMV (.wmv)
- FLV (.flv)
- 3GP (.3gp)

## Output Structure

The generator creates the following structure:

```
gallery_output/
├── index.html              # Root gallery page
├── style.css               # Stylesheet
├── thumbs/                 # Thumbnails with gallery pages
│   ├── photo1.jpg
│   ├── photo2.jpg
│   └── Vacation/
│       ├── index.html      # Subfolder gallery page
│       ├── photo3.jpg
│       └── photo4.jpg
└── large/                  # Large preview images for lightbox
    ├── photo1.jpg
    ├── photo2.jpg
    └── Vacation/
        ├── photo3.jpg
        └── photo4.jpg
```

**Note:** 
- Original files remain in your source directory only
- Gallery pages (index.html) are placed alongside thumbnails in the `thumbs/` folder structure
- The `large/` folder contains optimized versions for lightbox viewing
- This simplified structure eliminates redundant directories and simplifies image references

## Features in Detail

### Lightbox Viewer

- **Click any thumbnail** to open full-size view
- **Navigation**: Use arrow buttons or keyboard (← →)
- **Close**: Click X, press ESC, or click outside image
- **Captions**: Displayed below the image

### Navigation

- **Sidebar**: Shows complete folder structure with links
- **Breadcrumbs**: Current location path at the top
- **Responsive**: Collapses on mobile devices

### EXIF Support

The generator reads EXIF metadata from photos:
- Date taken (DateTimeOriginal)
- Camera date (DateTime)
- Digitized date (DateTimeDigitized)

Falls back to file modification time if EXIF data is unavailable.

## Logging

Check `gallery.log` (or your configured log file) for:
- Processing information
- EXIF date extraction details
- Index file processing
- Warnings about missing files
- Error messages

## Customization

### Styling

Edit `style.css` to customize:
- Colors and fonts
- Thumbnail sizes and spacing
- Lightbox appearance
- Navigation layout
- Responsive breakpoints

### Thumbnail Sizes

Adjust in `config.ini`:
```ini
[thumbnails]
width = 200    # Larger thumbnails
height = 200
```

### Arrow Size

In `style.css`, adjust the `.prev, .next` font-size:
```css
.prev, .next {
    font-size: 46px;  /* Make arrows larger */
}
```

## Troubleshooting

### Photos not displaying in correct order
- Check that filenames in `00index.txt` match exactly
- Review `gallery.log` for "not found" warnings
- Ensure no extra spaces in filenames

### Thumbnails not generating
- Verify Pillow is installed: `pip install Pillow`
- Check file permissions on source files
- Review log file for error messages

### EXIF dates not working
- Ensure photos have EXIF metadata (check with photo viewer)
- Some formats (PNG, GIF) don't support EXIF
- Falls back to file modification date automatically

### Lightbox issues
- Clear browser cache and reload
- Check browser console (F12) for JavaScript errors
- Verify `style.css` is in the output directory

## Performance Tips

- Process subdirectories separately for very large collections
- The gallery only stores optimized versions (no original copies)
- Thumbnails and large versions are automatically sized for fast loading
- Use `.jpg` format for photos (smaller than PNG)
- Keep original files organized in the input directory

## Example Workflow

```bash
# 1. Set up directory structure
mkdir -p gallery_pictures/Summer_2024
cd gallery_pictures/Summer_2024

# 2. Add photos
cp ~/Photos/vacation/* .

# 3. Create custom order (optional)
cat > 00index.txt << EOF
beach_sunset.jpg Beautiful sunset at the beach
group_photo.jpg Our group at the resort
surfing.mp4 First time surfing!
EOF

# 4. Generate gallery
cd ../..
python main.py

# 5. View gallery
firefox gallery_output/index.html
```

## License

MIT license. You may freely use, modify, and distribute this software, as long as the original copyright notice and license terms are included.  
(c) Copyright 2025 by John Dalbey

## Attribution

Most of this code as well as this README was generated by a LLM.

