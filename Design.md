# 架构设计与核心思想 (Architecture & Design)

## 1. 工作区 (The Workspace)

CCLI 采用类似 `git` 的“工作区”模式。用户在某个目录下运行 `ccli init` 后，会在此处创建一个 `.ccli` 子目录。这个目录包含了与该工作区相关的所有状态（配置、缓存、数据），使得在多个项目或策略之间切换变得轻而易举。

- **`.ccli/config.yml`**: YAML 格式的用户配置文件。
- **`.ccli/cache.db`**: SQLite 数据库，用于缓存网络数据。
- **`.ccli/securities.json`**: 用户的自选股/币列表。

## 2. 设计原则

- **提供者模式 (Provider Pattern)**: 为支持多平台（券商、交易所），系统定义一个标准的 `Provider` 接口，然后为每个平台创建具体实现。
- **分层与解耦 (Layering & Decoupling)**: 系统划分为表现层 (CLI)、核心逻辑层 (Managers)、提供者层 (Providers)、数据/服务层 (API)。
- **配置与状态分离 (Separation of Config & State)**: 工具本身无状态，所有状态都保存在用户的工作区中。

## 3. 系统工作流程

```plantuml
@startuml
!theme vibrant
actor User
participant "CLI (表现层)" as CLI
participant "Workspace (工作区)" as Workspace
participant "Provider (提供者)" as Provider
database "Cache (缓存)" as Cache
participant "External API" as API
User -> CLI: 执行命令 (e.g., `ccli stock price 600000`)
CLI -> Workspace: 1. 加载工作区和配置
CLI -> Cache: 2. 检查缓存
alt 缓存命中
    Cache -->> CLI: 返回缓存数据
else 缓存未命中
    CLI -> Provider: 3. (根据配置)获取提供商
    Provider -> API: 4. 请求真实数据
    API -->> Provider: 返回数据
    Provider -> Cache: 5. 将数据存入缓存
    Provider -->> CLI: 返回数据
end
CLI -> User: 6. 显示结果
@enduml
```

## 4. 文件结构

```
ccli/
├── cli/              # 表现层 (Click Commands)
│   ├── __init__.py
│   ├── main.py
│   ├── utils.py        # 命令行工具函数 (e.g., symbol normalization)
│   └── commands/
│       ├── account.py
│       ├── crypto.py
│       ├── provider.py
│       ├── quant.py
│       └── stock.py
├── core/             # 核心逻辑层
│   ├── __init__.py
│   ├── factors.py      # 因子计算逻辑
│   ├── retry.py        # 重试装饰器
│   └── providers/
│       ├── __init__.py
│       ├── interface.py  # Provider 统一接口
│       ├── factory.py    # Provider 工厂
│       ├── baostock.py
│       ├── coingecko.py
│       ├── okx.py
│       └── sina.py
├── db/               # 数据库管理
│   ├── __init__.py
│   ├── cache_manager.py # 缓存读写逻辑
│   ├── connection.py
│   └── schema.py
├── config/           # 应用默认配置
│   └── default_settings.py
├── workspace/        # 工作区管理
│   └── manager.py
└── ...
```

## 5. 配置设计 (Configuration Design)

所有配置均在 `.ccli/config.yml` 中定义，其核心模块如下：

1.  **`data_sources` (数据源)**:
    -   **结构**: 采用 `资产类型 -> 数据类别 -> {default, available}` 的分层结构。
    -   **目的**: 允许为同一资产下的不同数据类别（行情、基本面、新闻）配置不同的提供商，并支持备选。
    -   **命令行交互**: 数据获取指令（如 `price`）可通过 `--provider <NAME>` 选项动态选择 `available` 列表中的提供商。

2.  **`trading_venues` (交易平台)**:
    -   **作用**: 定义用户用于执行交易的实际账户列表。

3.  **`credentials` (凭证)**:
    -   **作用**: 统一存放所有 `available` 提供商所需的认证信息。

4.  **`network` (网络配置)**:
    -   **作用**: 可选配置，用于为所有外部网络请求设置全局 HTTP/HTTPS 代理。

#### **完整配置示例 (`config.yml`)**

```yaml
# .ccli/config.yml
data_sources:
  ashare:
    market:
      default: baostock
      available: [baostock, tushare]
    fundamentals:
      default: sina
      available: [sina]
    news:
      default: sina
      available: [sina]
  crypto:
    market:
      default: okx
      available: [okx, binance]
    fundamentals:
      default: coingecko
      available: [coingecko]
trading_venues:
  - name: my_crypto_account
    platform: okx
  - name: my_stock_account
    platform: huatai
credentials:
  baostock: {}
  tushare:
    token: "YOUR_TUSHARE_TOKEN"
  sina: {}
  coingecko: {}
  okx:
    api_key: "YOUR_OKX_APIKEY"
    secret_key: "YOUR_OKX_SECRETKEY"
    passphrase: "YOUR_OKX_PASSPHRASE"
    flag: "0" # "0" for live, "1" for demo
  binance:
    api_key: "YOUR_BINANCE_API_KEY"
    secret_key: "YOUR_BINANCE_SECRET_KEY"
  huatai:
    account_id: "YOUR_HUATAI_ACCOUNT_ID"
    trade_password: "YOUR_HUATAI_TRADE_PASSWORD"
quant_models:
  - name: my_ma_cross
    type: ma_crossover
    scene: all
    params:
      fast_period: 10
      slow_period: 30
network:
  # proxy: "http://127.0.0.1:20171"
```

## 6. 提供商实现细节 (Provider Implementation)

1.  **接口分离**: 建议将 `ProviderInterface` 拆分为 `MarketDataProvider`, `FundamentalsDataProvider` 等更专注的接口。
2.  **SDK优先**: 优先使用官方 SDK (如 `python-okx`, `baostock`)。对于无 SDK 的服务 (如 `sina`)，则进行网页抓取。
3.  **重试机制**: 所有外部 API 请求都应包含自动重试逻辑。
4.  **代码标准化**: CLI 层负责将用户输入 (`600000`) 标准化为内部格式 (`sh.600000`)，而各 Provider 负责将内部格式转换为各自 API 所需的格式。
