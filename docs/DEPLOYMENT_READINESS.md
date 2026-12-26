# 部署时机与预发布步骤

## Render 方案（2026-12-27，未应用）

`deploy/render-preview.yaml` 仅供审核。前端和 API 选用免费服务，可能休眠。独立 Worker 计费，512 MB 能否承载实际负载尚待实测。各服务禁用自动部署。以 Supabase 私有桶、pgvector 和 local_hash 为基础，首轮使用带字幕新视频，不安装本地语音模型。不要配置所有者模型 Key。

先核对目标项目、三个迁移目录的版本、私有桶、现有加密主密钥和队列。API 覆盖默认启动命令，不自动迁移。Worker 一启动就会消费已有任务，未确认队列为空前不要应用。审核服务域名后填入 HTTPS 前端、API 基地址及精确 CORS 来源，确保数据库连接启用 TLS，复用下方配置检查。服务商密钥只在平台私有配置填写。前端公开变量变更需要重新构建。确认费用、域名、账号限制后另行批准部署。

## 受邀账号配置（2026-12-27）

1. 预发布使用独立 Supabase Auth 项目，关闭公开注册并核对邮件回调域名。仅给受邀账号开通登录。前端服务设置 `PREVIEW_LOGIN_ONLY=true` 隐藏注册，不能代替认证平台限制。
2. API 设置 `AUTH_MODE=supabase`、`INVITE_ONLY=true`，在平台私有配置中将受邀账号的 Auth 用户 ID 用英文逗号分隔放入 `INVITED_USER_IDS`。名单不进入前端。启用后空名单拒绝所有账号。移除 ID 并重启全部 API 实例后，已登录账号的新请求也被拒绝。已入队任务不会因此取消。
3. 复用下方部署预检。前后端模式必须一致，邀请模式要求名单非空。旧环境默认关闭邀请限制，两项开关都省略时通用预检仍可通过，部署前需确认已显式开启。
4. 在目标环境确认匿名访问视频列表返回 401，已认证但未受邀返回 403，受邀者可访问本人数据，跨账号读取视频及任务返回 404。平台入口保护另行验证。

## 2026-12-14 隔离浏览器联调

在已激活的 Python 3.12 虚拟环境中安装 `backend/requirements.txt`，使用 Node 22，在 `frontend` 执行 `npm run test:journey`。该命令在临时副本安装依赖、运行前端检查和生产构建，用 Chromium 访问本机 43181/43182 端口。两个端口须空闲。原有 `npm run test:e2e` 仍负责模拟失败、取消、重试和轮询。

- 实际执行 Next.js 登录及路由保护、服务端与浏览器会话读取、FastAPI 权限检查、个人设置加解密、URL 提交、SQLite 入队、独立 Worker 消费、VTT 解析、Markdown 落盘、Chroma/local_hash 检索和引用回跳。测试要求同一任务首次执行成功，笔记出现前主文档没有重载。另一账号读取视频和任务均返回 404，问答没有该来源。
- 仅回环 HTTP。认证服务为测试替身，下载写入占位文件和合成字幕，模型检查个人配置与上下文后返回固定文本。临时数据库、存储和加密材料独立生成。未验证公网访问保护、真实 Supabase、媒体下载、ASR、回答质量、目标共享存储及重启恢复。
- 本机通过 21 项前端检查、build/typecheck/lint、4 项原浏览器用例及 1 项联调。后端 Ruff 通过，SQLite 环境 489 项通过、184 项跳过。PostgreSQL 等扩展检查以对应提交的 GitHub CI 为准。

2026-11-08 最新补充：Supabase 测试项目已完成真实空库三组迁移、13 表后端专用权限、私有桶传输和当前就绪函数检查。用户已授权 Colima 扩容到 4GB，独立云端 HTTP 预览已启动于前端 3001/API 8002，真实 ready=200、无令牌 videos=401，云 Worker 已运行；原本地环境已恢复。可继续准备受保护预发布，真实双用户、本人模型闭环、恢复与目标平台部署仍待验收。见 [接入记录](VERIFICATION_2026-11-08_SUPABASE.md)。以下有日期说明保留为此前阶段记录。

