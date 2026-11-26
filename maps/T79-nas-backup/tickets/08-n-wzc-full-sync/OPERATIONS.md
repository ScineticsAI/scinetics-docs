# N 用户全量滚动同步

后台入口为 `full_sync.py serve`，用户服务 `scinetics-n-wzc-full-sync.service`；12小时只读盘点为 `scinetics-n-wzc-full-sync-inventory.timer`，UTC 00:00/12:00触发。固定回执在 `scratch/infra/t79-08-full-sync/report.json`、`report.md`，实时队列在 `progress.json` 和 `cycles/<cycle>/*/status.json`。正常检查不调用模型，新异常定向原 driver UUID `01a1ffa7-6631-77e3-9a03-977f927a5f5a`，投递记录为 `alert.json`。

源只枚举 N `/nas/nas1..8/users/wzc`，含隐藏项、空目录与链接本身，不跟随目录链接。原50项登记源和已完成26份精确目录交给原队列，见 `delegated-sources.json`；原服务及代码不变。私人目标是 h01 `/root/nfsdata/users/wzc/rolling-n-pool-t79-08/nasN/users/wzc/...`，私有根0700；不进入团队目录。`COPIED_ROLLING` 表示该遍历计划已复制，不是冻结一致快照。

单进程 flock，systemd限制1 CPU、2GiB内存、Nice=19、idle IO；rsync限8MiB/s。普通文件按计划512MiB/10000项批次，使用rsync默认临时替换与partial-dir续传，不用append更新可变源。大文件按512MiB分段；复制前后比源size/mtime_ns，不一致不组装；在私有目标组装并原子替换。每批/组装前检查NAS至少保留10TiB，预留双份文件及一个分段的峰值。源大小在活写期间仍可能变化，结果一律rolling。

大文件本地缓存独占 `/tmp/t79-08-private-segments`；目标内部控制记录保留纳秒源stat，因为NAS观测只保留秒级mtime。完成标记先写再清分段；重启恢复，以及跨cycle同size/mtime跳过均已用真实NAS小分段验证。该验证不扫描内容hash。

一个cycle结束后等待12小时再增量遍历；错误逐目录记录并继续其他目录。不可达卷和超过扫描时限的目录写缺项，不能据缺项声明全量完成。nas1无用户目录，nas5/nas6当前15秒入口探测超时。源du最多30秒、df最多12秒，4路有界只读盘点，不因某卷阻塞其他卷。已复制目标不删除已消失的源文件；这是保留旧文件的滚动备份。

恢复只需启动同一用户服务；不要删除 `cycles/`、批次done或目标内部控制记录。首次运行曾因完善恢复逻辑仅重启本票新服务，旧 `scinetics-nas-n-backup.service` PID2652104始终保留。未执行commit/push。

nas5/nas6 已由 `held-volumes.json` 标记等待 STORAGE：discover、df、du 均跳过，盘点只保留已知缺项，不重复探测或因该已知等待唤醒。RESOURCE跨节点原件在 `nas56-pool-probe.json`。STORAGE确认恢复后，由driver删除对应卷等待标记，下一轮重发现才恢复访问；不能仅因12小时到期解除。
