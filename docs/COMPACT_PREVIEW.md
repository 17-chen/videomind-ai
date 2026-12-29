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

真正交付前要验证固定域名下匿名拒绝、受邀者登录、跨账号隔离、关机后访问、空闲唤醒、新素材处理、重启后数据保留及备份恢复。不得将镜像或模拟测试通过视为上述验收。
