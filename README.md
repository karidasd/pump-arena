<p align="center">
  <img src="assets/banner.jpg" alt="PUMP // ARENA" width="100%" />
</p>

<h1 align="center">⚡ PUMP // ARENA</h1>

<p align="center">
  <strong>Open-Source Live Pump.fun Paper-Trading Arena, AI Sniper Bot SDK &amp; Provably Fair Crypto Crash Simulator — Real-Time Solana Firehose (`PumpPortal`) • HMAC-SHA256 Commit-Reveal • 3-Min Battle Rooms • Phantom/MetaMask Devnet</strong>
</p>

<p align="center">
  <a href="https://github.com/karidasd/pump-arena/stargazers">
    <img src="https://img.shields.io/github/stars/karidasd/pump-arena?style=for-the-badge&color=00ff88&labelColor=0b1019" alt="GitHub Stars" />
  </a>
  <a href="https://github.com/karidasd/pump-arena/network/members">
    <img src="https://img.shields.io/github/forks/karidasd/pump-arena?style=for-the-badge&color=00e5ff&labelColor=0b1019" alt="GitHub Forks" />
  </a>
  <a href="https://github.com/karidasd/pump-arena/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/karidasd/pump-arena/ci.yml?style=for-the-badge&label=CI&labelColor=0b1019" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Feed-Live%20Pump.fun%20WS-00ff88?style=for-the-badge&labelColor=0b1019" alt="Live Pump.fun Feed" />
  <img src="https://img.shields.io/badge/Provably%20Fair-HMAC--SHA256-00e5ff?style=for-the-badge&labelColor=0b1019" alt="Provably Fair" />
  <img src="https://img.shields.io/badge/License-MIT-ffbe0b?style=for-the-badge&labelColor=0b1019" alt="MIT License" />
</p>

<p align="center">
  <a href="https://pump-arena.onrender.com/">
    <img src="https://img.shields.io/badge/%F0%9F%9A%80%20PLAY%20LIVE%20ARENA-OPEN%20NOW-00ff88?style=for-the-badge" alt="Play Live Arena" />
  </a>
  &nbsp;
  <a href="https://github.com/karidasd/pump-arena/blob/main/docs/PUMP_ARENA_MANUAL.pdf">
    <img src="https://img.shields.io/badge/%F0%9F%93%98%2010--PAGE%20MANUAL-READ%20PDF-00e5ff?style=for-the-badge" alt="Read 10-Page PDF Manual" />
  </a>
  &nbsp;
  <a href="https://render.com/deploy?repo=https://github.com/karidasd/pump-arena">
    <img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render" />
  </a>
</p>

---

## 🖥️ Live Arena Preview (Animated v3.0)

<p align="center">
  <img src="assets/arena_live.gif" alt="PUMP // ARENA v3.0 Live Animated Demo" width="100%" />
</p>

