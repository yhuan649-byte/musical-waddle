# -*- coding: utf-8 -*-
"""
本地预览《寄往 2027》。

- 自动寻找 8080～8099 之间第一个可用端口；
- 启动后自动打开浏览器；
- 禁用缓存，改完 config.js 刷新就能看到新文案；
- 关闭这个窗口或按 Ctrl+C 即停止。
"""

from __future__ import annotations

import argparse
import http.server
import threading
import webbrowser
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = PROJECT_ROOT / "index.html"
HOST = "127.0.0.1"


class PreviewHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PROJECT_ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        # 保持控制台干净；请求错误仍然会通过 Python 异常显示。
        return


class PreviewServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def find_server(start_port: int, end_port: int) -> tuple[PreviewServer, int]:
    for port in range(start_port, end_port + 1):
        try:
            server = PreviewServer((HOST, port), PreviewHandler)
            return server, port
        except OSError:
            continue
    raise OSError(
        f"{start_port}～{end_port} 之间没有可用端口。"
        "请先关掉占用端口的程序，或换一个端口范围。"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="启动《寄往 2027》本地预览。")
    parser.add_argument("--port", type=int, default=8080, help="起始端口，默认 8080。")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="只启动服务，不自动打开浏览器。",
    )
    args = parser.parse_args()

    if not INDEX_PATH.exists():
        print(f"找不到 index.html：{INDEX_PATH}")
        return 1

    try:
        server, port = find_server(args.port, args.port + 19)
    except OSError as error:
        print(f"\n启动失败：{error}")
        return 1

    url = f"http://{HOST}:{port}/"

    print("=" * 58)
    print("《寄往 2027》本地预览")
    print("=" * 58)
    print(f"地址：{url}")
    print(f"目录：{PROJECT_ROOT}")
    print("\n请保持这个窗口开着。关闭窗口或按 Ctrl+C 即停止。")
    print("不要双击 index.html；必须通过 localhost 打开。")
    print("=" * 58, flush=True)

    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n预览已停止。")
    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
