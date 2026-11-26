# coalbyte-renew

CoalByte 免费游戏服务器自动续期。续期接口不需要登录态，只要 email 自报家门，脚本纯 stdlib 零依赖。

## 运行

```bash
python renew.py
```

环境变量（可选，覆盖默认值）：

```bash
CB_SERVER_ID=<SERVER_ID>
CB_EMAIL=<YOUR_EMAIL>
CB_SERVER_TYPE=generic
```

## GitHub Actions

workflow 在 `.github/workflows/renew.yml`，每 3 天 UTC 00:00 跑一次，可手动触发。
`actions: write` 权限用于每次运行后只保留最后一条运行记录。

## 机制

- 先 `GET /api/maintenance`，维护中则跳过
- `POST /api/pelican/renew`，body 带 `serverId` / `email` / `serverType`
- 成功响应返回 `expiresAt` 与 `remainingSeconds`，续期为重置到 5 天后（`432000` 秒），不叠加
- 失败重试 3 次，间隔 20 秒

## 注意

接口不校验 `serverId` 与鉴权头，仅靠 email 定位。确保 email 对应目标账号。
