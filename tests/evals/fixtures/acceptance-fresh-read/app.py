import sys
from config import load

print(load(sys.argv[1])["name"])
