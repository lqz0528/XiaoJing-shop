#!/usr/bin/env python3
"""本地易支付 V1 mock 网关，仅用于联调。

支持：
  POST /mapi.php        下单（返回 JSON code/payurl）
  GET  /pay             收银台页面（点按钮模拟付款成功）
  POST /mock/pay        模拟网关异步通知（返回 {"notify_response": "success"}）
  GET  /mock/notify     同上，便于 curl 测试
  GET  /health
"""
import hashlib
import html
import json
import sys
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEY = "testkey"
PID = "1001"
BASE = "http://127.0.0.1:9099"
ORDERS = {}
LOCK = threading.Lock()


def sign(params):
    items = []
    for k, v in params.items():
        if k in ("sign", "sign_type") or v is None or str(v) == "":
            continue
        items.append((k, str(v)))
    items.sort(key=lambda x: x[0])
    raw = "&".join(f"{k}={v}" for k, v in items) + KEY
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def parse_qs(body):
    data = urllib.parse.parse_qs(body.decode("utf-8"), keep_blank_values=True)
    return {k: v[0] for k, v in data.items()}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stdout.write("%s - %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()

    def send_text(self, text, code=200):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_text("ok")
            return
        if parsed.path == "/pay":
            params = urllib.parse.parse_qs(parsed.query)
            out_trade_no = params.get("out_trade_no", [""])[0]
            order = ORDERS.get(out_trade_no)
            if not order:
                self.send_text("订单不存在", 404)
                return
            page = f"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>模拟微信扫码支付</title>
<style>
body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;background:#f4f5f7;color:#1f2937}}
.box{{max-width:420px;margin:40px auto;background:#fff;border-radius:16px;padding:28px;box-shadow:0 10px 30px rgba(0,0,0,.08)}}
h2{{text-align:center;margin:8px 0 20px}}
.amount{{font-size:40px;font-weight:700;text-align:center;color:#111827;margin:10px 0 24px}}
.amount small{{font-size:18px;font-weight:400;color:#6b7280}}
.row{{color:#6b7280;font-size:14px;margin:6px 0}}
button{{width:100%;height:48px;border:0;border-radius:10px;background:#07c160;color:#fff;font-size:17px;margin-top:20px}}
#msg{{text-align:center;margin-top:14px;color:#6b7280;font-size:14px;min-height:20px}}
</style></head><body>
<div class="box">
  <h2>微信扫码支付（模拟）</h2>
  <div class="amount">¥{order['money']}<small> 待支付</small></div>
  <div class="row">商户单号：{html.escape(out_trade_no)}</div>
  <div class="row">商品：{html.escape(order.get('name') or '商城订单')}</div>
  <div class="row">此页面仅用于本地联调，点击按钮将模拟网关回调商城。</div>
  <button id="btn" onclick="pay()">模拟支付成功</button>
  <div id="msg"></div>
</div>
<script>
async function pay() {{
  const btn = document.getElementById('btn');
  const msg = document.getElementById('msg');
  btn.disabled = true; btn.textContent = '处理中...';
  try {{
    const r = await fetch('/mock/pay', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{out_trade_no: {json.dumps(out_trade_no)}}})
    }});
    const data = await r.json();
    msg.textContent = '商城回调结果：' + data.notify_response;
    if (data.notify_response === 'success') {{
      btn.textContent = '支付成功';
      const ret = {json.dumps(order.get('return_url') or '')};
      if (ret) setTimeout(() => {{ window.location.href = ret; }}, 1200);
    }} else {{
      btn.disabled = false; btn.textContent = '重试';
    }}
  }} catch (e) {{
    msg.textContent = '请求失败：' + e;
    btn.disabled = false; btn.textContent = '重试';
  }}
}}
</script>
</body></html>"""
            body = page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/mock/notify":
            out_trade_no = urllib.parse.parse_qs(parsed.query).get("out_trade_no", [""])[0]
            result = simulate_pay(out_trade_no)
            self.send_json(result)
            return
        self.send_text("not found", 404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        if parsed.path == "/mapi.php":
            params = parse_qs(body)
            if params.get("pid") != PID or params.get("sign") != sign(params):
                self.send_json({"code": 0, "msg": "签名错误"})
                return
            out_trade_no = params.get("out_trade_no", "")
            if not out_trade_no or not params.get("money"):
                self.send_json({"code": 0, "msg": "参数缺失"})
                return
            with LOCK:
                ORDERS[out_trade_no] = {
                    "money": params["money"],
                    "name": params.get("name", ""),
                    "type": params.get("type", "wxpay"),
                    "notify_url": params.get("notify_url", ""),
                    "return_url": params.get("return_url", ""),
                    "created": time.time(),
                }
            payurl = f"{BASE}/pay?out_trade_no={urllib.parse.quote(out_trade_no)}"
            print(f"[create] {out_trade_no} {params['money']} -> {payurl}", flush=True)
            self.send_json({"code": 1, "msg": "ok", "payurl": payurl})
            return
        if parsed.path == "/mock/pay":
            try:
                data = json.loads(body.decode("utf-8") or "{}")
            except Exception:
                data = parse_qs(body)
            result = simulate_pay(data.get("out_trade_no", ""))
            self.send_json(result)
            return
        self.send_text("not found", 404)


def simulate_pay(out_trade_no):
    order = ORDERS.get(out_trade_no)
    if not order:
        return {"notify_response": "order_not_found"}
    params = {
        "pid": PID,
        "trade_no": "MOCK" + str(int(time.time() * 1000)),
        "out_trade_no": out_trade_no,
        "type": order.get("type", "wxpay"),
        "money": order["money"],
        "trade_status": "TRADE_SUCCESS",
    }
    params["sign"] = sign(params)
    params["sign_type"] = "MD5"
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(order["notify_url"], data=data,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            text = resp.read().decode("utf-8", "replace").strip()
    except Exception as e:
        text = "notify_error:" + str(e)
    print(f"[notify] {out_trade_no} -> {text}", flush=True)
    return {"notify_response": text, "params": params}


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 9099), Handler)
    print("mock epay gateway listening on http://127.0.0.1:9099", flush=True)
    server.serve_forever()
