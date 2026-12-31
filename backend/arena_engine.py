import math
import random
import time
from typing import Any, Dict, List, Optional

from backend.provably_fair import ProvablyFair

MEME_POOL = [
    {"ticker": "$PEPEGPT", "name": "Pepe Neural AI", "emoji": "🐸", "tagline": "Zero utility. Infinite vibes."},
    {"ticker": "$GOLDWIF", "name": "Gold Wif Hat", "emoji": "🥇", "tagline": "XAUUSD meets Solana degens."},
    {"ticker": "$QUANTCAT", "name": "Quant Cat", "emoji": "🐱", "tagline": "Backtested on 9 lives."},
    {"ticker": "$RUGAI", "name": "RugProof Agent", "emoji": "🤖", "tagline": "Definitely not a rug (maybe)."},
    {"ticker": "$SOLBULL", "name": "Cyber Bull 9000", "emoji": "🐂", "tagline": "Only up until it isn't."},
    {"ticker": "$DEGENX", "name": "Degen Index", "emoji": "⚡", "tagline": "100x or McDonalds."},
    {"ticker": "$MOONDOG", "name": "Orbital Shiba", "emoji": "🐕", "tagline": "Bonding curve to Mars."},
    {"ticker": "$FEDPRINT", "name": "Powell Printer", "emoji": "🖨️", "tagline": "Brrr on Solana speed."},
]

BOT_HANDLES = [
    "0xWhale", "SolSniper", "DegenKing", "ApeLord", "QuantWolf",
    "JitoNinja", "PaperHands", "DiamondPaws", "MoonBoy", "RugSurvivor",
]


