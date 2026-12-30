# 休眠式单容器预发布

2026-12-30。适用于两名受邀用户的零付费预发布。保留 Next.js、FastAPI、SQLAlchemy 和原 Supabase。由云平台提供 HTTPS 与固定域名，容器只向外提供 Next.js，API 监听回环地址。休眠、重启和更换实例可能中断耗时任务。

## 部署条件

- 仅使用明确显示零月费、无超额扣费的免费工作区。Render 免费单服务创建返回 402，未绑定支付方式。Railway 使用仓库根目录与 railway.json，保留单实例和自动休眠，不配置定时保活、不添加付费磁盘。检查 [免费计划](https://docs.railway.com/pricing/free-plan) 和 [服务域名](https://docs.railway.com/networking/public-networking)。
- 在云端私有变量中配置 DATABASE_URL、INVITED_USER_IDS、SUPABASE_STORAGE_SERVICE_KEY、SUPABASE_STORAGE_BUCKET 和原 USER_API_KEY_ENCRYPTION_KEY。不得生成替代主密钥。用 SUPABASE_URL 和 SUPABASE_ANON_KEY 配置认证；仅这两个公开值可以分别复制到构建变量 NEXT_PUBLIC_SUPABASE_URL 和 NEXT_PUBLIC_SUPABASE_ANON_KEY。不要把服务密钥提供给浏览器，勿配置项目模型 Key。
- 生成平台 HTTPS 域名。运行时使用 RAILWAY_PUBLIC_DOMAIN，或显式设置 PREVIEW_ORIGIN 为 HTTPS 根地址。构建后修改公开变量需要重建。使用服务原生变量管理，勿把凭据写入 Git、CI、构建参数或日志。上线前核对原账号和空队列，停掉共享队列的其他 Worker，再启动容器。
- 数据库限定 psycopg 3 和原 Supabase 事务池 6543。仅数据库客户端信任随镜像打包的 Supabase Root 2021 CA 公共证书，保持 verify-full。证书取自项目控制台，2031-04-26 到期前应更新。关闭自动建表。文件和索引分别放在 Supabase 私有桶和 pgvector。临时目录可丢失。
- 设置 IN_PROCESS_WORKER 时由 API 在启动、任务入队或查询任务状态时唤醒同进程单线程 Worker。空闲时不轮询，事务池连接用完释放。仅领取仍在邀请名单内的任务。中断的模型分析仍按原策略要求人工检查，避免重复扣费。不开启这个选项时仍然使用独立 Worker。
- 低内存容器用量化 Whisper Tiny 和单线程 whisper.cpp，避免常驻模型；本机原有 Whisper Base 配置保留。长视频和复杂音频仍有内存、时限及识别质量风险。个人模型调用按服务商规则计费，用户须主动确认。

## 验收

本机通过 55 项后端测试和 Ruff。独立临时浏览器在同进程 Worker 下通过合成登录、视频入队、笔记和引用回跳，下载与模型均为替身。云库只读核对注册关闭、两名账号已关联、队列空闲、私有桶和向量扩展正常。系统通用根证书验证失败，改用 Supabase 公开根证书连接成功。首轮 CI 镜像构建与断网推理步骤通过，启动探测遭连接重置，已扩展启动重试和内存检查。

固定域名匿名拒绝和空闲唤醒已通过。仍需验证受邀者登录、跨账号隔离、关机后访问、新素材处理、重启后数据保留及备份恢复。不得将镜像或模拟测试通过视为上述验收。

## 2026-12-30 Railway 固定入口交接

私有项目 VideoMind AI 的 preview 环境使用单个 videomind 服务。域名在 Railway Networking 中查看，不将邀请入口、名单或任何密钥写入公开仓库。服务绑定 GitHub 提交 `c773ae7`，不跟随 main 自动上线。更新前核实目标 SHA 的 CI、当前队列和费用上限，避免中断处理中的视频。没有配置独立付费 Worker、持久磁盘或定时保活。工作区为 Trial，部署时账单和预计账单均为零，免费额度有限。保留自动休眠，不能保证持续在线或即时冷启动。

[镜像和 512 MB 限制复测](https://github.com/17-chen/videomind-ai/actions/runs/52640672166) 和 [常规 CI](https://github.com/17-chen/videomind-ai/actions/runs/52640672087) 通过。云端两次部署先后成功，旧实例已退场，域名保持不变。日志显示 API 与 Worker 启动。Mac 的临时前端与 API 未启动。手机尺寸的无登录浏览器打开工作台后进入邀请登录页，未见注册按钮。无效会话访问视频和设置返回 401，匿名上传与问答返回 401，跨域改设置与未确认的模型请求返回 403。未调用付费模型。

在 backend 目录使用以下命令做一次匿名验收，SITE_ORIGIN 为当前服务的 HTTPS 根地址。此命令不写入数据，不会请求真实模型，也不作为定时保活。允许首次请求等待休眠唤醒。

```sh
python -m scripts.check_preview_http --compact --site-origin "$SITE_ORIGIN"
```

切换后八项通过。探测覆盖登录页、四个受保护页面的同域跳转、两个接口的匿名拒绝和内部健康接口不对外开放。它不替代实际受邀登录、数据查询和长视频验收。旧的分域部署探测仍可用于独立后端，不能用它要求此同域服务开放健康端点和跨域访问。

## 2026-12-30 休眠复测

Railway 于 00:12:33 UTC 进入休眠，07:15:25 UTC 恢复。原域名首次请求 /auth 无重试返回 200，TLS 校验通过，首字节 13.167 秒，全程 13.636 秒。后续三次独立请求均为 200，分别耗时 7.09、3.36、5.78 秒。仅记录本次网络下的观测值。日志确认 API、Worker 和前端启动，同域探测再次通过 8/8。Trial 当前及预计应付均为零。

从本机只读核对 Supabase，公开注册关闭，两名邀请对象匹配已有账号，存储桶私有，存在非空笔记，排队及运行中任务均为零。未通过真实登录会话读取笔记，未发起模型调用。下一步在固定域名用原受邀账号核对本人旧笔记。
