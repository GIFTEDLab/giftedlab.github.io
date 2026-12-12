# GIFTED Lab website

The GIFTED Lab website at Santa Clara University is published through GitHub Pages at [giftedlab.scu.edu](https://giftedlab.scu.edu/).

## Preview and edit

From the repository root, run the following commands with Python 3.10 or later.

```sh
python _scripts/build_site.py
python -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000/).

| Content | Source |
| --- | --- |
| About, openings, research, bios, news, teaching, talks, grants, and links | `_data/lab.json` |
| Publication records, images, and resource links | `_data/publications.json` |
| Software & code catalog | `_data/software.json` |
| Page layout and templates | `_templates/base.html` and `_scripts/build_site.py` |
| Typography, banners, archive layouts, and search | `assets/site.css`, `assets/layout.css`, and `assets/site.js` |
| Visitor map | `_templates/visitors.html`, `assets/visitors.css`, `assets/visitors.js`, and `assets/map-positions.js` |
| Site images | `assets/images/` |

Edit `home.news` in `_data/lab.json` in newest-first order. Keep each story’s `id` stable so existing links keep working. Give it a category in `kind`, the original announcement in `html`, and one visual. Use `paper` for a publication ID, `person` for a team member ID, or `image` for a specific photograph or illustration. Add a `featured` object with `title`, `year` and `venue` to show the same story and image on Home.

For a publication or news `image`, supply a local `src`, its actual `width` and `height`, and descriptive `alt` text. Prefer a figure that shows the method or result. For papers, identify it in `figure_label` and link to the original in `figure_source`. For a standalone news image, use `image.source`. Include `source_label`, `credit`, `license` and `license_url` on the image as applicable. Clearly label original schematics and illustrations of a design concept.

For Software & code, add one record per public [GIFTEDLab research repository](https://github.com/orgs/GIFTEDLab/repositories). The page groups projects by `topic` in file order and builds filters from the topic and resource `type`. Use `Project overview` for a README-only repository. Set `paper` to the matching publication ID, or use `arxiv` and `arxiv_title` for a preprint missing from the publication list. The site repository has a separate link below the catalog.

Each software record has a `demo`. Save its illustration under `assets/images/software/` or reuse an existing site figure. Set `src`, `width`, `height`, and a descriptive `alt` sentence. The enlarged view uses that sentence as its caption and links to the original figure, paper or data through `source` and `source_label`. Include `credit`, `license` and `license_url` where applicable. Identify schematics and distinguish them from measured results.

Add a new publication by copying a record in `_data/publications.json`. Use a unique `id`, add the reference and image, and include public PDF and code links when available. Give a research summary an `abstract_source` link. Rebuild and commit the source and generated HTML together. The Pages workflow verifies that the checked-in pages match their sources.

The Publications page groups all works by `year`, newest first. Include `published` as `YYYY-MM-DD` or `YYYY-MM` when available to sort within that year. Use the online publication date or first preprint submission, or the issue month when only that is known. Year-only entries follow the dated ones. The optional type filter uses `group`.

Every record needs an `area` matching an ID in `_data/lab.json` under `research`. Research uses the same publication cards, grouped by that primary topic. Add a `related_figures` list with `src` and `title` for supporting illustrations. The main graphical abstract stays with the publication.

For each homepage research card, set `cover_paper` in `_data/lab.json` to a paper ID from that topic. The card uses the paper’s graphical abstract by default. An optional `cover_image` selects a different figure from the same publication. Keep its original URL in `source`, and include a figure link and credit when available. The magnifier opens the figure with the publication citation.

The Home banner opens with `home.research_overview`, which links to the Research page. Slide 2 shows `home.research_areas_figure`. Selecting it opens the full-size illustration with a link to the eight research topics. The following slides and the Selected publications list use `home.selection` in `_data/lab.json`. It includes papers strictly above the citation threshold plus journal articles and arXiv preprints from the selected focus areas and year. To refresh the Google Scholar snapshot, update `scholar_as_of` and `scholar_citations` using publication IDs. The optional `short_title` on a publication supplies its banner caption. The `first_slide` entry sets the first publication after the two illustrations. The banner advances every seven seconds unless paused or offscreen, and starts paused when reduced motion is enabled.

## Visitor map

The map below the Home footer shows aggregate counts from the `giftedlab-visits` Cloudflare Worker. Only pages on `https://giftedlab.scu.edu` use the service. Local previews, mirrors and 404 pages never count. The widget and its footer link stay hidden if there are no visits or the service is unavailable. To disconnect the counter, remove `data-endpoint` from the visitor script in `_templates/base.html` and rebuild.

The client sends the page identifier and a random per-tab token to `visit`. It skips recording when Global Privacy Control or Do Not Track is enabled. Home reads totals from `summary?days=30` (also 7 and 90). Other pages check `available` to show the link. An hourly job expires private event records and old country totals. Keep the footer disclosure and the service retention settings in sync. Keep credentials, database exports and individual visitor records outside this public repository. The map uses [Natural Earth](https://www.naturalearthdata.com/) geography.

## Sources

The [original Google Site](https://sites.google.com/site/junwang2020umd/) supplies the lab content and legacy citations. Publication resources also draw on the [Jun Wang Google Scholar profile](https://scholar.google.com/citations?user=hnPB1o8AAAAJ), DOI and preprint records, the [lab’s GitHub organization](https://github.com/GIFTEDLab), [Shaoliang Yang’s publication figures and code links](https://nbbllxx0.github.io/), and the [MTO-2D dataset](https://huggingface.co/datasets/IDEALLab/MTO-2D). Article figures and institutional marks retain their respective rights. The repository license applies to the website code.

The site uses the official [Santa Clara University logo](https://www.scu.edu/umc/brand/university-logos/) and [primary palette](https://www.scu.edu/umc/brand/colors/). Aptos and Aptos Light load from the visitor’s device when installed. The CSS font stack supplies fallbacks.

The Home page uses the [GitHub Invertocat](https://brand.github.com/foundations/logo), [Google Scholar logo](https://commons.wikimedia.org/wiki/File:Google_Scholar_logo.svg), and [LinkedIn “in” logo](https://brand.linkedin.com/downloads). The marks belong to their respective owners.
