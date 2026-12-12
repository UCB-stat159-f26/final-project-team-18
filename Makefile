ENV_NAME = proj03

KERNEL ?= $(ENV_NAME)
NOTEBOOKS = 01_calls.ipynb 02_stops.ipynb 03_collisions.ipynb 04_arrests.ipynb main.ipynb contributions.ipynb

.PHONY: env test all

## test: run the shared function tests
test:
	conda run -n $(ENV_NAME) python -m pytest tests/

env:
	if conda env list | grep -q "^$(ENV_NAME) "; then \
		conda env update -n $(ENV_NAME) -f environment.yml --prune; \
	else \
		conda env create -f environment.yml; \
	fi
	conda run -n $(ENV_NAME) python -m ipykernel install --user --name $(ENV_NAME) --display-name "Python ($(ENV_NAME))"

## all: run every notebook top to bottom, in order
all:
	jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=$(KERNEL) --ExecutePreprocessor.timeout=600 $(NOTEBOOKS)
