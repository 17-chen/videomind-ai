# 2026-12-02 统一运营检查接入预留容量

R8将只读预留观察下沉到reservation_monitoring服务，reservation_status继续保持原CLI和输出；check_operations新增checks.reservations，启用预留时检测活动预算后的阶段容量及媒体盘覆盖。容量不足attention，未知/初始化缺失/锁忙/坏登记/跨盘为unavailable，关闭时不读登记。没有迁移、依赖、服务配置或业务API变化，不创建/回收状态。

定向30项/Ruff通过，新增7项覆盖关闭兼容、物理余量正常但预留不足、释放后恢复、未初始化/损坏/忙锁拒绝、数据库失败下独立告警与跨盘覆盖拒绝。全量632项测试通过（94.34秒），三组PostgreSQL opt-in启用，Ruff与差异格式检查通过；仅已有LangGraph弃用警告。功能提交 `bd6944c` 已推送，[CI 46689466472](https://github.com/17-chen/videomind-ai/actions/runs/46689466472)前后端全部通过，包括前端构建、类型、Lint、Chromium生产界面验收和后端固定hash检索基线；前端未改，本机未重复构建。容量值部分使用稳定余量替身，文件锁/元数据真实；不代表生产压力或多主机验收。

前一临时检出已被系统清理，重新克隆/private/tmp/videomind-clean-20261202，基线88e1704；验证基线加本轮改动。原目录已有iCloud占位历史问题，不覆盖不可读文件或reset索引，本轮源码/文档另存原目录。未启用预留、重启API、启动Worker、调用模型或访问真实数据。生产持续监控、跨容器和长期负载仍待验收。
