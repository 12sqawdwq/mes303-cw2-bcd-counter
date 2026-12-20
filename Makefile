PYTHON ?= python3
PDFLATEX ?= pdflatex
REPORT_DIR := report
REPORT_TEX := report.tex
SUMMARY_CSV := data/summary_delay.csv

.PHONY: all theory plots report verify clean

all: theory plots report verify

theory:
	$(PYTHON) scripts/task1_theory.py
	$(PYTHON) scripts/task2_theory.py
	$(PYTHON) scripts/task3_bcd.py

plots:
	@if $(PYTHON) -c "import numpy, matplotlib" >/dev/null 2>&1; then \
		$(PYTHON) scripts/compare.py $(SUMMARY_CSV) 'Delay or period (ps)'; \
	elif command -v uv >/dev/null 2>&1; then \
		uv run scripts/compare.py $(SUMMARY_CSV) 'Delay or period (ps)'; \
	else \
		echo "Error: need numpy+matplotlib in $(PYTHON) or uv installed to regenerate plots."; \
		exit 1; \
	fi
	@if command -v uv >/dev/null 2>&1; then \
		uv run scripts/annotate_layouts.py; \
	elif $(PYTHON) -c "import numpy, matplotlib, PIL" >/dev/null 2>&1; then \
		$(PYTHON) scripts/annotate_layouts.py; \
	else \
		echo "Error: need uv or numpy+matplotlib+pillow to regenerate annotated layouts."; \
		exit 1; \
	fi

report:
	cd $(REPORT_DIR) && $(PDFLATEX) -interaction=nonstopmode -halt-on-error $(REPORT_TEX)
	cd $(REPORT_DIR) && $(PDFLATEX) -interaction=nonstopmode -halt-on-error $(REPORT_TEX)

verify:
	$(PYTHON) scripts/verify_all.py

clean:
	rm -f $(REPORT_DIR)/*.aux $(REPORT_DIR)/*.log $(REPORT_DIR)/*.out $(REPORT_DIR)/*.toc \
	      $(REPORT_DIR)/*.pdf $(REPORT_DIR)/*.fls $(REPORT_DIR)/*.fdb_latexmk $(REPORT_DIR)/missfont.log
