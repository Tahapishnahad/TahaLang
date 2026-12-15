#test_lexer.py
import pytest
from lexer import Lexer
from tokens import TokenType, Token
from errors import LexicalError


def test_advance():
    lexer = Lexer("abc")

    assert lexer.advance() == "a"
    assert lexer.position == 1

    assert lexer.advance() == "b"
    assert lexer.position == 2


def test_advance_at_end():
    lexer = Lexer("a")
    lexer.advance()

    assert lexer.advance() is None
    assert lexer.position == 1


def test_peek():
    lexer = Lexer("abc")

    assert lexer.peek() == "a"
    assert lexer.position == 0


def test_peek_at_end():
    lexer = Lexer("")

    assert lexer.peek() is None


def test_skip_whitespace():
    lexer = Lexer("  \t13")

    lexer.skip_whitespace()

    assert lexer.position == 3
    assert lexer.peek() == "1"


def test_skip_whitespace_preserves_newline():
    lexer = Lexer(" \t\n13")

    lexer.skip_whitespace()

    assert lexer.peek() == "\n"


def test_is_digit():
    lexer = Lexer("7a")

    assert lexer.is_digit() is True

    lexer.advance()

    assert lexer.is_digit() is False


def test_is_digit_at_end():
    lexer = Lexer("")

    assert lexer.is_digit() is False


def test_read_number():
    lexer = Lexer("12345")

    assert lexer.read_number() == "12345"
    assert lexer.position == 5


def test_read_number_stops_at_non_digit():
    lexer = Lexer("7abc")

    assert lexer.read_number() == "7"
    assert lexer.peek() == "a"
    assert lexer.position == 1


def test_read_number_without_digits():
    lexer = Lexer("abc")

    assert lexer.read_number() == ""
    assert lexer.position == 0


def test_line_and_column_initial_values():
    lexer = Lexer("abc")

    assert lexer.line == 1
    assert lexer.column == 1


def test_line_and_column_after_regular_characters():
    lexer = Lexer("abc")

    lexer.advance()
    lexer.advance()

    assert lexer.line == 1
    assert lexer.column == 3


def test_line_and_column_after_newline():
    lexer = Lexer("12\n34")

    lexer.advance()
    lexer.advance()

    assert lexer.line == 1
    assert lexer.column == 3

    lexer.advance()

    assert lexer.line == 2
    assert lexer.column == 1
    assert lexer.peek() == "3"


def test_scan_number():
    lexer = Lexer("123")

    lexer.scan_number()

    token = lexer.tokens[0]

    assert token.type == TokenType.INTEGER
    assert token.value == "123"
    assert token.line == 1
    assert token.column == 1
    assert lexer.position == 3


def test_scan_tokens_with_numbers_and_newlines():
    lexer = Lexer("123\n45")
    tokens = lexer.scan_tokens()

    assert tokens[0].type == TokenType.INTEGER
    assert tokens[0].value == "123"

    assert tokens[1].type == TokenType.NEWLINE
    assert tokens[1].value == "\n"
    assert tokens[1].line == 1
    assert tokens[1].column == 4

    assert tokens[2].type == TokenType.INTEGER
    assert tokens[2].value == "45"
    assert tokens[2].line == 2
    assert tokens[2].column == 1

    assert tokens[-1].type == TokenType.EOF
    assert tokens[-1].value == ""
    assert tokens[-1].line == 2
    assert tokens[-1].column == 3

    lexer = Lexer("")
    tokens = lexer.scan_tokens()

    assert len(tokens) == 1
    assert tokens[0].type == TokenType.EOF
    assert tokens[0].value == ""
    assert tokens[0].line == 1
    assert tokens[0].column == 1


def test_scan_operators():
    lexer = Lexer("+ -*")
    tokens = lexer.scan_tokens()

    assert tokens[0].type == TokenType.PLUS
    assert tokens[0].value == "+"

    assert tokens[1].type == TokenType.MINUS
    assert tokens[1].value == "-"

    assert tokens[2].type == TokenType.STAR
    assert tokens[2].value == "*"

    assert tokens[-1].type == TokenType.EOF


