from my_tools import read_file

from my_tools import search_files


print(search_files("chunk"))
print(search_files("zzzz"))
print(read_file("studybuddy_readme.md")[:100])
print(read_file("nothere.txt"))
print(read_file("../agent_loop.py"))