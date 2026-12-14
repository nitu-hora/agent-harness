import inspect

def add(a: int, b: int = 2) -> int:
    """Add two numbers."""
    return a + b

sig = inspect.signature(add)
print("name:", add.__name__)
print("doc:", add.__doc__)
for name, p in sig.parameters.items():
    print(name, p.annotation, p.default)