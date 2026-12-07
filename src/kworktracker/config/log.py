import logging
import sys
from dataclasses import dataclass
from typing import Final, Literal, override

FMT: Final[str] = (
    "[%(asctime)s.%(msecs)03d] "
    "[%(threadName)s] "
    "%(funcName)20s "
    "%(module)s:%(lineno)d "
    "%(levelname)-8s - %(message)s"
)

DATEFMT: Final[str] = "%Y-%m-%d %H:%M:%S"

RESET: Final[str] = "\033[0m"
DIM: Final[str] = "\033[2m"
CYAN: Final[str] = "\033[36m"
COLORS: Final[dict[int, str]] = {
    logging.DEBUG: "\033[90m",  # Gray
    logging.INFO: "\033[32m",  # Green
    logging.WARNING: "\033[33m",  # Yellow
    logging.ERROR: "\033[31m",  # Red
    logging.CRITICAL: "\033[1;31m",  # Bold red
}


class ColorFormatter(logging.Formatter):
    @override
    def format(self, record: logging.LogRecord) -> str:
        # Don't mutate the original record.
        colored = logging.makeLogRecord(record.__dict__.copy())

        color = COLORS.get(record.levelno, RESET)

        colored.asctime = f"{DIM}{self.formatTime(record, self.datefmt)}{RESET}"
        colored.threadName = f"{CYAN}{record.threadName}{RESET}"
        colored.levelname = f"{color}{record.levelname}{RESET}"

        return super().format(colored)


@dataclass(slots=True, frozen=True)
class LoggingConfig:
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

    def setup(self) -> None:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(
            ColorFormatter(
                fmt=FMT,
                datefmt=DATEFMT,
            )
        )

        logging.basicConfig(
            level=self.level,
            handlers=[handler],
            force=True,
        )
