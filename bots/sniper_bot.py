"""
PUMP // ARENA — Open-Source AI Sniper Bot SDK (Zero External Dependencies)
==========================================================================
Plug your own Python trading / Crash strategy into a live PUMP // ARENA
instance (local or Render) and compete against humans & bots on the
Global Leaderboard with Virtual SOL.

Usage:
    python bots/sniper_bot.py --url http://127.0.0.1:8098 --name MySniperBot
    python bots/sniper_bot.py --url https://pump-arena.onrender.com --name SolAlphaBot
"""

import argparse
import json
import time
import urllib.request


def post_json(base_url: str, path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(base_url: str, path: str) -> dict:
    with urllib.request.urlopen(f"{base_url.rstrip('/')}{path}", timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_bot(base_url: str, bot_name: str, crash_target: float = 2.10, stake: float = 1.0) -> None:
    pid = f"sdk_{bot_name.lower().replace(' ', '_')[:18]}"
    print(f"🤖 Launching [{bot_name}] against {base_url} (Crash Target: {crash_target}x, Stake: {stake} SOL)")
    post_json(base_url, "/api/player/init", {"player_id": pid, "name": f"🤖 {bot_name}"})

    while True:
        try:
            snap = get_json(base_url, f"/api/state?player_id={pid}")
            player = snap.get("player") or {}
            bal = float(player.get("balance", 0.0))

            # Auto-refill Virtual SOL when below 5 SOL
            if bal < 5.0:
                res = post_json(base_url, "/api/player/faucet", {"player_id": pid})
                if res.get("ok"):
                    print(f"💧 Refilled Virtual SOL -> {res.get('balance'):.2f} SOL")

            # 1. Crash Strategy: Bet during BETTING window with disciplined Auto-Cashout
            crash = snap.get("crash") or {}
            my_bets = [b for b in crash.get("bets", []) if b.get("player_id") == pid]
            if crash.get("phase") == "BETTING" and not my_bets and bal >= stake:
                r = post_json(base_url, "/api/crash/bet", {
                    "player_id": pid,
                    "name": f"🤖 {bot_name}",
                    "amount": stake,
                    "auto_cashout": crash_target,
                })
                if r.get("ok"):
                    print(f"🚀 Crash #{crash.get('nonce')}: Bet {stake:.2f} SOL (Auto-Cashout {crash_target}x)")

            # 2. Live Pump.fun / Meme Bonding Curve Strategy: Buy low Rug Risk, Take Profit +25% or Stop -20%
            meme = snap.get("meme") or {}
            rug_score = (meme.get("rug_meter") or {}).get("score", 50)
            pos = meme.get("my_position")

            if meme.get("status") == "LIVE":
                if not pos and rug_score <= 42 and bal >= 1.0:
                    r = post_json(base_url, "/api/meme/buy", {
                        "player_id": pid,
                        "name": f"🤖 {bot_name}",
                        "sol_amount": 1.0,
                    })
                    if r.get("ok"):
                        print(f"🟢 Aped 1.0 SOL into {meme.get('ticker')} @ ${meme.get('mc_k'):.1f}K (Rug Risk {rug_score}%)")
                elif pos:
                    pnl_pct = float(pos.get("pnl_pct", 0.0))
                    if pnl_pct >= 25.0 or pnl_pct <= -20.0 or rug_score >= 72:
                        r = post_json(base_url, "/api/meme/sell", {"player_id": pid, "fraction": 1.0})
                        if r.get("ok"):
                            print(f"💰 Exited {meme.get('ticker')} ({pnl_pct:+.1f}% | Rug Risk {rug_score}%) -> Bal {r.get('balance'):.2f} SOL")

        except Exception as exc:
            print(f"⚠️ Loop error: {exc}")

        time.sleep(1.5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PUMP // ARENA Open-Source AI Sniper Bot")
    parser.add_argument("--url", default="http://127.0.0.1:8098", help="Arena server URL")
    parser.add_argument("--name", default="AlphaSniper", help="Bot leaderboard display name")
    parser.add_argument("--target", type=float, default=2.10, help="Crash Auto-Cashout target (e.g. 2.10)")
    parser.add_argument("--stake", type=float, default=1.00, help="Virtual SOL stake per Crash round")
    args = parser.parse_args()
    run_bot(args.url, args.name, args.target, args.stake)