def test_all_single_character_operators():
    source = "+ - * / % ( ) { } [ ] = < > ! , ; :"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.PLUS, "+"),
        (TokenType.MINUS, "-"),
        (TokenType.STAR, "*"),
        (TokenType.SLASH, "/"),
        (TokenType.PERCENT, "%"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.RIGHT_PAREN, ")"),
        (TokenType.LEFT_BRACE, "{"),
        (TokenType.RIGHT_BRACE, "}"),
        (TokenType.LEFT_SQBRACKET, "["),
        (TokenType.RIGHT_SQBRACKET, "]"),
        (TokenType.EQUAL, "="),
        (TokenType.LESS, "<"),
        (TokenType.GREATER, ">"),
        (TokenType.BANG, "!"),
        (TokenType.COMMA, ","),
        (TokenType.SEMICOLON, ";"),
        (TokenType.COLON, ":")
    ]

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == expected
    assert tokens[-1].type == TokenType.EOF

def test_all_two_character_operators():
    source = "== != <= >= = < >"

    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.EQUAL_EQUAL, "=="),
        (TokenType.BANG_EQUAL, "!="),
        (TokenType.LESS_EQUAL, "<="),
        (TokenType.GREATER_EQUAL, ">="),
        (TokenType.EQUAL, "="),
        (TokenType.LESS, "<"),
        (TokenType.GREATER, ">")
    ]

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == expected
    assert tokens[-1].type == TokenType.EOF

def test_scan_identifier():
    source = "let user123 = 20\nprint(user123)"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        ("let", TokenType.LET),
        ("user123", TokenType.IDENTIFIER),
        ("=", TokenType.EQUAL),
        ("20", TokenType.INTEGER),
        ("\n", TokenType.NEWLINE),
        ("print", TokenType.IDENTIFIER),
        ("(", TokenType.LEFT_PAREN),
        ("user123", TokenType.IDENTIFIER),
        (")", TokenType.RIGHT_PAREN)
    ]

    
    actual = [(token.value, token.type) for token in tokens[:-1]]

    assert actual == expected
    assert tokens[-1].type == TokenType.EOF

def test_scan_identifier_keywords():

    expected = [
        ("let", TokenType.LET),
        ("if", TokenType.IF),
        ("else", TokenType.ELSE),
        ("True", TokenType.TRUE),
        ("False", TokenType.FALSE),
        ("while", TokenType.WHILE),
        ("for", TokenType.FOR),
        ("repeat", TokenType.REPEAT),
        ("function", TokenType.FUNCTION),
        ("return", TokenType.RETURN),
        ("unit", TokenType.UNIT)
    ]

    source = "let if else True False while for repeat function return unit"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    actual = [(token.value, token.type) for token in tokens[:-1]]

    assert actual == expected
    assert tokens[-1].type == TokenType.EOF

def test_read_float():
    lexer = Lexer("12.34")

    assert lexer.read_number() == "12.34"
    assert lexer.position == 5


def test_scan_float():
    lexer = Lexer("12.34")
    tokens = lexer.scan_tokens()

    assert tokens[0].type == TokenType.FLOAT
    assert tokens[0].value == "12.34"
    assert tokens[0].line == 1
    assert tokens[0].column == 1
    assert tokens[-1].type == TokenType.EOF


def test_scan_integer_and_float():
    lexer = Lexer("12 + 3.14")
    tokens = lexer.scan_tokens()

    actual = [(token.type, token.value) for token in tokens]

    assert actual == [
        (TokenType.INTEGER, "12"),
        (TokenType.PLUS, "+"),
        (TokenType.FLOAT, "3.14"),
        (TokenType.EOF, ""),
    ]


def test_float_without_fraction_digits():
    lexer = Lexer("4.")

    with pytest.raises(LexicalError) as exc_info:
        lexer.scan_tokens()

    error = exc_info.value
    assert error.line == 1
    assert error.column == 2


