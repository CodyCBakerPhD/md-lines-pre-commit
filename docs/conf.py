"""Sphinx configuration for the documentation site, hosted on Read the Docs."""

import os
import pathlib
import sys

# The local extension behind the `example` directive and the `test` role of the rule pages.
sys.path.insert(0, str(pathlib.Path(__file__).parent / "_ext"))

project = "sentence-lines"
html_title = "sentence-lines"

extensions = ["myst_parser", "rule_docs"]
source_suffix = {".md": "markdown"}
# The developer docs are read on GitHub, as plain Markdown, and are not part of the site.
exclude_patterns = ["_build", "development"]
myst_heading_anchors = 3

html_theme = "pydata_sphinx_theme"
html_theme_options = {
    "github_url": "https://github.com/CodyCBakerPhD/sentence-lines-pre-commit",
    "navbar_align": "left",
    # The Changelog sits on the right, before the search field, apart from the main pages.
    "navbar_persistent": ["changelog-link", "search-button-field"],
    # No "On this page" outline: the pages are short enough to read without one.
    "secondary_sidebar_items": [],
    "show_prev_next": False,
}
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["line-numbers.css", "markup-badges.css", "package-links.css"]
# Only the rules have a section to navigate. An empty sidebar list removes the left sidebar from
# every top-level page, without a wildcard pattern that would also match the rule pages.
html_sidebars = {page.stem: [] for page in pathlib.Path(__file__).parent.glob("*.md")}
# Read the Docs sets this, so that pages name their canonical URL.
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "")
