@echo off
chcp 936 >nul
title 打包 万能视频下载器
cd /d "%~dp0"

echo ============================================
echo   万能视频下载器 - 一键打包成 exe
echo   第一次运行要下载组件，请耐心等几分钟
echo ============================================
echo.

rem ---- 找 Python ----
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo [错误] 没找到 Python。
    echo 请先去 https://www.python.org/downloads/ 安装 Python，
    echo 安装时记得勾选 "Add python.exe to PATH"，装完再双击本文件。
    pause
    exit /b 1
)
echo 使用 Python: %PY%
%PY% --version
echo.

rem ---- 建独立环境（不污染系统）----
if not exist ".venv\Scripts\python.exe" (
    echo 正在创建打包环境...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [错误] 创建环境失败，请截图发给 Muse 看。
        pause
        exit /b 1
    )
)

echo 正在安装/更新组件（yt-dlp、打包工具、ffmpeg）...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install --upgrade -r requirements.txt
if errorlevel 1 (
    echo [错误] 组件安装失败，多半是网络问题。开着加速器再双击一次。
    pause
    exit /b 1
)
echo.

echo 正在打包 exe（单文件，稍等）...
".venv\Scripts\python.exe" -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "UniversalDownloader" ^
    --icon "icon.ico" ^
    --collect-all yt_dlp ^
    --collect-all imageio_ffmpeg ^
    --noconfirm ^
    "downloader.pyw"
if errorlevel 1 (
    echo [错误] 打包失败，请截图发给 Muse 看。
    pause
    exit /b 1
)

copy /y "dist\UniversalDownloader.exe" "UniversalDownloader.exe" >nul

echo.
echo ============================================
echo   打包完成！
echo   软件就在本文件夹里：万能视频下载器.exe
echo   双击它就能用，可以复制到桌面或任意位置。
echo ============================================
pause
