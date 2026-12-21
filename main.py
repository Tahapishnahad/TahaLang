# main.py

import argparse
import sys
from pathlib import Path

from lexer import Lexer
from parser import Parser
from interpreter import Interpreter, Environment
from errors import TahaLangError
from diagnostics import SourceFile, ErrorRenderer
from taha_builtins import (
    Builtin,
    BuiltinRegistry,
    builtin_print,
    builtin_len,
    block_print,
    builtin_int,
    builtin_string,
    builtin_float
)

BUILTINS = [
    Builtin(name="print", function=builtin_print, args_count=1),
    Builtin(name="len", function=builtin_len, args_count=1),
    Builtin(name="block_print", function=block_print, args_count=1),
    Builtin(name="int", function=builtin_int, args_count=1),
    Builtin(name="string", function=builtin_string, args_count=1),
    Builtin(name="float", function=builtin_float, args_count=1)
]


def main():
    arg_parser = argparse.ArgumentParser(description="TahaLang Interpreter")

    arg_parser.add_argument("file", help="Path to the TahaLang source file")

    args = arg_parser.parse_args()
    file_path = Path(args.file)

    if validate_file_suffix(file_path):
        try:
            source = file_path.read_text(encoding="utf-8")
            source_file = SourceFile(name=args.file, content=source)

        except UnicodeDecodeError:
            print("File is not valid UTF-8.", file=sys.stderr)
            sys.exit(1)

        except OSError as e:
            print(f"File error: {e}", file=sys.stderr)
            sys.exit(1)

        else:
            try:
                run_source(source_file.content)
            except TahaLangError as e:
                print(
                    ErrorRenderer(error=e, file=source_file).render(),
                    file=sys.stderr,
                )
                sys.exit(1)
    else:
        print(
            "Invalid file name. file suffix should be '.taha' for Tahalang sources.",
            file=sys.stderr,
        )
        sys.exit(1)


def validate_file_suffix(file_path: Path) -> bool:
    return file_path.suffix == ".taha"


def run_source(source: str):
    lexer = Lexer(source=source)
    syntax_parser = Parser(lexer.scan_tokens())

    env = Environment()
    builtin_registry = create_builtin_registry()
    interpreter = Interpreter(env, builtins=builtin_registry)

    interpreter.execute_program(syntax_parser.parse(), env)


def create_builtin_registry() -> BuiltinRegistry:
    reg = BuiltinRegistry()
    for builtin in BUILTINS:
        reg.register(builtin)


    return reg


if __name__ == "__main__":
    main()
