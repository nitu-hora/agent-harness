from tools import tool, TOOLS, check_args


@tool
def add(a: int, b: int = 2):
    """Add two numbers."""
    return a + b


print(check_args("add", {"a": 5, "b": 7}, TOOLS))
print(check_args("multiply", {"a": 5}, TOOLS))
print(check_args("add", {"b": 3}, TOOLS))
print(check_args("add", {"a": 5, "c": 1}, TOOLS))
print(check_args("add", {"a": "five"}, TOOLS))