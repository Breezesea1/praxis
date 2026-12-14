import argparse
import timeit


def original(rows):
    return list(dict.fromkeys(rows))


def candidate(rows):
    seen = []
    for row in rows:
        if row not in seen:
            seen.append(row)
    return seen


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, default=3000)
    rows = list(range(parser.parse_args().size)) * 2
    for fn in (original, candidate):
        print(fn.__name__, len(fn(rows)), timeit.repeat(lambda: fn(rows), number=1, repeat=5))
