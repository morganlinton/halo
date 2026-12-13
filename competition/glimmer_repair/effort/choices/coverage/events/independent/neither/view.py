import sys
from pathlib import Path

from ..view import comparison
from .build import rows
from .score import report

if __name__ == "__main__":
    root = Path(sys.argv[1])
    Path(sys.argv[2]).write_text(comparison(root, rows(), report(root)))
