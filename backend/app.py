import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.arena_engine import PumpArenaEngine
from backend.provably_fair import ProvablyFair
from backend.pumpfun_feed import PumpFunLiveFeed

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

engine = PumpArenaEngine()
pump_feed = PumpFunLiveFeed(engine.handle_pumpfun_event)


class PlayerInitReq(BaseModel):
    player_id: str
    name: str = ""


class CrashBetReq(BaseModel):
    player_id: str
    name: str = ""
    amount: float
    auto_cashout: float = 0.0


class CashoutReq(BaseModel):
    player_id: str


class MemeBuyReq(BaseModel):
    player_id: str
    name: str = ""
    sol_amount: float


class MemeSellReq(BaseModel):
    player_id: str
    fraction: float = 1.0


class MemeSelectReq(BaseModel):
    mint: str


class ChatReq(BaseModel):
    player_id: str
    name: str = ""
    text: str


class VerifyReq(BaseModel):
    server_seed: str
    server_seed_hash: str
    client_seed: str
    nonce: int


class Hub:
    def __init__(self) -> None:
        self.clients: Dict[WebSocket, str] = {}

    async def connect(self, ws: WebSocket, player_id: str) -> None:
        await ws.accept()
        self.clients[ws] = player_id

    def disconnect(self, ws: WebSocket) -> None:
        self.clients.pop(ws, None)

    async def broadcast_all(self) -> None:
        if not self.clients:
            return
        dead = []
        for ws, pid in list(self.clients.items()):
            try:
                snap = engine.get_snapshot(pid)
                await ws.send_text(json.dumps(snap))
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.clients.pop(ws, None)


hub = Hub()


async def arena_loop() -> None:
    """Runs the live Crash + Meme Bonding Curve tick engine at 5Hz (200ms)."""
    while True:
        try:
            engine.step()
            await hub.broadcast_all()
        except Exception:
            pass
        await asyncio.sleep(0.20)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    task1 = asyncio.create_task(arena_loop())
    task2 = asyncio.create_task(pump_feed.run_forever())
    try:
        yield
    finally:
        task1.cancel()
        task2.cancel()


app = FastAPI(title="PUMP // ARENA — Provably Fair Crypto Simulator", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- REST API ----------

@app.post("/api/player/init")
async def api_player_init(req: PlayerInitReq) -> Dict[str, Any]:
    p = engine.ensure_player(req.player_id, req.name or None)
    return {"ok": True, "player": p, "state": engine.get_snapshot(req.player_id)}


@app.post("/api/player/faucet")
async def api_faucet(req: CashoutReq) -> Dict[str, Any]:
    return engine.faucet_refill(req.player_id)


@app.post("/api/crash/bet")
async def api_crash_bet(req: CrashBetReq) -> Dict[str, Any]:
    return engine.place_crash_bet(req.player_id, req.name, req.amount, req.auto_cashout)


@app.post("/api/crash/cashout")
async def api_crash_cashout(req: CashoutReq) -> Dict[str, Any]:
    return engine.cashout_crash(req.player_id)


@app.post("/api/meme/buy")
async def api_meme_buy(req: MemeBuyReq) -> Dict[str, Any]:
    return engine.buy_meme(req.player_id, req.name, req.sol_amount)


@app.post("/api/meme/sell")
async def api_meme_sell(req: MemeSellReq) -> Dict[str, Any]:
    return engine.sell_meme(req.player_id, req.fraction)


@app.post("/api/meme/select")
async def api_meme_select(req: MemeSelectReq) -> Dict[str, Any]:
    tok = engine.select_pumpfun_mint(req.mint)
    if not tok:
        return {"ok": False, "error": "Token not found in live radar."}
    await pump_feed.request_switch_mint(req.mint)
    return {"ok": True, "ticker": tok["ticker"]}


@app.post("/api/chat")
async def api_chat(req: ChatReq) -> Dict[str, Any]:
    return engine.add_chat(req.player_id, req.name, req.text)


@app.post("/api/verify")
async def api_verify(req: VerifyReq) -> Dict[str, Any]:
    return ProvablyFair.verify_round(req.server_seed, req.server_seed_hash, req.client_seed, req.nonce)


@app.websocket("/ws/arena")
async def ws_arena(websocket: WebSocket, player_id: str = "guest") -> None:
    engine.ensure_player(player_id)
    await hub.connect(websocket, player_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        hub.disconnect(websocket)
    except Exception:
        hub.disconnect(websocket)


# ---------- STATIC FRONTEND ----------

app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.get("/")
async def serve_index() -> FileResponse:
    return FileResponse(str(FRONTEND_DIR / "index.html"))
