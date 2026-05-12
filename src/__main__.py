import argparse
import sys

from src import index


def get_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="Mard0c Search",
    )
    parser.add_argument("query")
    # parser.add_argument("pattern", nargs="?", default="*xml.xml")
    return parser.parse_args()


# rg --files | uv run python -m src {query}
def main():
    arguments = get_arguments()
    data = sys.stdin
    tfidf_index = index.build_index(data)

    [print(result) for result in tfidf_index.search(arguments.query)]


if __name__ == "__main__":
    main()
