<p align="center">
  <img src="assets/banner.jpg" alt="PUMP // ARENA" width="100%" />
</p>

<h1 align="center">⚡ PUMP // ARENA</h1>

<p align="center">
  <strong>Open-Source Pump.fun-Style Crypto Crash &amp; Meme-Coin Bonding Curve Simulator — HMAC-SHA256 Provably Fair • Real-Time WebSockets • Phantom/MetaMask Devnet Wallet Connect</strong>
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
  <img src="https://img.shields.io/badge/Provably%20Fair-HMAC--SHA256-00e5ff?style=for-the-badge&labelColor=0b1019" alt="Provably Fair" />
  <img src="https://img.shields.io/badge/License-MIT-ffbe0b?style=for-the-badge&labelColor=0b1019" alt="MIT License" />
  <img src="https://img.shields.io/badge/Docker-Ready-ff2e63?style=for-the-badge&labelColor=0b1019" alt="Docker Ready" />
</p>

<p align="center">
  <a href="https://pump-arena.onrender.com/">
    <img src="https://img.shields.io/badge/%F0%9F%9A%80%20PLAY%20LIVE%20ARENA-OPEN%20NOW-00ff88?style=for-the-badge" alt="Play Live Arena" />
  </a>
  &nbsp;
  <a href="https://render.com/deploy?repo=https://github.com/karidasd/pump-arena">
    <img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render" />
  </a>
</p>

---

## 🖥️ Live Arena Preview

<p align="center">
  <img src="assets/arena_preview.png" alt="PUMP // ARENA Live Interface" width="100%" />
</p>

> **Play right now with zero install:** 👉 **[https://pump-arena.onrender.com/](https://pump-arena.onrender.com/)** *(free-tier cold start takes ~25s on first visit • 100% Virtual SOL play-money simulator, zero real crypto wagered)*.

---

## 🔥 Why PUMP // ARENA?

Want to study **Provably Fair cryptography**, **bonding curve dynamics**, **real-time WebSocket game engines**, or just experience the adrenaline of **Pump.fun rugpulls & 10x Crash rockets** without losing a single cent of real money?

| Capability | Typical Black-Box Crypto Sites | **PUMP // ARENA (Open Source)** |
| :--- | :---: | :---: |
| Transparent HMAC-SHA256 Commit-Reveal Source Code | Closed / Opaque | ✅ 100% Auditable Python |
| Built-in 1-Click Cryptographic Round Verifier | Rarely verifiable | ✅ Click any past round pill |
| Live Pump.fun-Style Meme Bonding Curve Simulator | Real SOL risk | ✅ Virtual SOL + Free Faucet |
| Phantom (Solana Devnet) & MetaMask Wallet Connect | Risky mainnet signing | ✅ Read-only Testnet / Devnet |
| Pure Web Audio Synth SFX + 5Hz WebSockets | Heavy bloat | ✅ Zero external audio files |
| Self-Host Anywhere (Python / Docker / Render) | Proprietary | ✅ 1-Command / 1-Click |

---

## 🧩 Core Modules

1. **🚀 PUMP CRASH (Provably Fair HMAC-SHA256):**
   - 5Hz live WebSocket multiplier rocket curve (`1.00x → 100.00x`), Auto-Cashout (`2.00x`), quick bets (`0.5 / 1 / 2 / 5 SOL`), and instant **Cash Out**.
   - Click any past round pill (`12.84x`, `1.00x`, `4.55x`) to open the **🔐 FAIR Verifier Modal** and mathematically verify the round's `SHA-256(server_seed)` commit and crash point.
2. **🐸 MEME BONDING CURVE ARENA:**
   - Auto-launching AI meme coins (`$PEPEGPT`, `$GOLDWIF`, `$QUANTCAT`, `$RUGAI`, `$SOLBULL`, `$FEDPRINT`) racing to **Raydium Graduation (`$69K` Market Cap)** — or getting **dev-rugged (`-99%`)**!
   - Live **Rug Risk Meter**, whale pumps, jeet dumps, and instant **`APE 0.5 / 1 / 2 SOL`** + **`SELL 50% / DUMP 100%`**.
3. **🔌 Web3 Wallet Connect (Solana Devnet & EVM Testnet):**
   - Connect **Phantom** (reads live Solana Devnet balance via public RPC) or **MetaMask** to flex your address on the **Global Leaderboard** & **Live Degen Chat**.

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

Anyone can verify any past round independently in 5 lines of Python:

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
  If you had fun or learned from the Provably Fair engine, drop a ⭐ on GitHub!
</p>
