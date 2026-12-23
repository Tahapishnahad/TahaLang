# parser.py

from tokens import Token, TokenType
from errors import TahaSyntaxError
from type_hint import TypeHint
from ast_nodes import (
    Program,
    Statement,
    SourceLocation,
    LetStatement,
    BlockStatement,
    IfStatement,
    NumberLiteral,
    StringLiteral,
    BooleanLiteral,
    Identifier,
    BinaryExpression,
    UnaryExpression,
    ListExpression,
    IndexExpression,
    CallExpression,
    CallStatement,
    AssignmentStatement,
    CompoundAssignmentStatement,
    WhileStatement,
    ForStatement,
    RepeatStatement,
    FunctionDeclaration,
    Parameter,
    ReturnStatement,
    UnitLiteral
)

UNARY_OPERATORS = {TokenType.MINUS, TokenType.BANG}

PRECEDENCE = {
    TokenType.EQUAL_EQUAL: 1,
    TokenType.BANG_EQUAL: 1,
    TokenType.LESS: 2,
    TokenType.LESS_EQUAL: 2,
    TokenType.GREATER: 2,
    TokenType.GREATER_EQUAL: 2,
    TokenType.PLUS: 3,
    TokenType.MINUS: 3,
    TokenType.STAR: 4,
    TokenType.SLASH: 4,
    TokenType.PERCENT: 4,
}

COMPOUND_OPERATOR = {
    TokenType.PLUS_EQUAL,
    TokenType.MINUS_EQUAL,
    TokenType.STAR_EQUAL,
    TokenType.SLASH_EQUAL,
    TokenType.PERCENT_EQUAL,
}

