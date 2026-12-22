# Development

The [compatibility workflow](https://github.com/edupernaj/py_crcrsa/blob/main/.github/workflows/compatibility.yml) tests the
installed wheel on Python 3.11–3.15 with the newest compatible dependencies
selected by pip. A separate Python 3.11 job pins all four direct dependencies
to their declared minimums. Update that job when changing the minimums.

To reproduce the minimum check from the repository root on macOS or Linux,
use a fresh environment outside the Poetry project environment.

```sh
python3.11 -m venv .venv-min
source .venv-min/bin/activate
python -m pip install . pytest numpy==2.2.6 scipy==1.15.3 matplotlib==3.10.3 pycwt==0.5.0b0
python -m pip check
python -m pytest -q tests
MPLBACKEND=Agg python examples/quickstart.py
deactivate
```

## Local checks

From the checkout, run `poetry install`, then `poetry run pytest -q` and
`poetry run ruff check`. Use `poetry build` to produce the wheel and source
archive. The repository README supplies the package description.

## Preview the website

Install documentation tools in a separate environment. From the repository
root on macOS or Linux, run

```sh
python3.13 -m venv .venv-docs
.venv-docs/bin/python -m pip install -r requirements-docs.txt
.venv-docs/bin/mkdocs serve
```

Open [the local preview](http://127.0.0.1:8000/) while the server is running.
Edit the Markdown pages in `docs/` and the navigation in `mkdocs.yml`.
When adding a page, link it from the README if it should also be visible
to package users.

For a static build run `.venv-docs/bin/mkdocs build --strict`. Preview
`site/index.html` or serve the entire `site/` directory.

## Publishing

The Documentation workflow checks the site on documentation pull requests
targeting `main`. After merge, it builds the site again and deploys only
`site/` to [GitHub Pages](https://edupernaj.github.io/py_crcrsa/).
To republish manually, run the workflow on `main` from the Actions tab.
Local builds do not publish anything. Leave the historical `gh-pages`
branch separate.

To refresh the example figure, run `examples/quickstart.py` in an empty
working directory with the package installed. Copy only its synthetic
`crc.png` to `docs/assets/synthetic-crc.png`.
