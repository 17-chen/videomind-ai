# 完整邀请制预发布

## 2026-12-29 切换结果

用户已确认能登录原 HTTPS 地址，截图确认原账号能够读取云端视频列表。此前临时隧道曾报 1033，随后自动重连，探测偶有超时。切换后仍是临时入口，依赖本机进程和网络。不要把它视为固定部署。

在同一域名切换到完整前端。首页、邀请登录页返回 200，未登录访问工作台、知识库、设置和问答跳转同域登录页，视频和设置接口匿名 401，未列入转发清单的健康接口对公网 404。内部 readiness 200。注册仍关闭，核实两名已关联账号，Worker 在确认队列为空后启动。未自动重跑旧任务。

本机合成 6 秒视频实际通过 ffprobe、ffmpeg 和离线 Whisper Base 转写。隔离 Chromium 使用模拟认证、下载与模型，经同域接口完成个人配置、提交、取消费用确认、确认入队、独立 Worker、自动笔记、问答和引用回跳。还覆盖了名单外拒绝、跨账号隔离、跨域写拒绝、缺确认拒绝和无效上传。128 项后端定向测试、22 项前端脚本测试、Ruff、类型检查、lint 和隔离生产构建通过。

本轮未调用真实收费模型。真实受邀者在完整版操作新视频、真实引用质量、双账号隔离、长期部署、生产挂载和隔离恢复仍待验收。

## 运行要求

- Supabase 关闭公开注册。API 和 Worker 共用 AUTH_MODE=supabase、INVITE_ONLY=true、相同 INVITED_USER_IDS、原加密主密钥、私有存储和 pgvector。使用经过证书验证的数据库连接，psycopg 3 事务池启用 DATABASE_TRANSACTION_POOLER=true。禁用启动建表和旧任务恢复。调整名单后同步重启两端，撤销前处理已运行任务。
- 仅前端接收外部 HTTPS。构建时 NEXT_PUBLIC_API_BASE_URL=/api/v1 和公开 Supabase 配置。运行时设置 PREVIEW_ORIGIN 为完整 HTTPS 来源（不带末尾斜杠），PREVIEW_LOGIN_ONLY=true，INTERNAL_API_BASE_URL 指向回环 FastAPI 的 /api/v1。前端、后端和 Worker 均显式设置 PREVIEW_READ_ONLY=false。只读降级时停止 Worker，参见[只读方案](READ_ONLY_PREVIEW.md)。
- 前端只转发允许的方法和路径，写请求检查来源。API 独立校验身份和所有权。浏览器在一键处理、分析和问答前确认使用个人额度。确认头用于防止误触，无法保证供应商免费，也不是服务端的消费上限。不要提供平台模型密钥。临时隧道经过第三方 TLS 终止，个人 Key 只应在信任该传输路径时填写。
- API 与独立 Worker 共用可写暂存目录与权限 0700 的 MEDIA_RESERVATION_DIR。使用 ASR_PROVIDER=faster_whisper、已校验的本地 Base 模型目录、CPU int8、离线模式和 local_hash。确保 ffmpeg、ffprobe、yt-dlp 可用。当前临时配置为单次上传 50 MB、每用户上传总量 300 MB、每用户文件总量 350 MB，实际容量还受云端免费配额约束。
- 切换时先检查就绪与空队列，再启动 python -m scripts.video_worker。重新创建临时隧道后更新 PREVIEW_ORIGIN。恢复服务时不要直接复用只读启动脚本。用户可先用一条新素材选择“仅处理字幕”，不调用语言模型。
