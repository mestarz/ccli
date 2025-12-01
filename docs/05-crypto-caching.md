# 5. 加密货币缓存策略 (Crypto Caching Strategy)

与通用命令的按需缓存不同，加密货币的技术分析功能（如 `ccli crypto list`）采用了一种**预缓存 (Pre-caching)** 策略，以保证分析的速度和数据一致性。

- **写操作 (`ccli crypto add`)**: 当用户添加一个新的加密货币到自选列表时，系统会**主动**、**一次性**地获取该币种大量的历史数据（例如，500条1d和4h的K线）并存入 `cache.db`。这个过程确保了后续分析有充足的数据基础。
- **读操作 (`ccli crypto list`)**: 当用户列出加密货币列表时，该命令**只从本地缓存 (`cache.db`) 读取历史数据**来计算RSI等技术指标。它仅通过网络获取实时的价格信息。这种设计使得 `list` 命令的响应速度极快，并且不受网络波动影响。

## 工作流程图 (Workflow Diagram)

```plantuml
@startuml
!theme vibrant

actor User

box "CCLI System"
    participant "CLI: `crypto add`" as Add
    participant "CLI: `crypto list`" as List
    participant "Provider" as Provider
    database "Cache (kline table)" as Cache
    participant "External API" as API
end


group Pre-Caching on 'add'
    User -> Add: `ccli crypto add btc`
    Add -> Provider: 1. `get_historical_data(limit=500)`
    Provider -> API: 2. Fetch 500 candles
    API -->> Provider: 
    Provider -> Cache: 3. Save 500 candles
    Cache -->> Add: 
    Add -> User: ✅ Added & Cached
end

group Real-time Calculation on 'list'
    User -> List: `ccli crypto list`
    List -> Cache: 4. Read k-lines from cache
    Cache -->> List: 
    List -> List: 5. Calculate RSI & 4h Change
    List -> User: 6. Display Table
end

@enduml
```
