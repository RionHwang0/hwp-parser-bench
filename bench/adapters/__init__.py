"""One module per parser under test.

Each module defines:

- ``NAME``: the parser's name in results and on the command line.
- ``FORMATS``: the input formats it claims to read, ``("hwp", "hwpx")`` or a subset.
- ``PACKAGE``: what to install, as a pip requirement or ``npm:<name>``. Used for the
  version shown in the results and in the contribution guide.
- ``convert(path, work) -> (text, fmt)``: run the parser on one file with its documented
  default options. ``work`` is an empty scratch directory; ``fmt`` is ``"markdown"`` or
  ``"html"``.

Optionally ``version() -> str`` when the version cannot be read from ``PACKAGE``.

See CONTRIBUTING.md for how to add one.
"""
