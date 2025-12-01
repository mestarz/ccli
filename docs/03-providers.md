# 3. 提供商实现细节 (Provider Implementation)

1.  **接口分离**: 建议将 `ProviderInterface` 拆分为 `MarketDataProvider`, `FundamentalsDataProvider` 等更专注的接口。
2.  **SDK优先**: 优先使用官方 SDK (如 `python-okx`, `baostock`)。对于无 SDK 的服务 (如 `sina`)，则进行网页抓取。
3.  **重试机制**: 所有外部 API 请求都应包含自动重试逻辑。
4.  **代码标准化**: CLI 层负责将用户输入 (`600000`) 标准化为内部格式 (`sh.600000`)，而各 Provider 负责将内部格式转换为各自 API 所需的格式。
