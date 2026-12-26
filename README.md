# 万能视频下载器

免费下载视频的中文桌面工具。支持 yt-dlp 覆盖的 1000+ 网站：YouTube / B站 / 抖音 / X / TikTok / Instagram 等（实际支持范围以 yt-dlp 为准，个别站需登录或有地区限制）。

## 功能

- 贴任意视频链接解析，显示标题、作者、时长
- 无水印原始流：抖音/TikTok 自动选无水印源（不选带水印下载流）；个别平台源本身带水印则无法去除
- 清晰度多档可选，默认最高清；也可只提取 MP3 / M4A 音频
- 下载后可直接播放：全档位优先 H.264+AAC 通用 MP4；只有 AV1/VP9/HEVC 的档位下载后自动转码为 H.264 MP4，Windows 自带播放器也能播
- 自定义下载时段：填开始和结束（如结束填 59，只下前 59 分钟，其余不下载）；个别平台片段直下失败时自动整段下载后本地裁剪
- 登录状态可选：Firefox / Chrome / Edge / 不用（推荐 Firefox）
- 自选保存文件夹，下载进度条显示速度和剩余时间
- 大文件无上限
- 中英双语界面：右上角可切换中文 / English，全部文案即时切换并记住选择；深色蓝紫底、渐变条、圆角按钮、平滑进度条

## 使用（不用打包，双击启动）

1. 建议先下载 Firefox 浏览器（mozilla.org），打开登录要下载的网站；再安装 Python（勾选 Add python.exe to PATH）
2. 解压后双击 `START.bat`（或 `双击启动.bat`），首次自动装组件（只一次），以后双击直接打开
3. 贴链接 → 解析 → 选清晰度、时段、登录状态 → 下载（右上角可切换中文 / English，下次打开自动保持）
4. 想要快捷方式的话，可以双击build.bat 等半分钟左右在本地打包完成会跳出来一个点任意键继续，这时候不用管，直接关掉,会出来universaldown Loader.exe文件夹 剪切到桌面就是快捷方式了

## 说明
基于开源项目 yt-dlp。仅供个人学习使用，请只下载自己有权保存的内容，遵守当地法律法规与平台条款。
Based on the open-source project yt-dlp. For personal learning use only. Please only download content you have the right to save, and comply with local laws and platform terms.

Universal Video Downloader (Windows desktop). Supports 1000+ sites covered by yt-dlp (YouTube / Bilibili / Douyin / X / TikTok / Instagram, etc.). Watermark-free original streams, multiple quality options up to the highest available, custom download range, audio-only MP3/M4A, and downloads are converted to universal H.264 MP4 so they play directly. No file-size limit.

1. Install Firefox (mozilla.org) and log in to the site you want to download from; install Python (check "Add python.exe to PATH").
2. Unzip and double-click `START.bat`; components install automatically on first run.
3. Paste a link → Parse video → choose quality, range and login state → Start download.
4. Switch the interface language (中文 / English) at the top-right corner; your choice is remembered.

Optional: double-click `build.bat` to package a single-file `UniversalDownloader.exe` locally. For personal learning use only; download only content you have the right to save.