def test_float_with_multiple_decimal_points():
    lexer = Lexer("12..34")

    with pytest.raises(LexicalError) as exc_info:
        lexer.scan_tokens()

    error = exc_info.value
    assert error.line == 1
    assert error.column == 3


def test_unexpected_character():
    lexer = Lexer("^")

    with pytest.raises(LexicalError) as exc_info:
        lexer.scan_tokens()

    error = exc_info.value
    assert error.line == 1
    assert error.column == 1
    assert "^" in error.message

def test_bang_equal_is_valid():
    lexer = Lexer("!=")
    tokens = lexer.scan_tokens()

    assert tokens[0].type == TokenType.BANG_EQUAL
    assert tokens[0].value == "!="
    assert tokens[-1].type == TokenType.EOF


def test_empty_string():
    tokens = Lexer('""').scan_tokens()

    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == ""


def test_string_with_escape():
    tokens = Lexer(r'"Hi\nTaha"').scan_tokens()

    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == r"Hi\nTaha"


def test_string_with_escaped_quotes():
    tokens = Lexer(r'"Say \"Hi\""').scan_tokens()

    assert tokens[0].value == r"Say \"Hi\""


def test_unterminated_string():
    with pytest.raises(LexicalError):
        Lexer('"Hello').scan_tokens()


def test_invalid_escape():
    with pytest.raises(LexicalError):
        Lexer(r'"Hello\q"').scan_tokens()

def test_newline_string():
    with pytest.raises(LexicalError):
        Lexer('"Hello\nTaha"').scan_tokens()

#Edge Cases

@pytest.mark.parametrize(
    "source",
    [
        "3.14.5",
        "1..2",
        "12.",
        ".5",
    ],
)
def test_invalid_number_formats(source):
    with pytest.raises(LexicalError):
        Lexer(source).scan_tokens()


def test_string_with_backslash_escape():
    tokens = Lexer(r'"A\\B"').scan_tokens()

    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == r"A\\B"


def test_string_with_tab_escape():
    tokens = Lexer(r'"A\tB"').scan_tokens()

    assert tokens[0].value == r"A\tB"


def test_string_with_backslash_at_eof():
    with pytest.raises(LexicalError):
        Lexer('"Hello\\').scan_tokens()


def test_string_with_actual_newline():
    with pytest.raises(LexicalError):
        Lexer('"Hello\nWorld"').scan_tokens()


def test_keyword_prefix_is_identifier():
    tokens = Lexer("letter printing trueValue").scan_tokens()

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == [
        (TokenType.IDENTIFIER, "letter"),
        (TokenType.IDENTIFIER, "printing"),
        (TokenType.IDENTIFIER, "trueValue"),
    ]


def test_operator_positions():
    tokens = Lexer("a == 3").scan_tokens()

    assert (tokens[0].line, tokens[0].column) == (1, 1)
    assert tokens[1].type == TokenType.EQUAL_EQUAL
    assert (tokens[1].line, tokens[1].column) == (1, 3)
    assert tokens[2].type == TokenType.INTEGER
    assert (tokens[2].line, tokens[2].column) == (1, 6)


def test_multiline_token_positions():

    tokens = Lexer("let x = 1\nprint(x)").scan_tokens()

    print_token = next(
        token for token in tokens
        if token.type == TokenType.IDENTIFIER and token.value == "print"
    )

    assert print_token.line == 2
    assert print_token.column == 1

def test_list_tokens():
    source = "[10, 20, 30]"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.LEFT_SQBRACKET, "["),
        (TokenType.INTEGER, "10"),
        (TokenType.COMMA, ","),
        (TokenType.INTEGER, "20"),
        (TokenType.COMMA, ","),
        (TokenType.INTEGER, "30"),
        (TokenType.RIGHT_SQBRACKET, "]")
    ]

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == expected

def test_all_two_character_assignment_operators():
    source = "+= -= *= /= %="
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.PLUS_EQUAL, "+="),
        (TokenType.MINUS_EQUAL, "-="),
        (TokenType.STAR_EQUAL, "*="),
        (TokenType.SLASH_EQUAL, "/="),
        (TokenType.PERCENT_EQUAL, "%=")
    ]

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == expected

