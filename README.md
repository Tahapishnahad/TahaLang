# TahaLang

**A small, custom programming language and interpreter built with Python.**

<p align="center">
  <strong>Version 1.1.0</strong>
  <br>
  <img src="https://img.shields.io/badge/version-1.1.0-blue" alt="Version 1.1.0">
  <img src="https://img.shields.io/badge/python-3.11+-blue" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/tests-passing-brightgreen" alt="Tests Passing">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
</p>

---

## Overview

**TahaLang** is a lightweight, interpreted programming language developed from scratch using Python.

The project implements the fundamental stages of a programming language implementation, including lexical analysis, parsing, Abstract Syntax Tree (AST) construction, environment management, and interpretation.

TahaLang was designed as both a practical programming language project and an exploration of how programming languages work internally.

Rather than relying on existing interpreter frameworks, its core components were implemented independently.

Working on 1.2.0

## Syntax fast view
See [factorial](https://wikipedia.org/wiki/Factorial) algorithm with Tahalang:
```taha
function factorial(n) {
    if (n <= 1) { 
        return 1
    }
    return n * factorial(n - 1)
}
```


## Features

### Language Features

- Variable declarations
- Numbers (integers and floats), string, list, and boolean literals
- Arithmetic operations
- Comparison operators
- Assignment operators
- Unary operators
- While loops
- For Loops
- Repeat Loops
- Built-ins and Builtin Registry
- User-defined function registry
- Type conversion functions (`int` / `string` / `float`)
- Operator precedence
- Parenthesized expressions
- Conditional statements (`if` / `else`)
- Block statements
- Unit type
- Single-Line Comments
- Lexical scoping
- Runtime type checking
- Runtime error handling
- Error rendering

### Interpreter Architecture

TahaLang includes its own implementation of:

- **Lexer:** Converts source code into tokens.
- **Parser:** Converts tokens into an Abstract Syntax Tree.
- **AST:** Represents the program's syntactic structure.
- **Environment:** Stores variables and manages nested scopes.
- **Interpreter:** Evaluates expressions and executes statements.
- **Error Handling:** Provides structured lexical, syntax, and runtime errors.
- **CLI:** Allows users to execute `.taha` source files from the command line.

## Project Architecture

The execution pipeline follows this structure:

```text
Source Code (.taha)
       |
       v
     Lexer
       |
       v
     Tokens
       |
       v
     Parser
       |
       v
      AST
       |
       v
  Interpreter
       |
       v
   Environment
       |
       v
     Output or Error rendering
```

### Project Structure

```text
TahaLang/
│
├── .gitignore
├── main.py
├── lexer.py
├── parser.py
├── interpreter.py
├── ast_nodes.py
├── tokens.py
├── errors.py
├── taha_builtins.py
├── function_registry.py
├── diagnostics.py
├── type_hint.py
│
├── examples/
│   ├── factorial.taha
│   ├── is_prime.taha
│   ├── mango.taha
│   ├── paperworks.taha
│   ├── power.taha
│   ├── sum_list.taha
│   └── wolf.taha
│
├── tests/
│   ├── __init__.py
│   ├── test_lexer.py
│   ├── test_parser.py
│   ├── test_ast_nodes.py
│   ├── test_tokens.py
│   ├── test_interpreter.py
│   ├── test_errors.py
│   ├── test_builtins.py
│   ├── test_main.py
│   ├── test_function_registry.py
│   └── test_diagnostics.py
│
├── README.md
├── requirements.txt
└── LICENSE
```

## Getting Started

### Requirements

- Python 3.11 or newer
- pip
- Git (optional, for cloning the repository)

### Installation

Clone the repository:

```bash
git clone https://github.com/Tahapishnahad/TahaLang.git
```

Navigate to the project directory:

```bash
cd TahaLang
```

Install the development dependency:

```bash
pip install -r requirements.txt
```

## Running TahaLang

TahaLang source files use the `.taha` extension.

Create a file named `hello.taha`:

```taha
print("Hello, TahaLang!")
```

Run it using:

```bash
python main.py hello.taha
```

Expected output:

```text
Hello, TahaLang!
```

## Language Syntax

The syntax of this language can be considered a combination of the syntax of Python, C, and JavaScript. Some syntactic elements are also unique and novel—for instance, defining comments using `@`.

### Variables

Declare variables using `let`:

```taha
let age = 18
let name = "Jack"
let is_programmer = True

print(name)
print(age)
print(is_programmer)
```

Result:

```taha
Jack
18
True
```

Variables can also store computational values, such as `2 + 2`.

### Arithmetic Operations

TahaLang supports arithmetic expressions:

```taha
let a = 10
let b = 5

print(a + b)
print(a - b)
print(a * b)
print(a / b)
print(a % b)
```

Result:

```taha
15
5
50
2
0
```

Operator Descriptions:

- `+` -> Adds the left and right operands. It supports both numeric addition and string concatenation.

For Example:

```taha
let string = "String"

print(string + " Yes")
```

Result:

```taha
String Yes
```

- `-` -> Subtracts the right operand from the left operand.

- `*` -> Multiplies the left operand by the right operand.

- `/` -> Divides the left operand by the right operand.

- `%` -> Divides the left operand by the right operand and returns the remainder of the division.

### Comparison Operators

Supported comparison operators include:

```text
==
!=
<
<=
>
>=
```

Operator Descriptions:

- `==` (`EQUAL_EQUAL`): Returns `True` only if the left and right operands are equal.

- `!=` (`BANG_EQUAL`): Returns `True` only if the left and right operands are not equal.

- `<` (`LESS`): Returns `True` only if the left operand is less than the right operand.

- `<=` (`LESS_EQUAL`): Returns `True` only if the left operand is less than or equal to the right operand.

- `>` (`GREATER`): Returns `True` only if the left operand is greater than the right operand.

- `>=` (`GREATER_EQUAL`): Returns `True` only if the left operand is greater than or equal to the right operand.

- In case the inputs are strings, the language uses Lexicographical Comparison to compare them.


Example:

```taha
let age = 18
let animal = "cat"

print(age >= 18)
print(age == 18)
print(animal > "dog")
```

Result:
```taha
True
True
False
```

### Assignment Operators

Supported assignment operators include:

```text
=
+=
-=
*=
/=
%=
```

Operator Descriptions:

- `=`: Assigns the right-hand value to the variable on the left.

- `+=`: Adds the right operand to the variable's current value and assigns the result to that variable.

- `-=`: Subtracts the right operand from the variable's current value and assigns the result to that variable.

- `*=`: Multiplies the variable's current value by the right operand and assigns the result to that variable.

- `/=`: Divides the variable's current value by the right operand and assigns the result to that variable.

- `%=`: Calculates the remainder when the variable's current value is divided by the right operand and assigns the result to that variable.

Example:

```taha
let age = 18
let name = "Sarah"

age += 10
name += " Jane"
age *= 2

print(age)
print(name)

```

Result:
```taha
56
Sarah Jane
```

Note: TahaLang can assign float and int to each other, because both are NumberLiteral.

### Unary Operators

Supported unary operators include:

```text
-
!
```

Operator Descriptions:

- `-`: Returns the negated value of a number.

- `!`: Calculates and returns the inverse of Boolean values.

Example:
```taha
print(-20)
print(!True)
```

Result:
```
-20
False
```

### Conditional Statements

Use `if` and `else` to control program execution:

Example:

```taha
let age = 18

if (age >= 18) {
    print("Adult")
} else {
    print("Minor")
}
```

Result:

```
Adult
```

- `else` must come after the closing curly brace of the `if`.
- Parentheses are mandatory for writing conditions.

### Block Scope

Blocks create their own local environments.

A block can access variables declared in its parent scopes, but variables declared inside the block are not accessible outside it.

Example:

```taha
let value = 10

if (True) {
    let local_value = 20
    print(local_value)
}

print(value)
```

Result:

```
20
10
```

### Type conversion functions

Type conversion functions in TahaLang and also in other programing languages, must convert types into each other.

Supported functions:
```text
int(value)
string(value)
float(value)
```

- `int` -> Coverts string, int, float and boolean into int.

Example:
```taha
print(int(2))
print(int("4"))
print(int(3.3))
print(int(True))
print(int(False))
```

Result:
```text
2
4
3
1
0
```

- `string` -> Converts string, int, float and boolean into string.

Example:
```taha
print(string(2))
print(string("4"))
print(string(3.3))
print(string(True))
print(string(False))
```

Result:
```text
2
4
3.3
True
False
```

- `float` -> Converts string, int and float into float.

Example:
```taha
print(float(2))
print(float("4"))
print(float(3.3))
```

Result:
```text
2.0
4.0
3.3
```

Note: You can use the return value of these functions to do something like binary expressions

### Lists and Indexing

TahaLang supports lists.

Defining a list:
```taha
let list = [1, 2, 3]
```

Getting list / string element:
```taha
list[0]
list[1]
"StringString"[4]
```

Result:
```
1
2
n
```

A list can contain different types.
TahaLang has zero-based indexes.

### Builtins

TahaLang has built-in functions:

Available Built-in Functions:

```text
print(value)
len(value)
block_print(value)
```

- `print` -> Prints the value to the terminal.
- `len` ->  Returns the length of a list or a string.
- `block_print` -> Prints the value as an ascii art with block font to the terminal. It just supports string type for the value.

```taha
print("Something")
print(len([1, 2, 3]))
```

Result:

```taha
Something
3
```

`block_print` Example:
```taha
block_print("Hi!")
```

Result:
```taha

_|    _|  _|  _|  
_|    _|      _|  
_|_|_|_|  _|  _|  
_|    _|  _|      
_|    _|  _|  _| 

```

### While loop

The while loop repeatedly executes a block of statements as long as its condition evaluates to True.

- The condition must evaluate to a Boolean value.
- The condition is re-evaluated in each iteration.
- If the condition is `False` from the start, the body is not executed.
- The loop continues as long as the condition is `True`.
- If the condition never becomes `False`, the loop becomes infinite.
- While body can access variables declared in its parent scopes, but variables declared inside the block are not accessible outside it.

```taha
while (condition) {
  statement
}
```

Example:
```taha
let counter = 0

while (counter < 5) {
  print(counter)
  counter += 1
}

```

Result:
```
0
1
2
3
4
```

### For Loop

The `for` loop declares a variable and repeatedly executes a block of statements as long as its condition evaluates to `True`.

The loop consists of three parts:

- **Init:** Declares and initializes the loop variable. It executes only once, before the loop starts.
- **Condition:** Must evaluate to a Boolean value. The loop continues while the condition is `True`.
- **Update:** Executes once after the entire loop body has finished. It must be an assignment or compound assignment statement.

#### Features

- The condition must evaluate to a Boolean value.
- If the condition is `False` initially, the loop body is never executed.
- The loop continues until the condition becomes `False`.
- If the condition never becomes `False`, the loop runs indefinitely.
- The loop variable is scoped to the loop and cannot be accessed outside it.
- The loop body has its own scope.

#### Syntax

```taha
for (init; condition; update) {
    statements
}
```

#### Execution Order

1. Execute Init once.
2. Evaluate Condition.
3. If Condition is `False`, exit the loop.
4. Execute the body statements.
5. Execute Update.
6. Return to step 2.

#### Example

```taha
for (let i = 1; i <= 10; i += 1) {
    print(i)
}
```

**Output:**

```text
1
2
3
4
5
6
7
8
9
10
```

### Unit value

This value is something equal to `None` in python. It will be returned as default value of return statements.
Also when there is a side-effect only function or builtin, `unit` will be returned.

#### Example
```taha
function no_return() {

}

print(no_return())
```

**Output:**
```text
unit
```

Note: You can define `unit` as let statement value.
Note: If return statement doesn't have any expression for return, `unit` will be returned

## Repeat Loop

The `repeat` loop executes a block of statements a specified number of times.

### Syntax

```taha
repeat (times) {
    statements
}
```

The `times` expression determines how many times the loop body is executed.

### Examples

**1. Numeric value**

```taha
repeat (3) {
    print("Hello")
}
```

Output:

```text
Hello
Hello
Hello
```

**2. Arithmetic expression**

```taha
repeat (2 + 3) {
    print("TahaLang")
}
```

The expression is evaluated once before the loop starts.

**3. Variable**

```taha
let count = 4

repeat (count) {
    print("Running")
}
```

### Behavior

- The `times` expression is evaluated only once before execution.
- The expression must evaluate to an integer.
- Positive integers determine the number of iterations.
- A value of `0` skips the loop body entirely.
- Negative values cause a runtime error.
- Non-integer values cause a runtime error.
- The loop body is executed once per iteration.

### Runtime Errors

The `repeat` loop raises a runtime error when:

- The `times` expression evaluates to a non-integer value.
- The `times` expression evaluates to a negative integer.

For example:

```taha
repeat (-2) {
    print("Hello")
}
```

This produces a runtime error because negative iteration counts are not allowed.

```taha
repeat (2.5) {
    print("Hello")
}
```

This also produces a runtime error because the iteration count must be an integer.

### Zero Iterations

A zero iteration count is valid:

```taha
repeat (0) {
    print("This will not be printed")
}
```

The loop body is skipped completely.

### Single Line Comments

TahaLang supports single-line comments.
Comments are ignored by the interpreter.
`@` is used to start a comment.

```taha
let a = 10 @ Defining a variable
@ Comment
print(a) @ Printing
```

### Type Hints (NEW in 1.2.0)
You are not supposed to write type hints for every let statement, but if you write, Its value must be dissonant with its type hint.

Example:
```taha
let a: number = 20
```

- `number` -> Value must be int or float.
- `string` -> Value must be string.
- `boolean` -> Value must be boolean.
- `list` -> Value must be a list.

## Function Defining and Execution

### Overview

TahaLang supports user-defined functions, allowing developers to encapsulate reusable logic, pass arguments, and return values.

Function execution is handled by the Interpreter and integrates with the existing AST, Environment, and function registry architecture.

You can define return types(optional) in function signiture then you're supposed to return harmonic expressions.

We can define functions using `function` keyword.
```text
function function_name(parameters): return_type(optional) {
    statements
}
```

### Function Registration

When the Interpreter encounters a `FunctionDeclaration`, it registers the function in the `UserFunctionRegistry`.

Each function declaration contains:

- `name`: Function identifier.
- `parameters`: List of function parameters.
- `body`: Function body represented by a `BlockStatement`.
- `location`: Source location of the declaration.

User-defined functions cannot use the same names as built-in functions. Attempting to declare a function with a built-in name raises a `TahaRuntimeError`.

### Function Resolution

When a function call is evaluated, the Interpreter resolves its callee.

The resolution process distinguishes between:

1. Built-in functions registered in `BuiltinRegistry` builtins datas will be saved as a `Builtin` class.
2. User-defined functions registered in `UserFunctionRegistry`.

If the function does not exist, the Interpreter raises a `TahaRuntimeError`.

The callee must be an `Identifier`.

### Argument Evaluation

Before executing a function, its arguments are evaluated.

The evaluated arguments retain their source locations, allowing runtime errors to report meaningful line and column information.

The Interpreter validates the number of supplied arguments against the function's parameter count.

An invalid argument count raises a `TahaRuntimeError`.

### User Function Execution

Each user-defined function executes inside its own local environment.

The local environment is created with the caller's environment as its parent:

- Local variables take precedence over variables in outer environments.
- Functions can access variables from their outer environment.
- Parameters are defined in the local environment.
- Local variables do not leak into the outer environment.

Arguments are bound to parameters in declaration order.

### Return Statements

Functions support explicit return statements.

A return statement:

- Evaluates its expression, if one is provided.
- Immediately exits the current function.
- Returns the evaluated value to the caller.

A return statement without an expression returns `unit`.

If execution reaches the end of a function without encountering a return statement, the function returns `unit`.

The interpreter uses an internal return signal to propagate return statements through nested statement execution until the function execution boundary handles the signal.

### Built-in Function Compatibility

Function execution preserves compatibility with existing built-in functions.

Built-in functions receive evaluated argument values along with their source locations, allowing them to report precise runtime errors.

### Architecture

The function execution flow can be summarized as:

`FunctionDeclaration → UserFunctionRegistry → Function Resolution → Argument Evaluation → Local Environment → Statement Execution → Return Value`

### Example
```taha
function say(content) {
    return content
}

print(say("Hello"))
```

## Error Handling

TahaLang provides a structured error-handling system to identify and report errors during different stages of program execution.

All language errors inherit from the base `TahaLangError` class.

### Error Types

TahaLang defines three main categories of errors:

#### 1. Lexical Errors

`LexicalError` is raised when the lexer encounters invalid characters, malformed escape sequences, or invalid string literals.

Examples include:

- Unexpected characters
- Malformed numeric literals, such as `12.` and `.33`
- Unexpected escape sequences
- Newlines inside string literals
- Unterminated strings

#### 2. Syntax Errors

`TahaSyntaxError` is raised when the parser encounters invalid syntax or unexpected tokens while parsing a program.

Examples include:

- Unexpected token types
- Unexpected end of file (EOF)
- Invalid expressions
- Unexpected commas in lists or function arguments
- Missing expressions after commas
- Invalid expressions used for indexing
- Unexpected comma in function parameters
- Unexpected comma at the end of function parameters
- Invalid function name
- Repeated function parameter name
- Nested functions
- Out of function, `return` statement

#### 3. Runtime Errors

`TahaRuntimeError` is raised when an error occurs during program execution.

Examples include:

- Division by zero
- Undefined variables
- Assignments to undefined variables
- Invalid assignment types
- Duplicate variable declarations
- Invalid operand types
- Invalid objects or indexes in index expressions
- Invalid function calls or argument counts
- Invalid built-in function arguments
- Invalid `while` loop condition types
- Invalid `for` loop condition types
- Invalid `for` loop update types
- The `times` expression evaluates to a non-integer value.
- The `times` expression evaluates to a negative integer.
- Function name is already defined.
- Calling an undefined function.
- User function name couldn't be a buitlin name.
- Dissonant Type Hint

### Error Information

Every TahaLang error contains the following information:

- **Error Type:** The name of the error class.
- **Line:** The line number where the error occurred.
- **Column:** The column number where the error occurred.
- **Message:** A description of the error.

Errors are formatted using the following structure:

```text
Traceback:
    Error occurred in 'FILE_NAME':
    ERROR_MESSAGE

        ln: LINE, col: COLUMN:
            ERROR_LINE
                  ^(LOCATOR)
```

## Error Diagnostics

TahaLang provides a source-aware error reporting system that helps developers identify and debug errors more easily.

When a syntax or runtime error occurs, TahaLang displays detailed diagnostic information, including the source file, error message, line number, column number, and the exact location of the error in the source code.

### Error Output

For example, consider the following source code:

```taha
let age = 15
print(unknown_value)
```

TahaLang produces an error report similar to this:

```text
Traceback:
    Error occurred in 'code.taha':
    Undefined variable 'unknown_value'

        ln: 2, col: 7:
            print(unknown_value)
                  ^
```

### Diagnostic Components

The error report contains the following information:

- **Filename:** Identifies the source file where the error occurred.
- **Error Message:** Describes the type and cause of the error.
- **Line Number:** Specifies the line containing the error.
- **Column Number:** Specifies the column where the error was detected.
- **Source Highlighting:** Displays the relevant source line and uses a caret (`^`) to indicate the error location.

### Internal Architecture

The diagnostic system consists of two main components:

- **SourceFile:** Stores source file information, including its name and content, and provides access to individual source lines.
- **ErrorRenderer:** Generates readable diagnostic reports using error information and the corresponding source file.

This separation keeps source management independent from error formatting and makes the diagnostic system easier to maintain and extend.

## Testing

TahaLang uses **pytest** for automated testing.

Run the complete test suite:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest tests/test_main.py -v
```

The test suite covers the language components and CLI behavior, including successful execution and error handling.

## Version 1.1.0

**TahaLang 1.1.0** a very large step to a better language.

The initial release includes:

- All `1.0.0` version features.
- Assignment operators.
- Type conversion functions.
- Lists and Indexing
- Builtins
- While loop
- For loop
- Unit value
- Repeat loop
- Single line comments
- User-defined functions.
- Function execution
- Error diagnostics
- 609 passing tests
- Examples directory

The use of AI in this version was very limited.
Now you can write real scripts with TahaLang!

## Version 1.0.0

**TahaLang 1.0.0** represents the first stable milestone of the project.

The initial release includes:

- A complete lexer and parser
- AST-based program representation
- Variable and environment management
- Expression evaluation
- Statement and conditional execution
- Assignment to variables
- Nested block scopes
- Structured error handling
- Command-line execution
- Automated tests

## Future Development

Potential directions for future versions include:

- Add string methods (strip(), upper(), ...)
- Add list methods (append(), count(), ...)
- Add or / and operators.

## Author

**Taha Pishnahad**

GitHub: [@Tahapishnahad](https://github.com/Tahapishnahad)

## Acknowledgements

This project was designed and implemented by **Taha Pishnahad**.

AI assistance was used during development for technical discussions, code reviews and debugging guidance. (No Code)

The project architecture, implementation decisions, and final development work were directed and carried out by the author.

Make me happy with a star !

---

<p align="center">
  <strong>TahaLang 1.1.0</strong>
  <br>
  Built from scratch with Python. No frameworks.
</p>
