@echo off
setlocal enabledelayedexpansion

:: SATC MCP Server 설치 및 실행 스크립트 (Windows)
:: 최소 요구사항: Python 3.11+

title SATC MCP Server 설치 및 실행

:: 색상 설정 (Windows 10/11에서 지원)
echo [92m=======================================[0m
echo [96m🚀 SATC MCP Server 설치 및 실행 스크립트[0m
echo [92m=======================================[0m
echo.

:: Python 버전 확인
echo [94m[INFO][0m Python 버전 확인 중...

:: Python 명령어 찾기
set PYTHON_CMD=
for %%i in (python python3 py) do (
    %%i --version >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_CMD=%%i
        goto :found_python
    )
)

echo [91m[ERROR][0m Python이 설치되어 있지 않습니다!
echo [94m[INFO][0m Python 3.11+ 설치 방법:
echo   - Microsoft Store에서 Python 검색하여 설치
echo   - https://python.org에서 다운로드
echo   - Chocolatey: choco install python
echo   - Scoop: scoop install python
pause
exit /b 1

:found_python
:: Python 버전 확인
for /f "tokens=2" %%i in ('%PYTHON_CMD% --version 2^>^&1') do set PYTHON_VERSION=%%i

:: 버전 파싱 (3.11 이상 확인)
for /f "tokens=1,2 delims=." %%a in ("!PYTHON_VERSION!") do (
    set MAJOR=%%a
    set MINOR=%%b
)

set /a VERSION_NUM=!MAJOR!*100+!MINOR!
if !VERSION_NUM! geq 311 (
    echo [92m[SUCCESS][0m Python !PYTHON_VERSION! 감지됨 ✓
) else (
    echo [91m[ERROR][0m Python 3.11 이상이 필요합니다. 현재 버전: !PYTHON_VERSION!
    echo [94m[INFO][0m Python 업그레이드가 필요합니다.
    pause
    exit /b 1
)
echo.

:: uv 설치 확인 및 설치
echo [94m[INFO][0m uv 설치 상태 확인 중...

uv --version >nul 2>&1
if !errorlevel! equ 0 (
    for /f "tokens=*" %%i in ('uv --version 2^>^&1') do set UV_VERSION=%%i
    echo [92m[SUCCESS][0m uv가 이미 설치되어 있습니다: !UV_VERSION!
) else (
    echo [93m[WARNING][0m uv가 설치되어 있지 않습니다. 설치를 진행합니다...
    
    :: PowerShell이 있는지 확인
    powershell -Command "Get-Command powershell" >nul 2>&1
    if !errorlevel! equ 0 (
        echo [94m[INFO][0m PowerShell로 uv 설치 중...
        powershell -Command "irm https://astral.sh/uv/install.ps1 | iex"
        
        :: PATH 새로고침을 위해 uv 경로 직접 추가
        if exist "%USERPROFILE%\.cargo\bin\uv.exe" (
            set "PATH=%PATH%;%USERPROFILE%\.cargo\bin"
        )
    ) else (
        echo [94m[INFO][0m pip로 uv 설치 중...
        %PYTHON_CMD% -m pip install uv
    )
    
    :: 설치 확인
    uv --version >nul 2>&1
    if !errorlevel! equ 0 (
        for /f "tokens=*" %%i in ('uv --version 2^>^&1') do set UV_VERSION=%%i
        echo [92m[SUCCESS][0m uv 설치 완료: !UV_VERSION!
    ) else (
        echo [91m[ERROR][0m uv 설치에 실패했습니다.
        echo [94m[INFO][0m 수동으로 설치해보세요: pip install uv
        pause
        exit /b 1
    )
)
echo.

:: 환경변수 설정 확인
echo [94m[INFO][0m 환경변수 설정 확인 중...

if not exist ".env" (
    echo [93m[WARNING][0m .env 파일이 없습니다. 템플릿을 생성합니다...
    (
        echo # MCP 서버 설정
        echo MCP_SERVER_HOST=0.0.0.0
        echo MCP_SERVER_PORT=5555
        echo.
        echo # Figma API 연동 ^(TypeScript 프로젝트용^) - 선택사항
        echo # FIGMA_API_TOKEN=your_figma_token_here
        echo # FIGMA_FILE_KEY=your_file_key
        echo # FIGMA_FILE_URL=https://www.figma.com/file/your_file_key/your_file_name
        echo.
        echo # Bitbucket API 연동 ^(PR 자동화용^) - 선택사항
        echo # BITBUCKET_USERNAME=your_username
        echo # BITBUCKET_APP_PASSWORD=your_app_password
        echo # BITBUCKET_WORKSPACE=your_workspace_name
    ) > .env
    echo [92m[SUCCESS][0m .env 템플릿 파일이 생성되었습니다.
    echo [94m[INFO][0m 필요에 따라 .env 파일을 편집하여 API 토큰을 설정하세요.
) else (
    echo [92m[SUCCESS][0m .env 파일이 존재합니다 ✓
)
echo.

:: 패키지 빌드
echo [94m[INFO][0m 패키지 빌드 중...

if not exist "pyproject.toml" (
    echo [91m[ERROR][0m pyproject.toml 파일이 없습니다. SATC MCP 서버 디렉토리에서 실행하세요.
    pause
    exit /b 1
)

uv build
if !errorlevel! equ 0 (
    echo [92m[SUCCESS][0m 패키지 빌드 완료 ✓
    echo [94m[INFO][0m 빌드된 파일들:
    if exist "dist" (
        dir /b dist\
    ) else (
        echo [93m[WARNING][0m dist/ 디렉토리를 찾을 수 없습니다.
    )
) else (
    echo [91m[ERROR][0m 패키지 빌드에 실패했습니다.
    pause
    exit /b 1
)
echo.

:: 설치 완료 메시지
echo [92m=========================================[0m
echo [92m[SUCCESS][0m 설치가 완료되었습니다! 🎉
echo.
echo 다음 단계:
echo 1. Cursor에서 MCP 서버 설정 추가
echo 2. 서버 실행 (아래 명령어 중 선택)
echo.
echo [96m💡 실행 방법:[0m
echo    uvx --from . satc-mcp-server
echo    또는
echo    %PYTHON_CMD% main.py
echo.

:: 서버 실행 여부 확인
set /p RUN_SERVER="지금 서버를 실행하시겠습니까? (y/N): "
if /i "!RUN_SERVER!"=="y" (
    echo.
    echo [94m[INFO][0m SATC MCP 서버를 실행합니다...
    echo [94m[INFO][0m 서버 중지: Ctrl+C
    echo [94m[INFO][0m 서버 URL: http://0.0.0.0:5555/mcp
    echo.
    
    uvx --from . satc-mcp-server
) else (
    echo [94m[INFO][0m 나중에 'uvx --from . satc-mcp-server' 명령어로 서버를 실행하세요.
)

pause
