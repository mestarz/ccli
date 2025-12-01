# CCLI 设计文档 (CCLI Design Documents)

本文档库包含了 CCLI (Command-Line Capital Interface) 的核心架构、设计原则和实现细节。

## 目录 (Table of Contents)

1.  **[工作区 (Workspace)](./01-workspace.md)**
    - 深入理解 CCLI 的工作区概念，以及 `.ccli` 目录的结构和作用。

2.  **[总体架构 (Overall Architecture)](./02-architecture.md)**
    - 了解系统的核心设计原则、分层结构和通用数据工作流。

3.  **[提供商框架 (Provider Framework)](./03-providers.md)**
    - 探索如何通过提供商模式接入不同的数据源和交易平台。

4.  **[配置系统 (Configuration System)](./04-configuration.md)**
    - `config.yml` 文件的详细解读，包含所有可用选项的说明。

5.  **[加密货币缓存策略 (Crypto Caching Strategy)](./05-crypto-caching.md)**
    - 专门介绍为加密货币技术分析设计的预缓存机制。
