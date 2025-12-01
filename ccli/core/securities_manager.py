from pathlib import Path
import json
from dataclasses import dataclass, field

@dataclass
class Securities:
    stock_watchlist: set[str] = field(default_factory=set)
    crypto_watchlist: set[str] = field(default_factory=set)

    @classmethod
    def load(cls, path: Path):
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return cls(
                    stock_watchlist=set(data.get('stock_watchlist', [])),
                    crypto_watchlist=set(data.get('crypto_watchlist', []))
                )
        return cls()

    def save(self, path: Path):
        data = {
            "stock_watchlist": sorted(list(self.stock_watchlist)),
            "crypto_watchlist": sorted(list(self.crypto_watchlist))
        }
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
