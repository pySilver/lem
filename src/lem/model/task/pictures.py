"""The pictures a task keeps in its `media/` folder: a PNG, JPEG, GIF or WebP, told by its first
bytes (`artifacts.image_type` on `main`), which the board shows when its extension names the same
format, and which `lem task open --image` takes, named by that format.
"""

from types import MappingProxyType

PNG = "image/png"
JPEG = "image/jpeg"
GIF = "image/gif"
WEBP_TYPE = "image/webp"
# The type each extension of a picture names, and the extension Lem gives each type.
IMAGES = MappingProxyType(
    {
        ".png": PNG,
        ".jpg": JPEG,
        ".jpeg": JPEG,
        ".gif": GIF,
        ".webp": WEBP_TYPE,
    }
)
SUFFIXES = MappingProxyType({PNG: "png", JPEG: "jpg", GIF: "gif", WEBP_TYPE: "webp"})
TAKES = "PNG, JPEG, GIF or WebP"
MAGIC = (
    (b"\x89PNG\r\n\x1a\n", PNG),
    (b"\xff\xd8\xff", JPEG),
    (b"GIF87a", GIF),
    (b"GIF89a", GIF),
)
RIFF = b"RIFF"
# How many first bytes a picture's check reads, and where a WebP file names its format.
HEAD = 16
WEBP_AT = 8
WEBP = slice(WEBP_AT, WEBP_AT + len(RIFF))


def format_of(head: bytes) -> str | None:
    """The picture format the first bytes of a file name, if any."""
    if head.startswith(RIFF) and head[WEBP] == b"WEBP":
        return WEBP_TYPE
    return next((kind for magic, kind in MAGIC if head.startswith(magic)), None)


def image_type(name: str, head: bytes) -> str | None:
    """The type of a picture the board shows, by its extension and its first bytes alike."""
    suffix = name[name.rfind(".") :].lower()
    found = format_of(head)
    return found if found is not None and found == IMAGES.get(suffix) else None
