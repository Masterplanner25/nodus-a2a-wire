"""The names this package uses for itself (#9).

Every string a user or an A2A client sees that names this package is built from
``DIST_NAME``, which is "nodus-a2a-wire". The old name belongs to the coordinator,
a different package that once shared this module name (NAME-COL-001).
"""

DIST_NAME = "nodus-a2a-wire"

# docs/ is not in the wheel, so the deferral inventory is linked, not pathed.
DEFERRED_FEATURES_URL = (
    "https://github.com/Masterplanner25/nodus-a2a-wire/blob/main/"
    "docs/design/05-deferred-features.md"
)
