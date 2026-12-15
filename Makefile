.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara587 demo

grafico:
	./bin/ara587 grafico assets/grafico.svg

serve:
	./bin/ara587 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara587 demo > /dev/null
	./bin/ara587 analisar exemplo/aventura.json --hoje 2026-12-15 > /dev/null
	./bin/ara587 checklist exemplo/checklist-trilha.json > /dev/null
	./bin/ara587 grafico /tmp/grafico-587.svg
	diff assets/grafico.svg /tmp/grafico-587.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
