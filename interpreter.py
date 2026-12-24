# interpreter.py

from errors import TahaRuntimeError, ReturnSignal
from ast_nodes import *
from taha_builtins import BuiltinRegistry, Builtin
from function_registry import UserFunctionRegistry
from unit_value import UNIT
from type_hint import TypeHint

EXPECTED_TYPE_HINTS = {
    TypeHint.NUMBER: NumberLiteral,
    TypeHint.STRING: StringLiteral,
    TypeHint.LIST: ListExpression,
    TypeHint.BOOLEAN: BooleanLiteral,
}

class Environment:
    def __init__(self, parent=None):
        self.variables = {}
        self.parent = parent

    def define(self, name: str, value: object, source_location: SourceLocation):
        if name in self.variables:
            raise TahaRuntimeError.variable_already_defined(
                name=name,
                line=source_location.line,
                column=source_location.column,
            )

        self.variables[name] = value

    def get(self, name: str, source_location: SourceLocation):
        if name in self.variables:
            return self.variables[name]
        else:
            current_environment: Environment = self.parent

            while current_environment is not None:
                if name in current_environment.variables:
                    return current_environment.variables[name]

                current_environment = current_environment.parent

        raise TahaRuntimeError.undefined_variable(
            name=name, line=source_location.line, column=source_location.column
        )

    def exists(self, name: str) -> bool:
        current_environment = self

        while current_environment is not None:
            if name in current_environment.variables:
                return True

            current_environment = current_environment.parent

        return False

    def assign(self, name: str, value: object, location: SourceLocation):
        current_env = self

        while current_env is not None:
            if name in current_env.variables:
                current_env.variables[name] = value
                return

            current_env = current_env.parent

        raise TahaRuntimeError.undefined_variable_assignment(
            line=location.line, column=location.column, name=name
        )


