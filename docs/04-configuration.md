# 4. 配置系统 (Configuration System)

所有配置均在工作区根目录的 `.ccli/config.yml` 中定义，其核心模块如下：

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

## 完整配置示例 (`config.yml`)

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
