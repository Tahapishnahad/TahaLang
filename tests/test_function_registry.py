
import pytest

from function_registry import UserFunctionRegistry
from ast_nodes import (
        FunctionDeclaration,
        SourceLocation,
        Parameter,
        BlockStatement,
        Statement,
        Expression,
        ReturnStatement,
        NumberLiteral,
        BinaryExpression,
        Identifier
    )
from errors import TahaRuntimeError
from tokens import TokenType

# Helpers
def location(line: int=1, column: int=1) -> SourceLocation:
    return SourceLocation(line, column)

def user_registry() -> UserFunctionRegistry:
    return UserFunctionRegistry()

def function(
        name: str, 
        parameters: list[Parameter],
        body: BlockStatement
    ) -> FunctionDeclaration:

    return FunctionDeclaration(
        name=name,
        parameters=parameters,
        body=body,
        location=location()
    )

def parameter(name: str) -> Parameter:
    return Parameter(name=name, location=location())

def block(statements: list[Statement]) -> BlockStatement:
    return BlockStatement(statements=statements, location=location())

def return_statement(expression: Expression|None) -> ReturnStatement:
    return ReturnStatement(value=expression, location=location())

def number(value: int) -> NumberLiteral:
    return NumberLiteral(value=value, location=location())

def binary(
        left: Expression, 
        operator: TokenType, 
        right: Expression
    ) -> BinaryExpression:

    return BinaryExpression(
        left=left,
        operator=operator,
        right=right,
        location=location()
    )

def identifier(name: str) -> Identifier:
    return Identifier(name=name, location=location())

# Ready Functions
def add_function() -> FunctionDeclaration:
    return function(
        name="add",
        parameters=[
            parameter("num1"),
            parameter("num2")
        ],
        body=block(
            statements=[
                return_statement(
                    expression=binary(
                        left=identifier("num1"),
                        operator=TokenType.PLUS,
                        right=identifier("num2")
                    )
                )
            ]
        )
    )

def sqrt_function() -> FunctionDeclaration:
    return function(
        name="sqrt",
        parameters=[
            parameter("num")
        ],
        body=block(
            statements=[
                return_statement(
                    expression=binary(
                        left=identifier("num"),
                        operator=TokenType.STAR,
                        right=identifier("num")
                    )
                )
            ]
        )
    )

# Unit Tests

def test_init():
    reg = user_registry()

    assert isinstance(reg.functions, dict)
    assert reg.functions == {}

def test_register():
    reg = user_registry()
    function_statement = add_function()

    reg.register(function=function_statement)

    assert len(reg.functions) == 1
    assert reg.get(name="add", location=location()) is function_statement
    assert reg.exists("add")

def test_register_raises_with_defined_names():
    reg = user_registry()
    function_statement = sqrt_function()
    reg.register(function_statement)

    with pytest.raises(TahaRuntimeError) as exc:
        reg.register(function_statement)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: 'sqrt' is already defined."

def test_get():
    reg = user_registry()
    function = add_function()
    reg.register(function)

    assert reg.get("add", location()) is function

def test_get_raises_with_undefined_function():
    reg = user_registry()
    # Didn't register

    with pytest.raises(TahaRuntimeError) as exc:
        reg.get("sqrt", location())

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: 'sqrt' is not defined yet."

def test_exists_with_existing_function():
    reg = user_registry()
    function = add_function()

    reg.register(function)

    assert reg.exists("add")

def test_exists_with_non_existing_function():
    reg = user_registry()

    assert not reg.exists("add")

def test_registry_handles_multiple_functions():
    reg = user_registry()
    add = add_function()
    sqrt = sqrt_function()

    reg.register(add)
    reg.register(sqrt)

    assert reg.get("add", location()) is add
    assert reg.get("sqrt", location()) is sqrt
    
    assert reg.exists("add")
    assert reg.exists("sqrt")