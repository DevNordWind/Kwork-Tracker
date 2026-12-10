import pytest

from kworktracker.presentation.aiogram.util.normalizer import TextNormalizer


class TestTextNormalizer:
    @pytest.fixture
    def sut(self) -> TextNormalizer:
        return TextNormalizer()

    def test_strips_inline_tags(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "<b>Hello</b> <i>world</i>"

        # Act
        result = sut(raw)

        # Assert
        assert result == "Hello world"

    def test_decodes_html_entities(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "Tom &amp; Jerry&mdash;friends"

        # Act
        result = sut(raw)

        # Assert
        assert result == "Tom & Jerry—friends"

    def test_converts_br_into_line_break(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "line1<br>line2"

        # Act
        result = sut(raw)

        # Assert
        assert result == "line1\nline2"

    def test_converts_self_closing_br_into_line_break(
        self, sut: TextNormalizer
    ) -> None:
        # Arrange
        raw = "line1<br/>line2"

        # Act
        result = sut(raw)

        # Assert
        assert result == "line1\nline2"

    def test_separates_block_elements_with_single_newline(
        self, sut: TextNormalizer
    ) -> None:
        # Arrange
        raw = "<p>first</p><p>second</p>"

        # Act
        result = sut(raw)

        # Assert
        assert result == "first\nsecond"

    def test_drops_script_content(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "<script>alert('x')</script>hello"

        # Act
        result = sut(raw)

        # Assert
        assert result == "hello"

    def test_drops_style_content(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "<style>p{color:red}</style>hello"

        # Act
        result = sut(raw)

        # Assert
        assert result == "hello"

    def test_appends_url_after_link_text(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = 'visit <a href="https://example.com/page">site</a>'

        # Act
        result = sut(raw)

        # Assert
        assert result == "visit site (https://example.com/page)"

    def test_skips_url_when_link_text_matches_it(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = '<a href="https://example.com/page">example.com/page</a>'

        # Act
        result = sut(raw)

        # Assert
        assert result == "example.com/page"

    def test_ignores_scheme_www_and_trailing_slash_when_comparing_urls(
        self, sut: TextNormalizer
    ) -> None:
        # Arrange
        raw = '<a href="https://www.example.com/">example.com</a>'

        # Act
        result = sut(raw)

        # Assert
        assert result == "example.com"

    def test_uses_href_when_link_text_is_empty(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = '<a href="https://example.com"></a>'

        # Act
        result = sut(raw)

        # Assert
        assert result == "https://example.com"

    def test_keeps_link_text_only_for_non_http_href(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = '<a href="mailto:user@example.com">contact</a>'

        # Act
        result = sut(raw)

        # Assert
        assert result == "contact"

    def test_ignores_anchor_without_href(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = '<a name="anchor">marker</a>'

        # Act
        result = sut(raw)

        # Assert
        assert result == "marker"

    def test_removes_invisible_characters(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a\u200bb\u2060c\ufeffd"

        # Act
        result = sut(raw)

        # Assert
        assert result == "abcd"

    def test_removes_control_characters(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a\x00b\x07c\x7f"

        # Act
        result = sut(raw)

        # Assert
        assert result == "abc"

    def test_keeps_zero_width_joiner(self, sut: TextNormalizer) -> None:
        # Arrange: ZWJ glues emoji together and must survive
        raw = "\U0001f468\u200d\U0001f469"

        # Act
        result = sut(raw)

        # Assert
        assert result == raw

    def test_collapses_runs_of_spaces(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a    b\t\tc"

        # Act
        result = sut(raw)

        # Assert
        assert result == "a b c"

    def test_replaces_nbsp_with_regular_space(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a\u00a0b"

        # Act
        result = sut(raw)

        # Assert
        assert result == "a b"

    def test_collapses_blank_lines_in_multiline_mode(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a\n\n\n\n\nb"

        # Act
        result = sut(raw)

        # Assert
        assert result == "a\n\nb"

    def test_keeps_single_newlines_in_multiline_mode(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a\nb\nc"

        # Act
        result = sut(raw)

        # Assert
        assert result == "a\nb\nc"

    def test_strips_whitespace_on_each_line(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "  a  \n  b  "

        # Act
        result = sut(raw)

        # Assert
        assert result == "a\nb"

    def test_collapses_all_whitespace_in_single_line_mode(
        self, sut: TextNormalizer
    ) -> None:
        # Arrange
        raw = "a\n\nb   c"

        # Act
        result = sut(raw, multiline=False)

        # Assert
        assert result == "a b c"

    def test_normalizes_crlf_and_cr_to_lf(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a\r\nb\rc"

        # Act
        result = sut(raw)

        # Assert
        assert result == "a\nb\nc"

    def test_replaces_lone_surrogates(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = "a" + chr(0xD800) + "b"

        # Act
        result = sut(raw)

        # Assert
        assert result == "a?b"

    def test_returns_empty_string_for_empty_input(self, sut: TextNormalizer) -> None:
        # Arrange
        raw = ""

        # Act
        result = sut(raw)

        # Assert
        assert result == ""
