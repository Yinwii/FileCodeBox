@echo off
setlocal EnableExtensions

set "ROOT_DIR=%~dp0"
set "LOCAL_COMPOSE=%ROOT_DIR%deploy\docker-compose.local.yml"
set "PUBLISHED_COMPOSE=%ROOT_DIR%docker-compose.yml"

if "%FCB_PORT%"=="" set "FCB_PORT=12345"
if "%FCB_IMAGE%"=="" set "FCB_IMAGE=filecodebox-fork:local"
if "%COMPOSE_PROJECT_NAME%"=="" set "COMPOSE_PROJECT_NAME=filecodebox"

set "CMD=%~1"
if "%CMD%"=="" set "CMD=up"

if /i "%CMD%"=="help" goto usage
if /i "%CMD%"=="-h" goto usage
if /i "%CMD%"=="--help" goto usage

where docker >nul 2>nul
if errorlevel 1 (
  echo [ERROR] docker not found. Please install Docker Desktop first.
  exit /b 1
)
docker info >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Docker daemon is not running. Please start Docker Desktop and retry.
  exit /b 1
)

set "COMPOSE=docker compose"
docker compose version >nul 2>nul
if errorlevel 1 (
  where docker-compose >nul 2>nul
  if errorlevel 1 (
    echo [ERROR] Docker Compose not found.
    exit /b 1
  )
  set "COMPOSE=docker-compose"
)

if /i "%CMD%"=="up" goto up
if /i "%CMD%"=="local" goto up
if /i "%CMD%"=="up-published" goto up_published
if /i "%CMD%"=="published" goto up_published
if /i "%CMD%"=="down" goto down
if /i "%CMD%"=="restart" goto restart
if /i "%CMD%"=="logs" goto logs
if /i "%CMD%"=="status" goto status

echo Unknown command: %CMD%
goto usage_error

:up
echo Building and starting local Fork image (dual themes + admin changes)...
%COMPOSE% -f "%LOCAL_COMPOSE%" up -d --build
if errorlevel 1 exit /b %errorlevel%
echo Deployed: http://localhost:%FCB_PORT%
echo View logs: deploy.bat logs
exit /b 0

:up_published
echo Starting with upstream image lanol/filecodebox:2.9.4 (without Fork changes)...
%COMPOSE% -f "%PUBLISHED_COMPOSE%" up -d
if errorlevel 1 exit /b %errorlevel%
echo Deployed: http://localhost:12345
exit /b 0

:down
%COMPOSE% -f "%LOCAL_COMPOSE%" down
exit /b %errorlevel%

:restart
%COMPOSE% -f "%LOCAL_COMPOSE%" restart
exit /b %errorlevel%

:logs
%COMPOSE% -f "%LOCAL_COMPOSE%" logs -f --tail=100
exit /b %errorlevel%

:status
%COMPOSE% -f "%LOCAL_COMPOSE%" ps
exit /b %errorlevel%

:usage_error
echo.
:usage
echo Usage: deploy.bat [command]
echo.
echo Commands:
echo   up             Build local Fork image and start (default, includes dual themes + admin changes)
echo   up-published   Start with upstream image lanol/filecodebox:2.9.4 (without Fork changes)
echo   down           Stop and remove container (data volume is kept)
echo   restart        Restart container
echo   logs           Follow container logs
echo   status         Show container status
echo   help           Show this help
echo.
echo Environment variables:
echo   FCB_PORT       Public port, default 12345
echo   FCB_IMAGE      Local image name, default filecodebox-fork:local
echo   FCB_LOG_LEVEL  Log level, default warning
echo.
echo Examples:
echo   deploy.bat
echo   set FCB_PORT=8080 ^&^& deploy.bat up
if /i "%CMD%"=="help" exit /b 0
if /i "%CMD%"=="-h" exit /b 0
if /i "%CMD%"=="--help" exit /b 0
exit /b 2
