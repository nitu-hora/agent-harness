import json
from tools import tool, TOOLS


@tool
def greet(name: str, shout: bool = False):
    """Say hello to someone."""
    return "HELLO " + name if shout else "Hello " + name


@tool
def area(width: float, height: float):
    """Find the area of a rectangle."""
    return width * height


for name in TOOLS:
    print(name)
    print(json.dumps(TOOLS[name]["menu"], indent=2))

print(greet("Nitu"))
print(area(2.5, 4))