
from ast_nodes import FunctionDeclaration, SourceLocation
from errors import TahaRuntimeError

class UserFunctionRegistry:
    def __init__(self):
        self.functions: dict[str, FunctionDeclaration] = {}

    def register(self, function: FunctionDeclaration) -> None:
        if function.name in self.functions:
            raise TahaRuntimeError.function_name_already_defined(
                line=function.location.line,
                column=function.location.column,
                function_name=function.name
            )

        self.functions[function.name] = function

    def get(self, name: str, location: SourceLocation) -> FunctionDeclaration:
        if name not in self.functions:
            raise TahaRuntimeError.trying_to_access_undefined_function(
                line=location.line,
                column=location.column,
                function_name=name
            )

        return self.functions[name]

    def exists(self, name) -> bool:
        return name in self.functions