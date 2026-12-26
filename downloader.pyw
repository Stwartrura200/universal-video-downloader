# -*- coding: utf-8 -*-
"""
万能视频下载器（Windows 桌面版）
支持 yt-dlp 覆盖的 1000+ 网站：YouTube / B站 / 抖音 / X / TikTok / Instagram 等（以 yt-dlp 支持为准）。
贴链接 -> 解析 -> 选清晰度 -> 选下载时长（可选） -> 选保存文件夹 -> 下载。
大文件无上限（只受硬盘空间限制）。
"""
import argparse
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import traceback

APP_NAME = "万能视频下载器"
VERSION = "2.2.0"
# Cookie 浏览器选项：显示名 -> yt-dlp 浏览器名（None=不用登录状态）
COOKIE_BROWSERS = {"Firefox（推荐）": "firefox", "Chrome": "chrome", "Edge": "edge", "不用登录状态": None}

# ---------------------------------------------------------------- 语言（中文 / English）
TEXTS = {
    "zh": {
        "app_name": "万能视频下载器",
        "subtitle": "支持 YouTube / B站 / 抖音 / X / TikTok / Instagram 等 1000+ 网站（以 yt-dlp 支持为准）。无水印原始流 · 清晰度多档可选。",
        "lang_label": "语言",
        "paste": "粘贴", "parse": "解析视频",
        "info_empty": "还没有解析视频。把任意视频链接贴进来，点「解析视频」。",
        "quality": "清晰度",
        "segment_title": "下载时长（可选：只下这一段，其余删掉）",
        "from": "从", "to": "到",
        "segment_hint": "纯数字按分钟，如到 59 = 只下前 59 分钟；也可填 59:00；结束留空 = 下到结尾",
        "folder": "保存到文件夹", "choose": "选择…", "open_folder": "打开文件夹",
        "choose_folder_title": "选择保存文件夹",
        "cookie": "登录状态（Cookie）",
        "cookie_hint": "先在浏览器登录对应网站能过验证；Chrome/Edge 读不到时换 Firefox",
        "cookie_firefox": "Firefox（推荐）", "cookie_none": "不用登录状态",
        "download": "开始下载", "cancel": "取消",
        "ready_log": "准备好了。支持 YouTube/B站/抖音/X/TikTok/Instagram 等 1000+ 网站。提示：先在 Firefox 登录对应网站，下载更稳。",
        "ffmpeg_warn": "警告：没找到 ffmpeg，高清合并/转 MP3 可能失败。请用 build.bat 打包版（自带 ffmpeg）。",
        "lang_switched": "语言已切换为中文，下次打开会记住。",
        "paste_first": "先把视频链接贴进来。",
        "search_page": "这是搜索页链接。请打开具体视频，复制视频页链接再贴进来。",
        "parsing": "正在解析…", "parse_log": "解析：{url}",
        "select_quality": "先解析视频并选择清晰度。",
        "select_folder": "先选择保存文件夹。",
        "folder_open_fail": "文件夹打不开：{err}",
        "downloading": "正在下载…",
        "download_log": "开始下载：{label}{seg} -> {folder}",
        "segment_part": "，片段 {start} 到 {end}", "end_word": "结尾",
        "eta": " · 还剩约 {eta} 秒", "merging": "下载完成，正在合并/转码…",
        "no_title": "（无标题）", "duration_word": "时长",
        "parse_done_status": "解析完成，选好清晰度点「开始下载」。",
        "parse_done_log": "解析完成：《{title}》，共 {n} 个清晰度选项，默认最高清。",
        "cookie_fallback_log": "提示：浏览器登录状态没读到，已用无登录方式解析。",
        "downloaded_status": "下载完成！",
        "downloaded_log": "下载完成，已保存到：{folder}",
        "downloaded_ask": "下载完成！现在打开保存文件夹吗？",
        "cancelled_status": "已取消。",
        "cancelled_log": "下载已取消（未下完的临时文件可能留在保存文件夹里，可手动删除）。",
        "cancelling": "正在取消…",
        "error_status": "出错了，看下面日志。",
        "quality_best": "最高清（自动，{top}p）", "quality_hd": "（高清）",
        "quality_about": " · 约 {size}",
        "audio_mp3": "仅音频 MP3（320kbps）", "audio_m4a": "仅音频 M4A（原始音质）",
        "segment_suffix": "片段",
        "no_ffmpeg_transcode": "警告：没找到 ffmpeg，无法做通用 MP4 转码兜底。",
        "transcoding": "正在转为通用 MP4（H.264），下载后可直接播放…（原编码 {v}+{a}）",
        "unknown": "未知", "no_audio": "无音频",
        "transcode_fail": "转码失败，保留原文件（可用 PotPlayer/VLC 打开）。",
        "transcoded": "已转为通用 MP4：{name}",
        "trimming": "正在裁剪所选时段…",
        "segment_retry": "片段直下失败，改整段下载后本地裁剪…",
        "time_format_err": "时间格式不对：{text}。可以填 59（分钟）、59:00 或 1:02:30。",
        "time_negative": "时间不能是负数。",
        "segment_end_err": "结束时间要比开始时间晚。比如开始 0、结束 59，就是只下前 59 分钟。",
        "segment_start_err": "开始时间超过视频总时长（{duration}）了。",
        "err_bot": "网站要求验证不是机器人：请先在所选浏览器里登录该网站，再选对应的「登录状态」重试（推荐 Firefox）。",
        "err_private": "这是私享视频，当前账号看不了，无法下载。",
        "err_age": "这是年龄/登录限制视频：请在所选浏览器登录已验证的账号后重试。",
        "err_unavailable": "视频不存在或已被删除。",
        "err_live": "直播进行中无法下载，等直播结束生成回放后再下。",
        "err_ffmpeg": "缺少 ffmpeg 组件，无法合并高清音视频。请重新运行 build.bat 打包（会自动带上）。",
        "err_unsupported": "链接不对或该站暂不支持：请贴具体视频页链接，不要贴搜索页链接。支持范围以 yt-dlp 为准。",
        "err_cookies": "读取浏览器登录状态失败：请确认所选浏览器已安装并登录，或把「登录状态」改成「不用登录状态」重试。Chrome/Edge 可能因加密读不到，推荐 Firefox。",
        "err_generic": "出错了：{text}",
        "cli_title": "标题", "cli_uploader": "作者", "cli_duration": "时长",
        "cli_cookies": "使用登录状态", "cli_options": "清晰度选项:",
        "cli_no_quality": "没有 {q} 这个清晰度，可选: {opts}",
        "cli_merging": "\n下载完成，合并/转码中…",
        "cli_range": "只下载片段: {start} 到 {end}",
        "cli_final": "最终文件:", "cli_done": "完成，保存到:",
    },
    "en": {
        "app_name": "Universal Video Downloader",
        "subtitle": "Supports YouTube / Bilibili / Douyin / X / TikTok / Instagram and 1000+ sites (as supported by yt-dlp). Watermark-free original streams · multiple quality options.",
        "lang_label": "Language",
        "paste": "Paste", "parse": "Parse video",
        "info_empty": "No video parsed yet. Paste any video link and click \u201cParse video\u201d.",
        "quality": "Quality",
        "segment_title": "Download range (optional: keep only this part)",
        "from": "From", "to": "to",
        "segment_hint": "Plain number = minutes, e.g. to 59 = first 59 minutes only; 59:00 also works; leave end empty = to the end",
        "folder": "Save to folder", "choose": "Choose…", "open_folder": "Open folder",
        "choose_folder_title": "Choose save folder",
        "cookie": "Login state (cookies)",
        "cookie_hint": "Log in to the site in your browser first to pass checks; if Chrome/Edge cannot be read, use Firefox",
        "cookie_firefox": "Firefox (recommended)", "cookie_none": "No login state",
        "download": "Start download", "cancel": "Cancel",
        "ready_log": "Ready. Supports YouTube/Bilibili/Douyin/X/TikTok/Instagram and 1000+ sites. Tip: log in to the site in Firefox first for more reliable downloads.",
        "ffmpeg_warn": "Warning: ffmpeg not found; merging HD video/audio or MP3 conversion may fail. Use the build.bat packaged version (ffmpeg included).",
        "lang_switched": "Language switched to English. It will be remembered next time.",
        "paste_first": "Paste a video link first.",
        "search_page": "This is a search-page link. Open the actual video and copy the video page link instead.",
        "parsing": "Parsing…", "parse_log": "Parsing: {url}",
        "select_quality": "Parse a video and choose a quality first.",
        "select_folder": "Choose a save folder first.",
        "folder_open_fail": "Cannot open folder: {err}",
        "downloading": "Downloading…",
        "download_log": "Starting download: {label}{seg} -> {folder}",
        "segment_part": ", range {start} to {end}", "end_word": "end",
        "eta": " · about {eta}s left", "merging": "Download finished, merging/transcoding…",
        "no_title": "(no title)", "duration_word": "Duration",
        "parse_done_status": "Parsed. Choose a quality and click \u201cStart download\u201d.",
        "parse_done_log": "Parsed: \u201c{title}\u201d, {n} quality options, highest selected by default.",
        "cookie_fallback_log": "Note: browser login state could not be read; parsed without login instead.",
        "downloaded_status": "Download complete!",
        "downloaded_log": "Download complete, saved to: {folder}",
        "downloaded_ask": "Download complete! Open the save folder now?",
        "cancelled_status": "Cancelled.",
        "cancelled_log": "Download cancelled (partial temp files may remain in the save folder and can be deleted manually).",
        "cancelling": "Cancelling…",
        "error_status": "Something went wrong; see the log below.",
        "quality_best": "Highest (auto, {top}p)", "quality_hd": " (HD)",
        "quality_about": " · ~{size}",
        "audio_mp3": "Audio only MP3 (320kbps)", "audio_m4a": "Audio only M4A (original quality)",
        "segment_suffix": "clip",
        "no_ffmpeg_transcode": "Warning: ffmpeg not found; cannot transcode to universal MP4.",
        "transcoding": "Converting to universal MP4 (H.264) so it plays directly… (original codec {v}+{a})",
        "unknown": "unknown", "no_audio": "no audio",
        "transcode_fail": "Transcoding failed; keeping the original file (open it with PotPlayer/VLC).",
        "transcoded": "Converted to universal MP4: {name}",
        "trimming": "Trimming the selected range…",
        "segment_retry": "Direct range download failed; downloading the full video and trimming locally…",
        "time_format_err": "Invalid time format: {text}. Use 59 (minutes), 59:00 or 1:02:30.",
        "time_negative": "Time cannot be negative.",
        "segment_end_err": "End time must be later than start time. E.g. start 0, end 59 = first 59 minutes only.",
        "segment_start_err": "Start time is beyond the video duration ({duration}).",
        "err_bot": "The site wants to verify you are not a bot: log in to the site in the selected browser, then retry with that login state (Firefox recommended).",
        "err_private": "This is a private video; the current account cannot view or download it.",
        "err_age": "This video is age/login restricted: log in with a verified account in the selected browser and retry.",
        "err_unavailable": "The video does not exist or has been removed.",
        "err_live": "Live streams cannot be downloaded while live; wait for the replay.",
        "err_ffmpeg": "ffmpeg is missing, so HD video/audio cannot be merged. Re-run build.bat to package it (ffmpeg is included automatically).",
        "err_unsupported": "The link is wrong or the site is not supported yet: paste a specific video page link, not a search page. Supported sites follow yt-dlp.",
        "err_cookies": "Could not read browser login state: make sure the selected browser is installed and logged in, or switch login state to \u201cNo login state\u201d. Chrome/Edge may be unreadable due to encryption; Firefox is recommended.",
        "err_generic": "Error: {text}",
        "cli_title": "Title", "cli_uploader": "Uploader", "cli_duration": "Duration",
        "cli_cookies": "Login state used", "cli_options": "Quality options:",
        "cli_no_quality": "No quality {q}; available: {opts}",
        "cli_merging": "\nDownload finished, merging/transcoding…",
        "cli_range": "Downloading range only: {start} to {end}",
        "cli_final": "Final file:", "cli_done": "Done, saved to:",
    },
}
_current_lang = "zh"


