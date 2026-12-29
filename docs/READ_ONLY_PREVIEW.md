# 邀请制只读预览

适合从另一台设备检查登录和已有笔记。仅使用已关联的 Supabase 账号。退出后关闭隧道。外部 HTTPS 服务商会转发会话和内容，须在获准后使用。不要在仓库保存账号、凭据、隧道地址或请求正文。

1. 确认 Supabase 禁止公开注册。仅后端配置 AUTH_MODE=supabase、INVITE_ONLY=true 和 INVITED_USER_IDS。核对名单与已关联账号，保持原加密主密钥。停用 Worker。
2. 前后端运行时均设置 PREVIEW_READ_ONLY=true。后端另设 APP_ENV=production、AUTO_CREATE_DATABASE_TABLES=false、RECOVER_INTERRUPTED_TASKS_ON_STARTUP=false。使用校验证书和主机名的 PostgreSQL 连接。若使用 psycopg 3 和 Supabase 事务池 6543，另设 DATABASE_TRANSACTION_POOLER=true，避免跨事务使用已命名的预备语句。直接连接保持默认。
3. 后端只监听回环地址。在 backend 启动 uvicorn app.main:app --host 127.0.0.1 --port 18002 --no-access-log。只放行 GET 视频列表、分类及详情。此模式也会拒绝常规健康检查，应单独检查匿名列表返回 401、写请求返回 403。
4. 前端使用已有的公开 Supabase 配置和 NEXT_PUBLIC_API_BASE_URL=/api/v1，在临时副本运行 npm ci 和 npm run build。运行时设置 PREVIEW_LOGIN_ONLY=true、INTERNAL_API_BASE_URL=http://127.0.0.1:18002/api/v1。由 Next.js 服务端读取 API。不要对公网代理后端。
5. 在专用空闲端口建立临时隧道，例如 cloudflared tunnel --url http://127.0.0.1:13003。将本次 HTTPS 根地址设为前端 PREVIEW_ORIGIN。在前端构建目录运行 npm run start -- --hostname 127.0.0.1 --port 13003。若使用 standalone，先复制 public 和 .next/static 到对应位置，再设置 HOSTNAME 和 PORT 并运行 node .next/standalone/server.js。
6. 从外网检查 /auth 200、/library 跳转同域 /auth、/settings 和 /chat 及 /api/v1/videos 均为 404。受邀用户本人检查笔记并退出。停止隧道后再停止前后端。重建隧道后必须同步更新 PREVIEW_ORIGIN。

## 2026-12-29 核查

临时 HTTPS 实测通过上述匿名检查和静态脚本加载。注册关闭、两名受邀账号已关联、队列空闲、私有桶和已有笔记存在。会话池 5432 连接中断，事务池 6543 可连。只读 API 匿名视频返回 401，提交、问答及设置请求返回 403。合成账号检查跨用户详情 404、移除邀请后 403、未关联账号 403、读取不提交资料、启动跳过建表和任务恢复。

该链接依赖本机在线。未验收真实账号跨设备登录、固定公网部署、真实模型、生产持久化或恢复。未启动 Worker，未重跑已有视频。合成完整流程与云库回滚测试见[前次核查](VERIFICATION_2026-12-27_INVITES.md)。
