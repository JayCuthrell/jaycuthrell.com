# jaycuthrell.com

Source repository for [jaycuthrell.com](https://jaycuthrell.com), built with [Jekyll](https://jekyllrb.com/) and deployed via GitHub Pages.

## Architecture

- **Static Site Generator:** Jekyll (`bundle exec jekyll build`), deployed via [`.github/workflows/page.yml`](.github/workflows/page.yml).
- **Automated Content Sync:** Daily GitHub Actions workflow ([`.github/workflows/cron.yml`](.github/workflows/cron.yml)) running Python 3.12 scripts in [`src/`](src/) to sync newsletter issues, podcast episodes, and Credly certifications into [`_pages/`](_pages/).

## Theme Attribution

Customized from [So Simple Theme](https://github.com/mmistakes/so-simple-theme) (Copyright (c) Michael Rose and contributors, MIT License).