def normalize_lang(lang):
    return "en" if str(lang or "").lower().startswith("en") else "zh"


def set_language(lang):
    global _current_lang
    _current_lang = normalize_lang(lang)
    return _current_lang


def get_language():
    return _current_lang


def t(key, lang=None, **kw):
    text = TEXTS[normalize_lang(lang) if lang else _current_lang].get(key, key)
    return text.format(**kw) if kw else text


def _config_path():
    return os.path.join(os.path.expanduser("~"), ".universal_video_downloader.json")


def load_saved_language():
    try:
        with open(_config_path(), encoding="utf-8") as fh:
            return normalize_lang(json.load(fh).get("language"))
    except Exception:
        return "zh"


def save_language(lang):
    try:
        with open(_config_path(), "w", encoding="utf-8") as fh:
            json.dump({"language": normalize_lang(lang)}, fh)
    except Exception:
        pass


def cookie_labels(lang=None):
    """当前语言下 Cookie 下拉选项：显示名 -> yt-dlp 浏览器名。"""
    return {t("cookie_firefox", lang): "firefox", "Chrome": "chrome",
            "Edge": "edge", t("cookie_none", lang): None}


def cookie_value_for_label(label):
    for lang in ("zh", "en"):
        if label in cookie_labels(lang):
            return cookie_labels(lang)[label]
    return "firefox"