核对日期：2026-11-07。当前是本地功能演示与生产准备阶段。2026-11-03 新增可选 [pgvector 共享向量适配](PGVECTOR.md)，本地真实 SQL 已验证，目标云服务未接入；2026-11-04 新增[对象传输/账本基础](OBJECT_STORAGE.md)，2026-11-05 视频删除意图已接入，2026-11-06 处理/分析/笔记服务已有显式对象路径，2026-11-07 上传 API、来源预留与持久 Worker/HTTP 后端选择已接入，默认仍本地；旧文件迁移和目标云端验收未完成，不能直接切换现有用户。上传、编辑、队列、本人配置调用路径及配额有代码和测试证据；真实双用户、本人模型闭环及云端持久存储未验收。后端测试数量不是产品完成百分比。

## 什么时候部署

| 阶段 | 当前判断 | 进入条件 |
| --- | --- | --- |
| 本机开发预览 | 已可使用 | 保留现有本地数据、密钥和 Docker 环境 |
| 受保护的线上预发布 | 现在开始准备；资源配置后进入联调 | 固定 HTTPS 前后端地址、Supabase 测试项目、可用的个人模型额度、明确 API/Worker 共享持久存储方案；前后端配置预检通过 |
| 邀请少量真实用户 | 尚不满足 | 双账号隔离、各自 Key、真实上传/下载→转写→笔记→入库→问答/引用、删除、重启和持久性在目标环境通过 |
| 公开发布 | 尚不满足 | 上述验收通过，并完成备份恢复、生产流量入口与告警；按真实负载明确剩余限制 |

下一阶段应开始部署联调，不必等所有检索优化和长期负载优化结束。也不能仅部署一个能打开的首页就宣称完整网站上线。没有账号配置和目标环境验收日期时，不给出承诺式上线日期；历史 50–80 小时是原始总量，不能作为现在的剩余时间。

项目所有者现在需要准备：Supabase 测试项目和两个测试账号、本人模型可用额度，以及目标平台账号/资源与费用选择。密钥只进入本地私有环境或平台密钥设置，不发在聊天里、不提交到 Git。实际创建、付费资源和公开发布仍以当次授权为准。

## 先解决 API 与 Worker 的存储拓扑

当前 API 接收上传、编辑/删除文件并访问 Chroma；Worker 读取媒体并生成音频/转写/笔记、写入向量。默认 local/Chroma 模式仍依赖相同本地路径；可选 supabase/pgvector 模式共享云对象与 SQL，须在目标环境验证。单独运行 API 不会消费持久任务。

