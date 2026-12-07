r"""Configuration file for the Sphinx documentation builder."""

import guppylang

html_title = f"Guppy v{guppylang.__version__} Documentation"

project = "guppylang"

html_theme = "quantinuum_sphinx"
html_theme_options = {
    "sidebar_hide_name": False,
}

html_show_sourcelink = False
html_copy_source = False


html_logo = "_static/guppy_icon_only.svg"
html_favicon = "_static/quantinuum_favicon.svg"

html_static_path = ["_static"]
templates_path = ["_templates"]

bibtex_bibfiles = ["refs.bib"]

master_doc = "index"
author = "Quantinuum"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.coverage",
    "sphinx.ext.viewcode",
    "sphinx.ext.autosummary",
    "myst_nb",
    "sphinx_copybutton",
    "sphinx.ext.mathjax",
    "sphinx.ext.intersphinx",
    "sphinx.ext.autosectionlabel",
    "quantinuum_sphinx",
    "sphinx_tabs.tabs",
    "sphinx.ext.napoleon",
    "sphinx_design",
    "sphinxcontrib.bibtex",
]
autosectionlabel_prefix_document = True


# Sphinx autosummary
# https://www.sphinx-doc.org/en/master/usage/extensions/autosummary.html

# See https://github.com/quantinuum/guppylang/pull/1028
autosummary_ignore_module_all = False  # Respect __all__ if specified


# Resolve some "duplicate names" which Sphinx complains about
# TODO Ensure that builtins.bool redirects to bool.bool
autosummary_filename_map = {
    "guppylang.std.builtins.Option": "guppylang.std.option.Option",
    "guppylang.std.builtins.array": "guppylang.std.array.array",
    "guppylang.std.builtins.bool": "guppylang.std.bool.bool",
    "guppylang.std.builtins.float": "guppylang.std.num.float",
    "guppylang.std.builtins.int": "guppylang.std.num.int",
    "guppylang.std.builtins.SizedIter": "guppylang.std.iter.SizedIter",
    "guppylang.std.builtins.list": "guppylang.std.list.list",
    "guppylang.std.builtins.str": "guppylang.std.string.str",
    "guppylang.std.builtins.range": "guppylang.std.iter.range",
    "guppylang.std.iter.Range": "guppylang.std.iter.range",
    "guppylang.std.builtins.Measurement": "guppylang.std.quantum.Measurement",
    "guppylang.std.builtins.nat": "guppylang.std.num.nat",
}
# ---------------------------------------------------------------------


# --- MyST-parser config ---
myst_heading_anchors = 4

myst_enable_extensions = [
    "dollarmath",
    "html_image",
    "attrs_inline",
    "colon_fence",
    "amsmath",
]
# --------------------------

# --- MyST-NB config ---
# https://myst-nb.readthedocs.io/en/latest/configuration.html
nb_execution_mode = "cache"
nb_execution_show_tb = True  # Show traceback if cell execution fails
nb_execution_raise_on_error = True  # Cell execution failures are errors not warnings
nb_execution_timeout = 90  # Cells which take >90s give timeout error.
nb_merge_streams = True  # Accumulates all stdout streams into one, same with stderr
# ----------------------


# Don't warn about cell highlighting fails. This is because some Guppy compiler
# tracebacks lead to a lexing failure in ipythontb.
# See https://github.com/quantinuum-dev/guppy-docs/pull/51#issuecomment-2757314376
suppress_warnings = [
    "misc.highlighting_failure",
    "autosectionlabel.release_notes",
]

exclude_patterns = [
    "_build",
    "build/**",
    "**.ipynb_checkpoints",
    "**.pyc",
    "**.py",
    ".venv",
    ".env",
    "**/README.md",
    ".jupyter_cache",
    "jupyter_execute",
    "guppylang_internals/**",
    "guppylang/docs/**",
    "guppylang/tests/**",
    "guppylang/guppylang-internals/CHANGELOG.md",
    "guppylang/guppylang/CHANGELOG.md",
    "guppylang/quickstart.md",
    "guppylang/DEVELOPMENT.md",
]


# Sphinx link checks
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-the-linkcheck-builder
linkcheck_ignore = [
    "https://docs.jax.dev/en/latest/notebooks/thinking_in_jax.html",
    "https://docs.quantinuum.com/selene",
    r"https://[a-z0-9-]+\.stackexchange\.com/",
    "https://docs.quantinuum.com/guppy/language_guide/comptime.html#capturing-python-values",
]

linkcheck_rate_limit_timeout = 100

# Intersphinx
# https://www.sphinx-doc.org/en/master/usage/extensions/intersphinx.html

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "nexus": ("https://docs.quantinuum.com/nexus/", None),
    "pytket": ("https://docs.quantinuum.com/tket/api-docs/", None),
    "tket": ("https://quantinuum.github.io/tket2/", None),
    "hugr": ("https://quantinuum.github.io/hugr/", None),
}

intersphinx_disabled_reftypes = ["*"]

# Sphinx coverage checks
# https://www.sphinx-doc.org/en/master/usage/extensions/coverage.html

coverage_modules = ["guppylang"]

coverage_statistics_to_stdout = False
coverage_show_missing_items = True

coverage_ignore_modules = [
    "guppylang.std.unsupported",
    "guppylang.std.array",
    "guppylang.module",
    "guppylang.std.qsystem._common",
    "guppylang.emulator._args",
]

# These classes and functions are shown in the docs but seem to be
# flagged by coverage checks anyway.
coverage_ignore_pyobjects = [
    "EmulatorInstance",
    "EmulatorResult",
    "EmulatorBuilder",
    "PartialState",
    "PartialVector",
    "NotSingleStateError",
    "PriorityQueue",
    "Stack",
]

coverage_ignore_functions = [
    "empty_priority_queue",
    "empty_stack",
]

master_doc = "index"

# Exclude unsupported members of guppylang.std
from guppylang.std import unsupported


def skip_member(app, what, name, obj, skip, options):
    if name in dir(unsupported):
        return True
    return None


import logging

from sphinx.util import logging as sphinx_logging


class IgnoreMaybeLeakedDuplicate(logging.Filter):
    def filter(self, record):
        return not record.getMessage().startswith(
            "duplicate object description of guppylang.std.qsystem._common.MaybeLeaked,"
        )


sphinx_logging.getLogger("sphinx.domains.python").logger.addFilter(
    IgnoreMaybeLeakedDuplicate()
)


def prune_sourceless_viewcode_modules(app):
    """Drop viewcode entries for modules whose source could not be read.

    ``sphinx.ext.viewcode`` stores ``False`` for a module it could not read the
    source of (e.g. the compiled ``builtins`` module) and never writes a page
    for it, but its ``_modules`` index is built from every module it saw, so it
    links to pages that do not exist. Pruning them before viewcode's own
    ``html-collect-pages`` handler (hence the lower priority) keeps the index
    limited to modules that actually get a page.

    The ``not entry`` test mirrors the skip condition in viewcode's own
    ``collect_pages``, so exactly the modules it declines to render are removed.
    Entries for real modules are ``(code, tags, used, refname)`` tuples and are
    therefore always truthy.
    """
    modules = getattr(app.env, "_viewcode_modules", None)
    if modules:
        for modname in [name for name, entry in modules.items() if not entry]:
            del modules[modname]
    return ()


def setup(app):
    app.connect("autodoc-skip-member", skip_member)
    app.connect("html-collect-pages", prune_sourceless_viewcode_modules, priority=100)