def cookie_label_for_value(value, lang=None):
    for label, val in cookie_labels(lang).items():
        if val == value:
            return label
    return t("cookie_firefox", lang)



# ---------------------------------------------------------------- 核心逻辑
def human_size(n):
    if not n:
        return ""
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(n)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024


def human_duration(seconds):
    if seconds is None:
        return ""
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def find_ffmpeg():
    """优先系统 ffmpeg，其次打包内置的 imageio-ffmpeg。"""
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def base_opts(cookie_browser="firefox"):
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "noplaylist": True,
        "windowsfilenames": True,
        "remote_components": ["ejs:npm"],
        "concurrent_fragment_downloads": 4,
        "retries": 5,
        "fragment_retries": 5,
    }
    deno = shutil.which("deno")
    if deno:
        opts["js_runtimes"] = {"deno": {"path": deno}}
    if cookie_browser:
        opts["cookiesfrombrowser"] = (cookie_browser,)
    ffmpeg = find_ffmpeg()
    if ffmpeg:
        opts["ffmpeg_location"] = ffmpeg
    return opts


def parse_video(url, cookie_browser="firefox"):
    """解析任意网站视频链接；带浏览器登录状态失败时自动退回无登录再试一次。"""
    from yt_dlp import YoutubeDL

    attempts = [cookie_browser]
    if cookie_browser:
        attempts.append(None)
    last_err = None
    for cookies in attempts:
        try:
            with YoutubeDL(base_opts(cookies)) as ydl:
                info = ydl.extract_info(url, download=False)
            if info and info.get("entries"):  # 播放列表链接只取当前视频
                entries = [e for e in info["entries"] if e]
                if entries:
                    info = entries[0]
            return info, cookies
        except Exception as err:  # noqa: BLE001 - 需要把原因翻译给用户
            last_err = err
    raise last_err


def build_quality_options(info, lang=None):
    """根据视频实际可用格式生成清晰度选项（多档高清 + 仅音频）。"""
    formats = info.get("formats") or []
    heights = sorted(
        {f["height"] for f in formats if f.get("height") and f.get("vcodec") not in (None, "none")},
        reverse=True,
    )
    # 估算每档大小：该高度最大视频流 + 最佳音频流
    best_audio_size = 0
    for f in formats:
        if f.get("acodec") not in (None, "none") and f.get("vcodec") in (None, "none"):
            best_audio_size = max(best_audio_size, f.get("filesize") or f.get("filesize_approx") or 0)

    options = []
    if heights:
        top = heights[0]
        options.append(
            {
                "label": t("quality_best", lang, top=top),
                "kind": "video",
                "height": None,
                "selector": video_selector(None),
                "merge_format": "mp4",
            }
        )
    for h in heights:
        vsize = 0
        for f in formats:
            if f.get("height") == h and f.get("vcodec") not in (None, "none"):
                vsize = max(vsize, f.get("filesize") or f.get("filesize_approx") or 0)
        est = vsize + best_audio_size if vsize else 0
        tag = t("quality_hd", lang) if h >= 720 else ""
        size_text = t("quality_about", lang, size=human_size(est)) if est else ""
        options.append(
            {
                "label": f"{h}p{tag}{size_text}",
                "kind": "video",
                "height": h,
                "selector": video_selector(h),
                "merge_format": "mp4",
            }
        )
    options.append(
        {
            "label": t("audio_mp3", lang),
            "kind": "audio_mp3",
            "height": None,
            "selector": "bestaudio/best",
            "merge_format": None,
        }
    )
    options.append(
        {
            "label": t("audio_m4a", lang),
            "kind": "audio_m4a",
            "height": None,
            "selector": "bestaudio[ext=m4a]/bestaudio/best",
            "merge_format": None,
        }
    )
    return options


def video_selector(height):
    """清晰度选择器：无水印原始流 + H.264 优先。

    所有档位（含 2K/4K）都先选 H.264(avc1)+AAC(m4a)，Windows 自带播放器可直接播；
    该档只有 AV1/VP9/HEVC 时才回退到其他编码，下载后由 ensure_playable_mp4 转码兜底。
    """
    cap = f"[height<={height}]" if height else ""
    nowm = "[format_id!=download_addr]"
    return (
        f"bestvideo{cap}{nowm}[vcodec^=avc1]+bestaudio[ext=m4a]"
        f"/bestvideo{cap}{nowm}[vcodec^=avc]+bestaudio"
        f"/bestvideo{cap}{nowm}[vcodec^=avc1]"
        f"/bestvideo{cap}{nowm}+bestaudio/best{cap}{nowm}"
        f"/bestvideo{cap}+bestaudio/best{cap}/best"
    )


def probe_codecs(path):
    """用 ffmpeg 探测音视频编码，返回 (vcodec, acodec)，探测不到为 (None, None)。"""
    ffmpeg = find_ffmpeg()
    if not ffmpeg or not os.path.isfile(path):
        return None, None
    try:
        proc = subprocess.run([ffmpeg, "-hide_banner", "-i", path],
                              capture_output=True, text=True, timeout=60)
    except Exception:
        return None, None
    text = proc.stderr or ""
    vm = re.search(r"Video:\s*([A-Za-z0-9_]+)", text)
    am = re.search(r"Audio:\s*([A-Za-z0-9_]+)", text)
    return (vm.group(1).lower() if vm else None,
            am.group(1).lower() if am else None)


