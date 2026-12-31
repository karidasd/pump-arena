<p align="center">
  <img src="assets/banner.jpg" alt="PUMP // ARENA" width="100%" />
</p>

<h1 align="center">⚡ PUMP // ARENA</h1>

<p align="center">
  <strong>Open-Source Provably Fair Crypto Crash &amp; Pump.fun-Style Meme-Coin Bonding Curve Simulator — HMAC-SHA256 Commit-Reveal • Real-Time WebSockets • Phantom/MetaMask Devnet Wallet Connect</strong>
</p>

<p align="center">
  <a href="https://github.com/karidasd/pump-arena/stargazers">
    <img src="https://img.shields.io/github/stars/karidasd/pump-arena?style=for-the-badge&color=00ff88&labelColor=0b1019" alt="GitHub Stars" />
  </a>
  <a href="https://github.com/karidasd/pump-arena/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/karidasd/pump-arena/ci.yml?style=for-the-badge&label=CI&labelColor=0b1019" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Provably%20Fair-HMAC--SHA256-00e5ff?style=for-the-badge&labelColor=0b1019" alt="Provably Fair" />
  <img src="https://img.shields.io/badge/License-MIT-ffbe0b?style=for-the-badge&labelColor=0b1019" alt="MIT License" />
  <img src="https://img.shields.io/badge/Mode-Play%20Money%20%2B%20Devnet-ff2e63?style=for-the-badge&labelColor=0b1019" alt="Play Money" />
</p>

<p align="center">
  <a href="https://pump-arena.onrender.com/">
    <img src="https://img.shields.io/badge/%F0%9F%9A%80%20PLAY%20LIVE%20ARENA-pump--arena.onrender.com-00ff88?style=for-the-badge" alt="Play Live Arena" />
  </a>
  &nbsp;
  <a href="https://render.com/deploy?repo=https://github.com/karidasd/pump-arena">
    <img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render" />
  </a>
</p>

---

> **Educational & Entertainment Simulator:** 100% free-to-play using **Virtual SOL** (`10.00 SOL` starting bankroll + free refill faucet) and read-only **Solana Devnet / EVM Testnet** wallet connection. **Zero real money or real cryptocurrency is ever wagered.**

## 🔥 What's Inside

| Module | Highlights |
| :--- | :--- |
| **🚀 PUMP CRASH (Provably Fair)** | Live 5Hz WebSocket multiplier rocket curve (`1.00x → 100.00x`), **HMAC-SHA256 Commit-Reveal** (`SHA256(server_seed)` committed pre-round, revealed post-crash), built-in **Cryptographic Verifier Modal**, Auto-Cashout & 1-click Cash Out |
| **🐸 MEME BONDING CURVE ARENA** | Pump.fun-style live token launches (`$PEPEGPT`, `$GOLDWIF`, `$QUANTCAT`, `$RUGAI`, `$SOLBULL`, `$FEDPRINT`), live Market Cap & **Bonding Curve Progress to Raydium ($69K)**, **Rug Risk Meter**, whale pumps, jeet dumps & instant `APE 0.5 / 1 / 2 SOL` + `SELL 50% / DUMP 100%` |
| **🔌 Web3 Wallet Connect** | Connect **Phantom (Solana Devnet)** or **MetaMask** to flex your address on the Leaderboard & Degen Chat and inspect your live Solana Devnet SOL balance |
| **🔊 Live Social & Arcade UX** | Pure Web Audio API synth sound FX (no audio files needed), shaking live Whale Tape, Global Leaderboard & real-time Degen Chat |

---

## 🔐 Provably Fair Architecture

```mermaid
sequenceDiagram
    participant S as Server (FastAPI)
    participant P as Player (Browser)
    S->>P: Pre-Round Commit: SHA-256(server_seed)
    P->>S: Place Virtual SOL Bet + Auto-Cashout
    S-->>P: Live 5Hz Multiplier Stream (1.00x -> Crash)
    S->>P: Post-Round Reveal: server_seed + client_seed + nonce
    P->>S: Click Past Round Pill -> Verify SHA-256 Hash & Crash Point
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

### 🐳 Run with Docker
```bash
docker build -t pump-arena .
docker run -p 8098:8098 pump-arena
```

---

<p align="center">
  If you enjoy <strong>PUMP // ARENA</strong>, drop a ⭐ on GitHub!
</p>
