import inspect
import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError

TYPE_NAMES = {int: "integer", str: "string", float: "number", bool: "boolean"}

def make_menu(func):
    properties = {}
    required = []
    sig = inspect.signature(func)
    for name, p in sig.parameters.items():
        properties[name] = {"type": TYPE_NAMES[p.annotation]}
        if p.default is inspect.Parameter.empty:
            required.append(name)
        else:
            properties[name]["description"] = "optional, default" + str(p.default)
    return {
        "type": "function",
        "function":{
            "name": func.__name__,
            "description": func.__doc__,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }

TOOLS = {}

def tool(func):
    TOOLS[func.__name__] = {"function": func, "menu": make_menu(func)}
    return func

JSON_TYPES = {"integer": int, "string": str, "number": (int, float), "boolean": bool}

def check_args(name, args, tools):
    if name not in tools:
        return "error: there is no tool called "+ name
    params = tools[name]["menu"]["function"]["parameters"]
    for need in params["required"]:
        if need not in args:
            return "error: missing input "+ need
    for key, value in args.items():
        if key not in params["properties"]:
            return "error: unknown input "+ key
        want = params["properties"][key]["type"]
        if not isinstance(value, JSON_TYPES[want]):
            return "error: input "+ key + " should be " + want
    return None

def run_tool(func, args, timeout):
    pool = ThreadPoolExecutor(max_workers=1)
    job = pool.submit(func, **args)
    try:
        return job.result(timeout= timeout)
    except TimeoutError:
        return "error: tool took longer than " + str(timeout) + " seconds"
    finally:
        pool.shutdown(wait = False)