def ensure_playable_mp4(path, log=None, lang=None):
    """保证下载的视频能直接查看：非 H.264+AAC 的 MP4 自动转码为通用 MP4。

    已是 H.264+AAC 的 MP4 原样保留；视频是 H.264 但容器/音频不对时只换封装/转音频；
    AV1/VP9/HEVC 等转 H.264(yuv420p)+AAC。返回最终文件路径。
    """
    if not path or not os.path.isfile(path):
        return path
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        if log:
            log(t("no_ffmpeg_transcode", lang))
        return path
    vcodec, acodec = probe_codecs(path)
    ext = os.path.splitext(path)[1].lower()
    if vcodec == "h264" and acodec in (None, "aac") and ext == ".mp4":
        return path
    base = os.path.splitext(path)[0]
    out = base + ".mp4"
    tmp = base + ".h264.tmp.mp4"
    if log:
        log(t("transcoding", lang, v=vcodec or t("unknown", lang), a=acodec or t("no_audio", lang)))
    if vcodec == "h264":
        cmd = [ffmpeg, "-y", "-i", path, "-c:v", "copy",
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp]
    else:
        cmd = [ffmpeg, "-y", "-i", path, "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "18", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not os.path.isfile(tmp):
        if log:
            log(t("transcode_fail", lang))
        if os.path.isfile(tmp):
            os.remove(tmp)
        return path
    if os.path.abspath(out) != os.path.abspath(path) and os.path.isfile(out):
        os.remove(out)
    os.replace(tmp, out)
    if os.path.abspath(out) != os.path.abspath(path):
        os.remove(path)
    if log:
        log(t("transcoded", lang, name=os.path.basename(out)))
    return out


def downloaded_filepath(info):
    """从 yt-dlp 返回信息里取实际下载文件路径。"""
    if not info:
        return None
    for item in info.get("requested_downloads") or []:
        if item.get("filepath"):
            return item["filepath"]
    return info.get("_filename") or info.get("filepath")


def parse_time_input(text, lang=None):
    """把用户输入的时间转成秒。支持：留空=None；纯数字=分钟（如 59）；59分钟/90秒；分:秒（如 59:00）；时:分:秒。"""
    if text is None:
        return None
    txt = str(text).strip().replace("：", ":")
    if not txt:
        return None
    mult = None
    for suffix, m in (("分钟", 60), ("分", 60), ("秒钟", 1), ("秒", 1), ("小时", 3600)):
        if txt.endswith(suffix):
            mult = m
            txt = txt[: -len(suffix)].strip()
            break
    if ":" in txt:
        parts = txt.split(":")
        if len(parts) not in (2, 3) or not all(x.strip().isdigit() for x in parts):
            raise ValueError(t("time_format_err", lang, text=text))
        nums = [int(x) for x in parts]
        return nums[0] * 60 + nums[1] if len(nums) == 2 else nums[0] * 3600 + nums[1] * 60 + nums[2]
    try:
        value = float(txt)
    except ValueError:
        raise ValueError(t("time_format_err", lang, text=text))
    if value < 0:
        raise ValueError(t("time_negative", lang))
    return value * (mult if mult is not None else 60)


def validate_segment(start_sec, end_sec, duration=None, lang=None):
    """校验起止时间，返回 (start, end)；end=None 表示到结尾。"""
    start = start_sec or 0
    if end_sec is not None and end_sec <= start:
        raise ValueError(t("segment_end_err", lang))
    if duration:
        if start >= duration:
            raise ValueError(t("segment_start_err", lang, duration=human_duration(duration)))
        if end_sec is not None and end_sec > duration:
            end_sec = duration
    return start, end_sec


def download_opts(option, folder, progress_hook=None, cookie_browser="firefox",
                  start_sec=None, end_sec=None, lang=None):
    opts = base_opts(cookie_browser)
    segment = bool(start_sec) or end_sec is not None
    suffix = ""
    if segment:
        end_text = human_duration(end_sec) if end_sec is not None else t("end_word", lang)
        suffix = f" [{t('segment_suffix', lang)} {human_duration(start_sec or 0)}-{end_text}]".replace(":", "-")
    opts.update(
        {
            "format": option["selector"],
            "outtmpl": os.path.join(folder, f"%(title)s [%(id)s]{suffix}.%(ext)s"),
        }
    )
    if segment:
        # 只下载选定时长片段，其余部分不下载（等同 --download-sections "*开始-结束"）
        from yt_dlp.utils import download_range_func

        opts["download_ranges"] = download_range_func(
            None, [(start_sec or 0, end_sec if end_sec is not None else float("inf"))]
        )
        opts["force_keyframes_at_cuts"] = True  # 切点精确，时长不差几秒
    if option["kind"] == "video" and option.get("merge_format"):
        opts["merge_output_format"] = option["merge_format"]
    if option["kind"] == "audio_mp3":
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"}
        ]
    elif option["kind"] == "audio_m4a":
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "m4a", "preferredquality": "0"}
        ]
    if progress_hook:
        opts["progress_hooks"] = [progress_hook]
    return opts


def trim_file(path, start_sec, end_sec, log=None, lang=None):
    """本地裁剪片段并转 H.264+AAC 通用 MP4，返回最终路径。"""
    ffmpeg = find_ffmpeg()
    if not ffmpeg or not path or not os.path.isfile(path):
        return path
    base = os.path.splitext(path)[0]
    out = base + ".mp4"
    tmp = base + ".trim.tmp.mp4"
    cmd = [ffmpeg, "-y", "-ss", str(start_sec or 0), "-i", path]
    if end_sec is not None:
        cmd += ["-t", str(max(0.1, end_sec - (start_sec or 0)))]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", tmp]
    if log:
        log(t("trimming", lang))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not os.path.isfile(tmp):
        if os.path.isfile(tmp):
            os.remove(tmp)
        return ensure_playable_mp4(path, log=log, lang=lang)
    if os.path.abspath(out) != os.path.abspath(path) and os.path.isfile(out):
        os.remove(out)
    os.replace(tmp, out)
    if os.path.abspath(out) != os.path.abspath(path):
        os.remove(path)
    return out


def run_download(url, option, folder, progress_hook=None, cookie_browser="firefox",
                 start_sec=None, end_sec=None, log=None, lang=None):
    """执行下载并保证视频为可直接播放的 H.264+AAC MP4，返回最终文件路径。

    片段模式优先只下所选时段；个别平台（如 B站 DASH 流）片段下载会让 ffmpeg
    报错，此时自动整段下载后本地裁剪兜底。
    """
    from yt_dlp import YoutubeDL

    segment = bool(start_sec) or end_sec is not None
    opts = download_opts(option, folder, progress_hook, cookie_browser, start_sec, end_sec, lang=lang)
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except Exception:
        if not segment:
            raise
        if log:
            log(t("segment_retry", lang))
        opts = download_opts(option, folder, progress_hook, cookie_browser, start_sec, end_sec, lang=lang)
        opts.pop("download_ranges", None)
        opts.pop("force_keyframes_at_cuts", None)
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        path = downloaded_filepath(info)
        if option["kind"] == "video":
            return trim_file(path, start_sec, end_sec, log=log, lang=lang)
        return path
    path = downloaded_filepath(info)
    if option["kind"] == "video":
        return ensure_playable_mp4(path, log=log, lang=lang)
    return path


def friendly_error(err, lang=None):
    text = str(err)
    low = text.lower()
    if "sign in to confirm" in low or "not a bot" in low:
        return t("err_bot", lang)
    if "private video" in low:
        return t("err_private", lang)
    if "age" in low and ("confirm" in low or "restrict" in low):
        return t("err_age", lang)
    if "video unavailable" in low or "removed" in low:
        return t("err_unavailable", lang)
    if "live" in low and "stream" in low:
        return t("err_live", lang)
    if "ffmpeg" in low:
        return t("err_ffmpeg", lang)
    if "unsupported url" in low:
        return t("err_unsupported", lang)
    if "could not copy" in low or "cookies" in low:
        return t("err_cookies", lang)
    return t("err_generic", lang, text=text)


