# 队列与本地磁盘阈值检查

2026-11-27：队列快照改用只读一致事务、拒绝有效RLS过滤视图，新增租约完整性/未知状态告警；见 [核查](VERIFICATION_2026-11-27.md)。

2026-11-10：R8 基础监控子项。`python -m scripts.check_operations` 只读查询队列、目录元数据及文件系统余量，输出聚合 JSON 和退出码；没有恢复任务、删除文件、释放额度或修改数据库的功能。不读取文件正文、密钥密文或服务商配置，不调用模型。

## 运行

普通 Compose 环境：

```bash
docker compose exec -T backend python -m scripts.check_operations
```

当前独立云预览通过启动器加载私有 dotenv，裸 docker exec 不继承启动器写入的进程环境。API 和 Worker 应分别执行，不能假设它们拥有同一暂存磁盘：

```bash
docker --host unix:///Users/chenxin/.colima/default/docker.sock exec videomind-preview-api python -c 'from dotenv import load_dotenv; load_dotenv("/run/secrets/cloud.env", override=True); from scripts.check_operations import main; raise SystemExit(main([]))'
docker --host unix:///Users/chenxin/.colima/default/docker.sock exec videomind-preview-worker python -c 'from dotenv import load_dotenv; load_dotenv("/run/secrets/cloud.env", override=True); from scripts.check_operations import main; raise SystemExit(main([]))'
```

这些命令不输出 dotenv 内容。当前路径仅适用于本机预览；目标部署应通过受保护环境配置运行同一 Python 模块。

## 阈值与状态

| 参数 | 默认 | 触发条件 |
| --- | --- | --- |
| `--max-queued-seconds` | 300 | 有排队任务且最老等待时间严格超过该值 |
| `--max-expired-leases` | 0 | 运行中且租约已经过期的任务数严格超过该值 |
| `--max-failures-last-hour` | 0 | 最近一小时结束的失败任务数严格超过该值 |
| `--min-free-mb` | 当前 `MIN_MEDIA_FREE_SPACE_MB`，应用默认 1024 | 任一被检查本地文件系统的可用空间严格低于该值 |

MB=1024×1024 字节。允许非负整数；负数参数在读取前拒绝。最大值为 0 表示不容许正数，并非关闭检查。磁盘最小值为 0 不触发低余量告警，但仍要求能读取磁盘信息。按部署的正常等待时间、失败量和磁盘预算调整阈值，不把预览的 128 MiB 阈值当作生产建议。

| `status` | 退出码 | 含义 |
| --- | --- | --- |
| `ok` | 0 | 本次选定检查均可读取，且没有超阈值 |
| `attention` | 1 | 数据可读取，但至少一个阈值超限或队列完整性异常 |
| `unavailable` | 2 | 至少一项无法核对；即使其他项同时告警，也不能当作健康 |

`checks.queue` 包含已有队列聚合字段，`checks.local_disk` 包含检查的文件系统数量、读取错误数及最小可用字节。`alerts` 使用固定代码：`queue_wait_exceeded`、`expired_leases_exceeded`、`recent_failures_exceeded`、`invalid_running_leases_detected`、`unknown_task_status_detected`、`local_disk_free_below_minimum`。`unavailable` 使用 `queue_read_failed` 或 `local_disk_read_failed`，不返回异常原文、地址、路径或身份。`mutations_performed=false` 恒定。

队列新增 `invalid_running_leases`（running任务缺截止时间、缺worker或worker为空/只含空格）和 `unknown_status_tasks`（不属于queued/running/succeeded/failed/cancelled的任务）。任一计数为正直接attention，不由过期/失败阈值掩盖；不输出未知状态正文。租约截止时间等于检查时间时已计过期。

PostgreSQL在干净专用Session中使用READ ONLY REPEATABLE READ并固定pg_catalog/public搜索路径，所有队列计数来自同一数据库快照；有效RLS过滤或无权限返回unavailable，不把受限空结果判为健康。已有调用者未提交的新建/修改/删除会拒绝，避免自动flush。结束只rollback，不修改任务。SQLite用于隔离单元测试，不宣称提供相同的跨连接快照保证。

