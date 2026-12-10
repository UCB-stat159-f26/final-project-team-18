ENV_NAME = proj03

.PHONY: env test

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
