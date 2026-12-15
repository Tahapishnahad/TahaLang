#tokens.py

from enum import Enum
from dataclasses import dataclass

class TokenType(Enum):
    EOF = "EOF"
    NEWLINE = "NEWLINE"

    LET = "LET"
    IF = "IF"
    ELSE = "ELSE"
    TRUE = "TRUE"
    FALSE = "FALSE"
    WHILE = "WHILE"
    FOR = "FOR"
    REPEAT = "REPEAT"
    FUNCTION = "FUNCTION"
    RETURN = "RETURN"
    UNIT = "UNIT"

    IDENTIFIER = "IDENTIFIER"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    STRING = "STRING"

    PLUS = "PLUS" # +
    MINUS = "MINUS" # -
    STAR = "STAR" # *
    SLASH = "SLASH" # /
    PERCENT = "PERCENT" # %
    BANG = "BANG" # !

    EQUAL_EQUAL = "EQUAL_EQUAL" # ==
    BANG_EQUAL = "BANG_EQUAL" # !=
    LESS = "LESS" # <
    LESS_EQUAL = "LESS_EQUAL" # <=
    GREATER = "GREATER" # >
    GREATER_EQUAL = "GREATER_EQUAL" # >=

    EQUAL = "EQUAL" # =
    PLUS_EQUAL = "PLUS_EQUAL" # +=
    MINUS_EQUAL = "MINUS_EQUAL" # -=
    STAR_EQUAL = "STAR_EQUAL" # *=
    SLASH_EQUAL = "SLASH_EQUAL" # /=
    PERCENT_EQUAL = "PERCENT_EQUAL" # %=
    
    LEFT_PAREN = "LEFT_PAREN" # (
    RIGHT_PAREN = "RIGHT_PAREN" # )
    LEFT_BRACE = "LEFT_BRACE" # {
    RIGHT_BRACE = "RIGHT_BRACE" # }
    LEFT_SQBRACKET = "LEFT_SQBRACKET" # [
    RIGHT_SQBRACKET = "RIGHT_SQBRACKET" # ]

    COMMA = "COMMA" # ,
    SEMICOLON = "SEMICOLON" # ;
    COLON = "COLON" # :

@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int
