# Docs map: which official page answers what

Bundled copy: `official-docs/<path>` (commit aeb6f1f, 2026-12-17). Live page: `https://zensical.org/docs/<path without .md>/`
(for `x/index.md` drop `index`). With the `llmstxt` plugin the live site also serves a Markdown copy of each page
at `<page URL>index.md` and an index at `https://zensical.org/docs/llms.txt` (URL pattern inferred from the docs' own
config; not fetched in the snapshot, so treat a refusal as "not available" and use another source).

Search the bundled copy first: `grep -rn -i "keyword" official-docs | head`.

## Start here

| Page (`official-docs/…`) | Title | What it covers | Live URL |
| --- | --- | --- | --- |
| `browser-support.md` | Browser support | Zensical tries to support the largest possible range of browsers while making it easy to customize the… | https://zensical.org/docs/browser-support/ |
| `changelog.md` | Changelog | Redirect page: the changelog is the GitHub releases page of `zensical/zensical`. | https://zensical.org/docs/changelog/ |
| `create-your-site.md` | Create your site | After you've installed Zensical, you can bootstrap your project documentation using the zensical… | https://zensical.org/docs/create-your-site/ |
| `customization.md` | Customization | Zensical makes it easy to get started with a modern documentation site. However, sometimes you may want to… | https://zensical.org/docs/customization/ |
| `get-started.md` | Get started | Zensical is a modern static site generator designed to simplify building and maintaining project… | https://zensical.org/docs/get-started/ |
| `index.md` | Documentation | Redirect to Get started. | https://zensical.org/docs/ |
| `license.md` | License | Redirect to `https://zensical.org/license/`. | https://zensical.org/docs/license/ |
| `publish-your-site.md` | Publish your site | The great thing about hosting project documentation in a git repository is the ability to deploy it… | https://zensical.org/docs/publish-your-site/ |
| `upgrade.md` | How to upgrade | Check the changelog to identify the version you would like to upgrade to. Remember that Zensical uses… | https://zensical.org/docs/upgrade/ |

## Setup (config, theme, features)

| Page (`official-docs/…`) | Title | What it covers | Live URL |
| --- | --- | --- | --- |
| `setup/analytics.md` | Site analytics | As with any other service offered on the web, understanding how your project documentation is actually… | https://zensical.org/docs/setup/analytics/ |
| `setup/basics.md` | Basics | A Zensical project is configured via a zensical.toml file. If you create your project using the new… | https://zensical.org/docs/setup/basics/ |
| `setup/blog.md` | Blog | Zensical adds first-class support for publishing a blog, either alongside your documentation or as the… | https://zensical.org/docs/setup/blog/ |
| `setup/colors.md` | Colors | Zensical allows to change the color palette of your documentation site through configuration to fit your… | https://zensical.org/docs/setup/colors/ |
| `setup/comment-system.md` | Comment system | Zensical allows to easily add the third-party comment system of your choice to the footer of any page by… | https://zensical.org/docs/setup/comment-system/ |
| `setup/data-privacy.md` | Data privacy | Zensical offers features to comply with data privacy regulations, as it offers a native cookie consent… | https://zensical.org/docs/setup/data-privacy/ |
| `setup/fonts.md` | Fonts | Zensical makes it easy to change the typeface of your project documentation, since it directly integrates… | https://zensical.org/docs/setup/fonts/ |
| `setup/footer.md` | Footer | The footer of your documentation hosts the copyright notice, links to the previous and next page, as well… | https://zensical.org/docs/setup/footer/ |
| `setup/header.md` | Header | The header can be customized to show an announcement bar that disappears upon scrolling, and provides some… | https://zensical.org/docs/setup/header/ |
| `setup/language.md` | Language | With the help of contributors, templates are localized into more than 60 languages, making it easy to… | https://zensical.org/docs/setup/language/ |
| `setup/logo-and-icons.md` | Logo and icons | When installing Zensical, you immediately get access to over 10,000 icons ready to be used for… | https://zensical.org/docs/setup/logo-and-icons/ |
| `setup/navigation.md` | Navigation | A clear and concise navigation structure is an important aspect of good project documentation. Zensical… | https://zensical.org/docs/setup/navigation/ |
| `setup/offline.md` | Offline usage | In order to build documentation and either offer it as a download or ship it with your product, Zensical… | https://zensical.org/docs/setup/offline/ |
| `setup/redirects.md` | Redirects | Pages and sections often move as documentation evolves. Redirects keep links from bookmarks, search… | https://zensical.org/docs/setup/redirects/ |
| `setup/repository.md` | Repository | If your documentation is related to source code, Zensical provides the ability to display information… | https://zensical.org/docs/setup/repository/ |
| `setup/search.md` | Search | Zensical offers seamless client-side search functionality, eliminating the need to integrate third-party… | https://zensical.org/docs/setup/search/ |
| `setup/tags.md` | Tags | Zensical adds first-class support for categorizing pages with tags, which allows users to discover related… | https://zensical.org/docs/setup/tags/ |
| `setup/validation.md` | Validation | Broken links are easy to miss – pages get renamed or moved, and references silently stop working. Zensical… | https://zensical.org/docs/setup/validation/ |

## Authoring (Markdown, blocks)