**不能直接把当前 API 和 Worker 分别部署成两个 Render 服务，再给它们各挂一块盘。** 两块同名路径的盘不是同一份文件。Render 持久盘只能由单个服务实例访问，其他服务无法共享；无持久盘的文件会在重部署时丢失。[Render 官方磁盘说明](https://render.com/docs/disks)。

原定 Vercel + Render + Supabase 路线保留，当前可选适配可用于空白受控预发布联调，最终服务配置仍须结合目标资源、临时空间与持久性验证确定：媒体、音频、转写和笔记需要共享对象存储，向量需通过 pgvector/可访问的独立向量服务共享。现有生产 Chroma 本地双进程模式也不能假定支持多服务并发。

另一种受限预览可以将现有 Compose 布置在一台受控主机，保留共享业务目录；这仍需入口 HTTPS、访问保护、备份、资源限制和该主机实测，不是本轮已交付的 Render 部署方案。本轮没有擅自切换平台或创建服务，因此不提供会掩盖上述问题的可直接启动 Render 双服务蓝图。

云模式联调先备份并显式升级业务、pgvector 和对象迁移（对象 head `20261107_o003`），核对后端 SQL 角色权限和私有 bucket，再为 API/Worker 同时配置 `FILE_STORAGE_BACKEND=supabase`、`VECTOR_STORE_BACKEND=pgvector` 及相同数据库/项目。服务端 Storage Key 只进后端私有设置。已有本地用户须先迁移并对账；本轮没有执行这些环境切换，详见 [对象说明](OBJECT_STORAGE.md)。

## 前端 Vercel 配置

1. 项目 Root Directory 选择 `frontend`，框架选择 Next.js，Node 22。仓库已有 `frontend/vercel.json`，使用 `npm ci` 与 `npm run build:deploy`。当前 Next.js 支持和自定义构建字段见 [Vercel Next.js 文档](https://vercel.com/docs/frameworks/full-stack/nextjs) 和 [静态配置文档](https://vercel.com/docs/project-configuration/vercel-json)。
2. 按 `deploy/frontend.env.example` 在对应 Preview/Production 环境配置四个公开变量。`NEXT_PUBLIC_APP_URL` 填实际、稳定的前端 HTTPS origin；API 地址必须包含 `/api/v1`。`INTERNAL_API_BASE_URL` 建议不设置，让服务端请求使用同一地址；不要沿用本地 `http://backend:8000`。
3. 公开 Supabase 变量只能使用 publishable key 或旧 anon key；禁止 secret/service-role Key、数据库密码、模型 Key、Cookie、主密钥出现在 `NEXT_PUBLIC_*`。预检允许项目四个公开变量和官方列出的 Vercel 框架元数据，其他公开变量需先明确用途。参见 [Vercel 框架变量](https://vercel.com/docs/environment-variables/framework-environment-variables)。
4. 部署命令先检查配置，再执行已有构建。普通本地 `npm run dev` 和 `npm run build` 保持原行为；部署时不要在平台覆盖回普通 build 来绕过检查。
5. 公开环境变量写入构建产物，修改后重新构建，不能只重启旧产物。[Next.js 环境变量说明](https://nextjs.org/docs/pages/guides/environment-variables)。预发布访问保护需在平台核对，代码文件本身不启用平台密码。

前端检查：在已导出目标环境变量的前端目录执行 `npm run check:deployment`。输出只含固定检查名和布尔值；返回 0 表示配置形式通过，2 表示被阻止；不会连接 Supabase 或 API。`build:deploy` 随后实际构建，普通 CI 还检查部署保护用例。

## 后端环境、迁移和就绪

后端模板为 `deploy/backend.env.example`。这些都是无凭证占位模板，不能直接当作可用环境：

| 配置组 | 要求 |
| --- | --- |
| 环境与认证 | `APP_ENV=production`、`AUTH_MODE=supabase`、前后端 Supabase 项目一致、使用公开项目 Key |
| 数据库 | 当前驱动为 `postgresql+psycopg`；按提供方 URL 设置连接与 TLS，模板要求 `sslmode=require` 或更严格模式；目标平台连通性另验 |
| Schema | `AUTO_CREATE_DATABASE_TABLES=false`；先备份，再单独运行现有 `python -m scripts.migrate`，核对 `alembic current` |
| 主密钥 | 从已有安全备份继承 `USER_API_KEY_ENCRYPTION_KEY`；部署/重启不生成或覆盖；格式有效不等于能解开真实密文 |
| CORS | 只允许确切前端 HTTPS origins，包含实际预发布域名；不使用 `*` 或域名通配符 |
| 文件与向量 | 绝对路径不代表有持久盘；须通过 R6 的目标拓扑与持久性验收 |
| ASR/检索 | 默认 ASR disabled 只能处理已有字幕；hash 检索仅基础实现；真实转写和检索质量另验 |

在目标后端环境执行只读检查：

```bash
python -m scripts.check_deployment --frontend-env-file /secure/frontend.env
```

该文件只用于比对拟部署的前端变量，环境中已有值优先；本地 Compose 已导出的 localhost 配置会优先于文件，因此本机开发环境被阻止是预期结果。不要为使预检变绿而改写正在使用的本地 `.env`。CLI 不输出变量值、URL、密码、Key 或校验异常正文，不访问网络/数据库，不迁移/写文件。`configuration_passed` 只是配置形式通过；输出始终保留 `ready_for_public_users=false` 和待做真实验收清单。格式错误/无法读取返回 2，不能以退出 0 替代验收。

如果 API 与 Worker 使用独立环境，在 API 的拟部署环境中把两份私有配置一并核对：

```bash
python -m scripts.check_deployment --frontend-env-file /secure/frontend.env --worker-env-file /secure/worker.env
```

Worker 文件应包含实际准备加载的配置，`DATABASE_URL` 和 `USER_API_KEY_ENCRYPTION_KEY` 必须显式填写。该文件不继承 API 环境，也不展开变量引用。检查比较两边的数据库连接串和加密主密钥，以及媒体后端、向量集合和 embedding 配置。当前约定两边使用同一数据库连接串，本地媒体使用一致的容器内路径。Supabase 媒体比较项目和桶，允许两边的临时目录不同。同名路径、桶或配置通过仍须在目标环境验证凭证权限、共享挂载和实际任务消费。诊断只输出固定检查名和布尔值。

配置预检要求已填写的 `MEDIA_RESERVATION_DIR` 为非根目录的绝对路径，且不含 `..`。比对 Worker 文件时，两端均须设置正数的最小剩余空间。共享本地媒体盘时，两端要么都关闭预留，要么使用同一容器内登记路径。对象存储部署可以为各自临时盘独立配置。实际同盘、权限和锁行为通过 [挂载探测](RESERVATION_MOUNT_PROBE.md) 验证。

最终 API 启动沿用生产镜像：迁移后启动 Uvicorn，禁用原始访问日志和代理头信任。Worker 为 `python -m scripts.video_worker`，独立消费同库任务；Linux 音频监督和 init 回收条件见 [临时空间说明](TEMPORARY_STORAGE.md)。不要在迁移不兼容的情况下让多个实例同时无序迁移。`/health` 是进程存活；`/api/v1/health/ready` 核对数据库、向量库与所选文件后端；supabase 文件模式检查账本列及私有桶元数据。就绪成功仍不证明 Worker、完整文件权限、持久性或模型服务可用。

Supabase 的 Site URL、允许重定向 URL 和实际预发布地址保持一致；需按当前密码登录/注册/邮箱验证流程测试。只添加受控预发布域名，不因调试把所有任意域名开放为可信回调。[Supabase 重定向说明](https://supabase.com/docs/guides/auth/redirect-urls)。

## 部署后的匿名 HTTPS 检查

配置预检通过并启动目标服务后，从能访问目标入口的机器运行：

```bash
cd backend
python -m scripts.check_preview_http --site-origin https://preview.example.com --api-origin https://api.example.com
```

默认写法的两个参数填写 HTTPS origin，探测自动使用 `/api/v1`。自定义前缀时，用 `--api-base-url` 代替 `--api-origin`，填写与 `NEXT_PUBLIC_API_BASE_URL` 一致的完整 HTTPS 地址，例如 `https://api.example.com/gateway/v2`。前缀应由普通路径段组成，不包含末尾斜杠、查询参数或片段。

命令验证 TLS，检查 `/auth` 返回 HTML、API 就绪响应为 ready、匿名视频列表返回 401，以及跨域预检允许预览站点携带 Authorization 和 Content-Type、拒绝测试来源。套接字超时为 5 秒。命令发出匿名 GET 和 OPTIONS 请求，输出固定检查名和布尔值。0 表示本组检查通过，1 表示至少一项失败，2 表示参数无效。

预览若使用入口访问保护，应在能匿名访问 VideoMind 应用路径的受控环境运行检查。入口重定向或拦截会体现为对应检查失败，受保护入口另用浏览器验收。Worker 消费任务、账号隔离、邮箱跳转、真实模型及数据恢复沿用下列验收。

## 目标环境必须留下的验收证据

- 两个真实账号的注册/验证、登录/退出、刷新/过期；A 不能读、改、处理、删除或检索 B 的资料。
- 各自模型和转写 Key 的保存/替换/删除与调用；缺 Key 不回退到站长 Key，错误和额度不足反馈明确。
- 真实视频完成转写、笔记、入库和问答，回答引用与原资料一致；说明使用的模型和剩余质量问题。
- Worker 中断后任务恢复；API/Worker 重部署和实例替换后，数据库、媒体、笔记和向量可对账。
- 删除、限流反馈、日志脱敏、备份/隔离恢复和主密钥可解性；记录未通过项。

当前这些目标服务验收没有完成。本轮预检、合成配置和本地构建只支持进入下一步联调，不构成发布成功。
