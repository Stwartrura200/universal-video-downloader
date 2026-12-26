@echo off
chcp 936 >nul
title 万能视频下载器
cd /d "%~dp0"

rem ===== 双击直接启动：首次自动装依赖，不用先打包 =====
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo [错误] 没找到 Python。
    echo 请先去 https://www.python.org/downloads/ 安装 Python，
    echo 安装时勾选 "Add python.exe to PATH"，装完再双击本文件。
    pause
    exit /b 1
)

if not exist "downloader.pyw" (
    echo [错误] 没找到 downloader.pyw。
    echo 请把本启动文件放到解压后的软件文件夹里，和 downloader.pyw 放在一起，再双击。
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo 首次启动，正在准备运行环境（只等这一次）...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [错误] 创建运行环境失败，请截图发给 Muse 看。
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" -c "import yt_dlp, imageio_ffmpeg" >nul 2>nul
if errorlevel 1 (
    echo 首次启动，正在自动安装依赖（yt-dlp / ffmpeg，只等这一次）...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install --upgrade yt-dlp imageio-ffmpeg
    if errorlevel 1 (
        echo [错误] 依赖安装失败，多半是网络问题。换个网络再双击一次。
        pause
        exit /b 1
    )
)

echo 正在启动万能视频下载器...
start "" ".venv\Scripts\pythonw.exe" "downloader.pyw"
if errorlevel 1 (
    echo [错误] 启动失败，正在用带窗口的方式重试，方便看报错...
    ".venv\Scripts\python.exe" "downloader.pyw"
    pause
)
exit /b 0
