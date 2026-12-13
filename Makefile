# SUNGUR D - TEKNOFEST 2027 Ileri Kategori Komut Seti

.PHONY: run test lint clean help

PYTHON ?= python

help:
	@$(PYTHON) -c "print('Komutlar:\n  make run    - SUNGUR D otonom sistemini / GCS arayuzunu baslatir\n  make test   - Pytest ile tum unite testlerini calistirir\n  make lint   - Flake8 ile kod standartlarini kontrol eder\n  make clean  - __pycache__ ve gecici dosyalari temizler')"

run:
	$(PYTHON) src/dashboard.py

test:
	pytest -v tests/

lint:
	flake8 src tests

clean:
	$(PYTHON) -c "import pathlib, shutil; root = pathlib.Path('.'); [shutil.rmtree(p, ignore_errors=True) for p in list(root.rglob('__pycache__')) + [root / '.pytest_cache', root / 'tests' / 'test_logs'] if p.exists()]; [p.unlink(missing_ok=True) for p in [root / 'out.txt', root / 'test_res.txt', root / '.coverage']]"
