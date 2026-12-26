@echo off
chcp 936 >nul
title 万能视频下载器
cd /d "%~dp0"

rem 不打包也能直接跑：检查组件，缺了自动装，然后无黑窗启动
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo 没找到 Python，请先安装 Python 并勾选 Add to PATH。
    pause
    exit /b 1
)

%PY% -c "import yt_dlp" >nul 2>nul
if errorlevel 1 (
    echo 第一次运行，正在安装 yt-dlp 和 ffmpeg 组件...
    %PY% -m pip install --upgrade yt-dlp imageio-ffmpeg
)

where pyw >nul 2>nul
if not errorlevel 1 (
    start "" pyw -3 "downloader.pyw"
) else (
    start "" pythonw "downloader.pyw"
)
