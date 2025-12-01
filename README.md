# CCLI - 命令行证券工具

CCLI (Command-Line Capital Interface) 是一个现代化的命令行工具，旨在为量化投资者和技术爱好者提供一个高效、快速的证券信息和交易接口。

项目采用**工作区 (Workspace)** 的设计，将用户的配置、数据与工具本身完全分离。用户可以在不同的目录中初始化多个独立的工作区，用于管理不同的投资策略或账户组合。

有关详细的架构设计，请参阅 [`docs/index.md`](./docs/index.md) 中的设计文档。

## 核心功能

- **多资产支持**: 同时支持 `A股` 和 `加密货币`。
- **多提供商框架**: 可为不同数据类别（行情、基本面）配置不同提供商，并支持命令行动态切换。
- **账户管理**: 查看已配置的交易账户的资产、持仓和订单。
- **数据查询**: 获取实时价格、历史K线、公司信息、财务数据和新闻。
- **量化分析**:
    - 计算内置的趋势持续性因子 (`c1`, `c2`) 及其历史走势。
    - 支持用户添加自定义的量化模型。
- **智能功能**:
    - **数据库缓存**: 自动缓存网络数据，提升重复查询速度。
    - **代码标准化**: 自动识别并转换 `600000` -> `sh.600000` 等代码格式。
    - **自动补全**: 支持 `Tab` 补全自选列表中的代码。

---

## 快速开始

#### 1. 安装

```bash
# 1. (可选) 创建并激活虚拟环境
python -m venv .venv
source .venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 以可编辑模式安装 ccli
pip install -e .
```
安装后，`ccli` 命令将在您的终端中全局可用。

#### 2. 初始化工作区

```bash
# 在您的项目目录下
ccli init
# --> ✅ Workspace initialized at ./my-project/.ccli.
```

#### 3. 配置 `config.yml`

编辑新生成的 `.ccli/config.yml` 文件，填入您的个人信息。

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
  - name: my_okx_account
    platform: okx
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
quant_models: []
network:
  # proxy: "http://127.0.0.1:20171"
```

#### 4. 使用命令

```bash
# 刷新代码列表缓存 (初次使用时建议运行)
ccli stock refresh-codes
ccli crypto refresh-ids

# 添加自选
ccli stock add 600000
ccli crypto add btc

# 查看列表 (包含价格、涨跌幅、名称、市值等)
ccli stock list
ccli crypto list

# 查询行情 (可使用 --provider 切换数据源)
ccli stock history 600000 --provider tushare

# 查询账户信息
ccli account positions my_okx_account

# 进行量化分析
ccli quant factors btc-usdt
```
---

## 命令参考

<details>
<summary><b><code>ccli init</code> & <code>ccli clean</code></b>: 工作区管理</summary>
</details>
<details>
<summary><b><code>ccli provider</code></b>: 数据提供商</summary>
<ul>
    <li><code>list [SEC_TYPE] [CAT]</code>: 显示已配置的数据提供商。</li>
</ul>
</details>
<details>
<summary><b><code>ccli account</code></b>: 交易账户</summary>
<ul>
    <li><code>list</code>: 列出所有交易账户。</li>
    <li><code>summary &lt;NAME&gt;</code>: 显示账户资产摘要。</li>
    <li><code>positions &lt;NAME&gt;</code>: 显示账户持仓。</li>
    <li><code>orders &lt;NAME&gt;</code>: 显示账户挂单。</li>
</ul>
</details>
<details>
<summary><b><code>ccli stock</code></b>: A股</summary>
<ul>
    <li><code>price &lt;TICKER&gt;</code>: 获取价格。</li>
    <li><code>quote &lt;TICKER&gt;</code>: 获取详细报价。</li>
    <li><code>history &lt;TICKER&gt;</code>: 获取历史K线。</li>
    <li><code>info &lt;TICKER&gt;</code>: 获取公司信息。</li>
    <li><code>financials &lt;TICKER&gt;</code>: 获取财务报表。</li>
    <li><code>news &lt;TICKER&gt;</code>: 获取新闻。</li>
    <li><code>add &lt;TICKER&gt;</code>: 添加自选。</li>
    <li><code>remove &lt;TICKER&gt;</code>: 移除自选。</li>
    <li><code>list [--no-quant]</code>: 显示自选列表。</li>
</ul>
</details>
<details>
<summary><b><code>ccli crypto</code></b>: 加密货币</summary>
<ul>
    <li><code>price &lt;SYMBOL&gt;</code>: 获取价格。</li>
    <li><code>quote &lt;SYMBOL&gt;</code>: 获取详细报价。</li>
    <li><code>history &lt;SYMBOL&gt;</code>: 获取历史K线。</li>
    <li><code>add &lt;SYMBOL...&gt;</code>: 添加自选，并预缓存最近500条历史数据。</li>
    <li><code>remove &lt;SYMBOL...&gt;</code>: 移除自选。</li>
    <li><code>list</code>: 显示自选列表，包含根据缓存数据计算的RSI和变化率。</li>
    <li><code>discover</code>: 按市值发现币种。</li>
    <li><code>screen</code>: 按多重条件筛选币种。</li>
    <li><code>refresh-ids</code>: 刷新币种ID缓存。</li>
</ul>
</details>
<details>
<summary><b><code>ccli quant</code></b>: 量化分析</summary>
<ul>
    <li><code>factors &lt;SYMBOL&gt;</code>: 计算内置因子 (c1, c2)。</li>
    <li><code>history-factor &lt;FACTOR&gt; &lt;SYMBOL&gt;</code>: 查看因子的历史走势。</li>
    <li><code>list</code>: 列出自定义模型和内置因子。</li>
    <li><code>add &lt;TYPE&gt; &lt;NAME&gt;</code>: 添加自定义模型。</li>
    <li><code>remove &lt;NAME&gt;</code>: 移除自定义模型。</li>
</ul>
</details>

*所有数据获取命令均支持 `--provider <NAME>` 选项来动态切换数据源。*

