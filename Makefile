.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara958 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara958 demo

grafico:
	./bin/ara958 grafico assets/grafico.svg

serve:
	./bin/ara958 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara958 grafico /tmp/ara958-grafico-check.svg
	diff assets/grafico.svg /tmp/ara958-grafico-check.svg
	./bin/ara958 demo > /dev/null
	./bin/ara958 simular exemplo/cenario.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
