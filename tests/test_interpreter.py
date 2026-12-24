# test_interpreter.py

import pytest
import pyfiglet

from types import SimpleNamespace
from interpreter import Interpreter, Environment
from errors import TahaRuntimeError
from ast_nodes import *
from tokens import TokenType
from main import create_builtin_registry
from taha_builtins import(
    Builtin,
    BuiltinRegistry,
    builtin_int,
    builtin_string,
    builtin_float,
    builtin_print,
    builtin_len,
    block_print
)


# --------- Test Environment -----------
def test_define():
    env = Environment()
    num =  NumberLiteral(
        value=3,
        location=SourceLocation(3, 7)
    )

    env.define(
        name="num", 
        value=num,
        source_location=num.location
    )

    assert isinstance(env.variables["num"], NumberLiteral)
    assert env.variables["num"].value == 3

    env = Environment()
    string =  StringLiteral(
        value="Taha",
        location=SourceLocation(4, 16)
    )

    env.define(
        name="name", 
        value=string,
        source_location=string.location
    )

    assert isinstance(env.variables["name"], StringLiteral)
    assert env.variables["name"].value == "Taha"

def test_define_in_parent():
    temp_location = SourceLocation(1, 1)

    env_parent = Environment()
    env_parent.define(
        "num",
        2,
        temp_location
    )

    env = Environment(env_parent)
    env.define(
        "num",
        4,
        temp_location
    )

    assert env_parent.get("num", temp_location) == 2
    assert env.get("num", temp_location) == 4
    assert env.get("num", temp_location) != env_parent.get("num", temp_location)

def test_define_raises_error():

    env = Environment()
    num =  NumberLiteral(
        value=3,
        location=SourceLocation(3, 7)
    )

    env.define(
        name="num", 
        value=num,
        source_location=num.location
    )
    
    with pytest.raises(TahaRuntimeError):
        env.define(
        name="num", 
        value=9,
        source_location=SourceLocation(34, 5)
    )

def test_get():
    env = Environment()
    num =  NumberLiteral(
        value=3,
        location=SourceLocation(3, 7)
    )

    env.define(
        name="num",
        value=num,
        source_location=num.location
    )

    assert env.get("num", num.location) == num

    env = Environment()
    string =  StringLiteral(
        value="Taha",
        location=SourceLocation(4, 16)
    )

    env.define(
        name="name", 
        value=string,
        source_location=string.location
    )

    assert env.get("name", string.location) == string

def test_get_raises_error():
    env = Environment()

    with pytest.raises(TahaRuntimeError):
        env.get("undefined", SourceLocation(100, 100))

def test_get_with_parent():
    temp_location = SourceLocation(1, 1)
    
    env_parent = Environment()
    env_parent.define(
        "num",
        2,
        temp_location
    )
    
    env = Environment(env_parent)

    assert env.get("num", temp_location) == 2

    with pytest.raises(TahaRuntimeError):
        env.get("undefined", temp_location)

def test_exists():
    env = Environment()
    num =  NumberLiteral(
        value=3,
        location=SourceLocation(3, 7)
    )

    env.define(
        name="num",
        value=num,
        source_location=num.location
    )

    assert not env.exists("undefined")
    assert env.exists("num")

    env = Environment()
    string =  StringLiteral(
        value="Taha",
        location=SourceLocation(4, 16)
    )

    env.define(
        name="name", 
        value=string,
        source_location=string.location
    )

    assert not env.exists("undefined")
    assert env.exists("name")

def test_exists_with_parent():
    temp_location = SourceLocation(1, 1)
    
    env_parent = Environment()
    env_parent.define(
        "num",
        2,
        temp_location
    )
    
    env = Environment(env_parent)

    assert env.exists("num")
    assert not env.exists("undefined")

def test_assign():
    env = Environment()
    env.define(
        name="age",
        value=7,
        source_location=LOC
    )
    env.assign(
        name="age",
        value=9,
        location=LOC
    )

    assert env.exists("age")
    assert env.get("age", LOC) == 9

def test_chained_assignments():
    env = Environment()
    env.define(
        name="age",
        value=7,
        source_location=LOC
    )

    env.assign(
        name="age",
        value=9,
        location=LOC
    )

    env.assign(
        name="age",
        value=11,
        location=LOC
    )
    
    assert env.exists("age")
    assert env.get("age", LOC) == 11

def test_assign_raises_error_in_unexpected_case():
    env = Environment()

    with pytest.raises(TahaRuntimeError):
        env.assign(
            name="undefined",
            value=10,
            location=LOC
        )

def test_assign_with_nested_envs():
    env = Environment()
    env.define(
        name="x",
        value=9,
        source_location=LOC
    )

    child = Environment(env)

    child.assign(
        name="x",
        value=10,
        location=LOC
    )

    assert env.get("x", LOC) == 10

def test_assign_with_nested_envs_with_existing_variable_in_both():
    env = Environment()
    env.define(
        name="x",
        value=10,
        source_location=LOC
    )

    child = Environment(env)
    child.define(
        name="x",
        value=20,
        source_location=LOC
    )

    child.assign(
        name="x",
        value=30,
        location=LOC
    )

    assert env.get("x", LOC) == 10
    assert child.get("x", LOC) == 30

# -------------------------
# Helpers
# -------------------------

def make_node(cls, **kwargs):
    node = cls.__new__(cls)

    for key, value in kwargs.items():
        setattr(node, key, value)

    return node


def make_location(line=1, column=1):
    return SimpleNamespace(line=line, column=column)


def number(value):
    return make_node(
        NumberLiteral,
        value=value,
        location=make_location()
    )


def string(value):
    return make_node(
        StringLiteral,
        value=value,
        location=make_location()
    )


def boolean(value):
    return make_node(
        BooleanLiteral,
        value=value,
        location=make_location()
    )


def identifier(name):
    return make_node(
        Identifier,
        name=name,
        location=make_location()
    )


def binary(left, operator, right):
    return make_node(
        BinaryExpression,
        left=left,
        operator=operator,
        right=right,
        location=make_location()
    )


def unary(operator, operand):
    return make_node(
        UnaryExpression,
        operator=operator,
        operand=operand,
        location=make_location()
    )

def list(elements):
    return make_node(
        ListExpression,
        elements=elements,
        location=make_location()
    )

def index(object, index):
    return make_node(
        IndexExpression,
        object=object,
        index=index,
        location=make_location()
    )

def call(callee, arguments):
    return make_node(
        CallExpression,
        callee=callee,
        arguments=arguments,
        location=make_location()
    )

def assign_statement(name, value, env):
    return make_node(
        AssignmentStatement,
        name=name,
        value=value,
        location=make_location()
    )

def while_statement(condition, body):
    return make_node(
        WhileStatement,
        condition=condition,
        body=body,
        location=make_location()
    )

def compound_assign_statement(name, value, operator):
    return make_node(
        CompoundAssignmentStatement,
        name=name,
        value=value,
        operator=operator,
        location=make_location()
    )

def block_statement(statements):
    return make_node(
        BlockStatement,
        statements=statements,
        location=make_location()
    )

