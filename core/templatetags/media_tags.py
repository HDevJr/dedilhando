import re
from urllib.parse import urlparse, parse_qs
from django import template

register = template.Library()

YOUTUBE_HOSTS = {"youtu.be", "www.youtu.be", "youtube.com", "www.youtube.com", "m.youtube.com"}

def _extract_youtube_id(url: str) -> str | None:
    try:
        parsed = urlparse(url)
    except Exception:
        return None
    host = (parsed.netloc or "").lower()
    if host not in YOUTUBE_HOSTS:
        return None
    if host in {"youtu.be", "www.youtu.be"}:
        vid = (parsed.path or "").lstrip("/")
        return vid or None
    path = parsed.path or ""
    if path == "/watch":
        qs = parse_qs(parsed.query or "")
        return (qs.get("v") or [None])[0]
    m = re.match(r"^/embed/([^/?#]+)", path)
    if m:
        return m.group(1)
    m = re.match(r"^/shorts/([^/?#]+)", path)
    if m:
        return m.group(1)
    segs = [s for s in path.split("/") if s]
    if segs:
        cand = segs[-1]
        if re.match(r"^[A-Za-z0-9_-]{6,}$", cand):
            return cand
    return None

@register.filter
def youtube_id(url: str) -> str:
    return _extract_youtube_id(url) or ""

@register.filter
def youtube_embed(url: str) -> str:
    if not url:
        return ""
    vid = _extract_youtube_id(url)
    if not vid:
        return url
    return f"https://www.youtube.com/embed/{vid}?rel=0&modestbranding=1&playsinline=1"

@register.filter
def is_youtube(url: str) -> bool:
    if not url:
        return False
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    return (parsed.netloc or "").lower() in YOUTUBE_HOSTS

@register.filter
def file_ext(url: str) -> str:
    if not url:
        return ""
    path = urlparse(url).path or ""
    m = re.search(r"\.([A-Za-z0-9]+)$", path)
    return (m.group(1).lower() if m else "")
