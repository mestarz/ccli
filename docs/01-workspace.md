# 1. 工作区 (The Workspace)

CCLI 采用类似 `git` 的“工作区”模式。用户在某个目录下运行 `ccli init` 后，会在此处创建一个 `.ccli` 子目录。这个目录包含了与该工作区相关的所有状态（配置、缓存、数据），使得在多个项目或策略之间切换变得轻而易举。

- **`.ccli/config.yml`**: YAML 格式的用户配置文件。
- **`.ccli/cache.db`**: SQLite 数据库，用于缓存网络数据。
- **`.ccli/securities.json`**: 用户的自选股/币列表。