`task_queue_status`仍是原始快照命令，成功退出0不代表健康；异常改为固定脱敏JSON并退出2。需要阈值/完整性退出码时使用`check_operations`。

数据库不可读时仍检查磁盘；某目录不可读时保留其他成功检查及低空间告警。video/audio/transcript/note 配置目录按文件系统设备去重；尚未创建的目录检查最近存在的父目录，不创建目录。配置位置为普通文件、断开的符号链接、无法读取或没有任何可检查根时标记 unavailable。此命令只检查容量，不扫描目录下的业务文件。

## 处理与边界

- 排队过久或租约过期：先核对 Worker 状态和脱敏任务日志，结合 [队列记录](VERIFICATION_2026-10-26.md) 判断；命令不会重领、取消或重跑任务，尤其不能据此重试可能已计费的阶段。
- 近期失败：用请求/任务关联日志定位类型，修复配置或资源后再决定重试；已结束一小时以上的失败不触发此项，但总 failed 数仍保留在快照中。
- 2026-11-15 起，媒体下载与云转写的已识别外部错误只保存固定文案。转写认证、限流/额度、超时和连接错误按 SDK 类型区分；下载保留固定 Bilibili 412、容量与超时提示。不要为了诊断恢复原始异常正文或把签名链接、代理/Cookie 配置写入共享日志。已有历史任务错误不自动改写；本轮没有新增任务重试，SDK 自身既有重试行为不变。见 [核查](VERIFICATION_2026-11-15.md)。
- 低余量：结合 [磁盘只读对账](STORAGE_MONITORING.md) 和 [临时空间边界](TEMPORARY_STORAGE.md) 核对，不凭文件年龄、数量或本次告警直接清理。
- unavailable：按数据库/文件系统检查状态排查；不能把读取失败当成空队列或充足空间，也不能自动切换到其他用户密钥或更宽松的数据源。

当前只是按需运行的检查入口，未接生产调度、通知、日志汇聚或告警去重。没有向外部监控服务发送数据。后续可由部署监控读取退出码和固定 JSON 代码；这不代表本轮已配置持续监控。

队列与磁盘不是同一时刻的原子快照，不保证未来的磁盘余量；不包含全局空间预留、远端对象配额、数据库磁盘、模型缓存、API/Auth 可用性、模型质量或 Worker 活性证明。路径检查只查询配置目标的文件系统，不提供并发路径替换的原子安全保证，不能据此扩展为删除器。云预览 API/Worker 各有独立 tmpfs，必须分别运行，容器视图不能代替宿主机监控。

## 预留容量集成（2026-12-02）

`checks.reservations`复用reservation_status的只读观察。MEDIA_RESERVATION_DIR为空时disabled，不读取登记目录；启用时核对全部已成功检查的媒体文件系统与登记目录同盘，不会用一个登记目录声称覆盖其他磁盘。未初始化、锁忙、坏记录、文件并发消失或设备不匹配，整体unavailable并给出reservation_read_failed，保留其他队列/磁盘检查结果。

观察成功但maximum_stage_fits=false时返回attention和reservation_capacity_below_stage，即使实际磁盘free仍高于普通低空间阈值，也能识别活动预留造成的容量不足。容量需求使用实际准入配置MAX_MEDIA_STAGE_MB + MIN_MEDIA_FREE_SPACE_MB，不受CLI --min-free-mb覆盖；后者仍只用于物理余量告警。原始reservation_status的退出0仅代表观察成功，统一健康退出码由check_operations提供。

观察使用短暂非阻塞排他锁，不创建/回收登记，不调用模型、数据库修复或改变配置。磁盘与预算仍非整个主机的原子快照，观察成功不保证下一次准入成功；多主机、网络盘和未接入写者仍有原边界。见 [核查](VERIFICATION_2026-12-02.md)。