class Interpreter:

    def __init__(self, env: Environment, builtins: BuiltinRegistry):

        self.env = env
        self.builtins = builtins
        self.user_defined_functions = UserFunctionRegistry()

    def execute_program(self, program: Program, env: Environment):
        for statement in program.statements:
            self.execute_statement(statement, env=env)

    def execute_expression(self, expr: Expression, env: Environment) -> object:

        if (
            isinstance(expr, NumberLiteral)
            or isinstance(expr, StringLiteral)
            or isinstance(expr, BooleanLiteral)
        ):
            return expr.value

        elif isinstance(expr, Identifier):
            return env.get(expr.name, expr.location)

        elif isinstance(expr, UnitLiteral):
            return UNIT

        elif isinstance(expr, BinaryExpression):
            left_value = self.execute_expression(expr.left, env=env)
            right_value = self.execute_expression(expr.right, env=env)

            match expr.operator:
                case TokenType.PLUS:
                    if self.can_compare_order(left_value, right_value):
                        return left_value + right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="PLUS can only apply to two numbers or two strings.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.MINUS:
                    if self.is_number(left_value) and self.is_number(right_value):
                        return left_value - right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="MINUS can only apply to two numbers.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.STAR:
                    if self.is_number(left_value) and self.is_number(right_value):
                        return left_value * right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="STAR can only apply to two numbers.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.SLASH:
                    if self.is_number(left_value) and self.is_number(right_value):
                        if right_value == 0:
                            raise TahaRuntimeError.division_by_zero(
                                line=expr.right.location.line,
                                column=expr.right.location.column,
                            )
                        return left_value / right_value

                    else:
                        raise TahaRuntimeError.type_error(
                            message="SLASH can only apply to two numbers.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.PERCENT:
                    if self.is_number(left_value) and self.is_number(right_value):
                        if right_value == 0:
                            raise TahaRuntimeError.division_by_zero(
                                line=expr.right.location.line,
                                column=expr.right.location.column,
                            )
                        return left_value % right_value

                    else:
                        raise TahaRuntimeError.type_error(
                            message="PERCENT can only apply to two numbers.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.EQUAL_EQUAL:
                    return self.are_equal(left_value, right_value)

                case TokenType.BANG_EQUAL:
                    return not self.are_equal(left_value, right_value)

                case TokenType.LESS:
                    if self.can_compare_order(left_value, right_value):
                        return left_value < right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="LESS can only apply to two numbers or two strings.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.GREATER:
                    if self.can_compare_order(left_value, right_value):
                        return left_value > right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="GREATER can only apply to two numbers or two strings.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.LESS_EQUAL:
                    if self.can_compare_order(left_value, right_value):
                        return left_value <= right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="LESS_EQUAL can only apply to two numbers or two strings.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

                case TokenType.GREATER_EQUAL:
                    if self.can_compare_order(left_value, right_value):
                        return left_value >= right_value
                    else:
                        raise TahaRuntimeError.type_error(
                            message="GREATER_EQUAL can only apply to two numbers or two strings.",
                            line=expr.location.line,
                            column=expr.location.column,
                        )

        elif isinstance(expr, UnaryExpression):
            operand = self.execute_expression(expr.operand, env=env)

            match expr.operator:
                case TokenType.MINUS:
                    if type(operand) not in (int, float):
                        raise TahaRuntimeError.type_error(
                            message="MINUS can only apply to INT or FLOAT.",
                            line=expr.operand.location.line,
                            column=expr.operand.location.column,
                        )

                    return -operand

                case TokenType.BANG:
                    if type(operand) is not bool:
                        raise TahaRuntimeError.type_error(
                            message="BANG can only apply to BOOLEAN.",
                            line=expr.operand.location.line,
                            column=expr.operand.location.column,
                        )

                    return not operand

        elif isinstance(expr, ListExpression):
            list_elements = []

            for element in expr.elements:
                value = self.execute_expression(expr=element, env=env)

                if isinstance(value, list):
                    raise TahaRuntimeError.nested_list(
                        line=element.location.line,
                        column=element.location.column,
                    )

                list_elements.append(value)

            return list_elements

        elif isinstance(expr, IndexExpression):
            expr_object = self.execute_expression(expr.object, env)

            if type(expr_object) not in (list, str):
                raise TahaRuntimeError.invalid_object_for_index_expression(
                    line=expr.object.location.line,
                    column=expr.object.location.column,
                    got=type(expr_object).__name__,
                )

            expr_index = self.execute_expression(expr.index, env)

            if type(expr_index) != int:
                raise TahaRuntimeError.invalid_type_index(
                    got=expr_index,
                    line=expr.index.location.line,
                    column=expr.index.location.column,
                )

            if expr_index < 0:
                raise TahaRuntimeError.negative_index(
                    got=expr_index,
                    line=expr.index.location.line,
                    column=expr.index.location.column,
                )

            if expr_index >= len(expr_object):
                max_index = len(expr_object) - 1

                if max_index == -1:
                    raise TahaRuntimeError.zero_index(
                        line=expr.index.location.line,
                        column=expr.index.location.column,
                    )

                raise TahaRuntimeError.invalid_index(
                    max_index=max_index,
                    got_index=expr_index,
                    line=expr.index.location.line,
                    column=expr.index.location.column,
                )

            return expr_object[expr_index]

        elif isinstance(expr, CallExpression):
            return self.execute_call_expression(expr, env)

    def execute_statement(self, statement: Statement, env: Environment, expected_return_value: TypeHint | None = None):
        if isinstance(statement, LetStatement):
            self.execute_let_statement(statement=statement, env=env)

        elif isinstance(statement, IfStatement):
            self.execute_if_statement(statement=statement, env=env)

        elif isinstance(statement, BlockStatement):
            self.execute_block_statement(statement=statement, env=env)

        elif isinstance(statement, CallStatement):
            self.execute_call_statement(statement=statement, env=env)

        elif isinstance(statement, AssignmentStatement):
            self.execute_assignment_statement(statement=statement, env=env)

        elif isinstance(statement, CompoundAssignmentStatement):
            self.execute_compound_assignment_statement(statement=statement, env=env)

        elif isinstance(statement, WhileStatement):
            self.execute_while_statement(statement=statement, env=env)

        elif isinstance(statement, ForStatement):
            self.execute_for_statement(statement=statement, env=env)

        elif isinstance(statement, RepeatStatement):
            self.execute_repeat_statement(statement=statement, env=env)

        elif isinstance(statement, FunctionDeclaration):
            self.register_user_function(statement=statement)

        elif isinstance(statement, ReturnStatement):
            self.execute_return_statement(statement=statement, env=env, expected_value=expected_return_value)

    def register_user_function(self, statement: FunctionDeclaration):
        if statement.name in self.builtins.functions:
            raise TahaRuntimeError.user_function_name_could_not_be_a_buitlin_name(
                line=statement.location.line,
                column=statement.location.column,
                function_name=statement.name,
            )

        self.user_defined_functions.register(statement)

    def execute_call_statement(self, statement: CallStatement, env: Environment):
        self.execute_call_expression(expr=statement.call, env=env)

    def execute_let_statement(self, statement: LetStatement, env: Environment):

        value = self.execute_expression(expr=statement.value, env=env)

        if statement.type_hint is not None:
            if not isinstance(statement.value, EXPECTED_TYPE_HINTS[statement.type_hint]):
                raise TahaRuntimeError.dissonant_type_hint(
                    variable_name=statement.name,
                    type_hint=statement.type_hint.name.lower(),
                    actual_type=type(statement.value).__name__,
                    line=statement.location.line,
                    column=statement.location.column,
                )

        env.define(
            name=statement.name,
            value=value,
            source_location=statement.location,
        )

    def execute_block_statement(self, statement: BlockStatement, env: Environment):
        child_env = Environment(parent=env)
        inner_statements = statement.statements

        for statement in inner_statements:
            self.execute_statement(statement=statement, env=child_env)

    def execute_if_statement(self, statement: IfStatement, env: Environment):
        condition_value = self.execute_expression(expr=statement.condition, env=env)

        if type(condition_value) is not bool:
            raise TahaRuntimeError.type_error(
                message="IF condition must evaluate to BOOLEAN.",
                line=statement.condition.location.line,
                column=statement.condition.location.column,
            )

        if condition_value:
            self.execute_block_statement(statement=statement.then_branch, env=env)
        else:
            if statement.else_branch is not None:
                self.execute_block_statement(statement=statement.else_branch, env=env)

    def execute_call_expression(self, expr: CallExpression, env: Environment):

        if not isinstance(expr.callee, Identifier):
            raise TahaRuntimeError.invalid_function_callee(
                line=expr.location.line,
                column=expr.location.column,
                got=type(expr.callee).__name__,
            )

        expr_callee = expr.callee

        function_name = expr_callee.name

        function = self.resolve_function(
            name=function_name, location=expr_callee.location
        )

        args = []

        for argument in expr.arguments:
            value = self.execute_expression(argument, env)
            args.append((value, argument.location))

        if isinstance(function, FunctionDeclaration):
            try:
                self.execute_user_function(
                    func=function, args=args, env=env, location=expr.location
                )

            except ReturnSignal as signal:
                return signal.value

        elif isinstance(function, Builtin):

            if len(expr.arguments) != function.args_count:
                raise TahaRuntimeError.invalid_function_argument_counts(
                    line=expr.location.line,
                    column=expr.location.column,
                    got_arguments=len(expr.arguments),
                    expected_arguments=function.args_count,
                    function_name=function_name,
                )

            return self.execute_builtin_function(func=function.function, args=args)

        return UNIT

    def execute_builtin_function(self, func, args):
        return func(*args[0])

    def execute_user_function(
        self,
        func: FunctionDeclaration,
        args: list[tuple],
        env: Environment,
        location: SourceLocation,
    ):

        if len(func.parameters) != len(args):
            raise TahaRuntimeError.invalid_function_argument_counts(
                line=location.line,
                column=location.column,
                function_name=func.name,
                expected_arguments=len(func.parameters),
                got_arguments=len(args),
            )

        local_env = Environment(parent=env)

        for parameter, arg in zip(func.parameters, args):
            local_env.define(
                name=parameter.name,
                value=arg[0],
                source_location=parameter.location,
            )

        for statement in func.body.statements:
            if isinstance(statement, ReturnStatement):
                self.execute_return_statement(statement=statement, env=local_env, expected_value=func.return_type)

            self.execute_statement(statement=statement, env=local_env)

    def resolve_function(self, name: str, location):
        if name in self.builtins.functions:
            return self.builtins.get(name=name, location=location)

        elif name in self.user_defined_functions.functions:
            return self.user_defined_functions.get(name=name, location=location)

        raise TahaRuntimeError.trying_to_access_undefined_function(
            line=location.line, column=location.column, function_name=name
        )

    def execute_assignment_statement(
        self, statement: AssignmentStatement, env: Environment
    ):

        if not env.exists(statement.name):
            raise TahaRuntimeError.undefined_variable_assignment(
                line=statement.location.line,
                column=statement.location.column,
                name=statement.name,
            )

        value = self.execute_expression(statement.value, env)
        variable = env.get(statement.name, statement.location)

        if not self.is_compatible_type(value, variable):
            raise TahaRuntimeError.invalid_assignment_value_type(
                line=statement.value.location.line,
                column=statement.value.location.column,
                got=type(value).__name__,
                expected=type(variable).__name__,
            )

        env.assign(name=statement.name, value=value, location=statement.location)

    def execute_compound_assignment_statement(
        self, statement: CompoundAssignmentStatement, env: Environment
    ):
        if not env.exists(statement.name):
            raise TahaRuntimeError.undefined_variable_assignment(
                line=statement.location.line,
                column=statement.location.column,
                name=statement.name,
            )

        value = self.execute_expression(statement.value, env)
        variable = env.get(statement.name, statement.location)

        operator = statement.operator

        result = self.get_compound_assignment_value(
            variable=variable,
            value=value,
            operator=operator,
            location=statement.location,
        )

        if not self.is_compatible_type(result, variable):
            raise TahaRuntimeError.invalid_assignment_value_type(
                line=statement.value.location.line,
                column=statement.value.location.column,
                got=type(result).__name__,
                expected=type(variable).__name__,
            )

        env.assign(name=statement.name, value=result, location=statement.location)

    def get_compound_assignment_value(
        self,
        variable: object,
        value: object,
        operator: TokenType,
        location: SourceLocation,
    ) -> object:

        match operator:
            case TokenType.PLUS_EQUAL:
                if not self.can_compare_order(value, variable):
                    raise TahaRuntimeError.type_error(
                        message="PLUS can only apply to two numbers or two strings.",
                        line=location.line,
                        column=location.column,
                    )

                return variable + value

            case TokenType.MINUS_EQUAL:
                if not (self.is_number(value) and self.is_number(variable)):
                    raise TahaRuntimeError.type_error(
                        message="MINUS can only apply to two numbers.",
                        line=location.line,
                        column=location.column,
                    )

                return variable - value

            case TokenType.STAR_EQUAL:
                if not (self.is_number(value) and self.is_number(variable)):
                    raise TahaRuntimeError.type_error(
                        message="STAR can only apply to two numbers.",
                        line=location.line,
                        column=location.column,
                    )
                return variable * value

            case TokenType.SLASH_EQUAL:
                if not (self.is_number(value) and self.is_number(variable)):
                    raise TahaRuntimeError.type_error(
                        message="SLASH can only apply to two numbers.",
                        line=location.line,
                        column=location.column,
                    )

                if value == 0:
                    raise TahaRuntimeError.division_by_zero(
                        line=location.line, column=location.column
                    )

                return variable / value

            case TokenType.PERCENT_EQUAL:
                if not (self.is_number(value) and self.is_number(variable)):
                    raise TahaRuntimeError.type_error(
                        message="PERCENT can only apply to two numbers.",
                        line=location.line,
                        column=location.column,
                    )

                if value == 0:
                    raise TahaRuntimeError.division_by_zero(
                        line=location.line, column=location.column
                    )

                return variable % value

            case _:
                raise TahaRuntimeError.type_error(
                    message="Invalid operator for assignment",
                    line=location.line,
                    column=location.column,
                )

    def execute_while_statement(self, statement: WhileStatement, env: Environment):

        if type(self.execute_expression(expr=statement.condition, env=env)) != bool:
            raise TahaRuntimeError.unexpected_while_condition_type(
                line=statement.condition.location.line,
                column=statement.condition.location.column,
                condition_type=type(statement.condition.value).__name__,
            )

        while condition_value := self.execute_expression(
            expr=statement.condition, env=env
        ):

            for statement_ in statement.body.statements:
                self.execute_statement(statement=statement_, env=env)

    def execute_for_statement(self, statement: ForStatement, env: Environment):
        loop_env = Environment(parent=env)

        self.execute_let_statement(statement=statement.init, env=loop_env)

        if not (
            isinstance(statement.update, AssignmentStatement)
            or isinstance(statement.update, CompoundAssignmentStatement)
        ):
            raise TahaRuntimeError.unexpected_for_update_statement_type(
                line=statement.update.location.line,
                column=statement.update.location.column,
                update_type=type(statement.update).__name__,
            )

        while True:

            condition = self.execute_expression(statement.condition, loop_env)

            if type(condition) != bool:
                raise TahaRuntimeError.unexpected_for_condition_type(
                    line=statement.condition.location.line,
                    column=statement.condition.location.column,
                    condition_type=type(condition).__name__,
                )

            if condition:

                self.execute_block_statement(statement.body, loop_env)
                self.execute_statement(statement=statement.update, env=loop_env)

            else:
                return

    def execute_repeat_statement(self, statement: RepeatStatement, env: Environment):
        times_value = self.execute_expression(statement.times, env=env)

        if type(times_value) != int:
            raise TahaRuntimeError.unexpected_repeat_times_expression_type(
                line=statement.times.location.line,
                column=statement.times.location.column,
                times_type=type(times_value).__name__,
            )

        if times_value < 0:
            raise TahaRuntimeError.unexpected_repeat_times_expression_range(
                line=statement.times.location.line,
                column=statement.times.location.column,
                times_value=times_value,
            )

        for _ in range(times_value):
            self.execute_block_statement(statement=statement.body, env=env)

    def execute_return_statement(
            self, 
            statement: ReturnStatement, 
            env: Environment, 
            expected_value: TypeHint | None = None
        ):

        if statement.value is None:
            raise ReturnSignal(value=UNIT)

        if expected_value is not None:
            if not isinstance(statement.value, EXPECTED_TYPE_HINTS[expected_value]):
                raise TahaRuntimeError.unexpected_return_type_for_function(
                    line=statement.value.location.line,
                    column=statement.value.location.column,
                    got=type(statement.value).__name__,
                    expected=expected_value.name
                )

        value = self.execute_expression(expr=statement.value, env=env)

        raise ReturnSignal(value=value)

    def is_number(self, value: object) -> bool:
        return type(value) in (int, float)

    def can_compare_order(self, left: object, right: object) -> bool:
        if (
            self.is_number(left)
            and self.is_number(right)
            or type(left) is str
            and type(right) is str
        ):
            return True

        return False

    def is_compatible_type(self, old_value, new_value):
        if self.is_number(old_value) and self.is_number(new_value):
            return True

        return type(old_value) == type(new_value)

    def are_equal(self, left: object, right: object) -> bool:
        if (type(left) is bool and type(right) is not bool) or (
            type(left) is not bool and type(right) is bool
        ):
            return False
        else:
            return left == right
