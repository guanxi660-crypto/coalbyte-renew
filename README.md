# coalbyte-renew

GitHub Actions 每 3 天自动续期 CoalByte 免费服务器。

## 变量填写

在仓库 `Settings → Secrets and variables → Actions → New repository secret` 添加：

| Secret 名 | 值 | 说明 |
|---|---|---|
| `CB_SERVER_ID` | 服务器 UUID 前 8 位 | 如 `00ee67b1` |
| `CB_EMAIL` | 注册邮箱 | 如 `camera4fun@gmail.com` |
| `TG_BOT_TOKEN` | Telegram Bot Token | `@BotFather` 创建机器人获取 |
| `TG_CHAT_ID` | 接收通知的 Chat ID | 用户或群组的 chat id |

`GITHUB_TOKEN` 由 Actions 自动提供，无需手动填。workflow 已把上面四个 secret 注入为环境变量供脚本读取。TG 两项留空则不发通知。

本地运行：

```bash
CB_SERVER_ID=xxx CB_EMAIL=xxx python renew.py
```
