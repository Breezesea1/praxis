import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--name", default="guest")
print(f"Hello, {parser.parse_args().name}!")
