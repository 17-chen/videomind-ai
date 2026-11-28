# 2026-11-28 主动挂载探测

## 实现

R8新增显式probe_temporary_reservations CLI，在已存在目标下仅新建私有随机区域，以真实Python进程验证跨进程预算可见、持有者SIGKILL回收、子进程继承保留和正常释放恢复。保留原有文件和服务配置；只清理本次预期条目，不递归删除，清理异常显式失败。无依赖/迁移或业务API变化。见 [操作与边界](RESERVATION_MOUNT_PROBE.md)。

## 检查

- 55项定向测试/Ruff通过（6.23秒）；GitHub基线加本轮改动的 `python -m pytest -q` 全量613项通过（93.28秒），三组PostgreSQL opt-in全部启用。`ruff check app tests scripts` 通过；仅已有LangGraph弃用警告。
- 新增15项覆盖真实完整流程、原有文件内容/mtime/配置保留、不安全根与祖先符号链接/父路径拒绝、参数和缺锁能力不回退、协议/超时的进程停止、部分初始化清理、未知条目保留及CLI脱敏。
- 现有videomind-preview-api的实际/app/storage（512MiB tmpfs）实测四项passed、cleanup_complete=true、configuration_changed=false。采用白名单源码私有副本，不加载业务dotenv；只在该盘上创建并清理本次维护源码和探测区域，未替换运行源码或重启API。
- 前端未改，本机未重复构建；功能提交 `22dea17` 的 [CI 46161787795](https://github.com/17-chen/videomind-ai/actions/runs/46161787795) 前后端全部通过，含pytest/Ruff/固定hash检索、前端单元/build/typecheck/lint及Chromium生产界面合成验收。

## 边界

原目录仍有50个已跟踪iCloud dataless文件，未覆盖、reset或强行改索引。复用可读临时Git检出/private/tmp/videomind-clean-20261127，先核对远端无并行更新；验证对象是远端基线加本轮明确改动。本轮源码/文档另保存到原目录，Git历史仍待恢复后安全合入，见此前工作区恢复记录。

实际API挂载使用真实磁盘余量及真实锁/进程，未模拟free，但预留仅1字节、子进程最低余量为0；通过不等于默认2GiB阶段上限或生产阈值可满足，也不是磁盘写满/硬配额/长期负载测试。仅本API命名空间，停止的Worker未启动，独立容器/主机/目标部署仍待验收。

没有访问用户视频正文/密钥/备份、连接业务数据库、调用模型或重跑任务。预留仍默认关闭，生产监控/真实双账号与完整恢复未验收。原outputs/、backend/:memory:.ses未读取或清理。