class PumpArenaEngine:
    """
    Real-time multiplayer simulator engine powering:
      1. PUMP CRASH (Provably Fair HMAC-SHA256 multiplier game)
      2. MEME BONDING CURVE ARENA (Pump.fun-style live token launches)
      3. Virtual SOL Players, Live Whale Tape, Leaderboard & Chat
    """

    def __init__(self) -> None:
        self.client_seed = "pump-arena-public-seed-2026"
        self.nonce = 1

        # Players: player_id -> dict
        self.players: Dict[str, Dict[str, Any]] = {}
        self._seed_demo_leaderboard()

        # Crash state
        self.crash_phase = "BETTING"  # BETTING | RUNNING | CRASHED
        self.crash_phase_start = time.time()
        self.crash_server_seed = ProvablyFair.generate_server_seed()
        self.crash_seed_hash = ProvablyFair.hash_seed(self.crash_server_seed)
        self.crash_target = ProvablyFair.compute_crash_point(self.crash_server_seed, self.client_seed, self.nonce)
        self.crash_mult = 1.00
        self.crash_curve: List[Dict[str, float]] = []
        self.crash_bets: Dict[str, Dict[str, Any]] = {}
        self.crash_history: List[Dict[str, Any]] = []

        # Meme Bonding Curve state (supports REAL Live Pump.fun feed + Simulator fallback)
        self.pumpfun_connected = False
        self.pumpfun_launches: List[Dict[str, Any]] = []
        self.meme_round = 0
        self.meme_token: Dict[str, Any] = {}
        self.meme_history: List[Dict[str, Any]] = []
        self.meme_positions: Dict[str, Dict[str, Any]] = {}  # player_id -> {tokens, cost_sol}
        self._launch_new_meme()

        # Live tape, graveyard, battle rooms & chat
        self.tape: List[Dict[str, Any]] = []
        self.rug_graveyard: List[Dict[str, Any]] = [
            {"ticker": "$ELONRUG", "ath_k": 44.2, "drop_pct": -96.4, "ts": int(time.time()) - 180},
            {"ticker": "$SAFEMOON2", "ath_k": 28.9, "drop_pct": -91.2, "ts": int(time.time()) - 95},
        ]
        self.battle_rooms: Dict[str, Dict[str, Any]] = {}
        self.chat: List[Dict[str, Any]] = [
            {"user": "SYSTEM", "text": "Welcome to PUMP // ARENA v3.0! AI Sniper Bots, Rug-O-Meter & 3-Min Battle Rooms LIVE.", "ts": int(time.time()), "is_sys": True}
        ]
        self._last_whale_ts = time.time()
        self._last_bot_tick = time.time()
        self._recent_buys = 1
        self._recent_sells = 1

    def _seed_demo_leaderboard(self) -> None:
        demos = [
            ("bot_sniper", "🤖 PumpSniper", 38.40, 28.40),
            ("bot_kelly", "🤖 KellyCrash", 29.15, 19.15),
            ("bot_dodger", "🤖 RugDodger", 22.80, 12.80),
            ("demo_whale", "0xWhale", 48.60, 38.60),
        ]
        for pid, name, bal, pnl in demos:
            self.players[pid] = {
                "id": pid,
                "name": name,
                "balance": bal,
                "total_pnl": pnl,
                "wins": random.randint(4, 15),
                "is_bot": True,
                "auto_sniper": pid.startswith("bot_"),
            }

    def ensure_player(self, player_id: str, name: Optional[str] = None) -> Dict[str, Any]:
        pid = (player_id or "guest").strip()[:32]
        if pid not in self.players:
            clean_name = (name or f"Degen_{pid[-4:]}").strip()[:18]
            self.players[pid] = {
                "id": pid,
                "name": clean_name,
                "balance": 10.00,
                "total_pnl": 0.00,
                "wins": 0,
                "is_bot": False,
                "auto_sniper": False,
            }
        elif name:
            self.players[pid]["name"] = name.strip()[:18]
        return self.players[pid]

    def toggle_auto_sniper(self, player_id: str, enabled: bool) -> Dict[str, Any]:
        p = self.ensure_player(player_id)
        p["auto_sniper"] = bool(enabled)
        state_lbl = "ENABLED 🤖" if p["auto_sniper"] else "DISABLED"
        self._push_tape("BOT", p["name"], f"AI Auto-Sniper {state_lbl}", "cyan")
        return {"ok": True, "auto_sniper": p["auto_sniper"]}

    # ---------- 3-MINUTE PRIVATE BATTLE ROOMS ----------

    def create_battle_room(self, player_id: str, name: str = "") -> Dict[str, Any]:
        p = self.ensure_player(player_id, name or None)
        code = f"DEGEN-{random.randint(1000, 9999)}"
        now = time.time()
        self.battle_rooms[code] = {
            "code": code,
            "created_at": now,
            "ends_at": now + 180.0,
            "participants": {
                player_id: {"name": p["name"], "start_bal": p["balance"]}
            },
        }
        self._push_tape("BATTLE", p["name"], f"⚔️ Created 3-Min Battle Room {code}!", "amber")
        return {"ok": True, "code": code, "ends_at": self.battle_rooms[code]["ends_at"]}

    def join_battle_room(self, room_code: str, player_id: str, name: str = "") -> Dict[str, Any]:
        code = (room_code or "").strip().upper()
        room = self.battle_rooms.get(code)
        if not room:
            return {"ok": False, "error": f"Room {code} not found."}
        p = self.ensure_player(player_id, name or None)
        if player_id not in room["participants"]:
            room["participants"][player_id] = {"name": p["name"], "start_bal": p["balance"]}
            self._push_tape("BATTLE", p["name"], f"⚔️ Joined Battle Room {code}!", "cyan")
        return {"ok": True, "code": code}

    def _get_room_view(self, room_code: Optional[str]) -> Optional[Dict[str, Any]]:
        if not room_code:
            return None
        code = room_code.strip().upper()
        room = self.battle_rooms.get(code)
        if not room:
            return None
        now = time.time()
        rem = max(0, int(room["ends_at"] - now))
        standings = []
        for pid, meta in room["participants"].items():
            p = self.players.get(pid)
            if p:
                bpnl = round(p["balance"] - meta["start_bal"], 2)
                standings.append({"id": pid, "name": p["name"], "balance": p["balance"], "battle_pnl": bpnl})
        standings.sort(key=lambda x: x["battle_pnl"], reverse=True)
        return {
            "code": code,
            "remaining_sec": rem,
            "status": "LIVE" if rem > 0 else "FINISHED",
            "standings": standings[:8],
            "winner": standings[0]["name"] if standings and rem == 0 else None,
        }

    def faucet_refill(self, player_id: str) -> Dict[str, Any]:
        p = self.ensure_player(player_id)
        if p["balance"] >= 5.0:
            return {"ok": False, "error": "Refill available when balance is below 5.00 SOL."}
        p["balance"] = round(p["balance"] + 10.0, 2)
        return {"ok": True, "balance": p["balance"], "message": "+10.00 Virtual SOL added!"}

    def _push_tape(self, kind: str, user: str, text: str, color: str) -> None:
        self.tape.insert(0, {"kind": kind, "user": user, "text": text, "color": color, "ts": int(time.time())})
        if len(self.tape) > 28:
            self.tape.pop()

    def add_chat(self, player_id: str, name: str, text: str) -> Dict[str, Any]:
        p = self.ensure_player(player_id, name)
        clean = text.strip()[:140]
        if not clean:
            return {"ok": False}
        self.chat.append({"user": p["name"], "text": clean, "ts": int(time.time()), "is_sys": False})
        if len(self.chat) > 40:
            self.chat.pop(0)
        return {"ok": True}

    # ---------- CRASH ENGINE ----------

    def place_crash_bet(self, player_id: str, name: str, amount: float, auto_cashout: float = 0.0) -> Dict[str, Any]:
        p = self.ensure_player(player_id, name)
        if self.crash_phase != "BETTING":
            return {"ok": False, "error": "Wait for next round betting window (5s)."}
        if player_id in self.crash_bets:
            return {"ok": False, "error": "Bet already placed for this round."}
        amt = round(max(0.10, min(float(amount), 100.0)), 2)
        if amt > p["balance"]:
            return {"ok": False, "error": "Insufficient Virtual SOL. Use FREE REFILL!"}

        p["balance"] = round(p["balance"] - amt, 2)
        self.crash_bets[player_id] = {
            "player_id": player_id,
            "name": p["name"],
            "amount": amt,
            "auto_cashout": round(float(auto_cashout), 2) if auto_cashout and auto_cashout >= 1.1 else 0.0,
            "cashed_out": False,
            "cashout_mult": 0.0,
            "payout": 0.0,
        }
        self._push_tape("CRASH", p["name"], f"BET {amt:.2f} SOL on Crash #{self.nonce}", "amber")
        return {"ok": True, "balance": p["balance"], "bet": self.crash_bets[player_id]}

    def cashout_crash(self, player_id: str) -> Dict[str, Any]:
        if self.crash_phase != "RUNNING":
            return {"ok": False, "error": "Round is not running."}
        bet = self.crash_bets.get(player_id)
        if not bet or bet["cashed_out"]:
            return {"ok": False, "error": "No active bet to cash out."}
        return self._settle_cashout(bet, self.crash_mult)

    def _settle_cashout(self, bet: Dict[str, Any], mult: float) -> Dict[str, Any]:
        bet["cashed_out"] = True
        bet["cashout_mult"] = round(mult, 2)
        payout = round(bet["amount"] * bet["cashout_mult"], 2)
        profit = round(payout - bet["amount"], 2)
        bet["payout"] = payout
        p = self.players.get(bet["player_id"])
        if p:
            p["balance"] = round(p["balance"] + payout, 2)
            p["total_pnl"] = round(p["total_pnl"] + profit, 2)
            p["wins"] += 1
        self._push_tape("WIN", bet["name"], f"CASHED OUT {bet['cashout_mult']:.2f}x (+{profit:.2f} SOL)", "green")
        return {"ok": True, "payout": payout, "profit": profit, "mult": bet["cashout_mult"]}

    def _tick_crash(self, now: float) -> None:
        elapsed = now - self.crash_phase_start
        if self.crash_phase == "BETTING":
            if elapsed >= 5.5:
                self.crash_phase = "RUNNING"
                self.crash_phase_start = now
                self.crash_mult = 1.00
                self.crash_curve = [{"t": 0.0, "m": 1.00}]
        elif self.crash_phase == "RUNNING":
            # Smooth exponential multiplier curve: e^(0.085 * t)
            self.crash_mult = round(math.exp(0.088 * elapsed), 2)
            self.crash_curve.append({"t": round(elapsed, 2), "m": self.crash_mult})
            if len(self.crash_curve) > 300:
                self.crash_curve.pop(0)

            # Auto-cashout checks
            for bet in self.crash_bets.values():
                if not bet["cashed_out"] and bet["auto_cashout"] >= 1.1 and self.crash_mult >= bet["auto_cashout"]:
                    if bet["auto_cashout"] <= self.crash_target:
                        self._settle_cashout(bet, bet["auto_cashout"])

            if self.crash_mult >= self.crash_target:
                self.crash_mult = self.crash_target
                self.crash_phase = "CRASHED"
                self.crash_phase_start = now
                # Record losses for un-cashed bets
                for bet in self.crash_bets.values():
                    if not bet["cashed_out"]:
                        p = self.players.get(bet["player_id"])
                        if p:
                            p["total_pnl"] = round(p["total_pnl"] - bet["amount"], 2)
                self.crash_history.insert(
                    0,
                    {
                        "nonce": self.nonce,
                        "crash_point": self.crash_target,
                        "server_seed": self.crash_server_seed,
                        "server_seed_hash": self.crash_seed_hash,
                        "client_seed": self.client_seed,
                    },
                )
                if len(self.crash_history) > 18:
                    self.crash_history.pop()
                self._push_tape("RUG", "CRASH", f"Round #{self.nonce} RUGGED @ {self.crash_target:.2f}x", "red")
        elif self.crash_phase == "CRASHED":
            if elapsed >= 3.5:
                # Start fresh Provably Fair round
                self.nonce += 1
                self.crash_server_seed = ProvablyFair.generate_server_seed()
                self.crash_seed_hash = ProvablyFair.hash_seed(self.crash_server_seed)
                self.crash_target = ProvablyFair.compute_crash_point(self.crash_server_seed, self.client_seed, self.nonce)
                self.crash_mult = 1.00
                self.crash_curve = []
                self.crash_bets = {}
                self.crash_phase = "BETTING"
                self.crash_phase_start = now

    # ---------- MEME BONDING CURVE ARENA ----------

    def _launch_new_meme(self) -> None:
        self.meme_round += 1
        meta = random.choice(MEME_POOL)
        self.meme_positions = {}
        start_mc = round(random.uniform(4.2, 6.8), 2)  # $K market cap
        self.meme_token = {
            "round": self.meme_round,
            "source": "SIM",
            "mint": "",
            "pump_url": "",
            "ticker": meta["ticker"],
            "name": meta["name"],
            "emoji": meta["emoji"],
            "tagline": meta["tagline"],
            "status": "LIVE",  # LIVE | GRADUATED | RUGGED
            "mc_k": start_mc,
            "start_mc_k": start_mc,
            "ath_mc_k": start_mc,
            "curve_pct": round((start_mc / 69.0) * 100.0, 1),
            "rug_risk": random.randint(18, 42),
            "started_at": time.time(),
            "ended_at": 0.0,
            "points": [{"t": 0.0, "mc": start_mc}],
        }

    def handle_pumpfun_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Receives live events from PumpPortal WebSocket (wss://pumpportal.fun/api/data)."""
        if event_type == "status":
            self.pumpfun_connected = bool(data.get("connected", False))
            return

        if event_type == "new_token":
            self.pumpfun_launches.insert(0, data)
            if len(self.pumpfun_launches) > 10:
                self.pumpfun_launches.pop()
            self._push_tape("LAUNCH", "PUMP.FUN", f"🆕 {data['ticker']} launched @ ${data['mc_k']:.1f}K", "cyan")
            return

        if event_type == "active_token":
            self._switch_to_real_token(data)
            return

        if event_type == "trade":
            tk = self.meme_token
            if tk.get("source") != "PUMPFUN" or tk.get("mint") != data.get("mint"):
                return
            mc_k = float(data["mc_k"])
            age = round(time.time() - tk["started_at"], 1)
            tk["mc_k"] = mc_k
            tk["ath_mc_k"] = max(tk["ath_mc_k"], mc_k)
            tk["curve_pct"] = float(data["curve_pct"])
            # Dynamic rug risk based on drawdown from ATH
            dd_ratio = 1.0 - (mc_k / tk["ath_mc_k"]) if tk["ath_mc_k"] > 0 else 0.0
            tk["rug_risk"] = int(min(98, max(15, 25 + dd_ratio * 85)))
            tk["points"].append({"t": age, "mc": mc_k})
            if len(tk["points"]) > 180:
                tk["points"].pop(0)

            sol_amt = float(data["sol_amount"])
            side = data["side"]
            if side == "BUY":
                self._recent_buys += 1
            else:
                self._recent_sells += 1
            # Detect real Pump.fun severe rug drawdown (>55% from ATH) for Graveyard
            if dd_ratio >= 0.55 and tk["ath_mc_k"] >= 8.0:
                if not any(g["ticker"] == tk["ticker"] for g in self.rug_graveyard[:5]):
                    self.rug_graveyard.insert(0, {
                        "ticker": tk["ticker"],
                        "ath_k": round(tk["ath_mc_k"], 1),
                        "drop_pct": round(-dd_ratio * 100.0, 1),
                        "ts": int(time.time()),
                    })
                    self.rug_graveyard = self.rug_graveyard[:10]
            if sol_amt >= 0.25:
                col = "green" if side == "BUY" else "red"
                icon = "🐋" if sol_amt >= 1.5 else ("🟢" if side == "BUY" else "🔴")
                self._push_tape(side, data["trader"], f"{icon} {side} {sol_amt:.2f} SOL {tk['ticker']} (${mc_k:.1f}K)", col)

    def _switch_to_real_token(self, tok: Dict[str, Any]) -> None:
        # Auto-settle any existing paper positions cleanly at current market cap before switching
        cur_mc = float(self.meme_token.get("mc_k") or 5.0)
        for pid, pos in list(self.meme_positions.items()):
            p = self.players.get(pid)
            if p and pos["tokens"] > 0:
                sol_out = round(pos["tokens"] * cur_mc, 2)
                prof = round(sol_out - pos["cost_sol"], 2)
                p["balance"] = round(p["balance"] + sol_out, 2)
                p["total_pnl"] = round(p["total_pnl"] + prof, 2)
        self.meme_positions = {}

        self.meme_round += 1
        mc_k = float(tok.get("mc_k") or 5.2)
        mint = tok["mint"]
        self.meme_token = {
            "round": self.meme_round,
            "source": "PUMPFUN",
            "mint": mint,
            "pump_url": f"https://pump.fun/coin/{mint}",
            "ticker": tok["ticker"],
            "name": tok["name"],
            "emoji": "🔥",
            "tagline": f"LIVE SOLANA PUMP.FUN • {mint[:6]}..{mint[-4:]}",
            "status": "LIVE",
            "mc_k": mc_k,
            "start_mc_k": mc_k,
            "ath_mc_k": mc_k,
            "curve_pct": float(tok.get("curve_pct") or 5.0),
            "rug_risk": 30,
            "started_at": time.time(),
            "ended_at": 0.0,
            "points": [{"t": 0.0, "mc": mc_k}],
        }

    def select_pumpfun_mint(self, mint: str) -> Optional[Dict[str, Any]]:
        tok = next((x for x in self.pumpfun_launches if x["mint"] == mint), None)
        if tok:
            self._switch_to_real_token(tok)
            return tok
        return None

    def buy_meme(self, player_id: str, name: str, sol_amount: float) -> Dict[str, Any]:
        p = self.ensure_player(player_id, name)
        if self.meme_token["status"] != "LIVE":
            return {"ok": False, "error": "Token round ended. New meme launching in seconds!"}
        amt = round(max(0.10, min(float(sol_amount), 50.0)), 2)
        if amt > p["balance"]:
            return {"ok": False, "error": "Insufficient Virtual SOL. Click FREE REFILL!"}

        p["balance"] = round(p["balance"] - amt, 2)
        mc = self.meme_token["mc_k"]
        tokens = amt / max(0.5, mc)
        pos = self.meme_positions.get(player_id, {"tokens": 0.0, "cost_sol": 0.0})
        pos["tokens"] += tokens
        pos["cost_sol"] = round(pos["cost_sol"] + amt, 2)
        self.meme_positions[player_id] = pos

        # Player buy pushes bonding curve up!
        self.meme_token["mc_k"] = round(mc + amt * random.uniform(0.9, 1.5), 2)
        self._push_tape("BUY", p["name"], f"BOUGHT {amt:.2f} SOL of {self.meme_token['ticker']} @ ${mc:.1f}K", "green")
        return {"ok": True, "balance": p["balance"]}

    def sell_meme(self, player_id: str, fraction: float = 1.0) -> Dict[str, Any]:
        p = self.ensure_player(player_id)
        if self.meme_token["status"] != "LIVE":
            return {"ok": False, "error": "Cannot sell after rug/graduation."}
        pos = self.meme_positions.get(player_id)
        if not pos or pos["tokens"] <= 0:
            return {"ok": False, "error": "No tokens held in this meme coin."}
        frac = max(0.1, min(1.0, float(fraction)))
        sell_tokens = pos["tokens"] * frac
        mc = self.meme_token["mc_k"]
        sol_out = round(sell_tokens * mc, 2)
        cost_portion = round(pos["cost_sol"] * frac, 2)
        profit = round(sol_out - cost_portion, 2)

        pos["tokens"] -= sell_tokens
        pos["cost_sol"] = round(max(0.0, pos["cost_sol"] - cost_portion), 2)
        if pos["tokens"] <= 1e-6:
            del self.meme_positions[player_id]

        p["balance"] = round(p["balance"] + sol_out, 2)
        p["total_pnl"] = round(p["total_pnl"] + profit, 2)
        if profit > 0:
            p["wins"] += 1

        self.meme_token["mc_k"] = round(max(1.5, mc - sol_out * 0.65), 2)
        self._push_tape("SELL", p["name"], f"SOLD {self.meme_token['ticker']} for {sol_out:.2f} SOL ({profit:+.2f})", "amber")
        return {"ok": True, "balance": p["balance"], "sol_out": sol_out, "profit": profit}

    def _tick_meme(self, now: float) -> None:
        tk = self.meme_token
        # When locked onto a REAL live Pump.fun coin, real WebSocket trades drive the curve!
        if tk.get("source") == "PUMPFUN":
            age = round(now - tk["started_at"], 1)
            if not tk["points"] or (age - tk["points"][-1]["t"]) >= 1.5:
                tk["points"].append({"t": age, "mc": tk["mc_k"]})
                if len(tk["points"]) > 180:
                    tk["points"].pop(0)
            return

        if tk["status"] != "LIVE":
            if (now - tk["ended_at"]) >= 4.5:
                self._launch_new_meme()
            return

        age = now - tk["started_at"]
        # Random simulated orderflow on bonding curve
        drift = random.gauss(0.32, 1.45)
        if random.random() < 0.08:
            # Whale pump!
            pump = round(random.uniform(2.5, 6.5), 2)
            drift += pump
            if (now - self._last_whale_ts) > 2.2:
                self._last_whale_ts = now
                self._push_tape("WHALE", random.choice(BOT_HANDLES), f"🐋 APE {pump/1.5:.1f} SOL into {tk['ticker']}!", "cyan")
        elif random.random() < 0.06:
            # Jeet dump!
            dump = round(random.uniform(2.0, 5.2), 2)
            drift -= dump
            if (now - self._last_whale_ts) > 2.2:
                self._last_whale_ts = now
                self._push_tape("DUMP", random.choice(BOT_HANDLES), f"🤡 JEET dumped {tk['ticker']} (-${dump:.1f}K)", "red")

        new_mc = round(max(1.8, tk["mc_k"] + drift * 0.35), 2)
        tk["mc_k"] = new_mc
        tk["ath_mc_k"] = max(tk["ath_mc_k"], new_mc)
        tk["curve_pct"] = round(min(100.0, (new_mc / 69.0) * 100.0), 1)
        tk["rug_risk"] = int(min(95, max(12, tk["rug_risk"] + random.randint(-2, 3) + (1 if age > 35 else 0))))
        tk["points"].append({"t": round(age, 1), "mc": new_mc})
        if len(tk["points"]) > 180:
            tk["points"].pop(0)

        # Check Raydium Graduation ($69K) or Dev Rugpull!
        rug_prob = 0.004 if age < 20 else (0.015 if age < 55 else 0.045)
        if new_mc >= 69.0:
            tk["status"] = "GRADUATED"
            tk["ended_at"] = now
            # Auto-settle holders with 1.5x graduation bonus!
            for pid, pos in list(self.meme_positions.items()):
                p = self.players.get(pid)
                if p:
                    payout = round(pos["tokens"] * 69.0 * 1.25, 2)
                    prof = round(payout - pos["cost_sol"], 2)
                    p["balance"] = round(p["balance"] + payout, 2)
                    p["total_pnl"] = round(p["total_pnl"] + prof, 2)
                    p["wins"] += 1
            self.meme_positions = {}
            self.meme_history.insert(0, {"ticker": tk["ticker"], "result": "RAYDIUM 🎓", "ath": tk["ath_mc_k"]})
            self._push_tape("MOON", tk["ticker"], "🎓 GRADUATED TO RAYDIUM! Holders paid 1.25x bonus!", "green")
        elif age > 12 and random.random() < rug_prob:
            tk["status"] = "RUGGED"
            tk["mc_k"] = 0.4
            tk["curve_pct"] = 0.5
            tk["points"].append({"t": round(age + 0.1, 1), "mc": 0.4})
            tk["ended_at"] = now
            for pid, pos in list(self.meme_positions.items()):
                p = self.players.get(pid)
                if p:
                    p["total_pnl"] = round(p["total_pnl"] - pos["cost_sol"], 2)
            self.meme_positions = {}
            self.meme_history.insert(0, {"ticker": tk["ticker"], "result": "RUGGED 💀", "ath": tk["ath_mc_k"]})
            self.rug_graveyard.insert(0, {
                "ticker": tk["ticker"],
                "ath_k": round(tk["ath_mc_k"], 1),
                "drop_pct": -98.5,
                "ts": int(time.time()),
            })
            self.rug_graveyard = self.rug_graveyard[:10]
            self._push_tape("RUG", tk["ticker"], "💀 DEV RUGGED LIQUIDITY! (-99%)", "red")

        if len(self.meme_history) > 10:
            self.meme_history.pop()

    def _tick_ai_bots(self, now: float) -> None:
        """Autonomous AI Sniper Bots (built-in bots + any human with Auto-Sniper enabled)."""
        if (now - self._last_bot_tick) < 1.6:
            return
        self._last_bot_tick = now

        for pid, p in list(self.players.items()):
            if not p.get("auto_sniper"):
                continue
            # Refill demo bots if low
            if p.get("is_bot") and p["balance"] < 3.0:
                p["balance"] = round(p["balance"] + 10.0, 2)

            # 1. Crash strategy (disciplined Kelly-style auto-cashout 1.6x - 2.8x)
            if self.crash_phase == "BETTING" and pid not in self.crash_bets and p["balance"] >= 1.0:
                if random.random() < (0.85 if not p.get("is_bot") else 0.55):
                    stake = round(min(2.0, max(0.5, p["balance"] * 0.08)), 2)
                    target = round(random.uniform(1.55, 2.65), 2)
                    self.place_crash_bet(pid, p["name"], stake, target)

            # 2. Meme Bonding Curve strategy (buy low rug_risk, take profit +30% or cut on high risk)
            tk = self.meme_token
            if tk["status"] == "LIVE":
                pos = self.meme_positions.get(pid)
                if not pos and tk["rug_risk"] <= 48 and p["balance"] >= 1.0 and random.random() < 0.35:
                    self.buy_meme(pid, p["name"], round(min(1.0, p["balance"] * 0.08), 2))
                elif pos:
                    val = pos["tokens"] * tk["mc_k"]
                    roi = (val - pos["cost_sol"]) / max(0.01, pos["cost_sol"])
                    if roi >= 0.28 or tk["rug_risk"] >= 72 or roi <= -0.25:
                        self.sell_meme(pid, 1.0)

    def _compute_rug_meter(self) -> Dict[str, Any]:
        tk = self.meme_token
        ath = max(0.1, float(tk.get("ath_mc_k") or 1.0))
        mc = float(tk.get("mc_k") or 1.0)
        dd_pct = round(max(0.0, (1.0 - mc / ath) * 100.0), 1)
        bs_ratio = round(self._recent_buys / max(1, self._recent_sells), 2)
        score = int(tk.get("rug_risk", 30))
        if score >= 75:
            label, color = "CRITICAL RUG", "pink"
        elif score >= 52:
            label, color = "HIGH RISK", "amber"
        elif score >= 32:
            label, color = "MODERATE", "cyan"
        else:
            label, color = "LOW RISK", "green"
        return {"score": score, "label": label, "color": color, "dd_pct": dd_pct, "bs_ratio": bs_ratio}

    def step(self) -> None:
        now = time.time()
        self._tick_crash(now)
        self._tick_meme(now)
        self._tick_ai_bots(now)

    def get_snapshot(self, player_id: Optional[str] = None, room_code: Optional[str] = None) -> Dict[str, Any]:
        now = time.time()
        countdown = max(0.0, round(5.5 - (now - self.crash_phase_start), 1)) if self.crash_phase == "BETTING" else 0.0
        leaderboard = sorted(self.players.values(), key=lambda x: x["balance"], reverse=True)[:10]

        player_data = None
        meme_pos_view = None
        if player_id and player_id in self.players:
            player_data = self.players[player_id]
            pos = self.meme_positions.get(player_id)
            if pos:
                val = round(pos["tokens"] * self.meme_token["mc_k"], 2)
                pnl = round(val - pos["cost_sol"], 2)
                pnl_pct = round((pnl / pos["cost_sol"]) * 100.0, 1) if pos["cost_sol"] > 0 else 0.0
                meme_pos_view = {"cost_sol": pos["cost_sol"], "value_sol": val, "pnl_sol": pnl, "pnl_pct": pnl_pct}

        return {
            "crash": {
                "nonce": self.nonce,
                "phase": self.crash_phase,
                "countdown": countdown,
                "mult": self.crash_mult,
                "seed_hash": self.crash_seed_hash,
                "client_seed": self.client_seed,
                "curve": self.crash_curve[-120:],
                "bets": list(self.crash_bets.values()),
                "history": self.crash_history[:12],
            },
            "meme": {
                **self.meme_token,
                "points": self.meme_token["points"][-120:],
                "history": self.meme_history[:8],
                "live_launches": self.pumpfun_launches[:8],
                "pumpfun_connected": self.pumpfun_connected,
                "my_position": meme_pos_view,
                "rug_meter": self._compute_rug_meter(),
                "graveyard": self.rug_graveyard[:6],
            },
            "tape": self.tape[:18],
            "chat": self.chat[-25:],
            "leaderboard": [
                {"name": x["name"], "balance": x["balance"], "pnl": x["total_pnl"], "wins": x["wins"], "is_bot": bool(x.get("is_bot"))}
                for x in leaderboard
            ],
            "player": player_data,
            "room": self._get_room_view(room_code),
        }
