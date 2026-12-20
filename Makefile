.PHONY: lint test security security-report zap access-tests up

PYTHON ?= .venv/bin/python
env_value = $$(sed -n 's/^$(1)=//p' deploy/.env | tail -1)

# Весь стек, доступный из локальной сети по имени или IP этой машины; свой адрес: make up APP_HOST=...
up:
	@host=$${APP_HOST:-$$(./scripts/app-host.sh)}; \
	APP_HOST=$$host docker compose -f deploy/docker-compose.yml up --build -d && \
	echo "Приложение: http://$$host:$$(docker compose -f deploy/docker-compose.yml port frontend 80 | sed 's/.*://')"

# Статический анализ (ruff, правила в pyproject.toml) и проверка синтаксиса
lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m compileall -q app

# Все тесты на хосте с PostgreSQL из Compose, в отдельной базе concerts_test
test:
	docker compose -f deploy/docker-compose.yml up -d --wait postgres
	docker compose -f deploy/docker-compose.yml exec -T postgres sh -c 'createdb -U "$$POSTGRES_USER" concerts_test 2>/dev/null || true'
	@port=$(call env_value,POSTGRES_PORT); \
	TEST_DATABASE_URL="postgresql+asyncpg://$(call env_value,POSTGRES_USER):$(call env_value,POSTGRES_PASSWORD)@localhost:$${port:-5432}/concerts_test" \
	$(PYTHON) -m pytest -q

# Все проверки безопасности одной командой (docs/security/owasp-review.md)
security:
	./scripts/security-check.sh

# То же, с сохранением вывода в docs/security/security-check.txt
security-report:
	./scripts/security-check.sh --save

# ZAP Baseline против своего стенда, отчёт docs/security/zap-baseline.html
zap:
	./scripts/zap-baseline.sh

# Только автотесты доступа (docs/security/access-matrix.md)
access-tests:
	docker compose -f deploy/docker-compose.yml up -d --wait postgres
	docker compose -f deploy/docker-compose.yml exec -T postgres sh -c 'createdb -U "$$POSTGRES_USER" concerts_test 2>/dev/null || true'
	docker compose -f deploy/docker-compose.yml --profile test run --rm access-tests
