#!/usr/bin/env python3
"""办公宝 PC 版本地预览：静态文件 + 把 /buyer、/files 等同源请求转发到 buyer-api(8888)。

用法：
  python3 scripts/serve-pc-web.py [port]   # 默认 8080

页面里 API 根是相对路径 /buyer，图片地址会去掉 http://127.0.0.1:8888 前缀，
所以本地必须有一个同源服务把这两类请求转给 buyer-api。
"""
import os
import sys
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pc-web")
UPSTREAM = "http://127.0.0.1:8888"
PROXY_PREFIXES = ("/buyer", "/files", "/upload", "/im")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def _is_proxy(self):
        path = self.path.split("?", 1)[0]
        return any(path == p or path.startswith(p + "/") for p in PROXY_PREFIXES)

    def _proxy(self, method):
        url = UPSTREAM + self.path
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        req = urllib.request.Request(url, data=body, method=method)
        for key in ("Content-Type", "Authorization", "Accept", "Cookie"):
            if self.headers.get(key):
                req.add_header(key, self.headers[key])
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                self.send_response(resp.status)
                for key, value in resp.headers.items():
                    if key.lower() in ("transfer-encoding", "connection", "content-length"):
                        continue
                    self.send_header(key, value)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:  # 上游没起来时给出明确提示
            msg = ("buyer-api 转发失败: %s\n" % e).encode()
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)

    def do_GET(self):
        if self._is_proxy():
            return self._proxy("GET")
        return super().do_GET()

    def do_HEAD(self):
        if self._is_proxy():
            return self._proxy("HEAD")
        return super().do_HEAD()

    def do_POST(self):
        if self._is_proxy():
            return self._proxy("POST")
        return self.send_error(405)

    def do_PUT(self):
        if self._is_proxy():
            return self._proxy("PUT")
        return self.send_error(405)

    def do_DELETE(self):
        if self._is_proxy():
            return self._proxy("DELETE")
        return self.send_error(405)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("serving %s at http://127.0.0.1:%d (proxy -> %s)" % (ROOT, port, UPSTREAM), flush=True)
    server.serve_forever()
