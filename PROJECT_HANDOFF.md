# VideoMind AI 完整交接文档

2026-12-30 [Railway 固定 HTTPS](docs/COMPACT_PREVIEW.md) 已部署。私有项目 preview 环境锁定 c773ae7，开启休眠，原两人邀请制保留。新增 --compact 同域探测，切换及休眠超过 7 小时后均通过八项检查，唤醒首次访问耗时 13.6 秒。云端独立运行，不依赖 Mac 隧道。Trial 部署时应付为零。下一步用原受邀账号在固定域名登录并核对旧笔记。新素材、双账号隔离与恢复仍需实测。

2026-12-30 [单容器预发布](docs/COMPACT_PREVIEW.md) 已支持固定域名、按需唤醒 Worker、轻量本地转写和 Supabase 专用公共根证书。 旧临时服务已停止。Render 免费服务创建要求付款信息，未开通。之后已连接 Railway。

2026-12-29 [完整邀请制预发布](docs/INVITED_PREVIEW.md) 已替换只读入口。用户确认原账号可登录。恢复工作台、上传、笔记编辑、设置和引用问答，使用本人 Key，计费操作需确认。独立 Worker 已启动，本机离线转写实测通过。 原隧道曾中断，固定部署、完整版真实新视频与模型、双用户和恢复未验收。以下只读记录为切换前状态。

2026-12-29 [临时 HTTPS 只读预览](docs/READ_ONLY_PREVIEW.md) 已验证邀请登录页、匿名跳转和写入拒绝。保留两名已关联账号，注册关闭。事务池 6543 连续八次只读测试通过。本机 100 项后端定向测试、22 项前端测试、Ruff、lint、类型检查和隔离构建通过。 下一步由受邀者跨设备核对已有笔记。隧道随本机停止，固定部署、真实模型、双用户与持久化恢复未验收。继续零付费，禁止重跑既有任务。

## 最新交接 2026-12-27 · Supabase 已恢复

已恢复原免费项目，确认公开注册关闭、私有桶和 pgvector 就绪、三组迁移版本匹配，配置中的原主密钥能解开现有密文。按授权在本机私有配置保留两个已验证且已关联的账号。实际名单拒绝两个名单外临时账号。详情见[云端核查](docs/VERIFICATION_2026-12-27_INVITES.md)。以下暂停记录已过时。Render 方案未应用，不开通付费服务。

