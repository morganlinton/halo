import argparse


def arguments(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("dest")
    parser.add_argument("--adapter")
    return parser.parse_args(argv)
