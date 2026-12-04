# Store listing (en-US)

## Name

Underpressured

## Subtitle

Compress and resize images

## Promotional text

Compress and resize a whole folder of images at once. Pick a preset, then check each file's preview and how much smaller it got. It all runs on your Mac.

## Description

Underpressured is a free, open-source Mac app that compresses, converts, and resizes images. Drop in a whole folder or a single image, pick your settings, and it handles them all at once. You can save your settings as a preset for next time and choose where the results go. When it's done, you can compare the file sizes before and after.

Everything runs on your Mac. Nothing gets uploaded, there's no account to create, and the app collects no analytics.

PRESETS THAT REMEMBER YOUR SETTINGS
• Save as JPEG or PNG, or keep the original format
• Set the quality anywhere from 0 to 100, or go lossless
• Cap the width, the height, or the longer side. The aspect ratio stays put, and nothing ever gets upscaled
• Keep metadata like EXIF, GPS, IPTC, and XMP, or strip it out
• Four presets come built in: Balanced (convert to JPEG), Web, Small, and Screenshots (convert to PNG). Edit, duplicate, and reorder them, and keep up to 20
• Jump between presets with Command-1 through Command-9. Changed one by mistake? Undo has your back

WHERE THE SMALLER FILES GO
• Replace the originals. If you want a safety net, Underpressured can move each original to the Trash instead of overwriting it
• Or export copies to a folder you pick. Dropped folders keep their subfolders
• Underpressured never overwrites an existing file. It adds a suffix instead, so you get photo-2.jpg
• Saved files keep the source's dates, Finder tags, and permissions
• Each result goes to a temporary file first, and Underpressured checks that the source hasn't changed before it saves

FORMATS
Opens JPEG, PNG, HEIC, WebP, TIFF, AVIF, and JPEG XL. Saves JPEG and PNG. GIF, RAW, animated images, and multi-page TIFFs aren't supported.

UNDER THE HOOD
• jpegli writes progressive JPEGs. In lossless mode, JPEGs get rewritten without re-encoding their pixel data
• Palette reduction makes lossy PNGs smaller, and it won't drop below a quality floor
• oxipng squeezes lossless PNGs without changing a single pixel
• Resizing uses a Lanczos filter in linear light
• Color profiles come along for the ride. CMYK images convert to sRGB when re-encoded

IT KNOWS WHEN TO STOP
• If compressing would make a file bigger, the original stays and the image is marked as already optimal
• Images already optimized with the same settings get skipped
• Hidden files, packages, and anything that isn't an image are left alone

MADE FOR THE MAC
• Drop files or folders onto the window or the Dock icon, use File > Open, or pick Open With in Finder
• Each optimized file shows a small preview in the list. Files that are waiting, skipped, or failed show a status icon, and a moved or deleted output is marked as no longer available. You can turn previews off in Settings
• Look at results in Quick Look, open them, or show them in Finder
• Filter results by optimized, skipped, failed, or cancelled
• Changed your mind? Cancel stops the whole queue, even mid-scan, and Underpressured cleans up any half-written files
• Your Mac stays awake while the queue runs
• When a batch finishes, a notification tells you. By default it only appears while Underpressured is in the background, and you can turn that off
• The Dock icon can also bounce once when a batch finishes in the background
• Speaks English, Spanish, Brazilian Portuguese, German, French, Arabic, Japanese, and Simplified Chinese

Underpressured is free and open source under the MIT license.

## Keywords

jpeg,png,heic,webp,avif,jxl,optimizer,shrink,file size,batch,convert,photo,web,screenshot,lossless

## What's New

The file list now shows a small preview of each optimized image. Files that are waiting, processing, skipped, or failed show a status icon instead, and if you move or delete an output file, its row says the file is no longer available. To turn previews off, go to Settings > General > File List.

Two new notification options in Settings > General:
• Bounce the Dock icon once when processing finishes in the background
• Get a notification even when Underpressured is in front

Fixes:
• Cancel now stops a folder scan right away instead of reading the whole folder first
• An error in the PNG optimizer no longer quits the app. The image is saved with the standard macOS PNG encoder instead
• Lossy PNGs no longer use several times the planned memory. Underpressured now processes fewer large PNGs at the same time
