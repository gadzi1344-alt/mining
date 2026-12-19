@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title Новогодний майнинг - бот
echo ==============================================
echo    Новогодний майнинг: Telegram-бот + WebApp
echo ==============================================
echo.

rem ---------- 1. Python ----------
set "PY="
where py >nul 2>nul && set "PY=py -3"
if "%PY%"=="" where python >nul 2>nul && set "PY=python"
if "%PY%"=="" goto no_python

rem ---------- 2. Токен ----------
if exist .env goto have_env
echo Первый запуск. Нужен токен бота от @BotFather.
echo.
:ask_token
set "BOT_TOKEN="
set /p "BOT_TOKEN=Вставь токен бота и нажми Enter: "
if "%BOT_TOKEN%"=="" goto ask_token
set "ADMIN_ID="
set /p "ADMIN_ID=Твой Telegram ID для админки (Enter - пропустить): "
for /f "usebackq" %%S in (`powershell -NoProfile -Command "[guid]::NewGuid().ToString('N')+[guid]::NewGuid().ToString('N')"`) do set "JWT=%%S"
(
echo BOT_TOKEN=%BOT_TOKEN%
echo ADMIN_IDS=%ADMIN_ID%
echo JWT_SECRET=%JWT%
echo DATABASE_URL=sqlite+aiosqlite:///./data.db
) > .env
echo.
echo Токен сохранён в файле .env  ^(чтобы поменять токен - удали .env и запусти снова^)
echo.
:have_env

rem ---------- 3. Окружение и зависимости ----------
if exist venv\.ok goto have_venv
echo Создаю окружение и ставлю зависимости - это займёт 1-2 минуты...
%PY% -m venv venv || goto fail
venv\Scripts\python.exe -m pip install --upgrade pip -q
venv\Scripts\python.exe -m pip install --default-timeout=100 --retries 10 -r requirements.txt
if not errorlevel 1 goto pip_ok
echo.
echo pypi.org не отвечает, пробую зеркало...
venv\Scripts\python.exe -m pip install --default-timeout=100 --retries 10 -i https://mirrors.aliyun.com/pypi/simple/ -r requirements.txt || goto fail
:pip_ok
echo ok> venv\.ok
:have_venv

rem ---------- 4. cloudflared (HTTPS-туннель для WebApp) ----------
if exist cloudflared.exe goto have_cf
echo Скачиваю cloudflared...
powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe' -OutFile 'cloudflared.exe'" || goto fail
:have_cf

set "WEBAPP_URL="
for %%P in (auto http2) do (
  if "!WEBAPP_URL!"=="" (
    taskkill /f /im cloudflared.exe >nul 2>nul
    del tunnel.log >nul 2>nul
    echo Поднимаю туннель, режим %%P - до 45 секунд...
    start "" /b cmd /c "cloudflared.exe tunnel --no-autoupdate --protocol %%P --url http://localhost:8000 > tunnel.log 2>&1"
    for /f "usebackq delims=" %%U in (`powershell -NoProfile -ExecutionPolicy Bypass -File get_tunnel_url.ps1 -Seconds 45`) do set "WEBAPP_URL=%%U"
  )
)
if "%WEBAPP_URL%"=="" (
  echo.
  echo --- последние строки tunnel.log ---
  powershell -NoProfile -Command "if (Test-Path tunnel.log) { Get-Content tunnel.log -Tail 12 }"
  echo -----------------------------------
)
if not "%WEBAPP_URL%"=="" goto have_url
echo.
echo Не удалось получить адрес туннеля автоматически ^(смотри tunnel.log^).
set /p "WEBAPP_URL=Вставь https-адрес вручную или нажми Enter, чтобы запустить без WebApp: "
:have_url
echo.
echo Адрес WebApp: %WEBAPP_URL%
echo.
echo Запускаю бота. Остановить: Ctrl+C или закрыть окно.
echo.

rem ---------- 5. Запуск ----------
venv\Scripts\python.exe -m bot.main
echo.
echo Бот остановлен.
taskkill /f /im cloudflared.exe >nul 2>nul
pause
exit /b 0

:no_python
echo [ОШИБКА] Python 3.11+ не найден.
echo Скачай с https://www.python.org/downloads/ и поставь галочку "Add python.exe to PATH".
pause
exit /b 1

:fail
echo.
echo [ОШИБКА] Что-то пошло не так, смотри сообщения выше.
taskkill /f /im cloudflared.exe >nul 2>nul
pause
exit /b 1
