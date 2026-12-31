import asyncio
import json
import time
from typing import Any, Callable, Dict, List, Optional

import websockets

PUMPPORTAL_WS = "wss://pumpportal.fun/api/data"
SOL_USD_EST = 185.0  # Approximate SOL/USD for display


class PumpFunLiveFeed:
    """
    Connects to the public PumpPortal WebSocket (wss://pumpportal.fun/api/data)
    to stream REAL live Pump.fun Solana token launches and live token trades.
    Zero API key required. Automatically reconnects and falls back cleanly if offline.
    """

    def __init__(self, on_event: Callable[[str, Dict[str, Any]], None]) -> None:
        self.on_event = on_event
        self.connected = False
        self.active_mint: Optional[str] = None
        self.recent_launches: List[Dict[str, Any]] = []
        self._ws: Optional[Any] = None
        self._switch_queue: asyncio.Queue = asyncio.Queue()

    async def request_switch_mint(self, mint: str) -> None:
        await self._switch_queue.put(mint)

    async def _subscribe_token_trades(self, ws: Any, mint: str) -> None:
        if self.active_mint and self.active_mint != mint:
            try:
                await ws.send(json.dumps({"method": "unsubscribeTokenTrade", "keys": [self.active_mint]}))
            except Exception:
                pass
        self.active_mint = mint
        try:
            await ws.send(json.dumps({"method": "subscribeTokenTrade", "keys": [mint]}))
        except Exception:
            pass

    async def run_forever(self) -> None:
        while True:
            try:
                async with websockets.connect(PUMPPORTAL_WS, ping_interval=20, ping_timeout=15, open_timeout=10) as ws:
                    self._ws = ws
                    self.connected = True
                    self.on_event("status", {"connected": True})
                    await ws.send(json.dumps({"method": "subscribeNewToken"}))
                    if self.active_mint:
                        await ws.send(json.dumps({"method": "subscribeTokenTrade", "keys": [self.active_mint]}))

                    while True:
                        # Check if user requested switching to another real Pump.fun mint
                        while not self._switch_queue.empty():
                            target_mint = self._switch_queue.get_nowait()
                            await self._subscribe_token_trades(ws, target_mint)

                        try:
                            raw = await asyncio.wait_for(ws.recv(), timeout=1.0)
                        except asyncio.TimeoutError:
                            continue

                        data = json.loads(raw)
                        tx_type = data.get("txType")

                        if tx_type == "create" and data.get("mint"):
                            mc_sol = float(data.get("marketCapSol") or 28.0)
                            mc_k = round((mc_sol * SOL_USD_EST) / 1000.0, 2)
                            v_sol = float(data.get("vSolInBondingCurve") or 30.0)
                            # Pump.fun bonding curve graduates at ~85 SOL real (115 vSol)
                            curve_pct = round(max(1.0, min(100.0, ((v_sol - 30.0) / 85.0) * 100.0)), 1)
                            tok = {
                                "mint": data["mint"],
                                "ticker": f"${str(data.get('symbol') or 'MEME').strip().upper()[:12]}",
                                "name": str(data.get("name") or "Pump Token").strip()[:28],
                                "mc_sol": round(mc_sol, 2),
                                "mc_k": max(1.0, mc_k),
                                "curve_pct": curve_pct,
                                "ts": int(time.time()),
                            }
                            self.recent_launches.insert(0, tok)
                            if len(self.recent_launches) > 10:
                                self.recent_launches.pop()
                            self.on_event("new_token", tok)

                            # Auto-lock onto a real launch if we don't have one yet
                            if not self.active_mint:
                                await self._subscribe_token_trades(ws, tok["mint"])
                                self.on_event("active_token", tok)

                        elif tx_type in ("buy", "sell") and data.get("mint") == self.active_mint:
                            mc_sol = float(data.get("marketCapSol") or 30.0)
                            mc_k = round((mc_sol * SOL_USD_EST) / 1000.0, 2)
                            sol_amt = float(data.get("solAmount") or 0.0)
                            v_sol = float(data.get("vSolInBondingCurve") or 30.0)
                            curve_pct = round(max(0.5, min(100.0, ((v_sol - 30.0) / 85.0) * 100.0)), 1)
                            trader = str(data.get("traderPublicKey") or "SolUser")
                            self.on_event(
                                "trade",
                                {
                                    "mint": data["mint"],
                                    "side": tx_type.upper(),
                                    "sol_amount": round(sol_amt, 3),
                                    "mc_sol": round(mc_sol, 2),
                                    "mc_k": max(0.5, mc_k),
                                    "curve_pct": curve_pct,
                                    "trader": f"{trader[:4]}..{trader[-4:]}" if len(trader) > 8 else trader,
                                    "ts": int(time.time()),
                                },
                            )
            except Exception:
                self.connected = False
                self._ws = None
                self.on_event("status", {"connected": False})
                await asyncio.sleep(4.0)