def if_statement(condition, then_branch, else_branch):
    return make_node(
        IfStatement,
        condition=condition,
        then_branch=then_branch,
        else_branch=else_branch,
        location=make_location()
    )

def for_statement(init, condition, update, body):
    return make_node(
        ForStatement,
        init=init,
        condition=condition,
        update=update,
        body=body,
        location=make_location()
    )

def repeat_statement(times, body):
    return make_node(
        RepeatStatement,
        times=times,
        body=body,
        location=make_location()
    )

def parameter(name):
    return make_node(
        Parameter,
        name=name,
        location=make_location()
    )

def function_declaration(name, parameters, body):
    return make_node(
        FunctionDeclaration,
        name=name,
        parameters=parameters,
        body=body,
        location=make_location()
    )

def return_statement(value):
    return make_node(
        ReturnStatement,
        value=value,
        location=make_location()
    )

def unit():
    return make_node(
        UnitLiteral,
        location=make_location()
    )

@pytest.fixture
def env():
    return Environment()

@pytest.fixture
def builtins():
    return create_builtin_registry()

@pytest.fixture
def interpreter(env, builtins):
    return Interpreter(env, builtins)


# -------------------------
# Literal Tests
# -------------------------

@pytest.mark.parametrize(
    "expr, expected",
    [
        (number(10), 10),
        (number(3.5), 3.5),
        (string("Hello"), "Hello"),
        (boolean(True), True),
        (boolean(False), False),
        (list(elements=[number(1), number(2), number(3)]), [1, 2, 3]),
        (list(elements=[]), []),
        (list(elements=[binary(left=number(4), operator=TokenType.PLUS, right=number(6)), number(2), number(3)]), [10, 2, 3]),
        (list(elements=[string("Taha"), boolean(True), number(7), number(9.9)]), ["Taha", True, 7, 9.9])
    ]
)
def test_literal_evaluation(interpreter, expr, expected, env):
    assert interpreter.execute_expression(expr, env) == expected

# -------------------------
# PLUS
# -------------------------

@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(5), number(3), 8),
        (number(5), number(2.5), 7.5),
        (string("Hello "), string("World"), "Hello World"),
    ]
)
def test_plus(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.PLUS, right)

    assert interpreter.execute_expression(expr, env) == expected


def test_plus_invalid_types(interpreter, env):
    expr = binary(number(5), TokenType.PLUS, string("5"))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


# -------------------------
# MINUS
# -------------------------

@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(10), number(3), 7),
        (number(5), number(2.5), 2.5),
        (number(-5), number(3), -8),
    ]
)
def test_minus(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.MINUS, right)

    assert interpreter.execute_expression(expr, env) == expected


def test_minus_invalid_types(interpreter, env):
    expr = binary(string("10"), TokenType.MINUS, number(5))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


# -------------------------
# STAR
# -------------------------

@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(5), number(3), 15),
        (number(2.5), number(2), 5.0),
        (number(-4), number(3), -12),
    ]
)
def test_star(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.STAR, right)

    assert interpreter.execute_expression(expr, env) == expected


def test_star_invalid_types(interpreter, env):
    expr = binary(boolean(True), TokenType.STAR, number(5))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


# -------------------------
# SLASH
# -------------------------

@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(10), number(2), 5.0),
        (number(7), number(2), 3.5),
        (number(-10), number(2), -5.0),
    ]
)
def test_slash(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.SLASH, right)

    assert interpreter.execute_expression(expr, env) == expected


def test_slash_by_zero(interpreter, env):
    expr = binary(number(10), TokenType.SLASH, number(0))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


def test_slash_invalid_types(interpreter, env):
    expr = binary(number(10), TokenType.SLASH, boolean(False))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


# -------------------------
# PERCENT
# -------------------------

@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(10), number(3), 1),
        (number(10.5), number(3), 1.5),
        (number(20), number(5), 0),
        (number(-10), number(3), 2),
    ]
)
def test_percent(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.PERCENT, right)

    assert interpreter.execute_expression(expr, env) == expected


def test_percent_by_zero(interpreter, env):
    expr = binary(number(10), TokenType.PERCENT, number(0))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


def test_percent_invalid_types(interpreter, env):
    expr = binary(number(10), TokenType.PERCENT, string("3"))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


# -------------------------
# EQUAL_EQUAL and BANG_EQUAL
# -------------------------

@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(5), number(5), True),
        (number(5), number(3), False),
        (number(5), number(5.0), True),
        (number(5), string("5"), False),
        (boolean(True), boolean(True), True),
        (boolean(True), boolean(False), False),
        (boolean(True), number(1), False),
        (string("Hello"), string("Hello"), True),
        (string("Hello"), string("World"), False),
        (list(elements=[binary(number(10), operator=TokenType.PLUS, right=number(8)), number(99)]), list(elements=[number(18), number(99)]), True)
    ]
)
def test_equal_equal(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.EQUAL_EQUAL, right)

    assert interpreter.execute_expression(expr, env) is expected


@pytest.mark.parametrize(
    "left, right, expected",
    [
        (number(5), number(3), True),
        (number(5), number(5.0), False),
        (boolean(True), number(1), True),
        (boolean(True), boolean(True), False),
        (string("Hello"), string("World"), True),
    ]
)
def test_bang_equal(interpreter, left, right, expected, env):
    expr = binary(left, TokenType.BANG_EQUAL, right)

    assert interpreter.execute_expression(expr, env) is expected


# -------------------------
# Relational Operators
# -------------------------

@pytest.mark.parametrize(
    "operator, left, right, expected",
    [
        (TokenType.LESS, number(3), number(5), True),
        (TokenType.LESS, number(5), number(3), False),

        (TokenType.GREATER, number(5), number(3), True),
        (TokenType.GREATER, number(3), number(5), False),

        (TokenType.LESS_EQUAL, number(3), number(3), True),
        (TokenType.LESS_EQUAL, number(4), number(3), False),

        (TokenType.GREATER_EQUAL, number(3), number(3), True),
        (TokenType.GREATER_EQUAL, number(2), number(3), False),

        (TokenType.LESS, string("apple"), string("banana"), True),
        (TokenType.GREATER, string("banana"), string("apple"), True),
    ]
)
def test_relational_operators(
    interpreter, operator, left, right, expected
, env):
    expr = binary(left, operator, right)

    assert interpreter.execute_expression(expr, env) is expected


@pytest.mark.parametrize(
    "operator",
    [
        TokenType.LESS,
        TokenType.GREATER,
        TokenType.LESS_EQUAL,
        TokenType.GREATER_EQUAL,
    ]
)
def test_relational_operators_invalid_types(interpreter, operator, env):
    expr = binary(number(5), operator, string("5"))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


# -------------------------
# Unary Operators
# -------------------------

@pytest.mark.parametrize(
    "operand, expected",
    [
        (number(5), -5),
        (number(-10), 10),
        (number(2.5), -2.5),
    ]
)
def test_unary_minus(interpreter, operand, expected, env):
    expr = unary(TokenType.MINUS, operand)

    assert interpreter.execute_expression(expr, env) == expected


def test_unary_minus_invalid_type(interpreter, env):
    expr = unary(TokenType.MINUS, string("Hello"))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