| Page (`official-docs/…`) | Title | What it covers | Live URL |
| --- | --- | --- | --- |
| `authoring/admonitions.md` | Admonitions | Admonitions, also known as call-outs, are an excellent choice for including side content without… | https://zensical.org/docs/authoring/admonitions/ |
| `authoring/buttons.md` | Buttons | Zensical provides dedicated styles for primary and secondary buttons that can be added to any link, label… | https://zensical.org/docs/authoring/buttons/ |
| `authoring/code-blocks.md` | Code blocks | Code blocks and examples are an essential part of technical project documentation. Zensical provides… | https://zensical.org/docs/authoring/code-blocks/ |
| `authoring/content-tabs.md` | Content tabs | Sometimes, it's desirable to group alternative content under different tabs, e.g. when describing how to… | https://zensical.org/docs/authoring/content-tabs/ |
| `authoring/data-tables.md` | Data tables | Zensical defines default styles for data tables – an excellent way of rendering tabular data in project… | https://zensical.org/docs/authoring/data-tables/ |
| `authoring/diagrams.md` | Diagrams | Diagrams help to communicate complex relationships and interconnections between different technical… | https://zensical.org/docs/authoring/diagrams/ |
| `authoring/directives.md` | Directives | Directives let you build focused variants of a documentation site from one set of Markdown sources. Use… | https://zensical.org/docs/authoring/directives/ |
| `authoring/footnotes.md` | Footnotes | Footnotes are a great way to add supplemental or additional information to a specific word, phrase, or… | https://zensical.org/docs/authoring/footnotes/ |
| `authoring/formatting.md` | Formatting | Zensical provides support for several HTML elements that can be used to highlight sections of a document… | https://zensical.org/docs/authoring/formatting/ |
| `authoring/frontmatter.md` | Front matter | Zensical supports the inclusion of metadata in the front matter of a Markdown file that is stripped from… | https://zensical.org/docs/authoring/frontmatter/ |
| `authoring/grids.md` | Grids | Zensical supports arranging sections into grids, grouping blocks that convey similar meaning or are of… | https://zensical.org/docs/authoring/grids/ |
| `authoring/icons-emojis.md` | Icons, Emojis | One of the best features of Zensical is the possibility to use more than 10,000 icons and thousands of… | https://zensical.org/docs/authoring/icons-emojis/ |
| `authoring/images.md` | Images | While images are first-class citizens of Markdown and part of the core syntax, it can be difficult to work… | https://zensical.org/docs/authoring/images/ |
| `authoring/lists.md` | Lists | Zensical supports several flavors of lists that cater to different use cases, including unordered lists… | https://zensical.org/docs/authoring/lists/ |
| `authoring/markdown.md` | Markdown | Markdown is a lightweight markup language for authoring text such as technical documentation, blog posts,… | https://zensical.org/docs/authoring/markdown/ |
| `authoring/math.md` | Math | MathJax or KaTeX integration: `extra_javascript` setup, `pymdownx.arithmatex` config, syntax. | https://zensical.org/docs/authoring/math/ |
| `authoring/tooltips.md` | Tooltips | Technical documentation often incurs the usage of many acronyms, which may need additional explanation,… | https://zensical.org/docs/authoring/tooltips/ |

## CLI usage

| Page (`official-docs/…`) | Title | What it covers | Live URL |
| --- | --- | --- | --- |
| `usage/build.md` | Build | To build your documentation site, run zensical build. | https://zensical.org/docs/usage/build/ |
| `usage/cli.md` | Usage | The general command line syntax for Zensical is: | https://zensical.org/docs/usage/cli/ |
| `usage/new.md` | New project | You can create a new project from the command line using the zensical new command. Provide a path as an… | https://zensical.org/docs/usage/new/ |
| `usage/preview.md` | Preview | Local preview server with live reload, configuration options, and (since 0.1.3) reverse proxies with `--external-origin`. | https://zensical.org/docs/usage/preview/ |

## Compatibility (MkDocs, Markdown)

| Page (`official-docs/…`) | Title | What it covers | Live URL |
| --- | --- | --- | --- |
| `compatibility/markdown/index.md` | Markdown | Zensical currently uses Python Markdown and Python Markdown Extensions to render Markdown. This is the… | https://zensical.org/docs/compatibility/markdown// |
| `compatibility/markdown/python-markdown-extensions.md` | Python Markdown Extensions | The Python Markdown Extensions package is an excellent collection of additional extensions perfectly… | https://zensical.org/docs/compatibility/markdown/python-markdown-extensions/ |
| `compatibility/markdown/python-markdown.md` | Python Markdown | Zensical supports a large number of Python Markdown extensions, which is part of what makes it so… | https://zensical.org/docs/compatibility/markdown/python-markdown/ |
| `compatibility/mkdocs/index.md` | MkDocs | Zensical is built by the team behind Material for MkDocs. Compatibility is a core priority. | https://zensical.org/docs/compatibility/mkdocs// |
| `compatibility/mkdocs/migration.md` | Migrate from MkDocs | You do not need to change your configuration or replace your current workflow to adopt Zensical. Zensical… | https://zensical.org/docs/compatibility/mkdocs/migration/ |
| `compatibility/mkdocs/mike.md` | Versioning with mike | If your MkDocs project already uses mike, you can keep its versioned deployment workflow while adopting… | https://zensical.org/docs/compatibility/mkdocs/mike/ |
| `compatibility/mkdocs/plugins.md` | MkDocs plugins | The supported-plugin list with per-plugin differences (incl. git-authors, git dates, Jupyter, several instances of one plugin). | https://zensical.org/docs/compatibility/mkdocs/plugins/ |

## Contributing guides

| Page (`official-docs/…`) | Title | What it covers | Live URL |
| --- | --- | --- | --- |
| `guides/development.md` | Set up a development environment | We are providing instructions below to get you up and running if you want to build Zensical yourself and… | https://zensical.org/docs/guides/development/ |
| `guides/reproduction.md` | Reproduction | A reproduction is a simplified version of a bug that demonstrates the specific scenario in which the bug… | https://zensical.org/docs/guides/reproduction/ |

