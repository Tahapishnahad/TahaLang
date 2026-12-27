# errors.py


class TahaLangError(Exception):
    """
    Main error class.

    Parent Class:
        Exception
    """

    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(message)

    def __str__(self):
        return f"{type(self).__name__} at line {self.line}, column {self.column}: {self.message}"


class LexicalError(TahaLangError):
    """
    Erorrs who will be raised by the lexer.

    Parent Class:
        TahaLangError
    """

    def __init__(self, message, line, column):
        super().__init__(message, line, column)

    @classmethod
    def unexpected_number(cls, line, column):
        return cls(f"Unexpected number.", line, column)

    @classmethod
    def unexpected_character(cls, char, line, column):
        return cls(f"Unexpected character {char!r}.", line, column)

    @classmethod
    def unexpected_escape(cls, line, column):
        return cls(f"Unexpected escape sequence.", line, column)

    @classmethod
    def newline_in_string(cls, line, column):
        return cls("Newline inside string literal.", line, column)

    @classmethod
    def unterminated_string(cls, line, column):
        return cls("Unterminated string.", line, column)


class TahaSyntaxError(TahaLangError):
    """
    Errors who will be raised by parser. like, (let = a 2)

    Parent Class:
        TahaLangError
    """

    def __init__(self, message, line, column):
        super().__init__(message, line, column)

    @classmethod
    def unexpected_token_type(cls, line, column, expected, got):
        return cls(f"Unexpected token type: {got}, expected: {expected}", line, column)

    @classmethod
    def expected_primary(cls, line, column, got):
        return cls(
            f"Expected INTEGER, FLOAT, STRING, TRUE, FALSE, IDENTIFIER, LIST got: {got}",
            line,
            column,
        )

    @classmethod
    def expected_identifier(cls, line, column, got):
        return cls(f"Expected IDENTIFIER, got: {got}", line, column)

    @classmethod
    def repeated_parameter(cls, line, column, name):
        return cls(f"{name!r} is already in parameters.", line, column)

    @classmethod
    def unexpected_eof(cls, line, column, expected):
        return cls(f"Unexpected EOF, expected: {expected}", line, column)

    @classmethod
    def invalid_expression(cls, line, column):
        return cls("Invalid expression.", line, column)

    @classmethod
    def expected_eof_or_newline(cls, line, column, got):
        return cls(f"Expected EOF or NEWLINE, got: {got}", line, column)

    @classmethod
    def unexpected_comma_in_list_expression(cls, line, column):
        return cls("Unexpected COMMA in list expression", line, column)

    @classmethod
    def unexpected_comma_in_call_expression(cls, line, column):
        return cls("Unexpected COMMA in callable arguments", line, column)

    @classmethod
    def unexpected_comma_in_function_parameters(cls, line, column):
        return cls("Unexpected COMMA in function parameters.", line, column)

    @classmethod
    def unexpected_comma_at_end_in_function_parameters(cls, line, column):
        return cls(
            "Unexpected COMMA (at the end) in function parameters.",
            line,
            column,
        )

    @classmethod
    def invalid_function_name(cls, line, column, got):
        return cls(
            f"Invalid function name. expected IDENTIFIER, got: {got}.",
            line,
            column,
        )

    @classmethod
    def unexpected_comma_at_end_in_call_expression(cls, line, column):
        return cls("Unexpected COMMA (at the end) in callable arguments", line, column)

    @classmethod
    def expected_comma_or_right_paren_in_call_expression(cls, line, column):
        return cls(
            "Expected COMMA or RIGHT_PAREN at the end in callable expression",
            line,
            column,
        )

    @classmethod
    def expected_comma_or_right_paren_in_function_declaration(cls, line, column):
        return cls(
            "Expected COMMA or RIGHT_PAREN at the end in function declaration",
            line,
            column,
        )

    @classmethod
    def expected_expression_after_comma(cls, line, column, got):
        return cls(f"Expected Expression after COMMA. got: {got}", line, column)

    @classmethod
    def expected_list_or_identifier_for_postfix(cls, line, column, got):
        return cls(
            f"Expected list or identifier for locating index. got: {got}",
            line,
            column,
        )

    @classmethod
    def nested_function(cls, line, column):
        return cls("Nested functions are not allowed", line, column)

    @classmethod
    def invalid_type_hint_type(cls, invalid_type_name, line, column):
        return cls(f"Invalid type hint type {invalid_type_name!r}, expected: IDENTIFIER", line, column)

    @classmethod
    def invalid_type_hint_name(cls, invalid_name, line, column):
        return cls(f"Invalid type hint name {invalid_name!r}, expected: 'number', 'string', 'boolean', 'list'", line, column)

    @classmethod
    def out_of_function_return_statement(cls, line, column):
        return cls("Return statements must be in function scope", line, column)


