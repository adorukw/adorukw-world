from typing import Literal

MediaType = Literal["image", "audio", "book", "video"]
EXTENSIONS = {
    "image": {".jpg", ".jpeg", ".png", ".gif", ".webp"},
    "audio": {".mp3", ".wav", ".flac"},
    "book": {".pdf", ".epub", ".mobi"},
}
