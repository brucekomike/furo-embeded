# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

## change required >>>
project = 'template-intergrated'
copyright = '2025, brucekomike'
author = 'brucekomike'
release = 'v0.3.0'
version = release
language='en'
## change required <<<
# 'en' 'jp' 'zh_CN'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = ["sphinx_inline_tabs",
"sphinxext.opengraph",
'sphinx_copybutton',
'myst_parser',
'sphinx.ext.githubpages',
'sphinx_design'
## change required >>>
#'sphinxcontrib.mermaid',
#'sphinx.ext.mathjax',
]
#mathjax_path = 'tex-svg.js'
## change required <<<

# uncomment the two lines upon to have extendsions. 
# js file should placed at _static
# download from here:
# https://github.com/mathjax/MathJax/archive/master.zip

myst_enable_extensions = [#
    "amsmath",
    "colon_fence",
    "deflist",
    "dollarmath",
    "fieldlist",
    "html_admonition",
    "html_image",
    "linkify",
    "replacements",
    "smartquotes",
    "strikethrough",
    "substitution",
    "tasklist",
]
source_suffix = {
   '.rst': 'restructuredtext',
   '.txt': 'markdown',
   '.md': 'markdown',
   '': 'markdown',
}

templates_path = ['_templates']
exclude_patterns = ['_build', 'build', 'Thumbs.db',
  '.gitignore', '.gitattributes', '.git', 'Makefile',
  '*.py', '*.bat', '*.sh', 'LICENSE',
  'requirements.txt', '*venv',
  '.DS_Store', '._*',
  '_static/**', '_templates/**',
]

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'furo'
html_static_path = ['_static']
## change required >>>
html_title = "furo template"
html_last_updated_fmt = ''
html_css_files = [
        "footer.css",
        "version-language-selector.css",
        "print-expand.css",
]
html_js_files = [
        "print-expand.js",
]
html_theme_options = {
    # github config here,
    "source_repository": "https://github.com/brucekomike/furo-embeded",
    "source_branch": "main",
    "source_directory": "docs/source/",
    # key navigation
    "navigation_with_keys": True,
    # gitlab config here,
    #"source_view_link": "https://gitlab.change.this/OWNER/REPO/-/blob/main/docs/source/{filename}",
}
highlight_language = 'text'
#html_logo = '_static/logo.svg'
#html_favicon = '_static/frameworker.svg'
ogp_site_url = 'https://brucekomike.github.io/furo-embeded/'
#ogp_image = '_static/logo.svg'
#ogp_image_alt = 'site logo'
ogp_site_name = 'furo template'
ogp_use_first_image = True
## change required <<<

# -- Options for EPUB / LaTeX output -----------------------------------------
# Exclude web search page and HTML-only CSS/JS, and expand interactive widgets
epub_exclude_files = ['search.html']


def _make_admonition(title_nodes, body_nodes):
    """Build a static admonition node from title and body nodes."""
    from docutils import nodes

    admonition = nodes.admonition("", classes=["admonition", "note"])
    admonition += nodes.title("", "", *title_nodes)
    admonition.extend(body_nodes)
    return admonition


def setup(app):
    """Strip HTML-only assets from EPUB and expand interactive widgets for EPUB/LaTeX."""
    from docutils import nodes
    from sphinx.transforms.post_transforms import SphinxPostTransform

    class ExpandInteractiveWidgetsTransform(SphinxPostTransform):
        """Convert dropdowns, tabs, and carousels into expanded static blocks for EPUB/LaTeX."""

        default_priority = 10

        def run(self, **kwargs):
            if self.app.builder.name not in ("epub", "latex"):
                return

            try:
                from sphinx_inline_tabs._impl import TabContainer
            except ImportError:
                TabContainer = ()

            # 1. Expand sphinx-inline-tabs ({tab})
            if TabContainer:
                for node in list(self.document.findall(TabContainer)):
                    children = list(node.children)
                    label_nodes = list(children[0].children) if children else [nodes.Text("Tab")]
                    body_nodes = list(children[1].children) if len(children) > 1 else []
                    node.replace_self(_make_admonition(label_nodes, body_nodes))

            # 2. Expand sphinx-design components ({dropdown}, {tab-set}, {card-carousel})
            for node in list(self.document.findall(nodes.container)):
                comp = node.get("design_component")
                if comp == "dropdown":
                    children = list(node.children)
                    if node.get("has_title") and children and isinstance(children[0], nodes.rubric):
                        title_nodes = list(children[0].children)
                        body_nodes = [c for c in children[1:] if not isinstance(c, nodes.system_message)]
                    else:
                        title_nodes = [nodes.Text("Details")]
                        body_nodes = children
                    node.replace_self(_make_admonition(title_nodes, body_nodes))

                elif comp == "tab-set":
                    expanded = nodes.container("")
                    for item in list(node.children):
                        if item.get("design_component") == "tab-item":
                            item_children = list(item.children)
                            label_nodes = (
                                list(item_children[0].children)
                                if item_children and isinstance(item_children[0], nodes.rubric)
                                else [nodes.Text("Tab")]
                            )
                            body_nodes = list(item_children[1].children) if len(item_children) > 1 else []
                            expanded += _make_admonition(label_nodes, body_nodes)
                        else:
                            expanded += item
                    node.replace_self(expanded)

                elif comp == "card-carousel":
                    plain = nodes.container("", *node.children)
                    node.replace_self(plain)

    def _configure_non_html_builders(app):
        if app.builder.name == 'epub':
            html_only_assets = (
                'footer.css',
                'version-language-selector.css',
                'print-expand.css',
                'print-expand.js',
            )
            app.builder._css_files[:] = [
                css for css in app.builder._css_files
                if not str(css.filename).endswith(html_only_assets)
            ]
            app.builder._js_files[:] = [
                js for js in app.builder._js_files
                if not str(js.filename).endswith(html_only_assets)
            ]

    app.add_post_transform(ExpandInteractiveWidgetsTransform)
    app.connect('builder-inited', _configure_non_html_builders)
