PY := .venv/bin/python

.PHONY: setup build test site serve clean
setup:            ## create the environment
	python3 -m venv .venv && $(PY) -m pip install -q -r requirements-dev.txt
build:            ## every desktop and web file, plus the zips, into dist/
	$(PY) scripts/build.py
test:             ## languages, code pages, features, metrics (needs a full build)
	$(PY) -m pytest -q tests
site:             ## the type tester into build/site
	$(PY) scripts/site.py
serve:            ## quick rebuild of the variable fonts, then open the tester
	$(PY) scripts/build.py --fast && $(PY) scripts/site.py --serve
clean:
	rm -rf build dist
