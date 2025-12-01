# 2. 总体架构 (Overall Architecture)

## 设计原则 (Design Principles)

- **提供者模式 (Provider Pattern)**: 为支持多平台（券商、交易所），系统定义一个标准的 `Provider` 接口，然后为每个平台创建具体实现。
- **分层与解耦 (Layering & Decoupling)**: 系统划分为表现层 (CLI)、核心逻辑层 (Managers)、提供者层 (Providers)、数据/服务层 (API)。
- **配置与状态分离 (Separation of Config & State)**: 工具本身无状态，所有状态都保存在用户的工作区中。

## 通用系统工作流程 (Generic System Workflow)

大多数通用命令（如 `price`, `quote`）遵循一个简单的“旁路缓存” (Cache-Aside) 模式。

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

*注意：加密货币的技术分析功能采用了一种不同的[预缓存策略](./05-crypto-caching.md)。*

## 文件结构 (File Structure)

```
ccli/
├── cli/              # 表现层 (Click Commands)
│   ├── __init__.py
│   ├── main.py
│   ├── utils.py        # 命令行工具函数
│   └── commands/
│       └── ...
├── core/             # 核心逻辑层
│   ├── factors.py      # 因子计算逻辑
│   ├── retry.py        # 重试装饰器
│   └── providers/
│       ├── interface.py  # Provider 统一接口
│       ├── factory.py    # Provider 工厂
│       └── ...
├── db/               # 数据库管理
│   ├── cache_manager.py # 缓存读写逻辑
│   └── schema.py
├── config/           # 应用默认配置
│   └── default_settings.py
├── workspace/        # 工作区管理
│   └── manager.py
└── ...
```