TYPE_HINTS = {
    "number": TypeHint.NUMBER,
    "string": TypeHint.STRING,
    "boolean": TypeHint.BOOLEAN,
    "list": TypeHint.LIST
}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.is_in_function = False

    def parse(self):
        statements = []

        while self.current.type != TokenType.EOF:
            self.skip_newlines()

            if self.current.type == TokenType.EOF:
                break

            statements.append(self.parse_statement())

            if self.current.type not in (TokenType.EOF, TokenType.NEWLINE):
                raise TahaSyntaxError.expected_eof_or_newline(
                    self.current.line,
                    self.current.column,
                    self.current.type.name,
                )

        return Program(statements)

    def parse_statement(self):
        match self.current.type:
            case TokenType.LET:
                return self.parse_let_statement()

            case TokenType.IDENTIFIER:
                expression = self.parse_postfix()

                if isinstance(expression, CallExpression):
                    return CallStatement(call=expression)

                elif isinstance(expression, Identifier):
                    return self.parse_assignment_statement(expression)

            case TokenType.FOR:
                return self.parse_for_statement()

            case TokenType.IF:
                return self.parse_if_statement()

            case TokenType.WHILE:
                return self.parse_while_statement()

            case TokenType.REPEAT:
                return self.parse_repeat_statement()

            case TokenType.FUNCTION:
                return self.parse_function_declaration()

            case TokenType.RETURN:
                return self.parse_return_statement()

            case _:
                raise TahaSyntaxError.unexpected_token_type(
                    self.current.line,
                    self.current.column,
                    Statement.__name__,
                    self.current.type.name,
                )

    def parse_let_statement(self):
        location = SourceLocation(self.current.line, self.current.column)
        self.advance()  # Use 'let'

        identifier = self.consume(TokenType.IDENTIFIER)
        type_hint = None

        if self.current.type == TokenType.COLON:
            self.advance()

            if self.current.type != TokenType.IDENTIFIER:
                raise TahaSyntaxError.invalid_type_hint_type(
                    invalid_type_name=self.current.type.name,
                    line=self.current.line,
                    column=self.current.column
                )

            if self.current.value not in TYPE_HINTS:
                raise TahaSyntaxError.invalid_type_hint_name(
                    invalid_name=self.current.value,
                    line=self.current.line,
                    column=self.current.column
                )

            type_hint = TYPE_HINTS[self.current.value]

            self.advance()

        self.consume(TokenType.EQUAL)

        value = self.parse_expression()

        return LetStatement(
            name=identifier.value, value=value, location=location, type_hint=type_hint
        )

    def parse_if_statement(self):
        location = SourceLocation(self.current.line, self.current.column)
        self.advance()

        self.consume(TokenType.LEFT_PAREN)
        condition = self.parse_expression()
        self.consume(TokenType.RIGHT_PAREN)

        then_block = self.parse_block_statement()

        if self.current.type == TokenType.ELSE:
            self.advance()
            else_block = self.parse_block_statement()

            return IfStatement(
                condition=condition,
                then_branch=then_block,
                location=location,
                else_branch=else_block,
            )

        return IfStatement(
            condition=condition, then_branch=then_block, location=location
        )

    def parse_block_statement(self):
        location = self.get_location(self.current)
        self.consume(TokenType.LEFT_BRACE)

        statements = []

        while True:
            self.skip_newlines()

            if self.check(TokenType.EOF):
                raise TahaSyntaxError.unexpected_token_type(
                    self.current.line,
                    self.current.column,
                    expected=TokenType.RIGHT_BRACE.name,
                    got=TokenType.EOF.name,
                )

            if self.check(TokenType.RIGHT_BRACE):
                break

            statements.append(self.parse_statement())

            if not self.check(TokenType.RIGHT_BRACE):
                self.consume(TokenType.NEWLINE)

        self.consume(TokenType.RIGHT_BRACE)

        return BlockStatement(statements=statements, location=location)

    def parse_assignment_statement(self, identifier: Identifier):
        operator = self.advance()

        if operator.type == TokenType.EQUAL:
            value_expr = self.parse_expression()
            return AssignmentStatement(
                name=identifier.name,
                value=value_expr,
                location=identifier.location,
            )

        elif operator.type in COMPOUND_OPERATOR:
            return self.parse_compound_assignment_statement(
                identifier=identifier, token_type=operator.type
            )
        else:
            raise TahaSyntaxError.unexpected_token_type(
                line=operator.line,
                column=operator.column,
                expected="EQUAL, PLUS_EQUAL, MINUS_EQUAL, STAR_EQUAL, SLASH_EQUAL, PERCENT_EQUAL",
                got=operator.type.name,
            )

    def parse_compound_assignment_statement(
        self, identifier: Identifier, token_type: TokenType
    ):

        value_expr = self.parse_expression()

        return CompoundAssignmentStatement(
            name=identifier.name,
            operator=token_type,
            value=value_expr,
            location=identifier.location,
        )

    def parse_while_statement(self):
        location = self.get_location(self.current)
        self.advance()

        self.consume(TokenType.LEFT_PAREN)
        condition = self.parse_expression()
        self.consume(TokenType.RIGHT_PAREN)

        block = self.parse_block_statement()

        return WhileStatement(
            condition=condition, body=block, location=location
        )

    def parse_for_statement(self):
        location = self.get_location(self.current)
        self.advance()

        self.consume(TokenType.LEFT_PAREN)
        init = self.parse_let_statement()
        self.consume(TokenType.SEMICOLON)
        condition = self.parse_expression()
        self.consume(TokenType.SEMICOLON)
        update = self.parse_statement()
        self.consume(TokenType.RIGHT_PAREN)

        body = self.parse_block_statement()

        return ForStatement(
            init=init,
            condition=condition,
            update=update,
            body=body,
            location=location,
        )

    def parse_repeat_statement(self):
        location = self.get_location(self.current)
        self.advance()

        self.consume(TokenType.LEFT_PAREN)
        times = self.parse_expression()
        self.consume(TokenType.RIGHT_PAREN)

        body = self.parse_block_statement()

        return RepeatStatement(times=times, body=body, location=location)

    def parse_function_declaration(self):

        if self.is_in_function:
            raise TahaSyntaxError.nested_function(
                line=self.current.line, column=self.current.column
            )

        try:
            location = self.get_location(self.current)
            self.advance()
            name = self.parse_primary()

            if not isinstance(name, Identifier):
                raise TahaSyntaxError.invalid_function_name(
                    line=name.location.line,
                    column=name.location.column,
                    got=type(name).__name__,
                )

            self.consume(TokenType.LEFT_PAREN)
            parameters = []
            parameter_names = set()

            while self.current.type != TokenType.RIGHT_PAREN:
                if self.current.type == TokenType.COMMA:
                    raise TahaSyntaxError.unexpected_comma_in_function_parameters(
                        line=self.current.line, column=self.current.column
                    )
                if self.current.type == TokenType.RIGHT_PAREN:
                    break
                parameter = self.parse_parameter()
                if parameter.name in parameter_names:
                    raise TahaSyntaxError.repeated_parameter(
                        line=parameter.location.line,
                        column=parameter.location.column,
                        name=parameter.name,
                    )
                parameters.append(parameter)
                parameter_names.add(parameter.name)
                if self.current.type not in (
                    TokenType.COMMA,
                    TokenType.RIGHT_PAREN,
                ):
                    raise TahaSyntaxError.expected_comma_or_right_paren_in_function_declaration(
                        line=self.current.line, column=self.current.column
                    )
                if self.current.type == TokenType.RIGHT_PAREN:
                    break
                self.consume(TokenType.COMMA)
                if self.current.type == TokenType.RIGHT_PAREN:
                    raise TahaSyntaxError.unexpected_comma_at_end_in_function_parameters(
                        line=self.current.line, column=self.current.column
                    )
                if self.current.type == TokenType.COMMA:
                    raise TahaSyntaxError.unexpected_comma_in_function_parameters(
                        line=self.current.line, column=self.current.column
                    )

            self.consume(TokenType.RIGHT_PAREN)

            return_type = None
            if self.current.type == TokenType.COLON:
                self.advance()

                if self.current.type != TokenType.IDENTIFIER:
                    raise TahaSyntaxError.invalid_type_hint_type(
                        invalid_type_name=self.current.type.name,
                        line=self.current.line,
                        column=self.current.column
                    )

                if self.current.value not in TYPE_HINTS:
                    raise TahaSyntaxError.invalid_type_hint_name(
                        invalid_name=self.current.value,
                        line=self.current.line,
                        column=self.current.column
                    )

                return_type = TYPE_HINTS[self.current.value]

                self.advance()

            self.is_in_function = True

            body = self.parse_block_statement()

            return FunctionDeclaration(
                name=name.name,
                parameters=parameters,
                body=body,
                location=location,
                return_type=return_type
            )

        finally:
            self.is_in_function = False

    def parse_return_statement(self):
        if not self.is_in_function:
            raise TahaSyntaxError.out_of_function_return_statement(
                line=self.current.line, column=self.current.column
            )

        location = self.get_location(self.current)

        self.advance()

        if self.current.type in (TokenType.NEWLINE, TokenType.RIGHT_BRACE):
            return ReturnStatement(value=None, location=location)

        value = self.parse_expression()

        return ReturnStatement(value=value, location=location)

    def parse_parameter(self):
        parameter = self.parse_primary()

        if not isinstance(parameter, Identifier):
            raise TahaSyntaxError.expected_identifier(
                line=parameter.location.line,
                column=parameter.location.column,
                got=type(parameter).__name__,
            )

        return Parameter(name=parameter.name, location=parameter.location)

    def parse_expression(self):
        return self.parse_binary_expression(1)

    def parse_primary(self):
        token = self.current
        location = self.get_location(token)

        match token.type:
            case TokenType.INTEGER:
                return self._parse_literal(
                    token, int(token.value), NumberLiteral
                )

            case TokenType.FLOAT:
                return self._parse_literal(
                    token, float(token.value), NumberLiteral
                )

            case TokenType.STRING:
                return self._parse_literal(token, token.value, StringLiteral)

            case TokenType.TRUE:
                return self._parse_literal(token, True, BooleanLiteral)

            case TokenType.FALSE:
                return self._parse_literal(token, False, BooleanLiteral)

            case TokenType.UNIT:
                return self._parse_unit(self.current)
                
            case TokenType.LEFT_SQBRACKET:
                return self.parse_list_expression()

            case TokenType.IDENTIFIER:
                self.advance()
                return Identifier(token.value, location)

            case TokenType.LEFT_PAREN:
                self.advance()
                expression = self.parse_expression()
                self.consume(TokenType.RIGHT_PAREN)
                return expression

            case _:
                raise TahaSyntaxError.invalid_expression(
                    location.line, location.column
                )

    def _parse_unit(self, token):
        self.advance()

        return UnitLiteral(location=self.get_location(token))

    def _parse_literal(self, token, value, literal_class):
        self.advance()

        return literal_class(value, self.get_location(token))

    def parse_binary_expression(self, min_precedence: int):
        left = self.parse_unary()

        while True:
            current_token = self.current

            if current_token.type not in PRECEDENCE:
                break

            precedence = PRECEDENCE[current_token.type]

            if precedence < min_precedence:
                break

            operator_token = self.advance()
            right = self.parse_binary_expression(precedence + 1)

            left = BinaryExpression(
                left=left,
                operator=operator_token.type,
                right=right,
                location=left.location,
            )

        return left

    def parse_unary(self):
        current_token = self.current
        location = self.get_location(current_token)

        if current_token.type in UNARY_OPERATORS:
            self.advance()
            operand = self.parse_unary()

            return UnaryExpression(
                operand=operand, operator=current_token.type, location=location
            )

        return self.parse_postfix()

    def parse_postfix(self):

        object_expr = self.parse_primary()

        if (
            isinstance(object_expr, Identifier)
            and self.current.type == TokenType.LEFT_PAREN
        ):

            self.consume(TokenType.LEFT_PAREN)

            arguments = []

            while self.current.type != TokenType.RIGHT_PAREN:
                if self.current.type == TokenType.COMMA:
                    raise TahaSyntaxError.unexpected_comma_in_call_expression(
                        line=self.current.line, column=self.current.column
                    )

                arguments.append(self.parse_expression())

                if self.current.type not in (
                    TokenType.COMMA,
                    TokenType.RIGHT_PAREN,
                ):
                    raise TahaSyntaxError.expected_comma_or_right_paren_in_call_expression(
                        line=self.current.line, column=self.current.column
                    )

                if self.current.type == TokenType.COMMA:
                    self.advance()
                    if self.current.type == TokenType.RIGHT_PAREN:
                        raise TahaSyntaxError.unexpected_comma_at_end_in_call_expression(
                            line=self.current.line, column=self.current.column
                        )

            self.consume(TokenType.RIGHT_PAREN)

            return CallExpression(
                callee=object_expr,
                arguments=arguments,
                location=object_expr.location,
            )

        if self.current.type != TokenType.LEFT_SQBRACKET:
            return object_expr

        self.consume(TokenType.LEFT_SQBRACKET)

        index = self.parse_expression()

        self.consume(TokenType.RIGHT_SQBRACKET)

        return IndexExpression(
            object=object_expr, index=index, location=object_expr.location
        )

    def parse_list_expression(self):
        location = SourceLocation(self.current.line, self.current.column)
        self.consume(TokenType.LEFT_SQBRACKET)
        list_elements = []

        waiting_for_element = True

        while self.current.type != TokenType.RIGHT_SQBRACKET:
            if self.current.type == TokenType.COMMA:
                if not list_elements:
                    raise TahaSyntaxError.unexpected_comma_in_list_expression(
                        line=self.current.line, column=self.current.column
                    )

                else:
                    waiting_for_element = True
                    self.advance()

                    if self.current.type == TokenType.COMMA:
                        raise TahaSyntaxError.unexpected_comma_in_list_expression(
                            line=self.current.line, column=self.current.column
                        )

            if waiting_for_element:

                list_elements.append(self.parse_expression())
                waiting_for_element = False

            if self.current.type not in (
                TokenType.COMMA,
                TokenType.RIGHT_SQBRACKET,
            ):
                raise TahaSyntaxError.unexpected_token_type(
                    line=self.current.line,
                    column=self.current.column,
                    expected="COMMA, RIGHT_SQBRACKET",
                    got=self.current.type,
                )

        self.consume(TokenType.RIGHT_SQBRACKET)

        return ListExpression(elements=list_elements, location=location)

    @property
    def current(self) -> Token:
        return self.tokens[self.position]

    @property
    def tokens(self):
        return self._tokens

    @tokens.setter
    def tokens(self, tokens):

        validate_eof_count = (
            sum(token.type == TokenType.EOF for token in tokens) == 1
        )

        if len(tokens) == 0:
            raise ValueError(
                "Inner Error: Empty tokens is invalid. checkout lexer.py"
            )

        validate_types = all(isinstance(token, Token) for token in tokens)

        if not validate_types:
            raise ValueError("Inner Error: 'tokens' members must be Token.")

        validate_eof_position = tokens[-1].type == TokenType.EOF

        if not validate_eof_count or not validate_eof_position:
            raise ValueError(
                "Inner Error: EOF not found or It's at incorrect position. checkout lexer.py"
            )

        self._tokens = list(tokens)

    def advance(self) -> Token:

        if self.position > len(self.tokens) - 1 or self.position < 0:
            raise ValueError(
                "Inner Error: Invalid position for current tokens list."
            )

        if self.current.type == TokenType.EOF:
            return self.current

        current_token = self.current
        self.position += 1

        return current_token

    def check(self, token_type: TokenType) -> bool:
        return self.current.type == token_type

    def consume(self, token_type: TokenType):
        current_token = self.current

        if current_token.type != token_type:
            raise TahaSyntaxError.unexpected_token_type(
                line=current_token.line,
                column=current_token.column,
                expected=token_type.name,
                got=current_token.type.name,
            )

        self.advance()
        return current_token

    def get_location(self, token: Token) -> SourceLocation:
        return SourceLocation(line=token.line, column=token.column)

    def skip_newlines(self):
        while self.check(TokenType.NEWLINE):
            self.advance()