class DownloadCancelled(Exception):
    pass


# ---------------------------------------------------------------- 图形界面
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    BG = "#0e1016"
    PANEL = "#171a24"
    FG = "#f4f5fa"
    MUTED = "#9aa3b8"
    ACCENT = "#ff3b30"
    ACCENT2 = "#ff7a45"
    VIOLET = "#8b5cf6"
    FIELD = "#1f2331"
    FIELD_HOVER = "#2a2f42"
    BORDER = "#2e3448"

    set_language(load_saved_language())
    root = tk.Tk()
    root.title(f"{t('app_name')} v{VERSION}")
    root.geometry("780x720")
    root.minsize(700, 640)
    root.configure(bg=BG)

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TFrame", background=BG)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("TLabel", background=BG, foreground=FG, font=("Microsoft YaHei UI", 11))
    style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Microsoft YaHei UI", 10))
    style.configure("Title.TLabel", background=BG, foreground=FG, font=("Microsoft YaHei UI", 20, "bold"))
    style.configure("TEntry", fieldbackground=FIELD, foreground=FG, insertcolor=FG, font=("Microsoft YaHei UI", 11))
    style.configure("TCombobox", fieldbackground=FIELD, foreground=FG, font=("Microsoft YaHei UI", 11))
    style.configure(
        "Accent.TButton",
        background=ACCENT,
        foreground="#ffffff",
        font=("Microsoft YaHei UI", 12, "bold"),
        padding=(18, 9),
        borderwidth=0,
    )
    style.map("Accent.TButton", background=[("active", ACCENT2), ("disabled", "#5a3a38")])
    style.configure(
        "Ghost.TButton",
        background=FIELD,
        foreground=FG,
        font=("Microsoft YaHei UI", 11),
        padding=(12, 8),
        borderwidth=0,
    )
    style.map("Ghost.TButton", background=[("active", "#323746"), ("disabled", "#22252f")])
    style.configure("TCheckbutton", background=BG, foreground=FG, font=("Microsoft YaHei UI", 10))
    style.map("TCheckbutton", background=[("active", BG)])
    style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=FIELD, borderwidth=0, thickness=14)

    def _lerp_color(c1, c2, t):
        a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
        b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

    class RoundedButton(tk.Canvas):
        """圆角按钮：悬停平滑变色，接口兼容 ttk.Button 的 configure(state/command/text)。"""

        def __init__(self, parent, text, command=None, primary=False, width=None):
            font = ("Microsoft YaHei UI", 12, "bold") if primary else ("Microsoft YaHei UI", 11)
            w = width or max(76, sum(15 if ord(c) > 127 else 8 for c in text) + 44)
            super().__init__(parent, width=w, height=40, bg=BG, highlightthickness=0, bd=0)
            self._text, self._command, self._primary = text, command, primary
            self._state, self._hover, self._anim = "normal", 0.0, None
            self._font = font
            self.bind("<Enter>", lambda _e: self._animate(1.0))
            self.bind("<Leave>", lambda _e: self._animate(0.0))
            self.bind("<Button-1>", self._click)
            self._draw()

        def _colors(self):
            if self._state == "disabled":
                return ("#3a2c33", "#8a7f8c") if self._primary else ("#1a1d28", "#5d6478")
            if self._primary:
                return _lerp_color(ACCENT, ACCENT2, self._hover), "#ffffff"
            return _lerp_color(FIELD, FIELD_HOVER, self._hover), FG

        def _draw(self):
            self.delete("all")
            w, h, r = int(self["width"]), int(self["height"]), 12
            fill, fg = self._colors()
            # 圆角矩形（smooth 多边形）
            pts = [r, 1, w - r, 1, w - 1, 1, w - 1, r, w - 1, h - r, w - 1, h - 1,
                   w - r, h - 1, r, h - 1, 1, h - 1, 1, h - r, 1, r, 1, 1]
            outline = "" if self._primary else BORDER
            self.create_polygon(pts, smooth=True, fill=fill, outline=outline, width=1)
            self.create_text(w / 2, h / 2, text=self._text, fill=fg, font=self._font)
            tk.Canvas.configure(self, cursor="hand2" if self._state == "normal" else "arrow")

        def _animate(self, target):
            if self._anim:
                self.after_cancel(self._anim)
            step = 0.18 if target > self._hover else -0.18
            def tick():
                self._hover = min(1.0, max(0.0, self._hover + step))
                self._draw()
                if self._hover != target:
                    self._anim = self.after(16, tick)
            tick()

        def _click(self, _e):
            if self._state == "normal" and self._command:
                self._command()

        def configure(self, **kw):
            if "state" in kw:
                self._state = kw.pop("state")
            if "command" in kw:
                self._command = kw.pop("command")
            if "text" in kw:
                self._text = kw.pop("text")
                super().configure(width=max(76, sum(15 if ord(c) > 127 else 8 for c in self._text) + 44))
            if kw:
                super().configure(**kw)
            self._draw()

    class SmoothProgress(tk.Canvas):
        """圆角渐变进度条：数值变化平滑滑动，不跳格。"""

        def __init__(self, parent):
            super().__init__(parent, height=14, bg=BG, highlightthickness=0, bd=0)
            self._value, self._shown, self._anim = 0.0, 0.0, None
            self.bind("<Configure>", lambda _e: self._draw())

        def configure(self, **kw):
            if "value" in kw:
                self._value = float(kw.pop("value"))
                self._animate()
            if kw:
                super().configure(**kw)

        def _animate(self):
            if self._anim:
                self.after_cancel(self._anim)
            def tick():
                diff = self._value - self._shown
                if abs(diff) < 0.15:
                    self._shown = self._value
                else:
                    self._shown += diff * 0.22
                    self._anim = self.after(16, tick)
                self._draw()
            tick()

        def _draw(self):
            self.delete("all")
            w, h = max(self.winfo_width(), 10), 14
            r = h // 2
            self.create_polygon([r, 0, w - r, 0, w, 0, w, r, w, h - r, w, h, w - r, h, r, h, 0, h, 0, h - r, 0, r, 0, 0],
                                smooth=True, fill=FIELD, outline="")
            fw = int(w * min(max(self._shown, 0), 100) / 100)
            if fw > h:
                for x in range(0, fw, 3):  # 红->橙->紫渐变填充
                    t = x / max(w, 1)
                    color = _lerp_color(ACCENT, ACCENT2, t * 2) if t < 0.5 else _lerp_color(ACCENT2, VIOLET, (t - 0.5) * 2)
                    self.create_line(x, 1, x, h - 1, fill=color, width=3)
                self.create_oval(fw - h, 0, fw, h, fill=_lerp_color(ACCENT2, VIOLET, min(fw / max(w, 1), 1)), outline="")

    state = {
        "info": None,
        "url": "",
        "options": [],
        "busy": False,
        "cancel": False,
        "cookies_used": "firefox",
    }
    events = queue.Queue()

    main = ttk.Frame(root, padding=22)
    main.pack(fill="both", expand=True)
    main.columnconfigure(0, weight=1)

    gradient_bar = tk.Canvas(main, height=6, bg=BG, highlightthickness=0, bd=0)
    gradient_bar.grid(row=0, column=0, sticky="ew", pady=(0, 2))

    def _draw_gradient(event=None):
        gradient_bar.delete("all")
        w = gradient_bar.winfo_width()
        for x in range(0, w, 4):
            t = x / max(w, 1)
            color = _lerp_color(ACCENT, ACCENT2, t * 2) if t < 0.5 else _lerp_color(ACCENT2, VIOLET, (t - 0.5) * 2)
            gradient_bar.create_line(x, 0, x, 6, fill=color, width=4)

    gradient_bar.bind("<Configure>", _draw_gradient)
    title_label = ttk.Label(main, text=t("app_name"), style="Title.TLabel")
    title_label.grid(row=0, column=0, sticky="w", pady=(16, 0))
    subtitle_label = ttk.Label(main, text=t("subtitle"), style="Muted.TLabel", wraplength=720, justify="left")
    subtitle_label.grid(row=1, column=0, sticky="w", pady=(2, 16))
    # 右上角语言选择（中文 / English），记住选择
    lang_label_widget = ttk.Label(main, text=t("lang_label"), style="Muted.TLabel")
    lang_label_widget.place(relx=1.0, x=-128, y=22, anchor="ne")
    lang_var = tk.StringVar(value="English" if get_language() == "en" else "中文")
    lang_box = ttk.Combobox(main, textvariable=lang_var, state="readonly",
                            values=["中文", "English"], width=10)
    lang_box.place(relx=1.0, x=0, y=18, anchor="ne")

    # 链接行
    url_row = ttk.Frame(main)
    url_row.grid(row=2, column=0, sticky="ew")
    url_row.columnconfigure(0, weight=1)
    url_var = tk.StringVar()
    url_entry = tk.Entry(url_row, textvariable=url_var, bg=FIELD, fg=FG, insertbackground=FG,
                         relief="flat", font=("Microsoft YaHei UI", 11),
                         highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT)
    url_entry.bind("<FocusIn>", lambda _e: url_entry.configure(highlightbackground=ACCENT))
    url_entry.bind("<FocusOut>", lambda _e: url_entry.configure(highlightbackground=BORDER))
    url_entry.grid(row=0, column=0, sticky="ew", ipady=7)
    url_entry.focus_set()

    def paste_url():
        try:
            url_var.set(root.clipboard_get().strip())
        except tk.TclError:
            pass

    paste_btn = RoundedButton(url_row, text=t("paste"), command=paste_url)
    paste_btn.grid(row=0, column=1, padx=(8, 0))
    parse_btn = RoundedButton(url_row, text=t("parse"), primary=True)
    parse_btn.grid(row=0, column=2, padx=(8, 0))

    info_var = tk.StringVar(value=t("info_empty"))
    ttk.Label(main, textvariable=info_var, style="Muted.TLabel", wraplength=700, justify="left").grid(
        row=3, column=0, sticky="w", pady=(12, 4)
    )

    # 清晰度 + 文件夹
    quality_label = ttk.Label(main, text=t("quality"))
    quality_label.grid(row=4, column=0, sticky="w", pady=(10, 4))
    quality_var = tk.StringVar()
    quality_box = ttk.Combobox(main, textvariable=quality_var, state="readonly")
    quality_box.grid(row=5, column=0, sticky="ew", ipady=5)

    segment_label = ttk.Label(main, text=t("segment_title"))
    segment_label.grid(row=6, column=0, sticky="w", pady=(14, 4))
    seg_row = ttk.Frame(main)
    seg_row.grid(row=7, column=0, sticky="ew")
    from_label = ttk.Label(seg_row, text=t("from"))
    from_label.pack(side="left")
    start_var = tk.StringVar(value="0")
    start_entry = tk.Entry(seg_row, textvariable=start_var, width=10, bg=FIELD, fg=FG, insertbackground=FG,
                           relief="flat", font=("Microsoft YaHei UI", 11), justify="center",
                           highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT)
    start_entry.pack(side="left", padx=(6, 6), ipady=6)
    to_label = ttk.Label(seg_row, text=t("to"))
    to_label.pack(side="left")
    end_var = tk.StringVar(value="")
    end_entry = tk.Entry(seg_row, textvariable=end_var, width=10, bg=FIELD, fg=FG, insertbackground=FG,
                         relief="flat", font=("Microsoft YaHei UI", 11), justify="center",
                         highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT)
    end_entry.pack(side="left", padx=(6, 10), ipady=6)
    for _e in (start_entry, end_entry):
        _e.bind("<FocusIn>", lambda ev: ev.widget.configure(highlightbackground=ACCENT))
        _e.bind("<FocusOut>", lambda ev: ev.widget.configure(highlightbackground=BORDER))
    segment_hint_label = ttk.Label(seg_row, text=t("segment_hint"), style="Muted.TLabel")
    segment_hint_label.pack(side="left")
    folder_label = ttk.Label(main, text=t("folder"))
    folder_label.grid(row=8, column=0, sticky="w", pady=(14, 4))
    folder_row = ttk.Frame(main)
    folder_row.grid(row=9, column=0, sticky="ew")
    folder_row.columnconfigure(0, weight=1)
    default_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    folder_var = tk.StringVar(value=default_folder if os.path.isdir(default_folder) else os.path.expanduser("~"))
    ttk.Entry(folder_row, textvariable=folder_var).grid(row=0, column=0, sticky="ew", ipady=7)

    def choose_folder():
        picked = filedialog.askdirectory(title=t("choose_folder_title"), initialdir=folder_var.get())
        if picked:
            folder_var.set(picked)

    def open_folder():
        folder = folder_var.get().strip()
        if os.path.isdir(folder):
            if sys.platform.startswith("win"):
                os.startfile(folder)  # noqa: S606 - 打开用户选的文件夹
            elif sys.platform == "darwin":
                subprocess.Popen(["open", folder])
            else:
                subprocess.Popen(["xdg-open", folder])

    choose_btn = RoundedButton(folder_row, text=t("choose"), command=choose_folder)
    choose_btn.grid(row=0, column=1, padx=(8, 0))
    open_btn = RoundedButton(folder_row, text=t("open_folder"), command=open_folder)
    open_btn.grid(row=0, column=2, padx=(8, 0))

    cookie_row = ttk.Frame(main)
    cookie_row.grid(row=10, column=0, sticky="ew", pady=(14, 0))
    cookie_label = ttk.Label(cookie_row, text=t("cookie"))
    cookie_label.pack(side="left")
    cookies_var = tk.StringVar(value=t("cookie_firefox"))
    cookie_box = ttk.Combobox(cookie_row, textvariable=cookies_var, state="readonly",
                              values=list(cookie_labels().keys()), width=22)
    cookie_box.pack(side="left", padx=(10, 10), ipady=4)
    cookie_hint_label = ttk.Label(cookie_row, text=t("cookie_hint"), style="Muted.TLabel")
    cookie_hint_label.pack(side="left")

    # 下载行
    action_row = ttk.Frame(main)
    action_row.grid(row=11, column=0, sticky="ew", pady=(16, 0))
    download_btn = RoundedButton(action_row, text=t("download"), primary=True)
    download_btn.configure(state="disabled")
    download_btn.pack(side="left")
    cancel_btn = RoundedButton(action_row, text=t("cancel"))
    cancel_btn.configure(state="disabled")
    cancel_btn.pack(side="left", padx=(8, 0))
    status_var = tk.StringVar(value="")
    ttk.Label(action_row, textvariable=status_var, style="Muted.TLabel").pack(side="left", padx=(14, 0))

    progress = SmoothProgress(main)
    progress.grid(row=12, column=0, sticky="ew", pady=(14, 0))

    log = tk.Text(
        main,
        height=7,
        bg=PANEL,
        fg=MUTED,
        insertbackground=FG,
        relief="flat",
        font=("Microsoft YaHei UI", 10),
        wrap="word",
    )
    log.grid(row=13, column=0, sticky="nsew", pady=(14, 0))
    main.rowconfigure(13, weight=1)
    log.configure(state="disabled")

    def write_log(text):
        log.configure(state="normal")
        log.insert("end", text + "\n")
        log.see("end")
        log.configure(state="disabled")

    def set_busy(busy, downloading=False):
        state["busy"] = busy
        parse_btn.configure(state="disabled" if busy else "normal")
        download_btn.configure(
            state="normal" if (not busy and state["options"]) else "disabled"
        )
        cancel_btn.configure(state="normal" if downloading else "disabled")


    def apply_language(lang, announce=False):
        """切换界面语言：全部文案即时切换，并记住选择。"""
        lang = set_language(lang)
        save_language(lang)
        root.title(f"{t('app_name')} v{VERSION}")
        title_label.configure(text=t("app_name"))
        subtitle_label.configure(text=t("subtitle"))
        lang_label_widget.configure(text=t("lang_label"))
        lang_var.set("English" if lang == "en" else "中文")
        paste_btn.configure(text=t("paste"))
        parse_btn.configure(text=t("parse"))
        quality_label.configure(text=t("quality"))
        segment_label.configure(text=t("segment_title"))
        from_label.configure(text=t("from"))
        to_label.configure(text=t("to"))
        segment_hint_label.configure(text=t("segment_hint"))
        folder_label.configure(text=t("folder"))
        choose_btn.configure(text=t("choose"))
        open_btn.configure(text=t("open_folder"))
        cookie_label.configure(text=t("cookie"))
        cookie_hint_label.configure(text=t("cookie_hint"))
        download_btn.configure(text=t("download"))
        cancel_btn.configure(text=t("cancel"))
        current_cookie = cookie_value_for_label(cookies_var.get())
        cookie_box.configure(values=list(cookie_labels(lang).keys()))
        cookies_var.set(cookie_label_for_value(current_cookie, lang))
        if state["info"]:
            idx = quality_box.current()
            state["options"] = build_quality_options(state["info"], lang)
            quality_box.configure(values=[o["label"] for o in state["options"]])
            quality_box.current(idx if 0 <= idx < len(state["options"]) else 0)
            info = state["info"]
            title = info.get("title") or t("no_title")
            uploader = info.get("uploader") or info.get("channel") or ""
            info_var.set(f"《{title}》  {uploader}  {t('duration_word')} {human_duration(info.get('duration'))}".strip())
            if not state["busy"]:
                status_var.set(t("parse_done_status"))
        else:
            info_var.set(t("info_empty"))
        if announce:
            write_log(t("lang_switched"))

    lang_box.bind("<<ComboboxSelected>>",
                  lambda _e: apply_language("en" if lang_var.get() == "English" else "zh", announce=True))

    # ---- 解析 ----
    def do_parse():
        url = url_var.get().strip()
        if not url:
            messagebox.showinfo(t("app_name"), t("paste_first"))
            return
        if "results" in url and "search_query" in url:
            messagebox.showinfo(t("app_name"), t("search_page"))
            return
        set_busy(True)
        status_var.set(t("parsing"))
        write_log(t("parse_log", url=url))

        def worker():
            try:
                info, cookies_used = parse_video(url, cookie_value_for_label(cookies_var.get()))
                events.put(("parsed", url, info, cookies_used))
            except Exception as err:  # noqa: BLE001
                events.put(("error", friendly_error(err)))

        threading.Thread(target=worker, daemon=True).start()

    parse_btn.configure(command=do_parse)
    url_entry.bind("<Return>", lambda _e: do_parse())

    # ---- 下载 ----
    def do_download():
        idx = quality_box.current()
        if idx < 0 or idx >= len(state["options"]):
            messagebox.showinfo(t("app_name"), t("select_quality"))
            return
        folder = folder_var.get().strip()
        if not folder:
            messagebox.showinfo(t("app_name"), t("select_folder"))
            return
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError as err:
            messagebox.showerror(t("app_name"), t("folder_open_fail", err=err))
            return
        option = state["options"][idx]
        try:
            start_sec, end_sec = validate_segment(
                parse_time_input(start_var.get()), parse_time_input(end_var.get()),
                (state["info"] or {}).get("duration"),
            )
        except ValueError as err:
            messagebox.showinfo(t("app_name"), str(err))
            return
        state["cancel"] = False
        set_busy(True, downloading=True)
        progress.configure(value=0)
        status_var.set(t("downloading"))
        seg_text = ""
        if start_sec or end_sec is not None:
            seg_text = t("segment_part", start=human_duration(start_sec),
                         end=human_duration(end_sec) if end_sec is not None else t("end_word"))
        write_log(t("download_log", label=option["label"], seg=seg_text, folder=folder))

        def hook(d):
            if state["cancel"]:
                raise DownloadCancelled()
            if d.get("status") == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes") or 0
                pct = done * 100 / total if total else 0
                speed = human_size(d.get("speed")) + "/s" if d.get("speed") else ""
                eta = d.get("eta")
                eta_text = t("eta", eta=eta) if eta else ""
                events.put(("progress", pct, f"{pct:.1f}% · {human_size(done)} / {human_size(total)} · {speed}{eta_text}"))
            elif d.get("status") == "finished":
                events.put(("progress", 100, t("merging")))

        def worker():
            from yt_dlp import YoutubeDL

            try:
                run_download(state["url"], option, folder, hook,
                             state["cookies_used"], start_sec, end_sec,
                             log=lambda text: events.put(("log", text)), lang=get_language())
                events.put(("downloaded", folder))
            except DownloadCancelled:
                events.put(("cancelled",))
            except Exception as err:  # noqa: BLE001
                if state["cancel"]:
                    events.put(("cancelled",))
                else:
                    events.put(("error", friendly_error(err)))

        threading.Thread(target=worker, daemon=True).start()

    download_btn.configure(command=do_download)

    def do_cancel():
        state["cancel"] = True
        status_var.set(t("cancelling"))

    cancel_btn.configure(command=do_cancel)

    # ---- 事件泵 ----
    def pump():
        try:
            while True:
                event = events.get_nowait()
                kind = event[0]
                if kind == "parsed":
                    _, url, info, cookies_used = event
                    state["url"] = url
                    state["info"] = info
                    state["cookies_used"] = cookies_used
                    state["options"] = build_quality_options(info, get_language())
                    quality_box.configure(values=[o["label"] for o in state["options"]])
                    quality_box.current(0)
                    title = info.get("title") or t("no_title")
                    uploader = info.get("uploader") or info.get("channel") or ""
                    duration = human_duration(info.get("duration"))
                    info_var.set(f"《{title}》  {uploader}  {t('duration_word')} {duration}".strip())
                    status_var.set(t("parse_done_status"))
                    write_log(t("parse_done_log", title=title, n=len(state["options"])))
                    if cookie_value_for_label(cookies_var.get()) and not cookies_used:
                        write_log(t("cookie_fallback_log"))
                    set_busy(False)
                elif kind == "log":
                    write_log(event[1])
                elif kind == "progress":
                    _, pct, text = event
                    progress.configure(value=pct)
                    status_var.set(text)
                elif kind == "downloaded":
                    _, folder = event
                    progress.configure(value=100)
                    status_var.set(t("downloaded_status"))
                    write_log(t("downloaded_log", folder=folder))
                    set_busy(False)
                    if messagebox.askyesno(t("app_name"), t("downloaded_ask")):
                        open_folder()
                elif kind == "cancelled":
                    status_var.set(t("cancelled_status"))
                    write_log(t("cancelled_log"))
                    set_busy(False)
                elif kind == "error":
                    _, text = event
                    status_var.set(t("error_status"))
                    write_log(text)
                    set_busy(False)
                    messagebox.showerror(t("app_name"), text)
        except queue.Empty:
            pass
        root.after(120, pump)

    apply_language(get_language())
    write_log(t("ready_log"))
    if not find_ffmpeg():
        write_log(t("ffmpeg_warn"))
    root.after(120, pump)
    root.mainloop()


