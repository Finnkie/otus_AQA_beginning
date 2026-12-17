# библиотеки внутри, версия playwright в requirements.txt совпадает с тегом.
FROM mcr.microsoft.com/playwright/python:v1.65.3-jammy

WORKDIR /app

# Зависимости отдельным слоем — кэшируется, пока requirements.txt не меняется
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && mkdir -p /app/allure-results /app/test-results \
    && chown -R pwuser:pwuser /app

COPY --chown=pwuser:pwuser . .

# Chromium не запускается от root без --no-sandbox — в образе есть непривилегированный pwuser
USER pwuser

CMD ["python", "-m", "pytest", "tests"]