class TahaRuntimeError(TahaLangError):
    """
    Errors who will be raised in runtime.

    Parent Class:
        TahaLangError
    """

    def __init__(self, message, line, column):
        super().__init__(message, line, column)

    @classmethod
    def division_by_zero(cls, line, column):
        return cls("Division by zero.", line, column)

    @classmethod
    def undefined_variable(cls, line, column, name):
        return cls(f"Undefined variable {name!r}", line, column)

    @classmethod
    def undefined_variable_assignment(cls, line, column, name):
        return cls(f"Undefined variable {name!r} for assigning value.", line, column)

    @classmethod
    def invalid_assignment_value_type(cls, line, column, got, expected):
        return cls(f"Can't assign {got} to {expected}.", line, column)

    @classmethod
    def type_error(cls, message, line, column):
        return cls(message, line, column)

    @classmethod
    def variable_already_defined(cls, name, line, column):
        return cls(f"{name!r} is already defined.", line, column)

    @classmethod
    def nested_list(cls, line, column):
        return cls(
            "Nested list. Can't define list expression in another one.",
            line,
            column,
        )

    @classmethod
    def invalid_object_for_index_expression(cls, line, column, got):
        return cls(
            f"Invalid object for index expression, expected iterable got {got}",
            line,
            column,
        )

    @classmethod
    def invalid_index(cls, max_index, got_index, line, column):
        return cls(
            f"Iterable's max index is {max_index}, got: {got_index}",
            line,
            column,
        )

    @classmethod
    def negative_index(cls, got, line, column):
        return cls(
            f"Iterable's index couldn't be negative. index: {got}",
            line,
            column,
        )

    @classmethod
    def invalid_type_index(cls, got, line, column):
        return cls(f"Iterable's index must be int. got: {got}", line, column)

    @classmethod
    def zero_index(cls, line, column):
        return cls(
            "Cannot access an index because the iterable is empty.",
            line,
            column,
        )

    @classmethod
    def invalid_function_callee(cls, line, column, got):
        return cls(
            f"Function's callee(name) must be Identifier. got: {got}",
            line,
            column,
        )

    @classmethod
    def invalid_function_argument_counts(
        cls, line, column, function_name, expected_arguments, got_arguments
    ):
        return cls(
            f"Function {function_name!r} expects {expected_arguments} argument(s), got {got_arguments}",
            line,
            column,
        )

    @classmethod
    def trying_for_accessing_to_an_invalid_function_in_registry(
        cls, line, column, function_name
    ):
        return cls(
            f"Trying for access to an invalid function. {function_name} is not defined in function registry",
            line,
            column,
        )

    @classmethod
    def unexpected_type_for_len_function_argument(cls, line, column, argument_type):
        return cls(
            f"'len' function argument must be list or string. got: {argument_type}",
            line,
            column,
        )

    @classmethod
    def unexpected_while_condition_type(cls, line, column, condition_type):
        return cls(
            f"While condition must be a boolean, got {condition_type}.",
            line,
            column,
        )

    @classmethod
    def unexpected_for_condition_type(cls, line, column, condition_type):
        return cls(
            f"For condition must be a boolean, got {condition_type}.",
            line,
            column,
        )

    @classmethod
    def unexpected_for_update_statement_type(cls, line, column, update_type):
        return cls(
            f"For update must be an assignment (=, +=, -=, *=, /=, %=), got {update_type}.",
            line,
            column,
        )

    @classmethod
    def unexpected_repeat_times_expression_type(cls, line, column, times_type):
        return cls(f"Repeat 'times' must be int, got {times_type}.", line, column)

    @classmethod
    def unexpected_repeat_times_expression_range(cls, line, column, times_value):
        return cls(
            f"Repeat 'times' must be positive or zero, got {times_value}.",
            line,
            column,
        )

    @classmethod
    def function_name_already_defined(cls, line, column, function_name):
        return cls(f"{function_name!r} is already defined.", line, column)

    @classmethod
    def trying_to_access_undefined_function(cls, line, column, function_name):
        return cls(f"{function_name!r} is not defined yet.", line, column)

    @classmethod
    def user_function_name_could_not_be_a_buitlin_name(
        cls, line, column, function_name
    ):
        return cls(
            f"User-defined function {function_name!r} could not be same with a builtin name.",
            line,
            column,
        )

    @classmethod
    def invalid_type_for_conversion(
        cls,
        line,
        column,
        invalid_type_name,
        target_type,
        allowed: str,  # type, type2, type3 ...
    ):
        return cls(
            f"Can not convert {invalid_type_name} into {target_type}. allowed: {allowed}",
            line,
            column,
        )

    @classmethod
    def can_not_convert_string_value_into_int(cls, line, column, value):
        return cls(
            f"Can not convert {value!r} string into int value because of invalid data",
            line,
            column,
        )

    @classmethod
    def can_not_convert_string_value_into_float(cls, line, column, value):
        return cls(
            f"Can not convert {value!r} string into float value because of invalid data",
            line,
            column,
        )

    @classmethod
    def dissonant_type_hint(
            cls,
            line,
            column,
            type_hint,
            actual_type,
            variable_name
    ):

        return cls(
            f"{variable_name!r} type hint is {type_hint!r} but the value's type is {actual_type}",
            line,
            column
        )

    @classmethod
    def unexpected_return_type_for_function(cls, line, column, got, expected):
        return cls(
            f"Unexpected return type for function. expected: {expected}, got: {got}",
            line,
            column
        )


class ReturnSignal(Exception):
    """
    A return signal who will be raised when found a return statement in runtime.
    """

    def __init__(self, value):
        self.value = value
