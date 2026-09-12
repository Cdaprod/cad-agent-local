.PHONY: bootstrap model bridges doctor agent stop test zip
bootstrap:
	./bin/bootstrap
model:
	./bin/model-pull
bridges:
	./bin/cad-bridges
doctor:
	./bin/doctor
agent:
	./bin/agent
stop:
	./bin/bridges-stop

test:
	python3 -m pytest -q tests
