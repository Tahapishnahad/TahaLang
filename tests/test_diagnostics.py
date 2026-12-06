import pytest

from diagnostics import SourceFile, ErrorRenderer
from errors import TahaLangError, TahaSyntaxError

# =============================
# Helpers
# =============================

def source_file(content: str, name: str="test.taha") -> SourceFile:
    return SourceFile(name=name, content=content)

def error_renderer(error: TahaLangError, file: SourceFile) -> ErrorRenderer:
    return ErrorRenderer(error=error, file=file)

# =============================
# Source File Tests
# =============================

def test_source_file():
    source = source_file(
        content="let a = 9\nlet b = 6",
        name="code.taha"
    )

    assert source.name == "code.taha"
    assert source.content == "let a = 9\nlet b = 6"

def test_source_file_is_frozen():
    source = source_file(
        content="something",
        name="code.taha"
    )

    with pytest.raises(AttributeError):
        source.name = "somthing_else.taha"

    with pytest.raises(AttributeError):
        source.content = "somthing_else"

    assert source.name == "code.taha"
    assert source.content == "something"

def test_get_line():
    source = source_file(
        content="let a = 9\nprint(a)"
    )

    assert source.get_line(1) == "let a = 9"
    assert source.get_line(2) == "print(a)"

def test_get_line_with_zero_value():
    source = source_file(
        content="let a = 9\nprint(a)"
    )

    assert source.get_line(0) is None

def test_get_line_with_negative_value():
    source = source_file(
        content="let a = 9\nprint(a)"
    )

    assert source.get_line(-1) is None

def test_get_line_with_out_of_range_value():
    source = source_file(
        content="let a = 9\nprint(a)"
    )

    assert source.get_line(3) is None

def test_get_line_with_empty_file_content():
    source = source_file(
        content=""
    )

    assert source.get_line(2) is None
    assert source.get_line(200) is None

def test_get_line_with_single_line_file_content():
    source = source_file(
        content='print("Hello, TahaLang!")'
    )

    assert source.get_line(1) == 'print("Hello, TahaLang!")'
    assert source.get_line(2) is None

# =============================
# Error Renderer Tests
# =============================

def test_error_renderer_render():
    renderer = error_renderer(
        error=TahaSyntaxError.unexpected_token_type(
            line=1,
            column=10,
            expected="COMMA",
            got="NUMBER"
        ),

        file=source_file("print([1 3])", "code.taha")
    )

    render_result = renderer.render()

    assert render_result == f"""Traceback:
    Error occurred in 'code.taha':
    TahaSyntaxError at line 1, column 10: Unexpected token type: NUMBER, expected: COMMA

        ln: 1, col: 10:
            print([1 3])
                     ^
"""

def test_get_error_line():
    renderer = error_renderer(
        error=TahaSyntaxError.unexpected_token_type(
            line=1,
            column=4,
            expected="COMMA",
            got="NUMBER"
        ),

        file=source_file('print([1 3])\nprint("Hello")', "code.taha")
    )

    error_line = renderer.get_error_line()

    assert error_line == "print([1 3])"

def test_get_error_line_raises_with_invalid_error_line():
    renderer = error_renderer(
        error=TahaSyntaxError.unexpected_token_type(
            line=3,
            column=4,
            expected="COMMA",
            got="NUMBER"
        ),

        file=source_file('print([1 3])\nprint("Hello")', "code.taha")
    )

    with pytest.raises(ValueError) as exc:
        renderer.get_error_line()

    assert str(exc.value) == "Inner Error: Check out index locating system"

def test_locate_error_column_line():
    renderer = error_renderer(
        error=TahaSyntaxError.unexpected_token_type(
            line=1,
            column=4,
            expected="COMMA",
            got="NUMBER"
        ),

        file=source_file('print([1 3])\nprint("Hello")', "code.taha")
    )

    locate_line = renderer.locate_error_column_line(column=renderer.error.column)

    assert locate_line == "   ^"

def test_locate_error_column_line_with_tabs():
    renderer = error_renderer(
        error=TahaSyntaxError.unexpected_token_type(
            line=1,
            column=4,
            expected="COMMA",
            got="NUMBER"
        ),

        file=source_file('    print([1 3])\nprint("Hello")', "code.taha")
    )

    locate_line = renderer.locate_error_column_line(column=renderer.error.column)

    assert locate_line == "   ^"

def test_locate_error_column_line_with_first_column():
    renderer = error_renderer(
        error=TahaSyntaxError.unexpected_token_type(
            line=1,
            column=1,
            expected="COMMA",
            got="NUMBER"
        ),

        file=source_file('    print([1 3])\nprint("Hello")', "code.taha")
    )

    locate_line = renderer.locate_error_column_line(column=renderer.error.column)

    assert locate_line == "^"