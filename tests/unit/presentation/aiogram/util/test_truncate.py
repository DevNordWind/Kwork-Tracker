from kworktracker.presentation.aiogram.util.misc import truncate


class TestTruncate:
    """text_to_truncate length is 16."""

    def test_returns_original_text_when_within_limit(
        self,
    ) -> None:
        # Arrange
        text = "text_to_truncate"

        # Act
        truncated = truncate(text, limit=20)

        # Assert
        assert truncated == text

    def test_appends_ellipsis_when_text_exceeds_limit(
        self,
    ) -> None:
        # Arrange
        text = "text_to_truncate"
        limit = 12

        # Act
        truncated = truncate(text, limit=limit)

        # Assert
        assert truncated.endswith("...")
        assert len(truncated) == limit + 3
