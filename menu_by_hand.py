import json

menu ={
    "type": "function",
    "function":{
       "name": "add",
       "description": "Add two numbers.",
       "parameters":{
           "type": "object",
           "properties":{
               "a": {"type": "integer"},
               "b": {"type": "integer"},
           },
           "required": ["a"],
       } 
    }
}

print(json.dumps(menu, indent = 2))