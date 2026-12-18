# freeapi-doctor 🩺

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

> 你的免费 AI API key 还活着吗？一条命令全测完：哪把活着、哪把被限流、哪把已经废了。
>
> Are your free AI API keys still alive? One command checks them all.

**快速开始 / Quick start**（Python 3.9+，零依赖 / zero dependencies）：

```bash
git clone https://github.com/chaofrcode/freeapi-doctor.git && cd freeapi-doctor
python3 freeapi_doctor.py --demo     # 先看假数据演示，不联网不用 key
export OPENROUTER_API_KEY=...        # 只从环境变量读，不落盘
python3 freeapi_doctor.py
```

```
[OK  ] OpenRouter               key sk-...a1  HTTP 200  412ms  x-ratelimit-remaining-requests=37
[WAIT] Groq                     key gsk...9z  HTTP 429  268ms  retry-after=42
[OK  ] Cloudflare Workers AI    key cf_...Q7  HTTP 200  531ms
[BAD ] Google Gemini            key AIz...k2  HTTP 403  390ms

2/4 keys alive
```

---

Free AI API tiers die quietly: keys expire, quotas shrink, a provider
starts asking for a credit card. This checks every key you have set,
against each provider's **official** endpoint, with a cheap read-only
call (list models / verify token) — never a paid generation request.

Supported out of the box: **OpenRouter, Groq, Cloudflare Workers AI,
Google Gemini, SiliconFlow**. Run `--list` for env vars and notes.

## Safety

- Keys are read from **environment variables only** — never from files,
  never stored, never printed in full (only `sk-...a1` style masks).
- Keys are sent only to that provider's own official HTTPS endpoint.
- No third-party aggregators, no keyless community gateways.
- `--demo` uses fake data and makes no network calls, so you can
  screenshot it safely.

## Usage

```bash
python3 freeapi_doctor.py            # check all keys found in env
python3 freeapi_doctor.py --json     # machine-readable, cron-friendly
python3 freeapi_doctor.py --list     # providers + env vars
python3 freeapi_doctor.py --demo     # fake data demo
```

Exit code `0` if at least one key is alive, `1` if keys are set but
all failed, `2` if no keys were found — drops into cron / CI:

```cron
0 9 * * * OPENROUTER_API_KEY=... python3 /opt/freeapi-doctor/freeapi_doctor.py --json >> ~/freeapi.log
```

States: `alive` (200), `rate-limited` (429, with `retry-after` when
the provider sends it), `bad-key` (401/403), `provider-error` (5xx),
`unreachable` (network/DNS/timeout). Rate-limit headers are shown
when the provider returns them; not every provider does, and free
quotas change often — the provider's official page always wins.

## 与替代方案对比 / How it compares

| | freeapi-doctor | 挨个登官网看 | 聚合网关/中转 |
|---|---|---|---|
| 形式 | 一条命令全测 | 每家开一个网页 | 把 key 交给第三方 |
| key 安全 | 本地环境变量，只发官方 | 浏览器登录态 | key 集中在别人服务器 |
| 花钱吗 | 免费，只读接口 | 免费 | 可能收费/跑路 |
| 输出 | 状态表+JSON+退出码 | 网页自己判断 | 统一接口 |

要统一调用接口用官方 SDK；要先知道哪把 key 还能用，用这个。

## 相关工具 / Related

[estate-doctor](https://github.com/chaofrcode/estate-doctor) · [ip-purity](https://github.com/chaofrcode/ip-purity) · [vless-link](https://github.com/chaofrcode/vless-link) · [clash-node-check](https://github.com/chaofrcode/clash-node-check) · YouTube [Pipa工具实测](https://www.youtube.com/@PipaTools)

真装真测记录在 YouTube：EP3《免费API官方实测》https://youtu.be/SyliM8u6KG0
