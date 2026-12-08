"""reCAPTCHA v3 · 验证「score」这一步到底算不算被接受。"""
import os, re, time, requests

API = "https://api.yescaptcha.com"
KEY = os.environ["YESCAPTCHA_CLIENT_KEY"]
SITE = "https://recaptcha-demo.appspot.com/recaptcha-v3-request-scores.php"
SITEKEY = "6LdKlZEpAAAAAAOQjzC2v_d36tWxCl6dWsozdSy9"

def call(method, payload):
    r = requests.post(f"{API}/{method}", json={"clientKey": KEY, **payload}, timeout=30)
    d = r.json()
    if d.get("errorId"):
        raise RuntimeError(f'{d.get("errorCode")}: {d.get("errorDescription")}')
    return d

def solve(task):
    tid = call("createTask", {"task": task})["taskId"]
    for _ in range(36):
        time.sleep(5)
        d = call("getTaskResult", {"taskId": tid})
        print("  status:", d.get("status"))
        if d.get("status") == "ready":
            return d["solution"]
    raise TimeoutError(tid)

s = requests.Session()
s.headers["User-Agent"] = requests.get(f"{API}/useragent", timeout=15).text.strip()
print("UA:", s.headers["User-Agent"][:50])
page = s.get(SITE, timeout=30).text
print("GET 页面:", len(page), "字节")
names = re.findall(r'<(?:input|textarea)[^>]*name="([^"]+)"', page)
print("页面里的字段:", names)
field = next((n for n in names if re.search(r'recaptcha|token|response', n, re.I)), None)
action = re.search(r'<form[^>]*action="([^"]*)"', page)
action = action.group(1) if action else SITE
if not field:
    print("\n页面里没有表单字段 → 纯 JS demo，脚本提交不了。")
    raise SystemExit(0)
print("token 落点:", field, "| 提交地址:", action)
solution = solve({"type": "RecaptchaV3TaskProxyless", "websiteURL": SITE,
                  "websiteKey": SITEKEY, "pageAction": "homepage", "minScore": 0.7})
token = solution["gRecaptchaResponse"]
print("token 长度:", len(token))
s.headers["User-Agent"] = solution["userAgent"]
r = s.post(action, data={field: token}, timeout=30)
print("HTTP:", r.status_code)
m = re.search(r'"score"\s*:\s*([0-9.]+)', r.text) or re.search(r'score[^0-9]{0,12}([01]\.\d+)', r.text, re.I)
print("✅ 被接受，score =", m.group(1)) if m else print("⚠️ 没找到 score，前 400 字：\n", r.text[:400].replace("\n"," "))
