import re
from html.parser import HTMLParser
from typing import ClassVar, Final, override

_SPACES: Final = re.compile(r"[^\S\n]+")  # any whitespace except newline
_BLANK_LINES: Final = re.compile(r"\n{3,}")
# Zero-width space, word joiner, BOM. ZWJ (U+200D) is kept: emoji use it.
_INVISIBLE: Final = re.compile(r"[\u200b\u2060\ufeff]")
_CONTROL: Final = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_URL_PREFIX: Final = re.compile(r"^(?:https?://)?(?:www\.)?", re.IGNORECASE)


def _same_url(text: str, href: str) -> bool:
    """Whether link text already shows the URL (ignoring scheme, www, slash)."""

    def norm(value: str) -> str:
        return _URL_PREFIX.sub("", value.strip()).rstrip("/").lower()

    return norm(text) == norm(href)


class _TextExtractor(HTMLParser):
    _BLOCK_TAGS: ClassVar[frozenset[str]] = frozenset(
        {"p", "div", "ul", "ol", "li", "blockquote", "tr",
         "h1", "h2", "h3", "h4", "h5", "h6"}
    )  # fmt: skip
    _SKIPPED_TAGS: ClassVar[frozenset[str]] = frozenset({"script", "style"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._parts: list[str] = []
        self._skip_depth = 0
        # (href or None, index in _parts where the link text starts)
        self._links: list[tuple[str | None, int]] = []

    @property
    def text(self) -> str:
        return "".join(self._parts)

    def _break_line(self) -> None:
        """Start a new line, unless we are already at the start of one."""
        if self._parts and not self._parts[-1].endswith("\n"):
            self._parts.append("\n")

    @override
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self._SKIPPED_TAGS:
            self._skip_depth += 1
        elif tag == "br":
            self._parts.append("\n")  # explicit break: always honoured
        elif tag == "a":
            href = dict(attrs).get("href")
            is_http = bool(href) and href.lower().startswith(("http://", "https://"))  # type: ignore[union-attr]
            self._links.append((href if is_http else None, len(self._parts)))
        elif tag in self._BLOCK_TAGS:
            self._break_line()

    @override
    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "br":  # <br/> must not be treated as a skipped/open tag
            self._parts.append("\n")

    @override
    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIPPED_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
        elif tag == "a":
            self._close_link()
        elif tag in self._BLOCK_TAGS:
            self._break_line()

    @override
    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            self._parts.append(data)

    def _close_link(self) -> None:
        if not self._links:
            return

        href, start = self._links.pop()
        if href is None:
            return

        link_text = "".join(self._parts[start:]).strip()
        if not link_text:
            self._parts.append(href)
        elif not _same_url(link_text, href):
            self._parts.append(f" ({href})")


class TextNormalizer:
    """Turns HTML-ish text coming from Kwork into clean plain text.

    Plain text means: no tags, entities decoded (``&mdash;`` -> ``—``),
    ``<br>``/block tags turned into line breaks, http(s) links kept as
    ``text (url)``, no invisible or control characters, no runs of spaces
    or blank lines, valid UTF-8 only.

    It deliberately does *not* escape for Telegram or truncate: both are
    presentation concerns and belong to the renderer.

    Apply it exactly once: text that contains escaped angle brackets
    (``&lt;b&gt;``) is not stable under a second pass.
    """

    def __call__(self, raw: str, *, multiline: bool = True) -> str:
        extractor = _TextExtractor()
        extractor.feed(raw)
        extractor.close()

        text = extractor.text.replace("\r\n", "\n").replace("\r", "\n")
        text = _CONTROL.sub("", _INVISIBLE.sub("", text))
        text = _SPACES.sub(" ", text)  # also turns NBSP into a regular space
        text = "\n".join(line.strip() for line in text.split("\n"))

        if multiline:
            text = _BLANK_LINES.sub("\n\n", text).strip()
        else:
            text = " ".join(text.split())

        # Lone surrogates make orjson/Telegram payloads fail; replace them.
        return text.encode("utf-8", "replace").decode("utf-8")
