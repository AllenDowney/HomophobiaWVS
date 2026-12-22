# Build and deploy the site to GitHub Pages: the MyST pages in this folder (home page, the post) plus the
# country, methods, groups and data pages that scripts/build_country_pages.py writes as plain HTML
# (jb/myst.yml explains the two parts). Run from jb/. Deploy only when Allen asks; each publication also
# needs a citation sent to the EVS and WVS repositories (CLAUDE.md).
# Jupyter Book needs Node.js; JB_ALLOW_NODEENV=yes lets it install Node in the user data
# directory the first time, outside the repo.

export JB_ALLOW_NODEENV := yes
VENV := $(abspath ../.venv/bin)
PY := $(VENV)/python

.PHONY: help pages build build-local clean deploy serve

help:
	@echo "  make build        build and check the whole site for GitHub Pages (sets BASE_URL)"
	@echo "  make build-local  the same, for local viewing"
	@echo "  make serve        build locally and serve on :8000"
	@echo "  make deploy       build, check, and FORCE-PUSH to the gh-pages branch"
	@echo "  make clean        remove _build"

# The country pages, their checks and the post's number check.
pages:
	cd .. && $(PY) scripts/build_country_pages.py && $(PY) scripts/check_country_pages.py | tail -1
	cd .. && $(PY) scripts/check_summary_post.py | tail -1

build: pages
	rm -rf _build/html
	BASE_URL=/HomophobiaWVS $(VENV)/jupyter-book build --html
	cd .. && $(PY) scripts/assemble_site.py

build-local: pages
	rm -rf _build/html
	$(VENV)/jupyter-book build --html
	cd .. && $(PY) scripts/assemble_site.py

clean:
	rm -rf _build

## Force-pushes _build/html to the gh-pages branch of origin, replacing whatever is there.
## Refuses if the files the site is built from have uncommitted changes.
deploy:
	@test -z "$$(git -C .. status --porcelain -- estimates scripts jb)" || { echo "commit estimates/, scripts/ and jb/ first" >&2; exit 1; }
	$(MAKE) build
	$(VENV)/ghp-import -n -p -f -m "Site from estimates $$(cat ../estimates/VERSION) (built at HomophobiaWVS $$(git -C .. rev-parse --short HEAD))" _build/html

serve: build-local
	cd _build/html && $(PY) -m http.server 8000
