# diagnostics.py

from dataclasses import dataclass
from errors import TahaLangError, TahaRuntimeError

@dataclass(frozen=True)
class SourceFile:
    """
    Represents a source file, including its name and content.

    Attributes:
        name: Name of the file.
        content: File's content as a str.
    """

    name: str
    content: str

    def get_line(self, line_number: int) -> str | None:
        lines = self.content.split("\n")

        if line_number < 1 or line_number > len(lines):
            return None

        return lines[line_number-1]

class ErrorRenderer:
    def __init__(self, error: TahaLangError, file: SourceFile) -> None:
        self.error = error
        self.file = file
        
    def render(self) -> str:
        error_column = self.error.column
        error_line_content = self.get_error_line()
        error_message  = self.error.message
        error_column_locate = self.locate_error_column_line(error_column)

        return f"""Traceback:
    Error occurred in {self.file.name!r}:
    {error_message}

        ln: {self.error.line}, col: {error_column}:
            {error_line_content}
            {error_column_locate}
"""

    def get_error_line(self) -> str:
        error_line_content = self.file.get_line(self.error.line)
        if error_line_content is None:
            raise ValueError("Inner Error: Check out index locating system")

        return error_line_content

    def locate_error_column_line(self, column: int) -> str:
        return " " * (column - 1) + "^"
