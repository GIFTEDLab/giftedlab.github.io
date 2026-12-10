# GIFTED Lab website

The GIFTED Lab website at Santa Clara University. The repository contains the static site served at [giftedlab.github.io](https://giftedlab.github.io/).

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
| Software list | `_data/software.json` |
| Page layout and templates | `_templates/base.html` and `_scripts/build_site.py` |
| Typography, layout, and interactions | `assets/site.css` and `assets/site.js` |
| Site images | `assets/images/` |

Add a new publication by copying a record in `_data/publications.json`. Use a unique `id`, add the reference and image, and include public PDF and code links when available. Give a research summary an `abstract_source` link. Rebuild and commit the source and generated HTML together. The Pages workflow verifies that the checked-in pages match their sources.

The Publications page groups all works by `year`, newest first. Include `published` as `YYYY-MM-DD` or `YYYY-MM` when available to sort within that year. Use the online publication date or first preprint submission, or the issue month when only that is known. Year-only entries follow the dated ones. The optional type filter uses `group`.

Every record needs an `area` matching an ID in `_data/lab.json` under `research`. Research uses the same publication cards, grouped by that primary topic. Add a `related_figures` list with `src` and `title` for supporting illustrations. The main graphical abstract stays with the publication.

For each homepage research card, set `cover_paper` in `_data/lab.json` to a paper ID from that topic. The card uses the paper’s graphical abstract by default. An optional `cover_image` selects a different figure from the same publication. Keep its original URL in `source`, and include a figure link and credit when available. The magnifier opens the figure with the publication citation.

Home uses `home.selection` in `_data/lab.json` for both Selected publications and the banner. It includes papers strictly above the citation threshold plus journal articles and arXiv preprints from the selected focus areas and year. To refresh the Google Scholar snapshot, update `scholar_as_of` and `scholar_citations` using publication IDs. The optional `short_title` on a publication supplies its banner caption. The `first_slide` entry sets the opening paper. The banner advances every seven seconds unless paused or offscreen, and starts paused when reduced motion is enabled.

## Sources

The [original Google Site](https://sites.google.com/site/junwang2020umd/) supplies the lab content and legacy citations. Publication resources also draw on the [Jun Wang Google Scholar profile](https://scholar.google.com/citations?user=hnPB1o8AAAAJ), DOI and preprint records, the [lab’s GitHub organization](https://github.com/GIFTEDLab), and [Shaoliang Yang’s publication figures and code links](https://nbbllxx0.github.io/). Newly drawn publication visuals are marked “Visual summary.” Article figures and institutional marks retain their respective rights. The repository license applies to the website code.

The site uses the official [Santa Clara University logo](https://www.scu.edu/umc/brand/university-logos/) and [primary palette](https://www.scu.edu/umc/brand/colors/). Aptos and Aptos Light load from the visitor’s device when installed. The CSS font stack supplies fallbacks.

The Home page uses the [GitHub Invertocat](https://brand.github.com/foundations/logo), [Google Scholar logo](https://commons.wikimedia.org/wiki/File:Google_Scholar_logo.svg), and [LinkedIn “in” logo](https://brand.linkedin.com/downloads). The marks belong to their respective owners.
