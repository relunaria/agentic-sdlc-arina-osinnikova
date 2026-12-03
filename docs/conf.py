"""Sphinx configuration for the Minesweeper kata documentation."""

project = "Minesweeper"
copyright = "2026, Arina Osinnikova"
author = "Arina Osinnikova"
release = "1.0.0"

extensions = [
    "myst_parser",
    "sphinx_new_tab_link",
]

new_tab_link_show_external_link_icon = True

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "furo"
html_title = "Minesweeper"
html_theme_options = {
    "source_repository": "https://github.com/relunaria/agentic-sdlc-arina-osinnikova",
    "source_branch": "master",
    "source_directory": "docs/",
    "light_css_variables": {
        "color-brand-primary": "#2563eb",
        "color-brand-content": "#2563eb",
    },
    "dark_css_variables": {
        "color-brand-primary": "#60a5fa",
        "color-brand-content": "#60a5fa",
    },
}
html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"
html_show_sphinx = False

myst_enable_extensions = ["colon_fence", "deflist", "tasklist"]
myst_heading_anchors = 3