> **Play right now with zero install:** 👉 **[https://pump-arena.onrender.com/](https://pump-arena.onrender.com/)** *(free-tier cold start takes ~25s on first visit • 100% Virtual SOL play-money simulator, zero real crypto wagered)*.
>
> **📘 Official 10-Page Handbook:** 👉 **[Download / Read `PUMP_ARENA_MANUAL.pdf`](docs/PUMP_ARENA_MANUAL.pdf)** — full operational & technical manual covering Live Pump.fun trading, HMAC-SHA256 Provably Fair verification, Phantom/MetaMask Devnet setup, risk survival rules, architecture, and REST/WebSocket API reference.

---

## 🎯 What Exactly Does PUMP // ARENA Do?

**PUMP // ARENA** is a real-time, open-source **Solana Meme-Coin Paper-Trading & Provably Fair Crash Arena**. Every visitor starts with **`10.00 Virtual SOL`** (plus a free **`+10 FREE`** refill faucet if you get rekt) so you can practice sniping live Pump.fun launches, test risk discipline, and audit real Provably Fair cryptography with **zero financial risk**.

### 1. 🟢 Live Pump.fun Solana Feed & Bonding Curve Paper-Trading (Column 2)
- Connects directly to the public **PumpPortal WebSocket (`wss://pumpportal.fun/api/data`)** with zero API keys to stream **real brand-new Solana tokens launching on Pump.fun right now**.
- **📡 Live Launch Radar:** Displays the latest real Pump.fun token launches at the top of the card — click **any live coin** to lock onto its real-time bonding curve and paper-trade it immediately.
- **Real Swaps & Bonding Curve:** Streams real on-chain BUY/SELL trades, live Market Cap (`$K`), ATH, dynamic **Rug Risk %**, and **Bonding Curve % toward Raydium Graduation (`$69K`)**, plus a direct **`↗ PUMP.FUN`** link to inspect the real token on `pump.fun/coin/<mint>`.
- **Instant Execution:** Smash **`APE 0.5 / 1.0 / 2.0 SOL`** to buy and **`SELL 50%`** or **`DUMP 100%`** to lock profits before a rug.
- *(Includes automatic seamless fallback to the built-in Bonding Curve Simulator if the external feed is ever offline.)*

### 2. 🚀 Provably Fair PUMP CRASH Multiplier Engine (Column 1)
- Every round has a **5-second betting window** (`0.5 / 1 / 2 / 5 SOL` + optional **Auto-Cashout**, e.g. `2.00x`).
- Once launched, the glowing neon rocket multiplier climbs at **5Hz (`1.00x → 100.00x`)** until it **RUGS** at a cryptographically predetermined crash point.
- **100% Transparent Commit-Reveal:** Before betting closes, the server publishes **`SHA-256(server_seed)`**. After the round crashes, the server reveals the raw `server_seed`. Click any past round pill (`12.84x`, `4.55x`, `1.00x`) to open the built-in **🔐 FAIR Verifier Modal** and mathematically verify the round was never manipulated.

### 3. 🤖 Human vs. AI Sniper Bots & Open-Source Bot SDK (`bots/sniper_bot.py`)
- Toggle **`🤖 SNIPER: ON`** right inside the top bar to let the built-in AI Momentum Sniper play Crash & Live Pump.fun curves alongside autonomous bots (`🤖 PumpSniper`, `🤖 KellyCrash`, `🤖 RugDodger`) on the Global Leaderboard.
- **Plug in your own Python bot in 1 command (zero external dependencies):**
  ```bash
  python bots/sniper_bot.py --url https://pump-arena.onrender.com --name MyAlphaBot --target 2.25
  ```

### 4. 🛡️ Live Rug-O-Meter, ☠️ Rug Graveyard & ⚔️ 3-Minute Private Battle Rooms
- **🛡️ Rug-O-Meter & ☠️ Rug Graveyard:** Real-time drawdown & buy/sell velocity risk score (`LOW` → `CRITICAL RUG`) plus a live graveyard feed of rugged meme coins.
- **⚔️ 3-Minute Private Battle Rooms (`?room=DEGEN-XXXX`):** Click **`⚔️ BATTLE`** to spin up a private 3-minute paper-trading room, copy the invite link for friends/Discord/X, and battle for the highest Virtual SOL PnL.

### 5. 🔌 Web3 Wallet Connect (Phantom Devnet & MetaMask) + Social Layer (Column 3)
- Click **`🔌 CONNECT WALLET (DEVNET)`** to connect **Phantom (Solana Devnet)** or **MetaMask** — uses your shortened address on the **Global Leaderboard** & **Live Degen Chat** and displays your live Solana Devnet SOL balance (100% read-only, never requests transactions).
- **📸 Shareable Flex PnL Cards:** Click **`📸 FLEX`** in the top bar to generate and download a neon **PnL Flex Card PNG** to share on X / Discord.
- **🔊 Pure Web Audio Synth SFX:** Built-in arcade audio feedback for buys, wins, and rugpulls with zero external audio files.

---

## 🔥 Why PUMP // ARENA?

| Capability | Typical Black-Box Crypto Sites | **PUMP // ARENA (Open Source)** |
| :--- | :---: | :---: |
| Live Real-Time Pump.fun Token Launches & Swaps | Real SOL risk | ✅ Live Firehose + Virtual SOL Paper Trading |
| Transparent HMAC-SHA256 Commit-Reveal Source Code | Closed / Opaque | ✅ 100% Auditable Python |
| Built-in 1-Click Cryptographic Round Verifier | Rarely verifiable | ✅ Click any past round pill |
| Phantom (Solana Devnet) & MetaMask Wallet Connect | Risky mainnet signing | ✅ Read-only Testnet / Devnet |
| 1-Click Shareable Flex PnL Cards & Arcade SFX | Heavy bloat | ✅ Pure Canvas + Web Audio API |
| Self-Host Anywhere (Python / Docker / Render) | Proprietary | ✅ 1-Command / 1-Click |

---

## 🔐 Independent Cryptographic Verification

```mermaid
sequenceDiagram
    participant S as FastAPI Server
    participant P as Browser Client
    S->>P: Pre-Round Commit: SHA-256(server_seed)
    P->>S: Place Virtual SOL Bet + Auto-Cashout
    S-->>P: Live 5Hz Multiplier Stream (1.00x -> Crash)
    S->>P: Post-Round Reveal: server_seed + client_seed + nonce
    P->>S: Click Past Round Pill -> Verify SHA-256 Hash & Exact Crash Point
```

Anyone can verify any past Crash round independently in 4 lines of Python:

```python
import hashlib, hmac
digest = hmac.new(server_seed.encode(), f"{client_seed}:{nonce}".encode(), hashlib.sha256).hexdigest()
h = int(digest[:13], 16)
crash = 1.00 if h % 33 == 0 else round(max(1.00, ((100 * 2**52 - h) / (2**52 - h) / 100) * 0.97), 2)
```

---

## 🚀 Quick Start

```bash
git clone https://github.com/karidasd/pump-arena.git
cd pump-arena
pip install -r requirements.txt
uvicorn backend.app:app --host 127.0.0.1 --port 8098
```

Open **[http://127.0.0.1:8098](http://127.0.0.1:8098)** *(or double-click `START_PUMP_ARENA.bat` on Windows)*.

### 🐳 Run with Docker (1 Command)
```bash
docker compose up --build
```

---

## ⚠️ Disclaimer

**PUMP // ARENA** is a **100% free-to-play educational & entertainment simulator** using virtual play-money chips (`Virtual SOL`). No real money, real cryptocurrency, or financial value is wagered, won, or lost.

---

<p align="center">
  <strong>Built for Web3 builders, quants &amp; degens who love transparent open-source systems.</strong><br/>
  If you had fun or learned from the live Pump.fun feed &amp; Provably Fair engine, drop a ⭐ on GitHub!
</p>
