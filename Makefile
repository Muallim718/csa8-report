PYTHON ?= python3
LATEX = pdflatex -halt-on-error -file-line-error -interaction=nonstopmode
.PHONY: all
all:
	cd report && $(PYTHON) art.py
	cd report && for fig in tspc tg mux; do $(LATEX) $$fig.tex > $$fig.build || { tail -40 $$fig.build; exit 1; }; done
	cd report && for pass in 1 2 3; do $(LATEX) report.tex > report.build || { tail -40 report.build; exit 1; }; done
	! grep -E 'LaTeX Warning: (Reference|Citation|There were undefined)|Overfull' report/report.log
	cp report/report.pdf site/ESE555FinalReport.pdf
	cp site/ESE555FinalReport.pdf site/report.pdf

