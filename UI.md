# CCLI - UI/UX 设计文档

本文档定义了 CCLI (Command-Line Capital Interface) 的用户界面 (UI) 和用户体验 (UX) 设计规范，旨在确保所有命令的交互和显示都保持一致、清晰和高效。

## 1. 核心设计原则

- **一致性**: 相似的操作应有相似的命令结构和选项。
- **清晰性**: 输出信息应易于理解，表格数据需对齐，错误消息需明确。
- **可发现性**: 每个命令都必须提供详细的 `--help` 输出。
- **安全性**: 对所有有风险的操作（如交易、删除）必须有交互式确认。
- **响应式**: 对耗时操作应提供即时的加载反馈。

## 2. 通用 UI 元素

- **成功提示**: `✅` 和绿色文字。
- **错误提示**: `❌` 和红色文字。
- **加载提示**: `⠹` 形式的 spinner 动画。
- **表格数据**: 使用 `tabulate` 库的 `grid` 风格。

## 3. 命令交互与显示逻辑

本章节定义了所有核心命令的具体交互行为和输出格式。

### `ccli init` & `ccli clean`
- `init`: 初始化工作区。
- `clean`: 清理工作区（有安全确认）。

### `ccli provider` (数据提供商)
- `list [TYPE] [CAT]`: 显示已配置的数据提供商信息。

### `ccli account` (交易账户)
- `list`: 列出所有交易账户。
- `summary <NAME>`: 显示账户资产摘要。
- `positions <NAME>`: 显示账户持仓。
- `orders <NAME>`: 显示账户挂单。

### `ccli stock` (A股)
*代码会自动标准化 (e.g., `600000` -> `sh.600000`)。自选股支持Tab补全。*
- `price <TICKER>`: 显示价格。
- `quote <TICKER>`: 显示详细报价。
- `history <TICKER>`: 显示历史K线。
- `info <TICKER>`: 显示公司信息。
- `financials <TICKER>`: 显示财务报表。
- `news <TICKER>`: 显示相关新闻。
- `add <TICKER>`: 添加自选（带验证）。
- `remove <TICKER>`: 移除自选。
- `list [--no-quant]`: 显示自选列表（含名称、价格、涨跌幅、市值及量化因子）。
- `refresh-codes`: 刷新股票代码缓存。

### `ccli crypto` (加密货币)
*代码会自动标准化 (e.g., `btc` -> `BTC-USDT`)。自选币支持Tab补全。*
- `price <SYMBOL>`: 显示价格。
- `quote <SYMBOL>`: 显示详细报价。
- `history <SYMBOL>`: 显示历史K线。
- `add <SYMBOL...>`: 添加自选，并触发历史数据后台缓存。
- `remove <SYMBOL...>`: 移除自选。
- `list`: 显示自选列表（含价格、实时变化率及根据缓存计算的RSI）。
- `refresh-ids`: 刷新币种ID缓存。
- `discover`: 按市值发现币种。

#### `ccli crypto list`
- **交互**: `ccli crypto list`
- **显示**:
  - `⠹ 正在从缓存计算指标...`
  - 加载结束后，以表格形式展示结果（按市值降序排列）：
  ```
+----------+----------------+-------------+--------------+-------------+--------------+
| Symbol   | Price          | 1d Change   |   1d RSI(14) | 4h Change   |   4h RSI(14) |
+==========+================+=============+==============+=============+==============+
| BTC-USDT | 86070.9000 USD | -5.32%      |         42.4 | -4.75%      |        28.03 |
+----------+----------------+-------------+--------------+-------------+--------------+
  ```

#### `ccli crypto screen`
- **交互**: 
  - `ccli crypto screen --mktcap-max 50M --vol-min 1M`
  - 如果不带任何参数运行，将显示帮助信息。
- **显示**:
  - `⠹ 正在扫描市场以筛选币种...`
  - 加载结束后，以表格形式展示结果（默认按交易量降序排列）：

### `ccli quant` (量化分析)
- `factors <SYMBOL>`: 计算内置因子 (`c1`, `c2`)。
- `history-factor <FACTOR> <SYMBOL>`: 查看因子的历史走势。
- `list`: 显示自定义模型和内置因子。
- `add <TYPE> <NAME>`: 添加自定义模型。
- `remove <NAME>`: 移除自定义模型。

### `ccli trade` (交易 - 规划中)
- `buy <SYMBOL> --account <NAME> ...`: 买入指令（带安全确认）。
- `sell <SYMBOL> --account <NAME> ...`: 卖出指令（带安全确认）。

