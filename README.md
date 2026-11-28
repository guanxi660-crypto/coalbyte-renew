# coalbyte-renew

GitHub Actions 每 3 天自动续期 CoalByte 免费服务器。

续期走 Supabase REST 直写 `server_renewals` 表（`expires_at = now + 5d`），
不经过带 Cloudflare Turnstile 校验的 `/api/pelican/renew`，因此不需要浏览器、代理或打码。
站点前端本身就用同一套 anon key 读写该表，脚本运行时从页面 bundle 现抓 key，站点更换也无需改代码。

## 变量填写

在仓库 `Settings → Secrets and variables → Actions → New repository secret` 添加：

| Secret 名 | 值 | 说明 |
|---|---|---|
| `CB_SERVER_ID` | 地址栏coalbyte.com/en/dashboard/server?id= | 等号后面的8位值 
| `CB_EMAIL` | 注册邮箱 | 注册 CoalByte 用的邮箱 |
| `TG_BOT_TOKEN` | Telegram Bot Token | `@BotFather` 创建机器人获取 |
| `TG_CHAT_ID` | 接收通知的 Chat ID | 用户或群组的 chat id |

`GITHUB_TOKEN` 由 Actions 自动提供，无需手动填。workflow 已把上面四个 secret 注入为环境变量供脚本读取。TG 两项留空则不发通知。

可选（一般不用填，用于站点改版兜底）：

| Secret 名 | 说明 |
|---|---|
| `CB_SUPABASE_URL` | 如 `https://<project>.supabase.co` |
| `CB_SUPABASE_KEY` | Supabase anon key |
| `CB_RENEWAL_DAYS` | 单次加时天数，默认 5 |

## 本地运行

```bash
CB_SERVER_ID=xxx CB_EMAIL=xxx python renew.py
```

只依赖标准库，Python 3.9+ 即可。