def test_comment_skipping():
    source = "let a = 20 @ Defining a variable"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.LET, "let"),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.EQUAL, "="),
        (TokenType.INTEGER, "20"),
    ]

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == expected

def test_single_comment_skipping():
    source = "@ Comment"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    assert tokens == [Token(TokenType.EOF, value="", line=1, column=10)]

def test_double_comments_skipping():
    source = "let a = 20 @ Defining a variable\nprint(a) @ Printing value"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.LET, "let"),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.EQUAL, "="),
        (TokenType.INTEGER, "20"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.IDENTIFIER, "print"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.RIGHT_PAREN, ")"),
    ]

    actual = [(token.type, token.value) for token in tokens[:-1]]

    assert actual == expected

def test_for_tokens_lexing():
    source = "for (let a = 10 ; a > 0 ; a -= 1) {\n print(a) \n}"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.FOR, "for"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.LET, "let"),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.EQUAL, "="),
        (TokenType.INTEGER, "10"),
        (TokenType.SEMICOLON, ";"),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.GREATER, ">"),
        (TokenType.INTEGER, "0"),
        (TokenType.SEMICOLON, ";"),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.MINUS_EQUAL, "-="),
        (TokenType.INTEGER, "1"),
        (TokenType.RIGHT_PAREN, ")"),
        (TokenType.LEFT_BRACE, "{"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.IDENTIFIER, "print"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.IDENTIFIER, "a"),
        (TokenType.RIGHT_PAREN, ")"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.RIGHT_BRACE, "}"),
    ]

    got = [(token.type, token.value) for token in tokens[:-1]]

    assert got == expected

def test_repeat_tokens_lexing():
    source = 'repeat (5) {\n print("Hello!") \n}'
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.REPEAT, "repeat"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.INTEGER, "5"),
        (TokenType.RIGHT_PAREN, ")"),
        (TokenType.LEFT_BRACE, "{"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.IDENTIFIER, "print"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.STRING, "Hello!"),
        (TokenType.RIGHT_PAREN, ")"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.RIGHT_BRACE, "}"),
    ]

    got = [(token.type, token.value) for token in tokens[:-1]]

    assert got == expected

def test_function_tokens_lexing():
    source = 'function return_item(item) {\n return item \n}'
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.FUNCTION, "function"),
        (TokenType.IDENTIFIER, "return_item"),
        (TokenType.LEFT_PAREN, "("),
        (TokenType.IDENTIFIER, "item"),
        (TokenType.RIGHT_PAREN, ")"),
        (TokenType.LEFT_BRACE, "{"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.RETURN, "return"),
        (TokenType.IDENTIFIER, "item"),
        (TokenType.NEWLINE, "\n"),
        (TokenType.RIGHT_BRACE, "}")
    ]

    got = [(token.type, token.value) for token in tokens[:-1]]

    assert got == expected

def test_lexing_type_conversion_tokens():
    source = 'int string boolean float'
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.IDENTIFIER, "int"),
        (TokenType.IDENTIFIER, "string"),
        (TokenType.IDENTIFIER, "boolean"),
        (TokenType.IDENTIFIER, "float"),
    ]

    got = [(token.type, token.value) for token in tokens[:-1]]
    assert got == expected

def test_lexint_unit_token():
    source = "let u = unit"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.LET, "let"),
        (TokenType.IDENTIFIER, "u"),
        (TokenType.EQUAL, "="),
        (TokenType.UNIT, "unit"),
    ]

    got = [(token.type, token.value) for token in tokens[:-1]]
    assert got == expected

def test_color_lexing():
    source = "let u: int = 23"
    lexer = Lexer(source)
    tokens = lexer.scan_tokens()

    expected = [
        (TokenType.LET, "let"),
        (TokenType.IDENTIFIER, "u"),
        (TokenType.COLON, ":"),
        (TokenType.IDENTIFIER, "int"),
        (TokenType.EQUAL, "="),
        (TokenType.INTEGER, "23")
    ]

    got = [(token.type, token.value) for token in tokens[:-1]]
    assert got == expected