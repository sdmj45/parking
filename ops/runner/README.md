# 自托管运行器（Oracle Always Free）

目的：仓库改成私有后，每天的数据流水线（约 1,700 分钟/月）和 CI、部署都不占 GitHub 免费的 2,000 分钟。

## 切换开关

所有工作流的 `runs-on` 读仓库变量 `RUNNER_LABELS`：

- 没设（默认）：`ubuntu-latest`，GitHub 托管机器，和以前完全一样。
- 设为 `["self-hosted","linux","ARM64"]`：全部跑在自托管机器上。
- 回退：删除这个变量即可。

`pipeline-watchdog.yml` 永远跑在 GitHub 托管机器上：每日流水线超过 36 小时没成功就开 issue。

**仓库公开期间不要设 `RUNNER_LABELS`**：公开仓库的 PR 代码会在你的机器上运行。先改私有，再切换。

## 一次性安装

1. Oracle Cloud：Ampere A1，4 OCPU / 24 GB，Ubuntu 24.04，启动盘 100–150 GB，只开 SSH（22 端口）。运行器只向外连 GitHub，不需要开放其他端口。
2. 本地取注册 token：`gh api -X POST repos/sdmj45/parking/actions/runners/registration-token --jq .token`
3. 拷贝并运行：`scp ops/runner/setup.sh ubuntu@<IP>:` 然后 `ssh ubuntu@<IP> ./setup.sh sdmj45/parking <token>`
4. 确认在线：`gh api repos/sdmj45/parking/actions/runners --jq '.runners[]|.name+" "+.status'`
5. 仓库改私有：`gh repo edit sdmj45/parking --visibility private --accept-visibility-change-consequences`
6. 切换：`gh variable set RUNNER_LABELS -R sdmj45/parking --body '["self-hosted","linux","ARM64"]'`
7. 手动跑一次 Update OSM parking（首次会完整下载全法 PBF，约 1 小时，之后常驻在 `~/osm-cache`，每天只下增量）和 Parking rules pipeline，确认成功。

## 注意

- 运行器用户 `actions` 可以免密执行 apt（工作流要装软件），等同于机器上的 root：这台机器只用来跑 Actions，不放别的东西。
- 一个运行器同一时间只跑一个任务；排队的任务会等。需要并行时可再装一个（换 runner-name）。
- 其他私有仓库（如 wcnear）也可以在同一台机器上各装一个运行器，用同样的变量开关。
- 机器被 Oracle 回收或宕机：watchdog 会开 issue；临时回退就删掉 `RUNNER_LABELS`（会开始消耗 GitHub 分钟）。
