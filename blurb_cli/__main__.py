"""Allow ``python -m blurb_cli`` to run the CLI."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
