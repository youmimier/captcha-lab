"""reCAPTCHA v3 · 只买一张 token，并拼好控制台要粘的那一行。

花费：20 points（RecaptchaV3TaskProxyless）
token 一次性、约 120 秒有效 —— 打印出来后立刻去页面控制台粘，别放着。

用法：
    export YESCAPTCHA_CLIENT_KEY=你的key
    python3 v3_buy.py
"""
import os, time, requests

API = "https://api.yescaptcha.com"
KEY = os.environ["YESCAPTCHA_CLIENT_KEY"]          # 密钥只放环境变量
SITE = "https://recaptcha-demo.appspot.com/recaptcha-v3-request-scores.php"
SITEKEY = "6LdKlZEpAAAAAAOQjzC2v_d36tWxCl6dWsozdSy9"


def call(method, payload):
    """YesCaptcha 通用封装：JSON 传参 + 超时 + 先看 errorId"""
    r = requests.post(f"{API}/{method}", json={"clientKey": KEY, **payload}, timeout=30)
    d = r.json()
    if d.get("errorId"):
        raise RuntimeError(f'{d.get("errorCode")}: {d.get("errorDescription")}')
    return d


def solve(task):
    """提交任务并轮询，ready 时返回 solution"""
    tid = call("createTask", {"task": task})["taskId"]
    for _ in range(36):                            # 36 × 5 秒 ≈ 3 分钟上限
        time.sleep(5)
        d = call("getTaskResult", {"taskId": tid})
        print("  status:", d.get("status"))
        if d.get("status") == "ready":
            return d["solution"]
    raise TimeoutError(tid)


solution = solve({
    "type": "RecaptchaV3TaskProxyless",            # v3 专用，20 points
    "websiteURL": SITE,
    "websiteKey": SITEKEY,
    "pageAction": "homepage",                      # 页面 execute() 里的 action
    "minScore": 0.7,
})

token = solution["gRecaptchaResponse"]
print("\nTOKEN:", token)
print("UA   :", solution["userAgent"])
print("\n---- 下面这行整行复制，粘到页面控制台回车 ----")
print(f"grecaptcha.execute = () => Promise.resolve('{token}');")
print("---- 然后点页面上的按钮，看它显示什么 ----")