# ---------------------------------------------------------------- 命令行自测
def cli_self_test(url):
    info, cookies_used = parse_video(url, cookie_browser=None)
    print(f"{t('cli_title')}: {info.get('title')}")
    print(f"{t('cli_uploader')}: {info.get('uploader') or info.get('channel')}")
    print(f"{t('cli_duration')}: {human_duration(info.get('duration'))}")
    print(f"{t('cli_cookies')}: {cookies_used}")
    print(t("cli_options"))
    for opt in build_quality_options(info):
        print(f"  - {opt['label']}  [{opt['selector']}]")
    return 0


def cli_download(url, quality, folder, start_text=None, end_text=None):
    info, _ = parse_video(url, cookie_browser=None)
    options = build_quality_options(info)
    chosen = None
    for opt in options:
        if quality in ("best", "最高清") and opt["height"] is None and opt["kind"] == "video":
            chosen = opt
            break
        if quality.isdigit() and opt["height"] == int(quality):
            chosen = opt
            break
        if quality.lower() in ("mp3", "m4a") and opt["kind"] == f"audio_{quality.lower()}":
            chosen = opt
            break
    if chosen is None:
        print(t("cli_no_quality", q=quality, opts=[o["label"] for o in options]))
        return 2
    os.makedirs(folder, exist_ok=True)
    from yt_dlp import YoutubeDL

    def hook(d):
        if d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            pct = done * 100 / total if total else 0
            print(f"\r{pct:.1f}% {human_size(done)}/{human_size(total)}", end="", flush=True)
        elif d.get("status") == "finished":
            print(t("cli_merging"))

    start_sec, end_sec = validate_segment(
        parse_time_input(start_text), parse_time_input(end_text), info.get("duration"))
    if start_sec or end_sec is not None:
        print(t("cli_range", start=human_duration(start_sec),
                end=human_duration(end_sec) if end_sec is not None else t("end_word")))
    final = run_download(url, chosen, folder, hook, cookie_browser=None,
                         start_sec=start_sec, end_sec=end_sec, log=print, lang=get_language())
    print(t("cli_final"), final)
    print(t("cli_done"), folder)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=APP_NAME)
    parser.add_argument("--self-test", metavar="URL", help="只解析并打印清晰度选项（自测用）")
    parser.add_argument("--download", metavar="URL", help="命令行下载（自测用）")
    parser.add_argument("--quality", default="best", help="best / 1080 / 720 / mp3 / m4a")
    parser.add_argument("--folder", default=os.path.join(os.path.expanduser("~"), "Downloads"))
    parser.add_argument("--lang", default=None, help="界面语言 zh / en（默认记住上次选择）")
    parser.add_argument("--start", default=None, help="片段开始：纯数字=分钟，或 1:30 / 90秒")
    parser.add_argument("--end", default=None, help="片段结束：如 59 = 只下前59分钟；留空到结尾")
    args = parser.parse_args(argv)
    set_language(args.lang or load_saved_language())
    try:
        if args.self_test:
            return cli_self_test(args.self_test)
        if args.download:
            return cli_download(args.download, args.quality, args.folder, args.start, args.end)
    except Exception as err:  # noqa: BLE001
        print(friendly_error(err))
        traceback.print_exc(limit=2)
        return 1
    run_gui()
    return 0


if __name__ == "__main__":
    sys.exit(main())