@pytest.mark.parametrize(
    "operand, expected",
    [
        (boolean(True), False),
        (boolean(False), True),
    ]
)
def test_unary_bang(interpreter, operand, expected, env):
    expr = unary(TokenType.BANG, operand)

    assert interpreter.execute_expression(expr, env) is expected


def test_unary_bang_invalid_type(interpreter, env):
    expr = unary(TokenType.BANG, number(5))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)


LOC = SourceLocation(line=1, column=1)

def print_statement(expression):
    return CallStatement(
        call=CallExpression(
            callee=Identifier("print", make_location()),
            arguments=[expression],
            location=make_location()
        )
    )

def block_print_statement(expression):
    return CallStatement(
        CallExpression(
            callee=Identifier("block_print", make_location()),
            arguments=[expression],
            location=make_location()
        )
    )


# -------------------------
# LetStatement
# -------------------------

def test_let_statement_defines_variable(interpreter, env):
    statement = LetStatement(
        name="x",
        value=NumberLiteral(10, LOC),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 10


def test_let_statement_evaluates_expression(interpreter, env):
    statement = LetStatement(
        name="x",
        value=BinaryExpression(
            left=NumberLiteral(5, LOC),
            operator=TokenType.PLUS,
            right=NumberLiteral(3, LOC),
            location=LOC
        ),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 8


def test_let_statement_can_use_existing_variable(interpreter, env):
    env.define("x", 10, LOC)

    statement = LetStatement(
        name="y",
        value=Identifier("x", LOC),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert env.get("y", LOC) == 10


# -------------------------
# PrintStatement
# -------------------------

def test_print_statement(capsys, interpreter, env):
    statement = print_statement(NumberLiteral(42, LOC))

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "42\n"


def test_print_statement_prints_identifier(capsys, interpreter, env):
    env.define("x", 25, LOC)

    statement = print_statement(
        expression=Identifier("x", LOC)
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "25\n"


# -------------------------
# BlockStatement
# -------------------------

def test_block_statement_executes_all_statements(capsys, interpreter, env):
    block = BlockStatement(
        statements=[
            print_statement(NumberLiteral(10, LOC)),
            print_statement(NumberLiteral(20, LOC))
        ],
        location=LOC
    )

    interpreter.execute_statement(block, env)

    assert capsys.readouterr().out == "10\n20\n"


def test_block_can_access_parent_variables(capsys, interpreter, env):
    env.define("x", 100, LOC)

    block = BlockStatement(
        statements=[
            print_statement(Identifier("x", LOC))
        ],
        location=LOC
    )

    interpreter.execute_statement(block, env)

    assert capsys.readouterr().out == "100\n"


def test_block_variable_does_not_leak(interpreter, env):
    block = BlockStatement(
        statements=[
            LetStatement(
                "x",
                NumberLiteral(10, LOC),
                LOC
            )
        ],
        location=LOC
    )

    interpreter.execute_statement(block, env)

    with pytest.raises(TahaRuntimeError):
        env.get("x", LOC)


def test_block_can_shadow_parent_variable(capsys, interpreter, env):
    env.define("x", 10, LOC)

    block = BlockStatement(
        statements=[
            LetStatement("x", NumberLiteral(20, LOC), LOC),
            print_statement(Identifier("x", LOC))
        ],
        location=LOC
    )

    interpreter.execute_statement(block, env)

    assert capsys.readouterr().out == "20\n"
    assert env.get("x", LOC) == 10


# -------------------------
# IfStatement
# -------------------------

def test_if_true_executes_then_branch(capsys, interpreter, env):
    statement = IfStatement(
        condition=BooleanLiteral(True, LOC),
        then_branch=BlockStatement(
            [print_statement(NumberLiteral(1, LOC))],
            LOC
        ),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "1\n"


def test_if_false_executes_else_branch(capsys, interpreter, env):
    statement = IfStatement(
        condition=BooleanLiteral(False, LOC),
        then_branch=BlockStatement(
            [print_statement(NumberLiteral(1, LOC))],
            LOC
        ),
        location=LOC,
        else_branch=BlockStatement(
            [print_statement(NumberLiteral(2, LOC))],
            LOC
        )
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "2\n"


def test_if_false_without_else_does_nothing(capsys, interpreter, env):
    statement = IfStatement(
        condition=BooleanLiteral(False, LOC),
        then_branch=BlockStatement(
            [print_statement(NumberLiteral(1, LOC))],
            LOC
        ),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == ""


def test_if_rejects_non_boolean_condition(interpreter, env):
    statement = IfStatement(
        condition=NumberLiteral(10, LOC),
        then_branch=BlockStatement([], LOC),
        location=LOC
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_statement(statement, env)


def test_if_branch_has_independent_scope(interpreter, env):
    statement = IfStatement(
        condition=BooleanLiteral(True, LOC),
        then_branch=BlockStatement(
            [
                LetStatement(
                    "x",
                    NumberLiteral(10, LOC),
                    LOC
                )
            ],
            LOC
        ),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    with pytest.raises(TahaRuntimeError):
        env.get("x", LOC)


def test_if_can_read_parent_variables(capsys, interpreter, env):
    env.define("x", 50, LOC)

    statement = IfStatement(
        condition=BooleanLiteral(True, LOC),
        then_branch=BlockStatement(
            [
                print_statement(Identifier("x", LOC))
            ],
            LOC
        ),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "50\n"

# -------------------------
# Program Execution
# -------------------------

def test_execute_program_executes_all_statements(capsys, interpreter, env):
    program = Program(
        statements=[
            print_statement(NumberLiteral(10, LOC)),
            print_statement(NumberLiteral(20, LOC)),
            print_statement(NumberLiteral(30, LOC)),
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "10\n20\n30\n"


def test_execute_program_preserves_statement_order(capsys, interpreter, env):
    program = Program(
        statements=[
            LetStatement("x", NumberLiteral(10, LOC), LOC),
            LetStatement(
                "y",
                BinaryExpression(
                    Identifier("x", LOC),
                    TokenType.PLUS,
                    NumberLiteral(5, LOC),
                    LOC
                ),
                LOC
            ),
            print_statement(Identifier("y", LOC)),
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "15\n"


def test_execute_program_uses_shared_environment(interpreter, env):
    program = Program(
        statements=[
            LetStatement("x", NumberLiteral(100, LOC), LOC),
            LetStatement("y", NumberLiteral(200, LOC), LOC),
        ]
    )

    interpreter.execute_program(program, env)

    assert env.get("x", LOC) == 100
    assert env.get("y", LOC) == 200


def test_execute_program_stops_after_runtime_error(capsys, interpreter, env):
    program = Program(
        statements=[
            print_statement(NumberLiteral(10, LOC)),
            print_statement(Identifier("undefined", LOC)),
            print_statement(NumberLiteral(30, LOC)),
        ]
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "10\n"


def test_execute_empty_program(interpreter, env):
    program = Program(statements=[])

    interpreter.execute_program(program, env)

    assert env.variables == {}

def test_nested_list_directly(interpreter, env):
    expr = list(elements=[
        number(10),
        list(elements=[number(20), number(30)])
    ])

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)

def test_nested_list_through_identifier(interpreter, env):
    env.define(
        name="numbers",
        value=[10, 20],
        source_location=LOC
    )

    expr = list(elements=[
        number(5),
        make_node(
            Identifier,
            name="numbers",
            location=make_location()
        )
    ])

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)

def test_nested_list_through_multiple_identifiers(interpreter, env):
    env.define("a", [10, 20], LOC)
    env.define("b", [30, 40], LOC)

    expr = list(elements=[
        make_node(Identifier, name="a", location=make_location()),
        make_node(Identifier, name="b", location=make_location())
    ])

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)

def test_list_assignment_to_variable(interpreter, env):
    env.define("a", [10, 20], LOC)

    statement = LetStatement(
        name="b",
        value=Identifier("a", LOC),
        location=LOC
    )

    interpreter.execute_statement(statement, env)

    assert env.get("b", LOC) == [10, 20]

# -------------------------
# IndexExpression
# -------------------------

def test_index_list_identifier(interpreter, env):
    env.define(
        name="numbers",
        value=[10, 20, 30],
        source_location=LOC
    )

    expr = index(
        object=make_node(
            Identifier,
            name="numbers",
            location=make_location()
        ),
        index=number(1)
    )

    assert interpreter.execute_expression(expr, env) == 20


def test_index_list_literal(interpreter, env):
    expr = index(
        object=list(elements=[
            number(5),
            number(15),
            number(25)
        ]),
        index=number(2)
    )

    assert interpreter.execute_expression(expr, env) == 25


def test_index_string_literal(interpreter, env):
    expr = index(
        object=string("Taha"),
        index=number(0)
    )

    assert interpreter.execute_expression(expr, env) == "T"

@pytest.mark.parametrize(
    ("expr", "i"),
    [
        (list([1, 2, 3]), unary(operator=TokenType.MINUS, operand=number(2))),
        (list([1, 2, 3]), number(99)),
        (list([]), number(2)),
        (list([1, 2, 3]), string("Invalid Type")),
        (list([1, 2, 3]), number(9.9)),
        (list([1, 2, 3]), boolean(True)),
        (number(232), number(2)),
        (number(9.9), number(2)),
        (boolean(True), number(2))
    ]
)
def test_index_errors(interpreter, expr, i, env):
    expr = index(object=expr, index=i)

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_expression(expr, env)

def test_index_negative_error(interpreter, env):
    expr = index(
        object=list([number(1), number(2), number(3)]),
        index=number(-1)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Iterable's index couldn't be negative. index: -1"

def test_index_out_of_range_error(interpreter, env):
    expr = index(
        object=list([number(1), number(2), number(3)]),
        index=number(10)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Iterable's max index is 2, got: 10"

def test_index_empty_list_error(interpreter, env):
    expr = index(
        object=list([]),
        index=number(1)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Cannot access an index because the iterable is empty."

def test_index_invalid_object_error(interpreter, env):
    expr = index(
        object=number(80),
        index=number(1)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Invalid object for index expression, expected iterable got int"

def test_index_float_error(interpreter, env):
    expr = index(
        object=list([number(1), number(2), number(3)]),
        index=number(1.1)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Iterable's index must be int. got: 1.1"

def test_index_boolean_error(interpreter, env):
    expr = index(
        object=list([number(1), number(2), number(3)]),
        index=boolean(True)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Iterable's index must be int. got: True"

def test_index_string_valid(interpreter, env):
    expr = index(
        object=string("Taha"),
        index=number(1)
    )

    assert interpreter.execute_expression(expr, env) == "a"

def test_index_string_out_of_range(interpreter, env):
    expr = index(
        object=string("Taha"),
        index=number(10)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert "max index is 3" in str(exc.value)

def test_index_empty_string(interpreter, env):
    expr = index(
        object=string(""),
        index=number(0)
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_expression(expr, env)

    assert "Cannot access an index because the iterable is empty." in str(exc.value)

# -------------------------
# Function Call
# -------------------------

def test_execute_call_expression(interpreter, env):
    expr = CallExpression(
        callee=Identifier("len", LOC),
        arguments=[list([number(1), number(2), number(3)])],
        location=LOC
    )

    assert interpreter.execute_call_expression(expr, env) == 3


def test_len_string(interpreter, env):
    expr = CallExpression(
        callee=Identifier("len", LOC),
        arguments=[string("Taha")],
        location=LOC
    )

    assert interpreter.execute_call_expression(expr, env) == 4


def test_len_empty_list(interpreter, env):
    expr = CallExpression(
        callee=Identifier("len", LOC),
        arguments=[list([])],
        location=LOC
    )

    assert interpreter.execute_call_expression(expr, env) == 0


def test_len_empty_string(interpreter, env):
    expr = CallExpression(
        callee=Identifier("len", LOC),
        arguments=[string("")],
        location=LOC
    )

    assert interpreter.execute_call_expression(expr, env) == 0


def test_len_invalid_type(interpreter, env):
    expr = CallExpression(
        callee=Identifier("len", LOC),
        arguments=[number(10)],
        location=LOC
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_call_expression(expr, env)


def test_unknown_function(interpreter, env):
    expr = CallExpression(
        callee=Identifier("unknown_function", LOC),
        arguments=[number(10)],
        location=LOC
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_call_expression(expr, env)


def test_invalid_function_callee(interpreter, env):
    expr = CallExpression(
        callee=number(2),
        arguments=[number(10)],
        location=LOC
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_call_expression(expr, env)


def test_invalid_function_argument_count(interpreter, env):
    expr = CallExpression(
        callee=Identifier("len", LOC),
        arguments=[],
        location=LOC
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_call_expression(expr, env)


def test_call_statement(capsys, interpreter, env):
    statement = print_statement(NumberLiteral(42, LOC))

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "42\n"


def test_call_statement_with_identifier(capsys, interpreter, env):
    env.define("x", 25, LOC)

    statement = print_statement(Identifier("x", LOC))

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "25\n"

def test_assignment_statement(interpreter, env: Environment):
    env.define(
        "x", 92, LOC
    )

    statement = assign_statement(
        name="x",
        value=number(100),
        env=env
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 100

def test_assignment_statement_with_binary_assign_value(interpreter, env: Environment):
    env.define(
        "x", 92, LOC
    )

    statement = assign_statement(
        name="x",
        value=binary(number(10), TokenType.PLUS, number(30)),
        env=env
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 40

def test_assignment_statement_from_child_env_to_parent(interpreter, env: Environment):
    env.define(
        "x", 92, LOC
    )

    child = Environment(env)

    statement = assign_statement(
        name="x",
        value=number(100),
        env=child
    )

    interpreter.execute_statement(statement, child)

    assert env.get("x", LOC) == 100

def test_assignment_statement_with_undefined_variable(interpreter, env: Environment):
    env.define(
        "x", 92, LOC
    )

    statement = assign_statement(
        name="undefined",
        value=number(100),
        env=env
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert exc.value.message == "Undefined variable 'undefined' for assigning value."

def test_assignment_statement_with_invalid_type(interpreter, env: Environment):
    env.define(
        "x", 92, LOC
    )

    statement = assign_statement(
        name="x",
        value=string("Invalid Type"),
        env=env
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert exc.value.message == "Can't assign str to int."
    assert env.get("x", LOC) == 92

def test_assignment_statement_from_child_environment(interpreter, env: Environment):
    env.define(
        "x", 92, LOC
    )

    child = Environment(env)

    child.define(
        "x", 50, LOC
    )

    statement = assign_statement(
        name="x",
        value=number(100),
        env=child
    )

    interpreter.execute_statement(statement, child)

    assert env.get("x", LOC) == 92
    assert child.get("x", LOC) == 100

# -------------------------
# CompoundAssignmentStatement
# -------------------------

def test_compound_assignment_plus(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PLUS_EQUAL,
        value=number(5),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 15


def test_compound_assignment_minus(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.MINUS_EQUAL,
        value=number(5),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 5


def test_compound_assignment_multiply(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.STAR_EQUAL,
        value=number(3),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 30


def test_compound_assignment_divide(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.SLASH_EQUAL,
        value=number(2),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 5.0


def test_compound_assignment_modulo(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PERCENT_EQUAL,
        value=number(3),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 1


def test_compound_assignment_plus_binary_expression(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PLUS_EQUAL,
        value=binary(
            left=number(2),
            operator=TokenType.STAR,
            right=number(3)
        ),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 16


def test_compound_assignment_minus_binary_expression(interpreter, env):
    env.define(name="x", value=20, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.MINUS_EQUAL,
        value=binary(
            left=number(10),
            operator=TokenType.SLASH,
            right=number(2)
        ),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 15.0


def test_compound_assignment_multiply_binary_expression(interpreter, env):
    env.define(name="x", value=4, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.STAR_EQUAL,
        value=binary(
            left=number(2),
            operator=TokenType.PLUS,
            right=number(3)
        ),
        location=make_location()
    )

    interpreter.execute_statement(statement, env)

    assert env.get("x", LOC) == 20

def test_compound_assignment_updates_parent_variable(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    child_env = Environment(parent=env)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PLUS_EQUAL,
        value=number(5),
        location=make_location()
    )

    interpreter.execute_statement(statement, child_env)

    assert env.get("x", LOC) == 15


def test_compound_assignment_updates_local_shadowed_variable(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    child_env = Environment(parent=env)
    child_env.define(name="x", value=20, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PLUS_EQUAL,
        value=number(5),
        location=make_location()
    )

    interpreter.execute_statement(statement, child_env)

    assert child_env.get("x", LOC) == 25
    assert env.get("x", LOC) == 10


def test_compound_assignment_without_local_shadow_updates_parent(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    child_env = Environment(parent=env)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.STAR_EQUAL,
        value=number(3),
        location=make_location()
    )

    interpreter.execute_statement(statement, child_env)

    assert env.get("x", LOC) == 30

def test_compound_assignment_undefined_variable(interpreter, env):
    statement = make_node(
        CompoundAssignmentStatement,
        name="unknown",
        operator=TokenType.PLUS_EQUAL,
        value=number(5),
        location=make_location()
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_statement(statement, env)


def test_compound_assignment_invalid_value_type(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PLUS_EQUAL,
        value=string("hello"),
        location=make_location()
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_statement(statement, env)


def test_compound_assignment_division_by_zero(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.SLASH_EQUAL,
        value=number(0),
        location=make_location()
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_statement(statement, env)


def test_compound_assignment_modulo_by_zero(interpreter, env):
    env.define(name="x", value=10, source_location=LOC)

    statement = make_node(
        CompoundAssignmentStatement,
        name="x",
        operator=TokenType.PERCENT_EQUAL,
        value=number(0),
        location=make_location()
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_statement(statement, env)

def test_compound_assignment_multiple_operations(interpreter, env):
    env.define(name="score", value=10, source_location=LOC)

    statements = [
        make_node(
            CompoundAssignmentStatement,
            name="score",
            operator=TokenType.PLUS_EQUAL,
            value=number(5),
            location=make_location()
        ),
        make_node(
            CompoundAssignmentStatement,
            name="score",
            operator=TokenType.STAR_EQUAL,
            value=number(2),
            location=make_location()
        ),
        make_node(
            CompoundAssignmentStatement,
            name="score",
            operator=TokenType.MINUS_EQUAL,
            value=number(4),
            location=make_location()
        ),
        make_node(
            CompoundAssignmentStatement,
            name="score",
            operator=TokenType.SLASH_EQUAL,
            value=number(2),
            location=make_location()
        )
    ]

    for statement in statements:
        interpreter.execute_statement(statement, env)

    assert env.get("score", LOC) == 13.0


def test_while_statament(interpreter, env: Environment):
    env.define(
        "x", 0, LOC
    )

    statement = while_statement(
        condition=binary(identifier("x"), TokenType.LESS, number(10)),
        body= block_statement(
            statements=[
                compound_assign_statement(
                    name="x",
                    operator=TokenType.PLUS_EQUAL,
                    value=number(1)
                )
            ]
        )
    )


    interpreter.execute_statement(statement, env)

    assert env.get(name="x", source_location=LOC) == 10

def test_while_statament_with_false_value(interpreter, env: Environment):
    env.define(
        "x", 0, LOC
    )

    statement = while_statement(
        condition=binary(identifier("x"), TokenType.GREATER, number(10)),
        body= block_statement(
            statements=[
                compound_assign_statement(
                    name="x",
                    operator=TokenType.PLUS_EQUAL,
                    value=number(1)
                )
            ]
        )
    )


    interpreter.execute_statement(statement, env)

    assert env.get(name="x", source_location=LOC) == 0

def test_while_statament_with_invalid_condition(interpreter, env: Environment):
    env.define(
        "x", 0, LOC
    )

    statement = while_statement(
        condition=number(10),
        body= block_statement(
            statements=[
                compound_assign_statement(
                    name="x",
                    operator=TokenType.PLUS_EQUAL,
                    value=number(1)
                )
            ]
        )
    )


    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert exc.value.message == "While condition must be a boolean, got int."

    assert env.get(name="x", source_location=LOC) == 0

def test_while_statament_with_if_statement(interpreter, env: Environment):
    env.define(
        "result", "", LOC
    )

    env.define(
        "x", 0, LOC
    )

    statement = while_statement(
        condition=binary(identifier("x"), TokenType.LESS, number(10)),
        body= block_statement(
            statements=[
                if_statement(
                    condition=binary(
                        left=binary(
                            left=identifier("x"),
                            operator=TokenType.PERCENT,
                            right=number(2)
                        ),
                        operator=TokenType.EQUAL_EQUAL,
                        right=number(0)
                    ),
                    then_branch=block_statement(
                        statements=[
                            compound_assign_statement(
                                name="result",
                                operator=TokenType.PLUS_EQUAL,
                                value=string(".")
                            )
                        ]
                    ),
                    else_branch= None
                ),

                compound_assign_statement(
                    name="x",
                    operator=TokenType.PLUS_EQUAL,
                    value=number(1)
                )
            ]
        )
    )


    interpreter.execute_statement(statement, env)

    assert env.get(name="x", source_location=LOC) == 10
    assert env.get(name="result", source_location=LOC) == "....."

# Block Print

def test_block_print_statement(capsys, interpreter, env):
    statement = block_print_statement(string("Hi!"))

    interpreter.execute_statement(statement, env)

    expected_font = pyfiglet.figlet_format("Hi!", font="block")

    assert capsys.readouterr().out == expected_font + "\n"


def test_block_print_statement_raises_error(interpreter, env):
    statement = block_print_statement(number(23))

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_statement(statement, env)

def test_for_statement(capsys, interpreter, env):
    statement = for_statement(
        init=LetStatement(
            name="x",
            value=number(0),
            location=LOC
        ),

        condition=binary(
            identifier("x"),
            TokenType.LESS,
            number(3)
        ),

        update=compound_assign_statement(
            name="x",
            value=number(1),
            operator=TokenType.PLUS_EQUAL
        ),

        body=block_statement(
            statements=[
                CallStatement(
                    call(
                        callee=identifier("print"),
                        arguments=[identifier("x")]
                    )
                )
            ]
        )
    )

    interpreter.execute_statement(
        statement,
        env
    )

    assert capsys.readouterr().out == "0\n1\n2\n"

def test_for_statement_with_multiplication_update(capsys, interpreter, env):
    statement = for_statement(
        init=LetStatement(
            name="x",
            value=number(1),
            location=LOC
        ),

        condition=binary(
            identifier("x"),
            TokenType.LESS_EQUAL,
            number(4)
        ),

        update=compound_assign_statement(
            name="x",
            value=number(2),
            operator=TokenType.STAR_EQUAL
        ),

        body=block_statement(
            statements=[
                CallStatement(
                    call(
                        callee=identifier("print"),
                        arguments=[identifier("x")]
                    )
                )
            ]
        )
    )

    interpreter.execute_statement(
        statement,
        env
    )

    assert capsys.readouterr().out == "1\n2\n4\n"

def test_for_statement_variable_scope_isolation(interpreter, env):
    program = Program(
        statements=[
            for_statement(
                init=LetStatement(
                    name="x",
                    value=number(0),
                    location=LOC
                ),

                condition=binary(
                    identifier("x"),
                    TokenType.LESS_EQUAL,
                    number(2)
                ),

                update=compound_assign_statement(
                    name="x",
                    value=number(1),
                    operator=TokenType.PLUS_EQUAL
                ),

                body=block_statement(
                    statements=[
                        LetStatement(
                            name="i",
                            value=number(40),
                            location=LOC
                        )
                    ]
                )
            ),

            CallStatement(
                call(
                    callee=identifier("print"),
                    arguments=[identifier("i")]
                )
            )

        ]
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_program(
            program,
            env
        )

def test_for_statement_loop_variable_scope_isolation(interpreter, env):
    program = Program(
        statements=[
            for_statement(
                init=LetStatement(
                    name="x",
                    value=number(0),
                    location=LOC
                ),

                condition=binary(
                    identifier("x"),
                    TokenType.LESS_EQUAL,
                    number(2)
                ),

                update=compound_assign_statement(
                    name="x",
                    value=number(1),
                    operator=TokenType.PLUS_EQUAL
                ),

                body=block_statement(
                    statements=[
                        CallStatement(
                            call(
                                callee=identifier("print"),
                                arguments=[string("...Test...")]
                            )
                        )
                    ]
                )
            ),

            CallStatement(
                call(
                    callee=identifier("print"),
                    arguments=[identifier("x")]
                )
            )

        ]
    )

    with pytest.raises(TahaRuntimeError):
        interpreter.execute_program(
            program,
            env
        )

def test_for_statement_raises_error_with_invalid_condition_type(interpreter, env):
    statement = for_statement(
        init=LetStatement(
            name="x",
            value=number(0),
           location=LOC
        ),

        condition=number(3),

        update=compound_assign_statement(
            name="x",
            value=number(1),
            operator=TokenType.PLUS_EQUAL
        ),

        body=block_statement(
            statements=[
                CallStatement(
                    call(
                        callee=identifier("print"),
                        arguments=[identifier("x")]
                    )
                )
            ]
        )
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: For condition must be a boolean, got int."

def test_for_statement_raises_error_with_invalid_update_type(interpreter, env):
    statement = for_statement(
        init=LetStatement(
            name="x",
            value=number(0),
           location=LOC
        ),

        condition=binary(
            left=identifier("x"),
            operator=TokenType.EQUAL_EQUAL,
            right=number(100)
        ),

        update=boolean(True),

        body=block_statement(
            statements=[
                CallStatement(
                    call(
                        callee=identifier("print"),
                        arguments=[identifier("x")]
                    )
                )
            ]
        )
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: For update must be an assignment (=, +=, -=, *=, /=, %=), got BooleanLiteral."

def test_for_statement_will_not_execute_with_false_condition(capsys, interpreter, env):
    statement = for_statement(
        init=LetStatement(
            name="x",
            value=number(100),
           location=LOC
        ),

        condition=binary(
            left=identifier("x"),
            operator=TokenType.LESS,
            right=number(50)
        ),

        update=compound_assign_statement(
            name="x",
            operator=TokenType.PLUS_EQUAL,
            value=number(1)
        ),

        body=block_statement(
            statements=[
                CallStatement(
                    call(
                        callee=identifier("print"),
                        arguments=[identifier("x")]
                    )
                )
            ]
        )
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == ""

def test_for_statement_update_will_execute_once_in_every_time(capsys, interpreter, env):
    program = Program(
        statements=[

            LetStatement(
                name="counter",
                value=number(0),
                location=LOC
            ),

            for_statement(
                init=LetStatement(
                    name="x",
                    value=number(0),
                    location=LOC
                ),

                condition=binary(
                    identifier("x"),
                    TokenType.LESS_EQUAL,
                    number(10)
                ),

                update=compound_assign_statement(
                    name="x",
                    value=number(1),
                    operator=TokenType.PLUS_EQUAL
                ),

                body=block_statement(
                    statements=[

                        CallStatement(
                            call=call(
                                callee=identifier("print"),
                                arguments=[
                                    identifier("counter")
                                ]
                            )
                        ),

                        compound_assign_statement(
                            "counter",
                            value=number(1),
                            operator=TokenType.PLUS_EQUAL
                        )
                    ]
                )
            ),

        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "0\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n"

def test_repeat_statement(capsys, interpreter, env):
    statement = repeat_statement(
        times=number(3),
        body=block_statement(
            statements=[
                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("Hi")]
                    )
                )
            ]
        )
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "Hi\nHi\nHi\n"
    assert capsys.readouterr().err == ""

def test_repeat_statement_with_expression_times(capsys, interpreter, env):
    statement = repeat_statement(
        times=binary(
            left=number(2),
            operator=TokenType.PLUS,
            right=number(2)
        ),
        body=block_statement(
            statements=[
                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("Hi")]
                    )
                )
            ]
        )
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "Hi\nHi\nHi\nHi\n"
    assert capsys.readouterr().err == ""

def test_repeat_statement_with_zero_times(capsys, interpreter, env):
    statement = repeat_statement(
        times=number(0),
        body=block_statement(
            statements=[
                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("Hi")]
                    )
                )
            ]
        )
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == ""
    assert capsys.readouterr().err == ""

def test_repeat_statement_with_multiple_statements(capsys, interpreter, env):
    statement = repeat_statement(
        times=number(3),
        body=block_statement(
            statements=[
                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("Hi")]
                    )
                ),

                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("---")]
                    )
                ),
            ]
        )
    )

    interpreter.execute_statement(statement, env)

    assert capsys.readouterr().out == "Hi\n---\nHi\n---\nHi\n---\n"
    assert capsys.readouterr().err == ""

def test_repeat_statement_with_identifier_times(capsys, interpreter, env):
    program = Program(
        statements=[

            LetStatement(
                name="i",
                value=number(2),
                location=LOC
            ),

            repeat_statement(
                times=identifier("i"),
                body=block_statement(
                    statements=[
                        CallStatement(
                            call=call(
                                callee=identifier("print"),
                                arguments=[string("Hi")]
                            )
                        )
                    ]
                )
            )
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "Hi\nHi\n"
    assert capsys.readouterr().err == ""

def test_repeat_statement_with_identifier_and_expression_times(capsys, interpreter, env):
    program = Program(
        statements=[

            LetStatement(
                name="i",
                value=number(2),
                location=LOC
            ),

            repeat_statement(
                times=binary(
                    left=identifier("i"),
                    operator=TokenType.PLUS,
                    right=number(2)
                ),
                body=block_statement(
                    statements=[
                        CallStatement(
                            call=call(
                                callee=identifier("print"),
                                arguments=[string("Hi")]
                            )
                        )
                    ]
                )
            )
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "Hi\nHi\nHi\nHi\n"
    assert capsys.readouterr().err == ""

@pytest.mark.parametrize(
    ("invalid_value", "invalid_type"),
    [
        (string("String"), str),
        (boolean(True), bool),
        (number(0.3), float),
        (list([number(1), number(2), number(3)]), list),
    ]
)
def test_repeat_statement_raises_error_with_invalid_times_type(capsys, interpreter, env, invalid_value, invalid_type):
    statement = repeat_statement(
        times=invalid_value,
        body=block_statement(
            statements=[
                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("Hi")]
                    )
                )
            ]
        )
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert str(exc.value) == f"TahaRuntimeError at line 1, column 1: Repeat 'times' must be int, got {invalid_type.__name__}."
    assert capsys.readouterr().out == ""
    assert capsys.readouterr().err == ""

@pytest.mark.parametrize(
    ("invalid_value", "expected_value"),
    [
        (number(-2), -2),
        (
            binary(
                left=number(2),
                operator=TokenType.MINUS,
                right=number(3)
            ),
            -1
        ),
    ]
)
def test_repeat_statement_raises_error_with_invalid_times_range(capsys, interpreter, env, invalid_value, expected_value):
    statement = repeat_statement(
        times=invalid_value,
        body=block_statement(
            statements=[
                CallStatement(
                    call=call(
                        callee=identifier("print"),
                        arguments=[string("Hi")]
                    )
                )
            ]
        )
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert str(exc.value) == f"TahaRuntimeError at line 1, column 1: Repeat 'times' must be positive or zero, got {expected_value}."
    assert capsys.readouterr().out == ""
    assert capsys.readouterr().err == ""

def test_register_user_function(interpreter, env):
    parameters = [
        parameter("name")
    ]

    function = function_declaration(
        name="say_name",
        parameters=parameters,
        body=block_statement(
            statements=[
                call(
                    callee="print",
                    arguments=[identifier("name")]
                )
            ]
        )
    )

    interpreter_: Interpreter = interpreter

    interpreter_.execute_statement(function, env)

    assert len(interpreter_.user_defined_functions.functions) == 1
    assert interpreter_.user_defined_functions.get("say_name", location=function.location) == function
    assert interpreter_.user_defined_functions.exists("say_name")

def test_register_user_function_raises_error_with_invalid_function_name(
        interpreter, 
        env
    ):

    parameters = [
        parameter("name")
    ]

    function = function_declaration(
        name="print",
        parameters=parameters,
        body=block_statement(
            statements=[
                call(
                    callee="print",
                    arguments=[identifier("name")]
                )
            ]
        )
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(function, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: User-defined function 'print' could not be same with a builtin name."

def test_user_function_call_without_arguments(capsys, interpreter, env):

    function = function_declaration(
        name="say_hello",
        parameters=[],
        body=block_statement(
            statements=[
                CallStatement(
                    call(
                        callee=identifier("print"),
                        arguments=[string("Hello")]
                    )
                )
            ]
        )
    )

    function_call = CallStatement(
        call=call(
            callee=Identifier("say_hello", LOC),
            arguments=[]
        )
    )

    print_function_return_value = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                function_call.call
            ]
        )
    )

    program = Program(
        statements=[
            function,
            function_call,
            print_function_return_value
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "Hello\nHello\nunit\n"
    assert capsys.readouterr().err == ""
    

def test_user_function_call_with_one_arguments(capsys, interpreter, env):

    function = function_declaration(
        name="sqrt",
        parameters=[parameter("n")],
        body=block_statement(
            statements=[
                return_statement(
                    value=binary(left=identifier("n"), operator=TokenType.STAR, right=identifier("n"))
                )
            ]
        )
    )

    function_call = CallStatement(
        call=call(
            callee=Identifier("sqrt", LOC),
            arguments=[
                number(4)
            ]
        )
    )

    print_call = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                function_call.call
            ]
        )
    )

    program = Program(
        statements=[
            function,
            print_call
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "16\n"
    assert capsys.readouterr().err == ""

def test_user_function_call_with_multiple_arguments(capsys, interpreter, env):

    function = function_declaration(
        name="sum",
        parameters=[parameter("num1"), parameter("num2")],
        body=block_statement(
            statements=[
                return_statement(
                    value=binary(left=identifier("num1"), operator=TokenType.PLUS, right=identifier("num2"))
                )
            ]
        )
    )

    function_call = CallStatement(
        call=call(
            callee=Identifier("sum", LOC),
            arguments=[
                number(4),
                number(6)
            ]
        )
    )

    print_call = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                function_call.call
            ]
        )
    )

    program = Program(
        statements=[
            function,
            print_call
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "10\n"
    assert capsys.readouterr().err == ""

def test_user_function_call_with_invalid_arguments(capsys, interpreter, env):

    function = function_declaration(
        name="sum",
        parameters=[parameter("num1"), parameter("num2")],
        body=block_statement(
            statements=[
                return_statement(
                    value=binary(left=identifier("num1"), operator=TokenType.PLUS, right=identifier("num2"))
                )
            ]
        )
    )

    function_call = CallStatement(
        call=call(
            callee=Identifier("sum", LOC),
            arguments=[
                number(4)
            ]
        )
    )

    print_call = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                function_call.call
            ]
        )
    )

    program = Program(
        statements=[
            function,
            print_call
        ]
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_program(program, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Function 'sum' expects 2 argument(s), got 1"

    assert capsys.readouterr().out == ""
    assert capsys.readouterr().err == ""

def test_user_function_call_with_invalid_name(capsys, interpreter, env):

    function_call = CallStatement(
        call=call(
            callee=Identifier("sum", LOC),
            arguments=[
                number(4)
            ]
        )
    )

    program = Program(
        statements=[
            function_call
        ]
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_program(program, env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: 'sum' is not defined yet."

    assert capsys.readouterr().out == ""
    assert capsys.readouterr().err == ""


def test_user_function_raises_with_invalid_return_type(interpreter, env):
    program = Program(
        statements=[
            FunctionDeclaration(
                name="func",
                parameters=[],
                body=block_statement(
                    statements=[
                        return_statement(
                            value=number(2)
                        )
                    ]
                ),
                return_type=TypeHint.STRING,
                location=LOC
            ),

            CallStatement(
                call(
                    callee=identifier("func"),
                    arguments=[]
                )
            )
        ]
    )

    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_program(program=program, env=env)

    assert str(exc.value) == "TahaRuntimeError at line 1, column 1: Unexpected return type for function. expected: STRING, got: NumberLiteral"

# Int Conversion tests

def test_int_conversion_with_int_value(capsys, interpreter, env):
    print_function_value = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                call(
                    callee=identifier("int"),
                    arguments=[
                        number(2)
                    ]
                )
            ]
        )
    )


    interpreter.execute_statement(print_function_value, env)

    assert capsys.readouterr().out == "2\n"
    assert capsys.readouterr().err == ""

def test_int_conversion_with_string_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("int"),
                        arguments=[
                            string("4")
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=number(6)

                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "10\n"
    assert capsys.readouterr().err == ""

def test_int_conversion_with_float_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("int"),
                        arguments=[
                            number(4.2)
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=number(6)

                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "10\n"
    assert capsys.readouterr().err == ""

def test_int_conversion_with_boolean_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                call(
                    callee=identifier("int"),
                    arguments=[
                        boolean(True)
                    ]
                )
            ]
        )
    )

    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "1\n"
    assert capsys.readouterr().err == ""

# String Conversion tests

def test_string_conversion_with_int_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("string"),
                        arguments=[
                            number(2)
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=string("3")
                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "23\n"
    assert capsys.readouterr().err == ""

def test_string_conversion_with_string_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("string"),
                        arguments=[
                            string("4")
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=string("6")

                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "46\n"
    assert capsys.readouterr().err == ""

def test_string_conversion_with_float_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("string"),
                        arguments=[
                            number(4.2)
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=string("6")

                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "4.26\n"
    assert capsys.readouterr().err == ""

def test_string_conversion_with_boolean_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                call(
                    callee=identifier("string"),
                    arguments=[
                        boolean(True)
                    ]
                )
            ]
        )
    )

    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "True\n"
    assert capsys.readouterr().err == ""

# Float Conversion tests

def test_float_conversion_with_int_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("float"),
                        arguments=[
                            number(2)
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=number(2)
                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "4.0\n"
    assert capsys.readouterr().err == ""

def test_float_conversion_with_string_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("float"),
                        arguments=[
                            string("4")
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=number(3.0)

                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "7.0\n"
    assert capsys.readouterr().err == ""

def test_float_conversion_with_float_value(capsys, interpreter, env):
    print_int_function = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                binary(
                    left=call(
                        callee=identifier("float"),
                        arguments=[
                            number(4.2)
                        ]
                    ),

                    operator=TokenType.PLUS,

                    right=number(6.1)

                )
            ]
        )
    )


    interpreter.execute_statement(print_int_function, env)

    assert capsys.readouterr().out == "10.3\n"
    assert capsys.readouterr().err == ""

def test_unit_value_printing(capsys, interpreter, env):
    print_unit = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                unit()
            ]
        )
    )

    interpreter.execute_statement(print_unit, env)

    assert capsys.readouterr().out == "unit\n"

def test_defining_unit_in_variable(capsys, interpreter, env):
    let_stmnt = LetStatement(
        name="nothing",
        value=unit(),
        location=LOC
    )

    print_nothing = CallStatement(
        call=call(
            callee=identifier("print"),
            arguments=[
                identifier("nothing")
            ]
        )
    )

    program = Program(
        statements=[
            let_stmnt,
            print_nothing
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "unit\n"

def test_side_effect_only_builtin_returns_unit_instead_of_None(capsys, interpreter, env):
    print = print_statement(
        expression=string("VALUE")
    )

    print_the_print = print_statement(
        expression=print.call
    )

    interpreter.execute_statement(print_the_print, env)

    assert capsys.readouterr().out == "VALUE\nunit\n" # prints 'print' AST value first.

def test_default_returning_in_user_defined_is_unit_and_not_None(capsys, interpreter, env):
    function_declaration_AST = function_declaration(
        name="no_return_function",
        parameters=[],
        body=block_statement(
            statements=[]
        )
    )

    print_no_return_function_returned_value = print_statement(
        call(
            callee=identifier("no_return_function"),
            arguments=[]
        )
    )

    program = Program(
        statements=[
            function_declaration_AST,
            print_no_return_function_returned_value
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "unit\n"

def test_can_return_unit_directly(capsys, interpreter, env):
    function_declaration_AST = function_declaration(
        name="unit_return_function",
        parameters=[],
        body=block_statement(
            statements=[
                return_statement(
                    value=unit()
                )
            ]
        )
    )

    print_unit_return_function_returned_value = print_statement(
        call(
            callee=identifier("unit_return_function"),
            arguments=[]
        )
    )

    program = Program(
        statements=[
            function_declaration_AST,
            print_unit_return_function_returned_value
        ]
    )

    interpreter.execute_program(program, env)

    assert capsys.readouterr().out == "unit\n"

@pytest.mark.parametrize(
    ("statement", "error_msg"),
    [
        (
            LetStatement(name="a", value=string("Invalid Type"), type_hint=TypeHint.NUMBER, location=LOC),
            "TahaRuntimeError at line 1, column 1: 'a' type hint is 'number' but the value's type is StringLiteral"
        ),

        (
            LetStatement(name="a", value=number(20), type_hint=TypeHint.STRING, location=LOC),
            "TahaRuntimeError at line 1, column 1: 'a' type hint is 'string' but the value's type is NumberLiteral"
        ),

        (
            LetStatement(name="a", value=number(30), type_hint=TypeHint.BOOLEAN, location=LOC),
            "TahaRuntimeError at line 1, column 1: 'a' type hint is 'boolean' but the value's type is NumberLiteral"
        ),

        (
            LetStatement(name="a", value=boolean(True), type_hint=TypeHint.LIST, location=LOC),
            "TahaRuntimeError at line 1, column 1: 'a' type hint is 'list' but the value's type is BooleanLiteral"
        ),
    ]
)
def test_let_type_hint_raises_error_in_invalid_cases(interpreter, env, statement, error_msg):
    with pytest.raises(TahaRuntimeError) as exc:
        interpreter.execute_statement(statement, env)

    assert str(exc.value) == error_msg