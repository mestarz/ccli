# This file will contain the default application settings.
DEFAULT_CONFIG = {
    # 1. Data Sources: Where to get market data from.
    "data_sources": {
        "ashare": {
            "market": {
                "default": "baostock",
                "available": ["baostock"]
            },
            "fundamentals": {
                "default": "sina",
                "available": ["sina"]
            },
            "news": {
                "default": "sina",
                "available": ["sina"]
            }
        },
        "crypto": {
            "market": {
                "default": "okx",
                "available": ["okx"]
            },
            "fundamentals": {
                "default": "coingecko",
                "available": ["coingecko"]
            }
        },
    },

    # 2. Trading Venues: Where to send trade orders to.
    "trading_venues": [],

    # 3. Credentials: A unified place for all credentials.
    #    Only credentials for pre-configured providers are added as empty dicts.
    "credentials": {
        "baostock": {},
        "sina": {},
        "okx": {
            "flag": "0" # "0" for live, "1" for demo
        },
        "coingecko": {}
    },

    # 4. Quant Models
    "quant_models": [],

    # 5. Network Configuration (Optional)
    "network": {
        "proxy": None
    }
}
