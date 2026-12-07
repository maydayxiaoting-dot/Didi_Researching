# Didi_Researching 工作区规则

## GitHub 同步（常驻授权）

- 仓库：`https://github.com/maydayxiaoting-dot/Didi_Researching`（私有），分支 `main`，本地路径 `/Users/didid/ITEM_Didi/Didi_item_cursor/Didi_Researching`。
- 用户已授权：本仓库每天上传一次；出现大改动时额外上传一次。该授权只覆盖本仓库，不覆盖其它仓库、分支或远程。
- 同步入口只用 `scripts/sync-to-github.sh [--reason "<原因>"]`，不要手写 `git push`。
- 每日同步由本机 launchd 任务 `com.didi.researching-sync` 每天 22:00 执行，agent 不需要重复执行。

### 大改动的判定（满足任一条，任务完成后立即同步）

- 本次任务变更或新增 10 个及以上文件。
- 新增或重写一份完整交付物：文档、原型、脚本、调研稿、验收报告。
- 调整目录结构、规则文件或自动化脚本。

同步命令：`scripts/sync-to-github.sh --reason "major: <一句话说明>"`。任务进行中不上传半成品，任务完成后再上传。

### 边界

- 禁止 `--force`、改写历史、`reset --hard`、删除远程分支。
- 脚本中止（超过 90 MB 的文件、检测到疑似密钥）时，不得绕过，须向用户报告原因并等待处理。
- 不提交密码、令牌、完整连接串、客户个人信息。`.venv/` 等可再生目录已在 `.gitignore`。
- 仓库保持私有，不添加协作者。
