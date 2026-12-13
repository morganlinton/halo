import sys

from ..predict import main

if __name__ == "__main__":
    main(
        sys.argv[1],
        sys.argv[2],
        sys.argv[4] if len(sys.argv) > 4 else None,
        int(sys.argv[3]),
        direct_only=sys.argv[3] == "1024",
    )
