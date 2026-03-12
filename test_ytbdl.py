# from yt_dlp import YoutubeDL

# def list_formats(url: str):
#     ydl_opts = {
#         "quiet": True,
#         "no_warnings": True,
#     }

#     with YoutubeDL(ydl_opts) as ydl:
#         info = ydl.extract_info(url, download=False)

#     formats = info.get("formats", [])

#     print("Title:", info.get("title"))
#     print(f"Tổng số format: {len(formats)}")
#     print()

#     header = f"{'id':<10} {'ext':<6} {'res':<12} {'fps':<6} {'vcodec':<18} {'acodec':<18} {'tbr':<8} {'filesize':<12} note"
#     print(header)
#     print("-" * len(header))

#     for f in formats:
#         width = f.get("width")
#         height = f.get("height")
#         resolution = f.get("resolution")
#         if not resolution:
#             resolution = f"{width}x{height}" if width and height else "audio only"

#         fps = f.get("fps")
#         vcodec = f.get("vcodec")
#         acodec = f.get("acodec")
#         tbr = f.get("tbr")
#         filesize = f.get("filesize") or f.get("filesize_approx")
#         note = f.get("format_note") or ""

#         print(
#             f"{str(f.get('format_id', '')):<10} "
#             f"{str(f.get('ext', '')):<6} "
#             f"{str(resolution):<12} "
#             f"{str(fps or ''):<6} "
#             f"{str(vcodec or ''):<18} "
#             f"{str(acodec or ''):<18} "
#             f"{str(round(tbr, 1) if tbr else ''):<8} "
#             f"{str(filesize or ''):<12} "
#             f"{note}"
#         )

# list_formats("https://www.youtube.com/watch?v=31nJjIjqcj4")

from yt_dlp import YoutubeDL

url = "https://www.youtube.com/watch?v=31nJjIjqcj4"

ydl_opts = {
    "format": "bv*+ba/b",
    "format_sort": ["res:1080", "fps"],
    "merge_output_format": "mp4",
    "outtmpl": "%(title)s.%(ext)s",
}

with YoutubeDL(ydl_opts) as ydl:
    ydl.download([url])