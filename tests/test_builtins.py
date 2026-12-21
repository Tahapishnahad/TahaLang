# test_builtins.py

import types

import pytest

from taha_builtins import (
    Builtin,
    BuiltinRegistry,
    builtin_print,
    builtin_int,
    builtin_string,
    builtin_float
)
from ast_nodes import SourceLocation
from errors import TahaRuntimeError


LOC = SourceLocation(1, 1)

def test_builtin():
    builtin = Builtin(
        name="print",
        function=builtin_print,
        args_count=1
    )

    assert isinstance(builtin, Builtin)
    assert isinstance(builtin.name, str)
    assert isinstance(builtin.function, types.FunctionType)
    assert isinstance(builtin.args_count, int)

    assert builtin.name == "print"
    assert builtin.args_count == 1
    assert builtin.function.__name__ == "builtin_print"


def test_register():
    builtins = BuiltinRegistry()
    builtin = Builtin(
        name="print",
        function=print,
        args_count=1
    )

    builtins.register(
        builtin=builtin
    )

    assert "print" in builtins.functions
    assert builtin in builtins.functions.values()

    builtin = Builtin(
        name="len",
        function=len,
        args_count=1
    )

    builtins.register(builtin)

    assert "len" in builtins.functions
    assert builtin in builtins.functions.values()

    builtin = Builtin(
        name="filter",
        function=filter,
        args_count=2
    )

    builtins.register(builtin=builtin)

    assert "filter" in builtins.functions
    assert builtin in builtins.functions.values()

def test_exists():
    builtins = BuiltinRegistry()
    builtins.register(Builtin("print", print, 1))
    builtins.register(Builtin("any", any, 1))

    assert builtins.exists("print")
    assert builtins.exists("any")
    assert not builtins.exists("filter")

def test_get():
    builtins = BuiltinRegistry()
    builtins.register(Builtin("print", print, 1))
    builtins.register(Builtin("any", any, 1))
    builtins.register(Builtin("filter", filter, 1))
    builtins.register(Builtin("abs", abs, 1))
    builtins.register(Builtin("slice", slice, 3))

    assert builtins.get("print", LOC) == Builtin("print", print, 1)
    assert builtins.get("any", LOC) == Builtin("any", any, 1)
    assert builtins.get("filter", LOC) == Builtin("filter", filter, 1)
    assert builtins.get("abs", LOC) == Builtin("abs", abs, 1)
    assert builtins.get("slice", LOC) == Builtin("slice", slice, 3)

    with pytest.raises(TahaRuntimeError):
        builtins.get("unknown", LOC)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1, 1),
        (0, 0),
        (20, 20),
        (-20, -20),
    ]
)
def test_builtin_int_with_int_value(value, expected):
    assert builtin_int(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.9, 1),
        (0.2, 0),
        (20.233, 20),
        (-20.23, -20),
    ]
)
def test_builtin_int_with_float_value(value, expected):
    assert builtin_int(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1", 1),
        ("0", 0),
        ("20", 20),
        ("-20", -20)
    ]
)
def test_builtin_int_with_string_value(value, expected):
    assert builtin_int(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (True, 1),
        (False, 0)
    ]
)
def test_builtin_int_with_boolean_value(value, expected):
    assert builtin_int(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "error_msg"),
    [
        (
            [1, 2, 3], 
            "TahaRuntimeError at line 1, column 1: Can not convert list into int. allowed: int, float, bool, str"
        ),

        (
            {1: "1", 2: "2"},
            "TahaRuntimeError at line 1, column 1: Can not convert dict into int. allowed: int, float, bool, str"
        ),

        (
            (1, 2),
            "TahaRuntimeError at line 1, column 1: Can not convert tuple into int. allowed: int, float, bool, str"
        ),

        (
            "1.0",
            "TahaRuntimeError at line 1, column 1: Can not convert '1.0' string into int value because of invalid data"
        ),

        (
            "H",
            "TahaRuntimeError at line 1, column 1: Can not convert 'H' string into int value because of invalid data"
        ),
        
    ]
)
def test_builtin_int_errors(value, error_msg):
    with pytest.raises(TahaRuntimeError) as exc:
        builtin_int(value=value, location=LOC)

    assert str(exc.value) == error_msg

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1, "1"),
        (0, "0"),
        (20, "20"),
        (-20, "-20"),
    ]
)
def test_builtin_string_with_int_value(value, expected):
    assert builtin_string(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.9, "1.9"),
        (0.2, "0.2"),
        (20.233, "20.233"),
        (-20.23, "-20.23"),
    ]
)
def test_builtin_string_with_float_value(value, expected):
    assert builtin_string(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1", "1"),
        ("0", "0"),
        ("20", "20"),
        ("-20", "-20")
    ]
)
def test_builtin_string_with_string_value(value, expected):
    assert builtin_string(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (True, "True"),
        (False, "False")
    ]
)
def test_builtin_string_with_boolean_value(value, expected):
    assert builtin_string(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "error_msg"),
    [
        (
            [1, 2, 3], 
            "TahaRuntimeError at line 1, column 1: Can not convert list into str. allowed: int, float, bool, str"
        ),

        (
            {1: "1", 2: "2"},
            "TahaRuntimeError at line 1, column 1: Can not convert dict into str. allowed: int, float, bool, str"
        ),

        (
            (1, 2),
            "TahaRuntimeError at line 1, column 1: Can not convert tuple into str. allowed: int, float, bool, str"
        )
        
    ]
)
def test_builtin_string_errors(value, error_msg):
    with pytest.raises(TahaRuntimeError) as exc:
        builtin_string(value=value, location=LOC)

    assert str(exc.value) == error_msg

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1, 1.0),
        (0, 0.0),
        (20, 20.0),
        (-20, -20.0),
    ]
)
def test_builtin_float_with_int_value(value, expected):
    assert builtin_float(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.9, 1.9),
        (0.2, 0.2),
        (20.233, 20.233),
        (-20.23, -20.23),
    ]
)
def test_builtin_float_with_float_value(value, expected):
    assert builtin_float(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1.0", 1.0),
        ("0.0", 0.0),
        ("20.0", 20.0),
        ("-20.0", -20.0)
    ]
)
def test_builtin_float_with_string_value(value, expected):
    assert builtin_float(value=value, location=LOC) == expected

@pytest.mark.parametrize(
    ("value", "error_msg"),
    [
        (
            [1, 2, 3], 
            "TahaRuntimeError at line 1, column 1: Can not convert list into float. allowed: int, float, str"
        ),

        (
            {1: "1", 2: "2"},
            "TahaRuntimeError at line 1, column 1: Can not convert dict into float. allowed: int, float, str"
        ),

        (
            (1, 2),
            "TahaRuntimeError at line 1, column 1: Can not convert tuple into float. allowed: int, float, str"
        ),

        (
            "H",
            "TahaRuntimeError at line 1, column 1: Can not convert 'H' string into float value because of invalid data"
        ),
        
    ]
)
def test_builtin_float_errors(value, error_msg):
    with pytest.raises(TahaRuntimeError) as exc:
        builtin_float(value=value, location=LOC)

    assert str(exc.value) == error_msg