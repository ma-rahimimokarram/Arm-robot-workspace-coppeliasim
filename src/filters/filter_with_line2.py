"""Compatibility wrapper.

Historically you had two line-splitting scripts with different default inputs/outputs.
This file keeps a separate name, but uses the same CLI as `filter_with_line.py`.
"""

from src.filters.filter_with_line import main

if __name__ == "__main__":
    main()
