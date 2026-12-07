"""The 7 store sales pages (v7). Each module defines one dict, P; build_clean.py turns it into a product template."""
from . import lint_filter, frog_roller, drain_cleaner, pink_paste, dino_freshener, wall_mold, fabric_mildew

ALL = [m.P for m in (lint_filter, frog_roller, drain_cleaner, pink_paste, dino_freshener, wall_mold, fabric_mildew)]
BY_SLUG = {p["slug"]: p for p in ALL}
