PYTHON ?= python3

.PHONY: all test spec errors copy popcnt vectors clean

all test spec errors copy popcnt vectors:
	$(PYTHON) tasks.py $@

clean:
	rm -rf out
	find . -name __pycache__ -not -path "./.git/*" -prune -exec rm -rf {} +
