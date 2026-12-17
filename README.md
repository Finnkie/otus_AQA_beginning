# Автотесты: UI интернет-магазина (Playwright) + API сервиса аренды жилья (requests)

Выпускной проект: 10+ базовых UI-тестов [automationexercise.com](https://automationexercise.com/)
и ~40 API-сценариев [restful-booker](https://restful-booker.herokuapp.com/apidoc/index.html).

## Структура

```
settings.py            # URL сервисов, креды, DEFAULT_HEADERS
utils/api/             # HTTP-клиент на requests + доменный BookingClient + Faker-фабрики
utils/ui/              # Page Object'ы для Playwright (BasePage + страницы)
tests/api/positive     # позитивные API-тесты
tests/api/negative     # негативные API-тесты
tests/api/schemas      # pydantic-схемы ответов
tests/ui/              # UI-тесты магазина
run.sh                 # полный прогон + allure serve
```

## Установка

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
```

Для отчётов нужен Allure CLI: `npm i -g allure-commandline`.

## Запуск

```bash
.venv/bin/python -m pytest tests            # всё: API + UI
.venv/bin/python -m pytest tests/api        # только API
.venv/bin/python -m pytest tests/ui         # только UI (headless Chromium)
.venv/bin/python -m pytest -m smoke         # смок
./run.sh                                    # прогон + отчёт Allure в браузере
```

Каждый `pytest`-прогон пишет результаты в `allure-results/` (см. `addopts` в `pytest.ini`),
поэтому отчёт можно открыть в любой момент: `allure serve allure-results`.
Свежий отчёт с нуля: `rm -rf allure-results` перед прогоном.

## Маркеры

`smoke` — ключевые проверки, `positive` / `negative` — разделение API-сценариев.

## Docker (независимо от окружения ПК)

Нужен только Docker — Python, зависимости и Chromium уже внутри образа
(база `mcr.microsoft.com/playwright/python`, версия совпадает с `requirements.txt`).

```bash
./docker.sh        # сборка + прогон всех тестов + allure serve
```

Вручную:

```bash
docker build -t otus-autotests .
docker run --rm -v "$(pwd)/allure-results:/app/allure-results" otus-autotests
allure serve allure-results
```

Прогнать только часть: `docker run --rm otus-autotests pytest tests/api`.
URL сервисов переопределяются переменными окружения `API_BASE_URL` / `UI_BASE_URL`.

## CI/CD (GitLab)

`.gitlab-ci.yml`: пайплайн из трёх стадий —
1. **build** — образ собирается и пушится в GitLab Container Registry;
2. **test** — `api-tests` и `ui-tests` идут параллельно внутри этого образа
   (артефакты: `allure-results/api` и `allure-results/ui`, собираются всегда, даже при падении);
3. **report** — единый отчёт Allure (API + UI) артефактом, а на дефолтной ветке —
   публикация в GitLab Pages (адрес: **Deploy → Pages** в интерфейсе GitLab).

Требования к раннеру: docker executor с включённым Docker-in-Docker для стадии build.