2026-12-27 邀请限制 `9901a82` 的 [CI](https://github.com/17-chen/videomind-ai/actions/runs/51975194499) 全通过。Render 工作区无现有服务，新增 `deploy/render-preview.yaml`，合成配置 33 项预检通过。当时 Supabase 暂不可用，后已恢复。Render 未部署。

## 当前交接 2026-12-27

独立检出基线 `eca5adb`，[CI 通过](https://github.com/17-chen/videomind-ai/actions/runs/50622561561)。新增预发布邀请模式。92 项后端定向检查和 Ruff、21 项前端检查、构建、类型检查、Lint 及 Chromium 登录至引用回跳通过。第三个合成账号认证成功但 API 返回 403。外部认证、模型与下载仍为替身。

下一步接入部署平台及 Supabase，按[部署说明](docs/DEPLOYMENT_READINESS.md)配置。未部署公网服务、未重跑旧任务、未调用付费模型，目标挂载与恢复待验收。

## 历史交接 2026-12-14

本机合成双账号已通过登录、个人设置、提交、独立 Worker、自动显示笔记及引用回跳。[复跑和验证边界](docs/DEPLOYMENT_READINESS.md)。基线 `f2943ad` 的 [CI](https://github.com/17-chen/videomind-ai/actions/runs/49102826124) 通过。原目录仍在 `65dda5c` 且有差异，本轮使用独立干净检出，后续先核对远端。

GitHub 部署记录及环境均为 0，仓库未确认可用 HTTPS 地址。下一步落实目标前端、API、Worker、邀请限制与持久存储，见 [计划页首](docs/COMPLETION_PLAN.md)。未启动旧 Worker、未重跑已有视频，未使用真实账号或收费模型，未做生产挂载及真实恢复演练。

2026-12-13 HTTPS 预发布探测支持完整 API 基地址。自定义前缀同时应用于就绪、匿名访问和跨域检查，原有默认前缀用法保留。73 项部署相关测试及 Ruff 通过。 上一轮部署预检的 GitHub CI 全部通过。 [CI 49102256121](https://github.com/17-chen/videomind-ai/actions/runs/49102256121)

2026-12-13 部署预检核对 API 与 Worker 的磁盘预留配置。共享本地媒体盘时，两端须一致启用并使用同一登记路径，或都关闭。61 项部署相关测试及 Ruff 通过。12 月 11 日的 GitHub CI 全部通过，包含首次共享卷任务。 [CI 48697798259](https://github.com/17-chen/videomind-ai/actions/runs/48697798259)

2026-12-11 将跨容器磁盘预留检查加入 GitHub CI。独立任务从后端 Dockerfile 构建镜像，在临时共享卷验证预算拒绝、退出恢复及资源清理。 12 月 9 日提交的 CI 已通过。 [CI 48252513813](https://github.com/17-chen/videomind-ai/actions/runs/48252513813)

2026-12-09 R8 跨容器检查新增预算边界。持有容器耗尽合成预算时，另一容器的准入返回 507。持有容器退出后，同样的请求恢复准入。隔离 Docker 五项检查及清理通过，后端全量 650 项与 Ruff 通过。12 月 5 日提交的 CI 已通过。 [CI 47493572686](https://github.com/17-chen/videomind-ai/actions/runs/47493572686)

2026-12-05：R8 可复跑的 Docker 共享卷检查通过，确认跨容器预留可见、SIGKILL 后回收、合成媒体保留及临时资源清理。隔离环境 648 项后端测试及 Ruff 通过。目标平台挂载和长期负载仍待验收。 见 [操作说明](docs/RESERVATION_MOUNT_PROBE.md)。

2026-12-04：R9 配置预检可比对 API 与 Worker 的数据库、加密主密钥、文件和向量设置。新增 8 项回归，隔离环境全量 648 项及 Ruff 通过。[本轮 CI](https://github.com/17-chen/videomind-ai/actions/runs/47270350052) 已通过。12-03 匿名 HTTPS 检查的 [GitHub CI](https://github.com/17-chen/videomind-ai/actions/runs/47054370295) 已通过。 见 [部署步骤](docs/DEPLOYMENT_READINESS.md)。

2026-12-03：R9 新增部署后匿名 HTTPS 检查，核对登录页、API 就绪、匿名拒绝及跨域预检。隔离环境全量 640 项通过，最终版部署检查 30 项及 Ruff 通过。目标环境仍待部署和实测。见 [部署步骤](docs/DEPLOYMENT_READINESS.md)。

2026-12-02：功能 `bd6944c` 已同步GitHub，[CI 46689466472](https://github.com/17-chen/videomind-ai/actions/runs/46689466472)前后端、Chromium及固定hash检索全部通过。R8统一运营检查接入只读预留容量，扣除活动预算后不足以容纳配置阶段会告警；启用时核对全部媒体盘覆盖，未知登记/跨盘不可核对。关闭路径不读登记，未启用配置或操作真实任务。新增7项回归，632项全量/Ruff通过；见 [核查](docs/VERIFICATION_2026-12-02.md)。

2026-11-30：重试后功能 `41b292b` 已成功同步GitHub，[CI 46354026283](https://github.com/17-chen/videomind-ai/actions/runs/46354026283)前后端、Chromium及检索检查全部通过；R8新增reservation_status只读容量观察，聚合活动/失效登记及预算，计算扣除预留后能否容纳配置阶段；不初始化、不回收，锁忙/异常返回不可核对。新增12项回归，最终625项全量测试/Ruff通过；验证及iCloud工作区边界见 [核查](docs/VERIFICATION_2026-11-30.md)。

2026-11-28：功能 `22dea17` 已同步GitHub，[CI 46161787795](https://github.com/17-chen/videomind-ai/actions/runs/46161787795)前后端、Chromium及固定hash检索全部通过。R8新增主动挂载探测命令，只在独立私有区域验证真实跨进程预留、SIGKILL恢复、继承保留和释放；现有API的512MiB存储tmpfs四项通过且探测/代码副本已清理，服务配置未改、Worker未启动。新增15项，55项定向与GitHub基线加本轮改动613项全量测试/Ruff通过；生产容量、Worker/跨容器/公开平台挂载及长期负载仍待验收。见 [核查](docs/VERIFICATION_2026-11-28.md) 与 [探测说明](docs/RESERVATION_MOUNT_PROBE.md)。

2026-11-27：功能 `e13451e` 已同步GitHub，[CI 45993381017](https://github.com/17-chen/videomind-ai/actions/runs/45993381017)前后端、Chromium及固定hash检索全部通过。R8队列监控补只读一致事务和RLS完整视图检查，新增无效running租约/未知状态告警，快照CLI失败固定脱敏。新增17项回归，GitHub基线加本轮改动的598项全量测试/Ruff通过；原目录iCloud占位源码/Git对象仍不可读，未覆盖或reset，提交从独立临时检出完成，原目录历史/索引待恢复后核对。见 [核查](docs/VERIFICATION_2026-11-27.md)。

2026-11-26：功能 `1e44d7e` 已同步 GitHub，[CI 45793779799](https://github.com/17-chen/videomind-ai/actions/runs/45793779799) 前后端、Chromium及固定hash检索检查全部通过。R8新增默认关闭的同盘临时空间协作预留，生成/上传/对象缓存按活动预算准入，下载与音频子进程继承预留描述符；自动笔记在准入后调用模型。新增40项回归，84项定向及581项全量后端测试/Ruff通过。仅合成数据与真实本地锁/进程/媒体，实际余量部分使用替身；现有环境未启用、未重启服务或调用模型，真实挂载/长期多实例与全盘硬配额仍待验收。见 [核查](docs/VERIFICATION_2026-11-26.md) 与 [说明](docs/TEMPORARY_RESERVATIONS.md)。

2026-11-25：功能 `76ef111` 已同步 GitHub，[CI 45619028927](https://github.com/17-chen/videomind-ai/actions/runs/45619028927) 前后端、Chromium及固定hash检索检查全部通过。R8新增离线事务式用户密钥轮换工具，默认只读全量预检；显式执行使用PostgreSQL表锁、RLS完整视图检查、固定public表与写后密文核验，提交前失败整体回滚。新增40项回归，最终541项后端测试及Ruff通过；均为合成密钥/隔离数据库，现有主密钥未读取或轮换，真实配置切换/完整恢复仍待验收。见 [核查](docs/VERIFICATION_2026-11-25.md) 与 [轮换说明](docs/KEY_ROTATION.md)。

2026-11-23：功能 `fa7c1e3` 已同步 GitHub，[CI 45207598215](https://github.com/17-chen/videomind-ai/actions/runs/45207598215) 前后端、Chromium及固定hash检索检查全部通过。R6/R8 对象清理补完整视图保护，预览及每次清理事务拒绝账本/videos 受有效 RLS 过滤，避免将不可见视频误判已删除或隐藏账本误报为空；与只读核查共用检查。新增10项真实PostgreSQL受限角色/事务回归，501项后端测试及Ruff通过。对象传输为合成替身，未执行真实云删除、调用模型、启动Worker或重启服务；真实完整恢复仍待验收。见 [核查](docs/VERIFICATION_2026-11-23.md)。

2026-11-21：功能 `3d57311` 已同步 GitHub，[CI 44866458202](https://github.com/17-chen/videomind-ai/actions/runs/44866458202) 前后端、Chromium及固定hash检索检查全部通过。R6/R8 对象账本核查新增本地归档模式，只读校验已导出对象的大小/SHA-256，拒绝符号链接和特殊文件，复用分批预算、并发账本变化检测及pending保护；PostgreSQL受RLS过滤的视图拒绝判定，避免空结果误报。本机489项全量及Ruff通过，最后参数边界补充后75项归档/SQL定向及Ruff再通过。未操作真实备份、主密钥、模型或任务；真实完整恢复仍待验收。见 [核查](docs/VERIFICATION_2026-11-21.md) 与 [归档说明](docs/OBJECT_ARCHIVE_VERIFICATION.md)。

2026-11-20：功能 `6b923a6` 已同步 GitHub，[CI 44663031292](https://github.com/17-chen/videomind-ai/actions/runs/44663031292) 前后端、Chromium验收及固定hash检索检查全部通过。R2/R7 问答模型错误改用中英文固定提示，区分本人Key/权限、额度/频率、超时、连接、其他SDK错误及空正文，失败不再伪装成功返回来源。上游认证失败返回502而非本站登录401；纯空白问题在检索、调用和额度计数前返回422。新增25项API回归，隔离PostgreSQL下466项后端测试/Ruff通过；模拟HTTP/SDK与隔离SQL检查结果见 [本轮核查](docs/VERIFICATION_2026-11-20.md)。未调用真实模型、重跑视频或改主密钥；真实服务验收仍待做。

2026-11-19：功能 `1329d44` 已同步 GitHub，[CI 44495053602](https://github.com/17-chen/videomind-ai/actions/runs/44495053602) 前后端全部通过，含Linux生产界面浏览器合成验收、后端pytest/Ruff与固定hash检索检查。R2/R5/R8 新增真实 Chromium 生产界面合成验收，覆盖入队后笔记自动出现、终态停止轮询、失败显式重试、取消和问答引用导航；21项前端单元回归、4项浏览器用例及临时副本 build/typecheck/lint通过。测试使用独立回环假API，不读取账号或调用模型；真实Supabase/Whisper/DeepSeek全过程、引用质量及完整恢复仍待验收。见 [本轮核查](docs/VERIFICATION_2026-11-19.md) 与 [运行说明](docs/BROWSER_ACCEPTANCE.md)。

2026-11-18：功能 `96c7768` 已同步 GitHub，[CI 44272962036](https://github.com/17-chen/videomind-ai/actions/runs/44272962036) 前后端及固定检索检查全部通过。R5/R8 URL下载与合并接入独立受控进程组，父进程采样阶段空间/超时，Worker退出后下载器停止自身组，返回前停止组并回收组长再清理/发布。真实本地HTTP、DASH/ffmpeg故障与模拟ASR重试覆盖新增12项，最终441项后端测试/Ruff通过。云API/前端健康200，队列空闲，两Worker仍停止；未重跑视频或调用模型。用户反馈基础账号隔离正常，Key/检索/越权具体验证范围未确认。全局空间预留、长期多实例和真实恢复仍待验收。见 [核查](docs/VERIFICATION_2026-11-18.md)。

2026-11-17 后续预览恢复：用户报告注册页打不开，已恢复现有 Colima 4GB；云前端3001 /auth与API8002 readiness均200。恢复前临时拦住Worker入口，随后明确停止videomind-preview-worker与videomind-worker，再逐字节恢复原源码；未领取/重跑任务。队列只读queued/running/failed/expired均0、succeeded=1。当前仅注册/登录所需云前端/API运行，Worker保持停止，旧3000/8001演示未恢复。

2026-11-17：功能 `f4d80e9` 已同步 GitHub，[CI 44001063110](https://github.com/17-chen/videomind-ai/actions/runs/44001063110) 前后端及固定检索检查全部通过。R2/R8 问答表单增加同步在途保护，同一挂载实例只允许一个未完成请求；空白问题不请求、失败可显式重试、卸载后忽略迟到结果。回答标注实际提交问题，草稿可继续编辑。19项前端回归及临时副本build/typecheck/lint通过，API为模拟；预览两文件经基线核对同步，Colima未运行，未调用模型/重跑视频。跨标签页/服务端幂等、真实双账号/引用/恢复仍待验收。见 [核查](docs/VERIFICATION_2026-11-17.md)。

2026-11-16：功能 `7aa6abc` 已同步 GitHub，[CI 43835049597](https://github.com/17-chen/videomind-ai/actions/runs/43835049597) 前后端及固定检索检查全部通过。R2/R7 问答正文有效编号可点击对应本人视频，来源按本次回答重新映射；未知编号、代码片段和编号Markdown链接保留原文，不将模型给出的URL变为链接。14项前端回归及临时副本build/typecheck/lint通过。预览私有副本两文件经基线核对后同步；Colima未运行，本轮未启动服务、调用模型或重跑视频。真实引用质量/双账号/恢复仍待验收。见 [核查](docs/VERIFICATION_2026-11-16.md)。

2026-11-15：功能 `09dbbea` 已同步 GitHub，[CI 43712986354](https://github.com/17-chen/videomind-ai/actions/runs/43712986354) 前后端及固定检索检查全部通过。R5/R8 媒体错误回传改用固定应用文案，下载异常不再把签名链接/代理凭据、Cookie路径带入任务；云转写按SDK类型给出认证/限流/超时/连接提示，不回传服务商正文，缺失媒体不回传绝对路径。最终429项后端测试/Ruff通过，含真实本地HTTP拒绝和模拟服务商的任务失败/重试；未调用真实模型或重跑视频。真实双账号、引用质量、用户备份/对象恢复仍待验收。见 [本轮核查](docs/VERIFICATION_2026-11-15.md)。

2026-11-13：功能 `ba07ed9` 已同步 GitHub，[CI 43350954201](https://github.com/17-chen/videomind-ai/actions/runs/43350954201) 前后端及固定检索检查全部通过。R6/R8 只读恢复比对补齐约束和索引，避免数据相同但外键、唯一/CHECK、延迟属性或索引丢失被判匹配；定向兼容实际 pg_restore 的 varchar 数组转 text[] 反解析差异，保留敏感字面量。最终410项后端测试/Ruff通过，一次性 PostgreSQL 16 实际13表备份恢复匹配、合成密文可解和同数量篡改检出。未操作真实备份/主密钥或调用模型，真实双账号/对象恢复仍待验收。见 [本轮核查](docs/VERIFICATION_2026-11-13.md)。

2026-11-12：快进保留远端17d53b8问答元信息修复；R5/R8 音频提取增加约0.5秒的在途磁盘余量检查，失败/超时先终止并回收 ffmpeg 再清理本次暂存，保留旧文件和无关目录。17项针对性及全量397项后端测试/Ruff通过，含真实 ffmpeg 故障/重试，ASR为模拟。云队列空闲后重载API/Worker，未重跑视频或调用模型；空间预留、下载合并、真实双账号/恢复仍待验收。见 [本轮核查](docs/VERIFICATION_2026-11-12.md)。

2026-11-10 恢复推进：新增只读数据库恢复比对命令，覆盖8张业务表及5张可选迁移/向量/对象表的选定结构与内容；拒绝自身比较和 RLS 过滤视图，预算不足不判匹配。394 项后端测试/Ruff 通过；一次性 PostgreSQL 16 实际 pg_dump/pg_restore 的合成13表匹配、合成密文可解、同数量正文改变可检出。真实 Supabase 17、用户主密钥与对象文件恢复仍未验收；未操作真实备份或付费模型。见 [恢复核查](docs/VERIFICATION_2026-11-10_RESTORE.md) 与 [比对说明](docs/RESTORE_VERIFICATION.md)。

2026-11-10：R8 新增只读运营阈值命令 check_operations，覆盖排队过久、过期租约、近期失败及本地低磁盘余量，提供 0/1/2 退出码和脱敏 JSON；读取失败不伪装健康。380 项后端测试/Ruff 通过，API/Worker 各自只读实测为 ok；未重启服务、重跑视频或调用模型。生产调度/通知、空间预留、真实双账号和完整恢复仍待做。见 [本轮核查](docs/VERIFICATION_2026-11-10.md) 与 [监控说明](docs/OPERATIONS_MONITORING.md)。

2026-11-09：推进 R2/R7 问答来源保护。生成前按业务库复核候选 Video 的本人归属和存在性，过滤重复/空正文；无有效资料不调用模型，SQL 失败不信任索引回退。上下文与来源卡片统一 [1] 编号。369 项后端测试/Ruff、12 项前端回归及隔离 build/typecheck/lint 通过；3001 来源卡片与云 API 已更新，未调用真实模型或重跑视频。真实引用质量、双账号、全程自动更新与恢复仍待验收。见 [本轮核查](docs/VERIFICATION_2026-11-09.md)。

2026-11-08 验收推进：修复入队响应及任务/视频快照错位时按钮提前解锁，补逐阶段轮询/错误重试/卸载与问答引用渲染回归。12 项前端测试、隔离 build/typecheck/lint；一次性 PostgreSQL 下 359 项后端测试/Ruff 通过，已同步 3001 单个组件。真实页面可见已有笔记，云队列活动/失败/过期均 0；现有 1 条用户密文以当前主密钥校验 verified，不等于备份恢复。未重复处理视频或调用模型；第二账号尚未准备，真实全过程自动更新、问答引用质量、双账号和隔离恢复仍待验收。见 [本轮核查](docs/VERIFICATION_2026-11-08_ACCEPTANCE.md)。

- **当前工作区恢复注意（2026-11-27）：**原目录50个源码与374个Git元数据为iCloud dataless，Git检查阻塞/部分SIGBUS，系统下载已请求但未恢复。原目录本轮源码/文档仍保存，未覆盖占位文件或重置索引；Git提交使用/private/tmp/videomind-clean-20261127干净检出。原目录main此前65dda5c，后续必须先恢复可读性再核对/合入GitHub最新提交，不能直接reset覆盖。其他可读已跟踪文件与远端基线无差异，未恢复文件差异未知。
- **本轮运行记录（2026-11-28）：**现有API媒体盘为512MiB tmpfs，主动探测在独立源码/登记/输出区域完成，四项passed且剩余探测目录计数0。云/旧/归档Worker均exited，未重启服务、连接业务数据库或调用模型；运行源码未替换。Worker/独立容器与目标公开平台挂载不算已验收。
- **当前目标：**完成真实账号/本人模型体验验收，再准备受保护部署。本轮继续验收；用户已反馈账号隔离正常；仅记基础隔离人工确认，Key/检索/越权具体范围尚未确认，继续独立工作。
- **代码与检查：**2026-12-02统一运营检查接入预留容量新增7项，632项后端测试/Ruff通过。功能bd6944c已推送、CI46689466472全部通过；当前可用检出位于/private/tmp/videomind-clean-20261202（旧临时检出已清理），原目录本轮文件另存一致，iCloud占位索引未强制修改。
- **人工确认（新增）：**用户反馈“是隔离的”；基础账号隔离记为人工确认，尚未明确Key独立、问答检索、引用质量、直接越权操作和刷新/过期会话各项范围，不据此勾选R7整项。
- **人工确认（此前）：**用户完成注册/邮箱确认并登录；登录跳转和任务完成状态修复后明确回复“两项都正常”，随后说“现在生成内容了”。没有检查生成正文或付费服务商账单，不据此认定问答/引用、整条模型链和双用户已验收。
- **当前首要待确认：**用户追问状态应自动更新。代码处理期约每 3 秒读取本人视频/任务，终态停止轮询并 router.refresh 更新详情；旧页面需刷新一次加载新代码。2026-11-19已在真实Chromium/生产Next独立假API中验证从入队到正文自动出现、无文档重载及终态停轮询；真实3001/Supabase/Whisper/DeepSeek全链仍待验证。新聊天以此区分测试与真实验收，不要求用户重做已完成视频，也不自动重跑收费阶段。
- **交接时只读复核（2026-11-15）：**空闲队列后重载云API/Worker；3001 /auth 与 8002 readiness均200、匿名videos=401，未重跑模型任务。
- **预览拓扑（上次运行）：**云预览前端 `http://localhost:3001`、API `http://localhost:8002/api/v1`；容器 videomind-preview-frontend/api/worker。原演示仍 3000/8001，local/Chroma，用户曾误打开旧页面。云端为 Supabase Auth/PostgreSQL 17/私有 Storage/pgvector，embedding_provider 仍 local_hash，并非真实 BGE 云检索验收。Supabase Site URL=3001。
- **本轮运行状态（2026-11-18）：**云frontend/api运行，3001/auth与8002 readiness均200；queued/running/failed/expired均0、succeeded=1。ASR=faster_whisper，文件=supabase，向量=pgvector/local_hash。云及旧演示Worker继续停止，未重启API；新下载入口随下次显式启动云Worker载入。禁止启动旧归档Worker。
- **转写：**云 API/Worker 使用已有 videomind-ai-local-ai-probe 镜像和当前源码，本地 Whisper base、CPU/int8，模型离线加载；用户的 DeepSeek 用于笔记/问答，不用 OpenAI 转写 Key。原模型缓存读取超时未覆盖，独立新缓存见私有目录 asr-model-cache。成功任务约 111 秒是整任务耗时，不是独立 ASR 基准；未宣称计算提速。
- **本机私有配置：**`~/Library/Application Support/VideoMind AI/` 中 `.env.preview.local`、frontend-public.json、launch-backend.py、launch-frontend.cjs、frontend-preview、证书、状态文件、模型与备份；不回显、不提交真实配置。3001 前端来自私有源码副本，后续改前端须将相关源码同步到该副本并验证，单改仓库不会自动更新 3001。不要全量覆盖或带入 .env/旧 .next。
- **资源/回退：**用户已授权 Colima 扩容至 4GB，Docker socket `unix:///Users/chenxin/.colima/default/docker.sock`。旧云 API/Worker 保存在带 `-before-local-asr-20261108` 后缀的停止容器，禁止与新 Worker 同时启动。重启前先核对活动队列；不删除数据卷、不重建加密主密钥。
- **下一步顺序：**自动更新浏览器全程复核 → 当前账号真实笔记/问答引用与本人模型错误路径 → 第二真实账号数据/Key 隔离 → 删除/重启持久性及隔离恢复 → 受保护公网预发布。R6 旧文件迁移/pending 安全解决、R8 并发空间/统一限流与监控、R1 中文质量/真实性能仍未完成。
- **本轮增量（2026-11-26）：**Colima现有frontend/API运行，云/旧/归档Worker只读确认均exited。新预留默认关闭，未改私有配置或载入新后端代码；启用前须按[说明](docs/TEMPORARY_RESERVATIONS.md)准备同盘/同UID私有登记目录并验证目标挂载。原采样保护、用户密钥与配额规则保留。
- **此前增量（2026-11-25）：**Colima原未运行，已恢复既有2CPU/4GB；现有云frontend/API随原策略恢复，未重建或改配置。只读确认云/旧/归档Worker均exited，3001/auth与8002 readiness均200，未启动Worker或调用模型。新增轮换工具属于显式维护命令，无需业务重启；[执行和回退](docs/KEY_ROTATION.md)要求停止全部读写者，工具不生成/安装主密钥。
- **本轮增量（2026-11-21）：**对象归档只读适配器/CLI与RLS完整视图保护；489项全量检查后，补空参数校验并完成75项定向/Ruff。未访问真实备份或对象正文、未回显/修改配置、未调用模型或启动Worker；真实Supabase默认只读聚合preview、ready=4且无pending或孤立ready，不代表文件已验证。3001/auth与8002 readiness只读200，两个Worker仍exited。维护命令不需重启服务；真实完整恢复仍待验收。
- **此前增量（2026-11-20）：**新增25项问答API回归，466项后端测试/Ruff通过。队列只读仅succeeded=1、无活动任务后仅重载云API；readiness与登录页200、匿名chat401，两个Worker仍exited；无模型调用或数据变更。前端源码未改，无需同步私有前端副本。真实问答/双账号详细权限/完整恢复仍待验收。
- **此前增量（2026-11-19）：**仅前端开发依赖、合成浏览器测试、CI与文档；无需同步3001业务源码。`cd frontend && npm run test:e2e`自动建立临时副本，报告独立保留。后端源码未变，本机未重跑后端全量检查；本次CI后端检查通过。前端3001/auth实测200，两个Worker仍停止；API8002首次15秒就绪请求超时，放宽至45秒重查返回200；未重启服务。
- **保护现状：**原未跟踪 `outputs/`、`backend/:memory:.ses` 保留，不读取内容、不提交、不清理。本轮新增隔离浏览器验收、CI与文档；新聊天以实际 Git/运行检查为准，历史发布授权不替代新请求。

证据：[真实 Supabase 基础接入](docs/VERIFICATION_2026-11-08_SUPABASE.md)、[本地转写运行](docs/VERIFICATION_2026-11-08_LOCAL_ASR.md)、[登录/时间/终态 UI](docs/VERIFICATION_2026-11-08_UI.md)。


2026-11-08 界面修复：登录成功改为持久化会话后的完整文档跳转，避免复用登录前导航；日期显式 Asia/Shanghai，消除服务端 UTC 与浏览器时区的 hydration 差异；视频操作直接按本人接口刷新视频/任务，终态停止轮询并恢复按钮，completed 阶段补中英文。7 项前端测试与隔离 build/typecheck/lint 通过；已更新 3001，用户明确反馈登录和完成状态两项均正常。后台成功任务实际耗时约 111 秒，不是持续转写；未证明 ASR 计算加速或完整模型链验收。见 [核查](docs/VERIFICATION_2026-11-08_UI.md)。

2026-11-08 转写运行修复：排查发现用户停留在 3000 旧演示页面；独立云预览仍为 3001/8002。云预览 API/Worker 已启用本地 Whisper base（CPU/int8），DeepSeek 仍由各用户本人配置用于笔记/问答，无需 OpenAI 转写 Key。已复用本地 AI 镜像，在非文稿同步私有目录建立新模型缓存；原缓存读取超时，保留未覆盖。真实 Worker 离线模型加载、合成静音解码、HTTP ready=200 及 10 项相关隔离测试通过。未自动重跑真实视频或调用付费模型，真实内容质量与端到端仍未验收，见 [记录](docs/VERIFICATION_2026-11-08_LOCAL_ASR.md)。

> 更新：2026-11-08。供新聊天或新开发者直接接手；这份文件描述当前状态，早期逐日过程请查 CHANGELOG 与有日期的验证记录。文档不含真实密钥。

## 1. 先读摘要

**2026-11-08 云端补充：**独立 Supabase 测试项目已完成真实 PostgreSQL 17 verify-full 连接、迁移前归档/目录检查、空库三组迁移和后端专用表权限配置；真实私有桶合成文件上传/摘要/精确删除通过，修复 HTTP 400 包装 NoSuchKey 的兼容性问题。359 项后端测试/Ruff、前端隔离 build/typecheck/lint 和 4 项保护用例通过。既有本地预览未切换；双账号、本人模型链、恢复与部署仍待验收。见 [真实基础接入记录](docs/VERIFICATION_2026-11-08_SUPABASE.md)。私有配置与状态在本机 `~/Library/Application Support/VideoMind AI/`，仅输出检查状态，不回显内容。Colima 2GB 下前端并行构建曾退出 137；用户随后授权扩容到 4GB，独立云预览已启动：前端 3001、API 8002、云 Worker；HTTP ready=200、未认证 videos=401，原本地 3000/8001 恢复正常。邮件确认返回地址已设为 3001。`57c0794` 的 CI 42452665353 前后端通过。

**2026-11-08 更新：**功能提交 `c98aad2` 已同步，[CI 42444875044](https://github.com/17-chen/videomind-ai/actions/runs/42444875044) 前后端均通过；后续补 PostgreSQL 聚合 JSON 类型修复，343 项本地全量复测通过。R6/R8 新增对象账本只读汇总与显式远端摘要核查；分批/字节预算、并发变化检测和脱敏输出已验证，始终不修改状态、释放额度或删除对象。343 项后端测试/Ruff、前端隔离 build/typecheck/lint 及 4 项保护用例通过；真实 PostgreSQL 与本地 HTTP，云响应仍为模拟。本机默认只读检查返回 not_installed，环境未切换；安全解决 pending、旧文件迁移和真实云验收仍待做。见 [核查](docs/VERIFICATION_2026-11-08.md)。

**2026-11-07 更新：**功能提交 `dfdc41c` 已同步 GitHub，[CI 42345630901](https://github.com/17-chen/videomind-ai/actions/runs/42345630901) 后端与前端均通过。R6 上传 API、笔记编辑与持久 Worker 已统一接入可选文件后端；上传先持久预留来源/总量配额，确认后才原子发布 Video。新增可选迁移 `20261107_o003`，默认 `FILE_STORAGE_BACKEND=local`，未切换现有环境。316 项后端测试/Ruff、前端 4 项保护用例及隔离 build/typecheck/lint 通过；真实 PostgreSQL/ffmpeg，身份、Supabase、ASR、LLM 和向量写入使用测试替身。旧文件迁移、pending 结果对账、真实双用户与云端持久性仍未验收。见 [核查](docs/VERIFICATION_2026-11-07.md)。

**2026-11-06 更新：**功能提交 `df1f8b2` 已同步 GitHub，[CI 42197987551](https://github.com/17-chen/videomind-ai/actions/runs/42197987551) 后端与前端均通过。R6 处理/分析/笔记编辑服务可显式注入对象客户端，已支持成组发布、按用户私有落地、对象 ID 引用及正文/引用与账本同事务提交；禁止本地/对象混用以防配额漏算。293 项后端测试/Ruff、前端隔离检查通过，含真实 PostgreSQL 并发/回滚和真实 ffmpeg；Supabase、ASR 与 LLM 响应为模拟。上传 API、持久 Worker 后端选择、迁移与真实云端验收仍待做，默认运行未切换。见 [说明](docs/OBJECT_STORAGE.md) 和 [核查](docs/VERIFICATION_2026-11-06.md)。

**2026-11-05 更新：**功能提交 `b8134aa` 已同步 GitHub，[CI 42004927480](https://github.com/17-chen/videomind-ai/actions/runs/42004927480) 后端与前端均通过。R6/R8 接通视频删除与对象清理意图：删除意图和业务记录同事务提交，显式维护命令默认只读，已确认对象可按精确键重试；pending 上传结果不明时保留。267 项后端测试/Ruff 通过，含真实 PostgreSQL 删除/上传与维护并发、SQL 故障回滚；身份、向量和 Supabase 响应仍为模拟。上传/Worker/编辑读取尚未接入，不代表完整云端存储或真实验收。见 [说明](docs/OBJECT_STORAGE.md) 和 [核查](docs/VERIFICATION_2026-11-05.md)。

**2026-11-04 更新：**功能提交 `b04ac37` 已同步 GitHub，[CI 41835276579](https://github.com/17-chen/videomind-ai/actions/runs/41835276579) 后端与前端均通过。R6 新增私有对象传输与版本账本基础：不可变键、摘要校验、用户归属、失败保留旧版和独立显式迁移；业务上传/Worker/编辑读取/删除尚未接入，当前仍用本地文件。244 项后端测试及 Ruff 通过，含真实本地 HTTP 和一次性 PostgreSQL 并发；Supabase 响应/身份仍是模拟，云端验收未完成。见 [对象基础说明](docs/OBJECT_STORAGE.md) 与 [本轮核查](docs/VERIFICATION_2026-11-04.md)。 Git 起点 `6040e6d` 包含已合入的 WebVTT 元数据修复；原有两项未跟踪文件保留。

**2026-11-03 更新：**功能提交 `f3ba87e` 已同步 GitHub，[CI 41614700666](https://github.com/17-chen/videomind-ai/actions/runs/41614700666) 后端与前端均通过。R6 新增可选 PostgreSQL/pgvector 共享向量后端，默认仍为 Chroma。独立显式迁移、按用户/模型隔离、分段去重、事务替换和跨模型删除已有本地真实 SQL 证据；未切换现有环境。后端 204 项测试/Ruff、前端 4 项保护用例及隔离 build/typecheck/lint 通过。真实 PostgreSQL/pgvector 不等于真实 Supabase 验收，BGE 分段用模拟向量；媒体对象存储、云端角色/持久性与真实模型闭环仍待做。见 [pgvector 说明](docs/PGVECTOR.md) 和 [本轮核查](docs/VERIFICATION_2026-11-03.md)。原有两项未跟踪文件保留。

**2026-11-02 更新：**功能提交 `28fcc6f` 已同步 GitHub，[CI 41428541351](https://github.com/17-chen/videomind-ai/actions/runs/41428541351) 后端与前端均通过。R9 新增只读部署配置预检、前端 Vercel 构建保护和无凭证环境模板。后端 180 项测试/Ruff，前端 4 项部署保护用例及临时副本 build:deploy/typecheck/lint 通过；构建使用虚构配置，不代表真实服务验收。本机预检按预期返回 blocked，未修改当前环境。当前可准备受保护预发布，公开使用前须完成真实双用户、本人模型闭环和共享持久存储；Render 磁盘不能跨服务共享，现有 API/Worker 不能直接拆成两块独立盘。见 [部署时机](docs/DEPLOYMENT_READINESS.md) 与 [本轮核查](docs/VERIFICATION_2026-11-02.md)。原有两项未跟踪文件保留。

**2026-11-01 更新：**功能提交 `fe52987` 已同步 GitHub，[CI 41295419944](https://github.com/17-chen/videomind-ai/actions/runs/41295419944) 后端与前端均通过。R5/R8 新增 Linux 音频进程随 Worker 退出保护；真实 ffmpeg 在 SIGKILL/SIGTERM 后停止，超时清理与过期租约重试通过。队列使用隔离 SQLite，ASR 返回为模拟，未访问外部服务。后端 146 项测试/Ruff、前端临时副本 build/typecheck/lint 通过，见 [本轮核查](docs/VERIFICATION_2026-11-01.md)。遗留暂存文件不自动删除，下载合并子进程和长期多实例仍待验收。原有两项未跟踪文件保留。

**2026-10-31 更新：**功能提交 `72db8ce` 已同步 GitHub，[CI 41192394623](https://github.com/17-chen/videomind-ai/actions/runs/41192394623) 后端与前端均通过。R8 新增阶段临时容量/余量检查、上传流/下载检查点与文本写入前检查，音频使用独立进程内核单文件上限。默认阶段 2048 MB、余量 1024 MB；并发空间预留和下载合并期间硬限制尚未完成。141 项后端测试/Ruff、前端隔离检查通过；真实本地 HTTP/ffmpeg 检查不代表 ASR/服务商验收。见 [本轮核查](docs/VERIFICATION_2026-10-31.md) 与 [临时空间说明](docs/TEMPORARY_STORAGE.md)。原有两项未跟踪文件保留。

**2026-10-30 更新：**功能提交 `99adac4` 已同步 GitHub，[CI 41034408189](https://github.com/17-chen/videomind-ai/actions/runs/41034408189) 后端与前端均通过。本机前端实际版本已修复为 Next.js 16.4.3，锁文件启动校验防止旧依赖静默启动，旧卷保留。R8 新增只读磁盘聚合对账；本机扫描完整、无活动任务，9 个未归属文件全部保留，无删除操作。后端无特权用户 124 项测试及 Ruff、前端隔离 build/typecheck/lint、四页真实开发预览 HTTP 200 通过。见 [本轮核查](docs/VERIFICATION_2026-10-30.md)、[前端依赖](docs/FRONTEND_DEVELOPMENT.md)、[磁盘对账](docs/STORAGE_MONITORING.md)。

**2026-10-29 更新（历史证据）：**功能 `1751e77`、测试隔离修复 `290cb47` 已同步 GitHub，[CI 40874438964](https://github.com/17-chen/videomind-ai/actions/runs/40874438964) 后端与前端均通过。首次 CI 的测试目录权限依赖已修复；无特权用户 118 项通过。空队列时重启 API/Worker 后在线策略正常。后续未跟踪 `backend/:memory:.ses` 来源未确认，保留且不提交。后端 118 项测试（含真实 PostgreSQL 并发）及 Ruff 通过。从本地/远端一致的 `4e8fced` 继续。R8 新增正式业务文件总量，默认 10240 MB，覆盖上传、下载/字幕、音频、转写、AI/手工笔记，临时生成后用用户行锁核算发布。PostgreSQL 双会话及真实 ffmpeg/ffprobe 自生成媒体检查通过，ASR/分析为模拟；前端当前版本检查通过。见 [配额说明](docs/STORAGE_QUOTA.md) 与 [本轮核查](docs/VERIFICATION_2026-10-29.md)。原有 `outputs/` 保留；临时磁盘/孤立文件与云端边界仍待补。

**2026-10-28 更新：**功能提交 `b192c78` 已同步 GitHub，[CI 40631839773](https://github.com/17-chen/videomind-ai/actions/runs/40631839773) 两项任务通过。先核对远端，本轮起点为 `d04f9df`，本地与远端一致，原有 `outputs/` 保留。新增 R8 认证前本地流量限制，102 项后端测试/Ruff 及隔离真实 HTTP 检查通过；当前锁文件匹配的 Next.js 16.4.3 临时副本 build/typecheck/lint 通过；详细配置、代理共享额度与多实例边界见 [限流说明](docs/INGRESS_LIMITS.md)，检查证据见 [本轮记录](docs/VERIFICATION_2026-10-28.md)。当时开发前端容器依赖为 16.3.3；2026-10-30 已修复实际预览为 16.4.3，旧结果不作为当前依据。以下有日期证据保留为历史记录。

项目把收藏的视频转为转写文本、结构化 AI 笔记、可搜索的个人知识库和可追溯来源的问答。基础产品已能在本地演示；正式多用户所需的真实认证验收、可靠队列、云端存储和上线收尾仍未完成。

- **真实仓库：**`/Users/chenxin/Documents/Codex 2/videomind-ai`。
- **GitHub：**`https://github.com/17-chen/videomind-ai`；remote 为 `git@github.com:17-chen/videomind-ai.git`，主分支 `main`。
- **最近功能基线：**2026-10-21 增加 PostgreSQL 视频任务、独立 Worker 和 `20261021_0007` 迁移；2026-10-22 补了本地 AI 兼容性与真实公开视频处理验收。恢复时以实际 Git 为准。
- **交接时 Git 基线：**2026-10-27 已快进合入 GitHub 并行文档提交 `41d743d`（中英文 README）；此前功能与恢复预检提交为 `1242761`，CI 记录提交为 `5b19d36`。交接文档自身提交后，以新聊天实际 `git status`、`git log` 为准。原有未跟踪 `outputs/` 保留不动。
- **最新后端证据：**2026-11-08，真实云端基础接入与兼容性修复；359 项后端测试（含真实 PostgreSQL 并发）及 Ruff 通过，见 [核查](docs/VERIFICATION_2026-11-08_SUPABASE.md)。2026-10-27 只读密钥预检仍为 0 条密文、`inconclusive`，真实恢复未验收。
- **最新前端证据：**2026-11-08 前端源码未变，一次性容器中当前源码隔离 build/typecheck/lint 及 4 项部署保护检查通过；实际预览版本 16.4.3 与四页 HTTP 200 是 2026-10-30 的运行证据；2026-10-25 的独立生产镜像与 `/auth` HTTP 检查为此前证据，临时副本不作为部署镜像。
- **自动检查：**对象只读核查提交 `c98aad2` 的 [CI 42444875044](https://github.com/17-chen/videomind-ai/actions/runs/42444875044) 后端与前端均通过；PostgreSQL 聚合 JSON 修复另有本地 343 项全量复测。上一轮目录权限失败与修复保留在 [2026-10-29 核查](docs/VERIFICATION_2026-10-29.md)。
- **2026-10-22 本地模型证据：**独立镜像的可选依赖与 `pip check` 通过；faster-whisper base 已转写合成中文音频及一个 NASA 真实公开视频。后者的 URL 下载、本地上传、无字幕缺 Key 失败路径在隔离数据库通过；真实 BGE 在固定虚构语料上完成隔离检索，详见 [核查记录](docs/VERIFICATION_2026-10-22.md)。
- **下一步：**R6 入口与真实云空库/传输基础已接入；在已启动的独立云预览（3001/8002）进行双用户与本人模型验收，继续旧文件迁移、数量/摘要对账与回退；删除意图已接入，已补 pending 的只读观察，继续有凭据的结果解决流程、用户整体删除与物理容量边界，再落实部署共享文件；不依赖外部账号时也可推进 R8 并发/合并空间预留、可恢复孤立文件清理及生产统一流量边界（只读聚合对账已补）（正式文件总量与本地认证前限流已有实现），并继续 R1 中文自然语音、跨主题检索与引用评测，R5 真实媒体故障演练。R2 真实分析/问答、R7 双用户和 R6/R9 云端验收需相应账号、资源或本人模型配置。
- **本轮未完成的验收：**中文自然语音质量、真实笔记/向量/问答、Supabase/服务商调用和多实例运行仍待验证；英文公开视频的 72.73% Recall@2 也不是完整服务质量验收。

先读本文件，再读 [剩余工作](docs/COMPLETION_PLAN.md)、[项目上下文](PROJECT_CONTEXT.md)、[TODO](TODO.md)。详细索引见 [项目资料](docs/PROJECT_MATERIALS.md)；新聊天开场文字见 [恢复说明](docs/NEW_CHAT_START.md)。

### 按原 R1–R9 计划的交接状态

| 编号 | 当前进度 | 下一道不能省略的验收关口 |
| --- | --- | --- |
| R1 | 本地 ASR/BGE 与 NASA 英文样本已实测，仍进行中 | 中文自然语音、跨主题资料与最终回答引用质量 |
| R2 | 流程代码和模拟故障续跑已验证，真实闭环未完成 | 本人服务商配置下的分析、入库、问答与引用 |
| R3 | 上传、校验、权限、清理及真实文件本地转写已验证 | 上传后真实笔记/入库和双用户隔离 |
| R4 | 编辑功能与本地接口检查已完成 | 真实双用户、模型检索及跨存储故障核查 |
| R5 | PostgreSQL 队列、Worker、取消、租约与部分真实媒体已验证 | 真实媒体在途故障、付费阶段及多实例长期运行 |
| R6 | 真实 Supabase 空库迁移、就绪与私有对象传输已通过；旧本地仍 local/Chroma，真实数据/持久性验收待做 | 迁移、隔离、持久性和恢复演练 |
| R7 | Supabase 认证代码和模拟测试已完成 | 真实两账号登录、会话、隔离及各自密钥 |
| R8 | 任务/请求/正式文件配额、脱敏日志、只读密钥检查已有本地证据 | 临时空间/孤立文件、云存储、生产统一限流、监控、真实恢复与轮换 |
| R9 | CI 和本机生产镜像已有证据 | 目标平台部署与发布后端到端验收 |

这是一张状态表，不是完成百分比。模拟身份、虚构检索语料与合成密文均不算真实服务验收；详细任务、依赖和完成标准见 [剩余工作](docs/COMPLETION_PLAN.md)。

## 2. 用户目标和协作偏好

1. 网站中英文切换，中文为默认界面；已实现，不要重做。
2. 登录用户使用自己的模型、API Key 和服务商账户计费；禁止回退到站长的密钥。
3. 开发应先核对现有功能、修复问题，再推进明确的后续项；完成后报告实际检查结果。
4. 用户多次要求开发成果同步 GitHub，并希望能本地预览。发布行为以当前聊天明确授权为准；历史偏好不能替代新会话授权。
5. 用中文、尽量不用不必要的技术术语；常规可逆开发自主完成，遇到真实缺失信息再说明。
6. 用户要求长期保留项目记忆；每轮重要工作更新文档，不依赖聊天自动继承。
7. 2026-10-16 的工程估算是原始总工作量：本地版 16–26 小时、完整小规模多用户版本累计 50–80 小时。部分任务已完成，不能把这些数字当成当前剩余工时或保证日期；详见剩余计划。

## 3. 架构和代码入口

保留现有 monorepo，不要为恢复上下文而更换框架。

| 模块 | 当前实现 | 入口 |
| --- | --- | --- |
| 前端 | Next.js 16.4.3、React 19、TypeScript、Tailwind | `frontend/app/`、`frontend/components/` |
| 中英文 | Cookie 记录语言，前后端提示逐步双语化 | `frontend/lib/{i18n,language,server-language}.*` |
| 前端接口 | 浏览器与服务端分别选择 API 地址，传递用户令牌 | `frontend/lib/api.ts` |
| 认证 | 默认 demo；可选 Supabase Auth 校验与用户映射 | `frontend/lib/supabase/`、`backend/app/{api/dependencies,services/auth}.py` |
| API | FastAPI /api/v1，SQLAlchemy 数据访问 | `backend/app/api/v1/routes/`、`backend/app/main.py` |
| 视频处理 | yt-dlp、字幕优先、ffmpeg 提取音频、可选 ASR | `backend/app/services/video_processing/` |
| 持久任务 | PostgreSQL 入队 → 独立 Worker 分阶段执行与取消 | `backend/app/services/video_tasks.py`、`backend/scripts/video_worker.py` |
| 分析 | LangGraph 生成结构化摘要和 Markdown | `backend/app/agents/video_analysis_agent.py`、`backend/app/services/analysis.py` |
| 个人 Key | 按用户保存，加密存储，不回传明文 | `backend/app/services/ai_settings.py`、`backend/app/models/ai_settings.py` |
| RAG | hash 默认、BGE 可选，Chroma 检索后生成回答 | `backend/app/services/{rag,embeddings,vector_store}.py` |
| 数据 | PostgreSQL 保存用户、视频、转写、摘要、向量映射和设置 | `backend/app/models/`、`backend/alembic/` |
| 本地文件 | 媒体、音频、转写、笔记和模型缓存 | `storage/`，不随 Git 提交 |
| 运维脚本 | 迁移、向量重建、固定检索评测 | `backend/scripts/` |

已接受的方向：本地优先，后续 Vercel + Render + Supabase；向量生产适配拟采用 pgvector。当前本地任务使用 PostgreSQL 队列，Redis/Celery 是后续部署负载明确后的候选。长期决定见 [DECISION_LOG](DECISION_LOG.md)。

## 4. 已有功能与验收边界

| 能力 | 代码状态 | 已有证据 / 仍缺什么 |
| --- | --- | --- |
| URL 和分享文本添加视频 | 已实现 | 本地 API 创建/读取/删除烟测通过；真实平台下载仍受网络和平台影响 |
| 详情、阶段状态和一键流程 | 已实现 | 模拟 API 全链路、失败续跑和并发请求保护通过；真实视频完整链路未验收 |
| 字幕与转写 | 已实现字幕优先，可选 faster-whisper/OpenAI | 真实 faster-whisper 已在合成中文音频及 NASA 自然语音视频上运行，均有识别错误；中文自然语音和完整笔记链路未验收 |
| AI 笔记 | 已实现摘要、观点、行动项和 Markdown | 模拟调用通过，前端支持复制/下载/手工编辑；手工笔记在重新分析时保留 |
| 中英文和个人模型设置 | 已实现 | 设置读写状态与加密、demo 禁止写 Key、本人配置调用路径已有测试；真实服务商计费待验收 |
| Supabase 注册/登录/退出/刷新 | 代码已实现 | 模拟身份、令牌验证、邮箱冲突与路由保护通过；真实双用户浏览器验收未做 |
| 知识库分页、搜索、分类 | 已实现 | 每页 20 条，筛选保留、AI 标题/摘要搜索、全库分类；52 项后端测试阶段和生产页面样例通过 |
| 持久化 Chroma 与删除 | 已实现本地单实例 | 持久化重开、用户过滤、跨集合清理和故障保留有测试 |
| BGE 长文本索引 | 已接入可选实现 | 真实模型已在虚构中文及 NASA 英文公开视频文本上对照 hash；英文样本三道阿波罗题漏检，中文真实资料质量待验收 |
| 固定检索评测 | 已完成工具、虚构语料基线及小型真实英文资料对照 | 内存 Chroma，15 个虚构问题加 12 个 NASA 视频人工问题；后者分段/候选对照与失败题见评测文档，生成回答未验收 |
| 本地上传 | 代码已实现 | 自生成视频的真实本地 HTTP 上传、重复冲突、删除清理及模拟处理链路通过；NASA 真实文件的上传来源与本地 ASR 在隔离数据库通过。上传视频累计容量限制在一次性 PostgreSQL 双会话验证通过；本人模型与真实认证双用户验收未做 |
| 资料编辑 | 代码已实现 | 本地 API 编辑/筛选、权限与模拟向量故障通过；真实多用户与模型未验收 |
| 持久任务、取消 | 本地代码已实现 | API 重启保留任务、独立 Worker、双 Worker 竞争、受控长任务心跳与执行进程 SIGKILL 恢复通过；真实 NASA URL 的 Worker 下载/转写通过。每用户排队加运行任务默认最多 2 个，PostgreSQL 双会话入队限制通过；真实媒体故障、付费阶段和多实例未验收 |
| 云存储/pgvector、配额监控、正式部署 | 未完成 | 活动任务、本人问答/入队分钟限制及上传视频累计容量已有本地验证；其他存储类型、匿名流量、监控及部署仍见 R6、R8、R9 |

## 5. 关键实现约束

- **密钥归属：**Supabase 模式按当前用户读取模型配置。demo 访问共用演示用户，因此禁止保存个人 Key，不能直接开放成多用户站点。
- **认证映射：**只按 Supabase subject 映射本地用户；已有邮箱冲突拒绝自动合并，避免接管 demo 或其他账号资料。
- **加密主密钥：**`USER_API_KEY_ENCRYPTION_KEY` 保存在未提交环境中。不能为排错随意覆盖或重新生成，否则已有加密 Key 无法读取。
- **恢复预检：**`docker compose exec -T backend python -m scripts.verify_key_recovery` 只读检查现有用户密文能否由当前主密钥解开；备份密钥可在隔离环境以私有文件传入。`inconclusive` 表示没有密文，不能证明密钥正确。步骤与删除失败边界见 [恢复手册](docs/RECOVERY_RUNBOOK.md)。
- **用户隔离：**视频查询、分类、处理和删除按 user_id；向量检索也有 user_id 过滤。未来上传、任务和存储接口必须继承同一边界。
- **任务：**处理、分析、入库目前使用 PostgreSQL VideoTask 与独立 Worker；同视频活动任务由状态与部分唯一索引保护。失联租约可恢复，旧 Worker 在接管后不能推进下一阶段或覆盖任务终态。分析和可能已计费的云端转写中断要求手动重试。取消在阶段边界生效，不能中断当前外部调用；在途调用的外部副作用仍需单独评估。
- **任务名额：**每用户 `queued` + `running` 总数默认上限 2，由 `MAX_ACTIVE_VIDEO_TASKS_PER_USER` 配置；入队锁定用户行，超限 429，同视频重复 409。取消排队任务立即释放名额；这是任务接收限制，不限制 Worker 的并行执行数。
- **请求频率：**问答和视频任务请求分别按用户在 PostgreSQL 记录 60 秒窗口，默认 20/10 次，由 `MAX_CHAT_REQUESTS_PER_MINUTE`、`MAX_VIDEO_TASK_REQUESTS_PER_MINUTE` 配置；超限 429。接口处理前提交计数，重复任务请求也计数。demo 用户共享名额，认证前已有本地进程限流，正式媒体/转写/笔记已有总量配额，临时空间、孤立文件和生产统一限流仍待补齐。
- **请求与任务日志：**API 返回服务端生成的 `X-Request-ID`，日志只写路由模板、状态、耗时和异常类型；入队日志将请求编号与任务 ID 关联。Worker 通过任务 ID 记录领取、阶段、恢复和终态。生产/Compose 下次按新命令启动时禁用 Uvicorn 原始访问日志。只读队列快照命令为 `docker compose exec -T backend python -m scripts.task_queue_status`；生产日志汇聚、告警与部署环境核查仍待做。
- **安全索引：**BGE 新分段使用内容版本 ID，先写入新版本，再清理旧版本；新写入失败时旧内容可继续检索。清理失败可能短时留两版，由检索按视频去重。
- **删除顺序：**账本存在时先准备本人对象清理意图，再删本人向量，将意图与视频删除一起提交，最后清理本地文件；对象维护命令另行显式执行，pending 保留待核对。跨存储不具有原子事务；失败边界见技术决策日志。
- **模型切换：**hash 与 BGE 使用不同集合；切换模型后要显式重建。重建先 dry-run，实际重建会写向量。
- **资料修改：**当前元信息与手工笔记编辑会同步索引，失败有标记和重试；未来转写编辑仍须处理旧摘要与索引一致性。

## 6. 检索评测和已有质量证据

固定语料：`backend/evals/retrieval_zh.json`；原始报告：`backend/evals/baseline_local_hash.json`。

- 12 条虚构视频文本、15 道问题，14 道计入检索质量，1 道空知识库只查隔离。
- hash 维度 384，top-k=3；Hit rate=100%，Recall=96.43%，Precision=38.10%，MRR=1.00，跨用户违规为 0。
- `paraphrase-resume` 漏掉一个标准视频，原始失败保留。
- 语料很小、由项目编写且不是真实视频标签；这些分数不能证明真实中文问答达标。
- 评测使用独立内存 Chroma，不读取 PostgreSQL 或项目持久向量。默认 `passed=true` 仅表示隔离检查通过；设置 `--min-recall` 后才增加召回门槛。
- 当前工具测检索，不测生成回答。真实 BGE 已在虚构语料运行、ASR 已在单条公开自然语音视频运行；真实资料检索质量与最终回答准确性仍须完成 R1/R2。
- 2026-10-23 增加 NASA 英文公开视频真实文本与人工问题：top-k=2 的 BGE Recall 为 72.73%，三道阿波罗题漏检；分段/候选对照没有改善召回。原始报告与限制见 [评测文档](docs/RETRIEVAL_EVALUATION.md)，不能推断中文资料或最终回答达标。

完整定义和命令见 [评测文档](docs/RETRIEVAL_EVALUATION.md)。

## 7. 本机环境与恢复步骤

以下是最后运行记录，开始新聊天仍应实际核对；Git 不包含这些服务或数据。

- 前端本地预览：`http://localhost:3000`，知识库 `/library`，模型设置 `/settings`。
- 本机 VideoMind API 使用 `http://localhost:8001`，容器内部后端仍为 8000；此前宿主 8000 被另一项目占用。
- Docker 实际使用 Colima socket：`unix:///Users/chenxin/.colima/default/docker.sock`。默认 Docker Desktop socket 不存在不代表项目停机。
- 后端/前端/PostgreSQL/Worker 容器分别为 `videomind-backend`、`videomind-frontend`、`videomind-postgres`、`videomind-worker`。
- 2026-10-24 本机实测 Alembic 版本为 `20261024_0008 (head)`；迁移前备份保存在被 Git 忽略的 `storage/backups/`。新环境要核对实际版本并迁移，不盲目 stamp。
- 之前为 demo 认证、embedded Chroma、local_hash、ASR disabled。实际值只在授权环境检查，不把 `.env` 整份输出。
- `storage/model-cache/` 映射模型缓存并已加入 Git 忽略；2026-10-22 两个模型已在独立验证镜像中下载，可选依赖仍未安装到默认运行容器。

### 只读恢复命令

```bash
cd '/Users/chenxin/Documents/Codex 2/videomind-ai'
git status --short --branch
git log -6 --oneline
git diff --check
export DOCKER_HOST=unix:///Users/chenxin/.colima/default/docker.sock
docker compose ps
curl --max-time 5 http://localhost:8001/api/v1/health/ready
```

readiness 应包含 `service=VideoMind AI`；必要时检查 `/openapi.json` 有视频路由，避免测试到另一应用。服务停机时先查日志和挂载，不删除数据库或数据卷。

视频处理现在需要独立 Worker。现有后端镜像可通过 `docker compose --profile app up -d --no-deps worker` 启动 Worker；从零启动时使用 `docker compose --profile app up -d --build`。检查 `docker compose logs --tail=50 worker` 和视频详情里的任务状态。API 接受任务只代表已入队，Worker 未运行时任务会保留 queued。

### 后端验证

```bash
docker compose exec -T backend python -m pytest -q
docker compose exec -T backend ruff check app tests scripts
docker compose exec -T backend alembic current
docker compose exec -T backend python -m scripts.evaluate_retrieval
```

向量重建预检查：

```bash
docker compose exec -T backend python -m scripts.reindex_vectors --dry-run
```

它支持 `--user-id` 和 `--limit`。重复运行同一 limit 仍从首条开始；并非带检查点的任务恢复。去掉 dry-run 才会写入向量。

### 前端验证

宿主机之前没有可用的 tsc/eslint，依赖在前端容器里。不要直接在正在预览的 `/app` 下运行生产构建，避免覆盖其 `.next`。可在容器内建立临时副本：

```bash
docker compose exec frontend sh
vm_check_dir=$(mktemp -d /tmp/videomind-check.XXXXXX)
cp -R app components lib public package.json package-lock.json tsconfig.json next-env.d.ts next.config.ts postcss.config.js tailwind.config.ts eslint.config.mjs proxy.ts "$vm_check_dir"/
ln -s /app/node_modules "$vm_check_dir/node_modules"
cd "$vm_check_dir"
npm run build
npm run typecheck
npm run lint
exit
```

构建会生成类型文件，因此先 build 再独立 typecheck。该副本不自动包含 `storage/` 和密钥。复制失败时先核对现有布局，不静默跳过文件。

## 8. 已遇到的问题

1. **端口串项目：**宿主 8000 曾指向其他服务，VideoMind 目前用 8001；前端浏览器地址和 API_PORT 必须对应，容器内部地址仍为 backend:8000。
2. **挂载或热更新失效：**旧容器曾出现空 `/app`，也曾未加载新代码。先对比容器源码与在线响应；确需重启前确认没有活跃视频任务。
3. **生产镜像重建：**2026-10-25 将后端官方 Debian 源改为 HTTPS 后，本机 Colima 从当前源码构建前后端默认生产镜像成功；目标云平台构建、运行和持久性仍未验收。可选本地 AI 未装进默认镜像。
4. **生成文件变动：**开发服务器可能改写 `frontend/next-env.d.ts` 的 dev 类型路径，提交前核对来源，不混入无关改动。
5. **依赖提示：**检索评测出现 Chroma 遥测签名兼容性提示和 ONNX CPU 提示；评测完成。pytest 有 LangGraph 待弃用提示。不要为消除提示擅自大范围升级依赖。
6. **未验收不是需要重写：**认证/BYOK/ASR/BGE 已有实现，缺真实账号或模型测试时应补验收，不从零做第二套。
7. **下载凭证：**Bilibili 等平台可能要求 Cookie。只能在用户授权环境使用，不提交到 Git，不把公共样例的失败推断成核心业务已坏。

## 9. 最近功能提交与证据

| 提交 | 内容 | 证据 |
| --- | --- | --- |
| `41d743d` | 中英文 README 与启动说明 | 文档核查；未新增业务验收 |
| `1242761`、`5b19d36` | R8 只读主密钥恢复预检及 CI 结果记录 | `docs/VERIFICATION_2026-10-27.md`，96 项后端测试；本机 0 条密文，结果 `inconclusive` |
| `65b041e`、`40d4acd` | R8 任务日志、队列只读快照及 CI 记录 | `docs/VERIFICATION_2026-10-26.md`，94 项后端测试 |
| `233e72f` | CI 中队列快照测试与领取顺序解耦 | Git diff 与对应 CI |
| `064b1b7` | 中文检索评测、基线与工时范围 | `docs/VERIFICATION_2026-10-16.md`，后端 62 项 |
| `6fce45f` | 分页、AI 摘要搜索和全库分类 | `docs/VERIFICATION_2026-10-15.md`，后端 52 项与前端检查 |
| `d3637fd` | 向量重建预检查、用户筛选与失败续跑 | `docs/VERIFICATION_2026-10-14.md` |
| `467c61e` | WebVTT 分钟时间戳修复 | 对应字幕测试与 Git diff |
| `8e03e73` | 可选本地 AI、索引安全更新和任务中断标记 | `docs/VERIFICATION_2026-10-12.md`、`docs/VERIFICATION_2026-10-13.md` |

早期 16/29/41 项测试和“未提交”描述是历史记录，不能覆盖最新事实。2026-10-21 的实现与验证见 [核查记录](docs/VERIFICATION_2026-10-21.md)。

## 10. 新聊天的第一轮工作

1. 确认是否能访问真实仓库；若只有 ChatGPT 项目镜像，`sources/` 只读，不在那里修改业务代码。
2. 读仓库 `AGENTS.md`、本文件、剩余计划和当前 Git；先保护任何后来出现的用户改动。
3. 用简短中文报告当前状态、下一项 R 编号和验收方法，再继续实现。
4. 预发布优先按剩余计划页首执行。确认 HTTPS 目标、邀请保护和共享存储后再进行真实账号联调。
5. 完成后运行适当检查，更新有日期证据和任务状态；若当前用户授权同步，再核对远端、提交和推送，不能 force push。
6. 不能访问仓库时，使用本文件和剩余计划恢复背景，但明确说明未检查代码，不虚构测试或部署成功。

需要用户参与的是账号开通、资源/费用选择、本人验证、真实计费确认及必要的私人素材授权；代码实现、模拟测试、公开样例、本地模型、文档和排障应继续自主推进。
