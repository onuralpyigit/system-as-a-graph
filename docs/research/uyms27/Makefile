# Build the UYMS 2027 paper. `make tables` re-runs the toy fault-injection pipeline first.
paper.pdf: paper.tex references.bib fault-injection/out/macros.tex
	pdflatex -interaction=nonstopmode paper >/dev/null || true
	bibtex paper
	pdflatex -interaction=nonstopmode paper >/dev/null || true
	pdflatex -interaction=nonstopmode -halt-on-error paper

tables:
	cd fault-injection && python3 toy/generate.py --seeds 3 && \
	python3 run.py --configs out/configs --gate-cmd "python3 toy/toy_gate.py {descriptor}" \
	  --delta-cmd "python3 toy/toy_gate.py {descriptor} --baseline {baseline}" \
	  --variants 30 --delta-variants 20 --jobs 8 && python3 analyze.py

test:
	cd fault-injection && python3 -m pytest -q tests

clean:
	rm -f paper.aux paper.bbl paper.blg paper.log paper.out build.log

.PHONY: tables test clean
