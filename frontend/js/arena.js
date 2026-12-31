(() => {
  let playerId = localStorage.getItem('pump_arena_pid');
  if (!playerId) {
    playerId = 'deg_' + Math.random().toString(36).slice(2, 10);
    localStorage.setItem('pump_arena_pid', playerId);
  }
  let playerName = localStorage.getItem('pump_arena_name') || `Degen_${playerId.slice(-4)}`;
  const urlParams = new URLSearchParams(location.search);
  let activeRoom = (urlParams.get('room') || '').trim().toUpperCase();
  let wsConn = null;

  const st = {
    crash: null,
    meme: null,
    lastCrashPhase: null,
    lastMemeStatus: null,
    autoSniper: false,
  };

  function toast(msg, isErr = false) {
    const box = document.getElementById('toastStack');
    const el = document.createElement('div');
    el.className = `toast ${isErr ? 'err' : ''}`;
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => el.remove(), 3500);
  }

  function drawCrashCanvas(crash) {
    const canvas = document.getElementById('crashCanvas');
    if (!canvas || !crash) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    // Subtle grid
    ctx.strokeStyle = 'rgba(255,255,255,0.05)';
    ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 64) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 0; y < H; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

    const pts = crash.curve || [];
    if (pts.length < 2) return;

    const maxT = Math.max(8, pts[pts.length - 1].t);
    const maxM = Math.max(2.2, pts[pts.length - 1].m * 1.15);
    const color = crash.phase === 'CRASHED' ? '#ff2e63' : '#00ff88';

    ctx.beginPath();
    pts.forEach((pt, i) => {
      const x = 24 + (pt.t / maxT) * (W - 48);
      const y = H - 24 - ((pt.m - 1.0) / (maxM - 1.0)) * (H - 56);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = color;
    ctx.lineWidth = 4;
    ctx.shadowColor = color;
    ctx.shadowBlur = 16;
    ctx.stroke();
    ctx.shadowBlur = 0;
  }

  function drawMemeCanvas(meme) {
    const canvas = document.getElementById('memeCanvas');
    if (!canvas || !meme) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    const pts = meme.points || [];
    if (pts.length < 2) return;

    const vals = pts.map((p) => p.mc);
    const minV = Math.min(...vals) * 0.9;
    const maxV = Math.max(...vals, 10) * 1.08;
    const span = maxV - minV || 1;
    const color = meme.status === 'RUGGED' ? '#ff2e63' : '#00ff88';

    ctx.beginPath();
    pts.forEach((pt, i) => {
      const x = 16 + (i / Math.max(1, pts.length - 1)) * (W - 32);
      const y = H - 20 - ((pt.mc - minV) / span) * (H - 40);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = color;
    ctx.lineWidth = 3;
    ctx.stroke();

    // Fill area under curve
    ctx.lineTo(W - 16, H - 16);
    ctx.lineTo(16, H - 16);
    ctx.closePath();
    ctx.fillStyle = meme.status === 'RUGGED' ? 'rgba(255,46,99,0.14)' : 'rgba(0,255,136,0.12)';
    ctx.fill();
  }

  function renderState(data) {
    if (!data) return;

    if (data.player) {
      document.getElementById('playerBal').textContent = `${Number(data.player.balance).toFixed(2)} SOL`;
      st.autoSniper = Boolean(data.player.auto_sniper);
      const snBtn = document.getElementById('btnAutoSniper');
      if (snBtn) {
        snBtn.textContent = st.autoSniper ? '🤖 SNIPER: ON' : '🤖 SNIPER: OFF';
        snBtn.classList.toggle('sniper-on', st.autoSniper);
      }
    }

    // 0. 3-MIN BATTLE ROOM BANNER
    const bBanner = document.getElementById('battleBanner');
    if (bBanner && data.room) {
      bBanner.classList.remove('hidden');
      const r = data.room;
      document.getElementById('battleCodeLbl').textContent = r.code;
      const mins = String(Math.floor(r.remaining_sec / 60)).padStart(2, '0');
      const secs = String(r.remaining_sec % 60).padStart(2, '0');
      document.getElementById('battleTimerLbl').textContent = r.status === 'LIVE' ? `${mins}:${secs}` : `🏆 WINNER: ${r.winner || 'TIE'}`;
      document.getElementById('battleStandings').innerHTML = (r.standings || [])
        .map((s, idx) => `<span class="battle-chip">#${idx + 1} <strong>${s.name}</strong> <span class="${s.battle_pnl >= 0 ? 'green' : 'pink'}">${s.battle_pnl >= 0 ? '+' : ''}${s.battle_pnl.toFixed(2)} SOL</span></span>`)
        .join('');
    } else if (bBanner && !activeRoom) {
      bBanner.classList.add('hidden');
    }

    // 1. CRASH
    const c = data.crash;
    if (c) {
      st.crash = c;
      if (st.lastCrashPhase === 'RUNNING' && c.phase === 'CRASHED') ArenaSFX.play('rug');
      st.lastCrashPhase = c.phase;

      document.getElementById('crashRoundLbl').textContent = `#${c.nonce}`;
      document.getElementById('crashHashShort').textContent = `${(c.seed_hash || '').slice(0, 28)}...`;

      const multEl = document.getElementById('crashMultBig');
      const subEl = document.getElementById('crashSubTxt');
      const phaseBadge = document.getElementById('crashPhaseBadge');
      const actBtn = document.getElementById('btnCrashAction');

      const myBet = (c.bets || []).find((b) => b.player_id === playerId);
      const betAmt = parseFloat(document.getElementById('crashBetAmt').value) || 1.0;

      if (c.phase === 'BETTING') {
        multEl.textContent = `${c.countdown.toFixed(1)}s`;
        multEl.className = 'mult-big amber';
        subEl.textContent = 'PLACE YOUR VIRTUAL SOL BETS';
        phaseBadge.textContent = 'BETTING';
        phaseBadge.className = 'badge badge-amber';
        if (myBet) {
          actBtn.textContent = `BET LOCKED (${myBet.amount.toFixed(2)} SOL)`;
          actBtn.className = 'btn-mega btn-warn';
        } else {
          actBtn.textContent = `PLACE BET (${betAmt.toFixed(2)} SOL)`;
          actBtn.className = 'btn-mega btn-green';
        }
      } else if (c.phase === 'RUNNING') {
        multEl.textContent = `${c.mult.toFixed(2)}x`;
        multEl.className = 'mult-big green';
        subEl.textContent = 'ROCKET FLYING — CASH OUT BEFORE RUG!';
        phaseBadge.textContent = 'LIVE';
        phaseBadge.className = 'badge badge-green';
        if (myBet && !myBet.cashed_out) {
          const est = (myBet.amount * c.mult).toFixed(2);
          actBtn.textContent = `💰 CASH OUT (${est} SOL)`;
          actBtn.className = 'btn-mega btn-warn';
        } else if (myBet && myBet.cashed_out) {
          actBtn.textContent = `✅ CASHED OUT @ ${myBet.cashout_mult.toFixed(2)}x`;
          actBtn.className = 'btn-mega btn-green';
        } else {
          actBtn.textContent = 'ROUND IN PROGRESS...';
          actBtn.className = 'btn-mega btn-sell';
        }
      } else {
        multEl.textContent = `RUGGED @ ${c.mult.toFixed(2)}x`;
        multEl.className = 'mult-big pink';
        subEl.textContent = 'NEXT PROVABLY FAIR ROUND STARTING...';
        phaseBadge.textContent = 'CRASHED';
        phaseBadge.className = 'badge badge-pink';
        actBtn.textContent = 'NEXT ROUND IN 3s...';
        actBtn.className = 'btn-mega btn-sell';
      }

      const histEl = document.getElementById('crashHistory');
      if (histEl && c.history) {
        histEl.innerHTML = c.history
          .map((h, idx) => {
            const cls = h.crash_point >= 5 ? 'high' : h.crash_point >= 2 ? 'mid' : 'low';
            return `<span class="hist-pill ${cls}" onclick="window.openVerify(${idx})" title="Click to verify SHA-256 proof">${h.crash_point.toFixed(2)}x</span>`;
          })
          .join('');
      }
      drawCrashCanvas(c);
    }

    // 2. MEME BONDING CURVE
    const m = data.meme;
    if (m) {
      if (st.lastMemeStatus === 'LIVE' && m.status === 'RUGGED') ArenaSFX.play('rug');
      if (st.lastMemeStatus === 'LIVE' && m.status === 'GRADUATED') ArenaSFX.play('win');
      st.lastMemeStatus = m.status;
      st.meme = m;

      document.getElementById('memeTickerTitle').textContent = `${m.emoji} ${m.ticker}`;
      document.getElementById('memeNameSub').textContent = m.name;
      const pumpLink = document.getElementById('memePumpLink');
      if (pumpLink) {
        if (m.pump_url) {
          pumpLink.href = m.pump_url;
          pumpLink.classList.remove('hidden');
        } else {
          pumpLink.classList.add('hidden');
        }
      }
      const mb = document.getElementById('memeStatusBadge');
      if (m.source === 'PUMPFUN') {
        mb.textContent = '🟢 PUMP.FUN LIVE';
        mb.className = 'badge badge-green';
      } else {
        mb.textContent = m.status === 'LIVE' ? '🟡 SIM CURVE' : m.status;
        mb.className = `badge ${m.status === 'LIVE' ? 'badge-amber' : m.status === 'GRADUATED' ? 'badge-green' : 'badge-pink'}`;
      }

      const radar = document.getElementById('pumpRadarStrip');
      if (radar && m.live_launches && m.live_launches.length > 0) {
        radar.innerHTML =
          '<span class="cyan" style="font-size:10px;font-weight:800;">📡 LIVE LAUNCHES:</span> ' +
          m.live_launches
            .map((lk) => {
              const active = lk.mint === m.mint ? 'high' : 'mid';
              return `<span class="hist-pill ${active}" onclick="window.selectPumpToken('${lk.mint}')" title="Click to paper-trade real Pump.fun token">${lk.ticker} $${lk.mc_k.toFixed(1)}K</span>`;
            })
            .join('');
      }

      document.getElementById('memeMc').textContent = `$${m.mc_k.toFixed(1)}K`;
      document.getElementById('memeAth').textContent = `$${m.ath_mc_k.toFixed(1)}K`;
      const rm = m.rug_meter || { score: m.rug_risk, label: 'RISK', color: 'pink', dd_pct: 0 };
      const riskEl = document.getElementById('memeRisk');
      riskEl.textContent = `${rm.score}% • ${rm.label}`;
      riskEl.className = rm.color;
      document.getElementById('memeCurvePct').textContent = `${m.curve_pct.toFixed(1)}%`;
      document.getElementById('memeCurveFill').style.width = `${Math.min(100, m.curve_pct)}%`;

      const gy = document.getElementById('rugGraveyard');
      if (gy && m.graveyard) {
        gy.innerHTML =
          '<span class="pink" style="font-size:10px;font-weight:800;">☠️ RUG GRAVEYARD:</span> ' +
          m.graveyard
            .map((g) => `<span class="hist-pill low" title="Peak ATH $${g.ath_k}K">${g.ticker} ${g.drop_pct}%</span>`)
            .join('');
      }

      const pnlEl = document.getElementById('memeMyPnl');
      if (m.my_position) {
        const p = m.my_position;
        pnlEl.textContent = `${p.pnl_sol >= 0 ? '+' : ''}${p.pnl_sol.toFixed(2)} (${p.pnl_pct >= 0 ? '+' : ''}${p.pnl_pct}%)`;
        pnlEl.className = p.pnl_sol >= 0 ? 'green' : 'pink';
      } else {
        pnlEl.textContent = '0.00 SOL';
        pnlEl.className = 'muted';
      }

      const mh = document.getElementById('memeHistory');
      if (mh && m.history) {
        mh.innerHTML = m.history
          .map((h) => `<span class="hist-pill ${h.result.includes('RAYDIUM') ? 'high' : 'low'}">${h.ticker} ${h.result}</span>`)
          .join('');
      }
      drawMemeCanvas(m);
    }

    // 3. TAPE
    const tapeEl = document.getElementById('tapeStrip');
    if (tapeEl && data.tape && data.tape.length) {
      tapeEl.innerHTML = data.tape
        .slice(0, 10)
        .map((t) => `<span class="tape-pill ${t.color}">${t.user}: ${t.text}</span>`)
        .join('');
    }

    // 4. LEADERBOARD
    const lb = document.getElementById('leaderboardBody');
    if (lb && data.leaderboard) {
      lb.innerHTML = data.leaderboard
        .map((u, i) => `
          <tr>
            <td class="amber">${i + 1}</td>
            <td><strong>${u.name}</strong></td>
            <td class="num green">${Number(u.balance).toFixed(2)}</td>
            <td class="num ${u.pnl >= 0 ? 'green' : 'pink'}">${u.pnl >= 0 ? '+' : ''}${Number(u.pnl).toFixed(2)}</td>
          </tr>
        `)
        .join('');
    }

    // 5. CHAT
    const chatBox = document.getElementById('chatMessages');
    if (chatBox && data.chat) {
      const prevCount = chatBox.childElementCount;
      if (prevCount !== data.chat.length) {
        chatBox.innerHTML = data.chat
          .map((c) => `<div class="chat-line ${c.is_sys ? 'sys' : ''}"><strong>${c.user}:</strong> ${c.text}</div>`)
          .join('');
        chatBox.scrollTop = chatBox.scrollHeight;
      }
    }
  }

  function connectWS() {
    if (wsConn) { try { wsConn.close(); } catch (_) {} }
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    const roomQ = activeRoom ? `&room=${encodeURIComponent(activeRoom)}` : '';
    const ws = new WebSocket(`${proto}://${location.host}/ws/arena?player_id=${encodeURIComponent(playerId)}${roomQ}`);
    wsConn = ws;
    const badge = document.getElementById('wsBadge');
    ws.onopen = () => { badge.textContent = 'LIVE'; badge.className = 'badge badge-green'; };
    ws.onmessage = (ev) => { try { renderState(JSON.parse(ev.data)); } catch (_) {} };
    ws.onclose = () => {
      if (wsConn !== ws) return;
      badge.textContent = 'RECONNECT';
      badge.className = 'badge badge-pink';
      setTimeout(connectWS, 2000);
    };
  }

  window.openVerify = (idx) => {
    const h = st.crash?.history?.[idx];
    if (!h) return;
    document.getElementById('vfServerSeed').value = h.server_seed;
    document.getElementById('vfServerHash').value = h.server_seed_hash;
    document.getElementById('vfClientSeed').value = h.client_seed;
    document.getElementById('vfNonce').value = h.nonce;
    document.getElementById('fairModal').classList.remove('hidden');
    document.getElementById('btnRunVerify').click();
  };

  window.selectPumpToken = async (mint) => {
    const r = await fetch('/api/meme/select', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mint }),
    });
    const d = await r.json();
    if (d.ok) { ArenaSFX.play('buy'); toast(`Locked onto LIVE Pump.fun token ${d.ticker}!`); }
    else toast(d.error || 'Switch failed', true);
  };

  function downloadFlexCard() {
    const c = document.createElement('canvas');
    c.width = 960;
    c.height = 540;
    const ctx = c.getContext('2d');
    const grad = ctx.createLinearGradient(0, 0, 960, 540);
    grad.addColorStop(0, '#05070c');
    grad.addColorStop(1, '#0c1a26');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 960, 540);

    ctx.strokeStyle = '#00ff88';
    ctx.lineWidth = 4;
    ctx.strokeRect(18, 18, 924, 504);

    ctx.fillStyle = '#00ff88';
    ctx.font = 'bold 34px Consolas, monospace';
    ctx.fillText('⚡ PUMP // ARENA — VERIFIED PLAY-MONEY FLEX', 48, 82);

    ctx.fillStyle = '#94a3b8';
    ctx.font = 'bold 24px Consolas, monospace';
    ctx.fillText(`PLAYER: ${playerName}`, 48, 150);

    const balTxt = document.getElementById('playerBal')?.textContent || '10.00 SOL';
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 88px Consolas, monospace';
    ctx.fillText(balTxt, 48, 275);

    const tk = st.meme?.ticker || '$PUMP';
    const pnlTxt = document.getElementById('memeMyPnl')?.textContent || '0.00 SOL';
    ctx.fillStyle = '#ffbe0b';
    ctx.font = 'bold 30px Consolas, monospace';
    ctx.fillText(`ACTIVE COIN: ${tk}   |   OPEN PNL: ${pnlTxt}`, 48, 360);

    ctx.fillStyle = '#00e5ff';
    ctx.font = 'bold 22px Consolas, monospace';
    ctx.fillText('PLAY FREE: pump-arena.onrender.com   •   github.com/karidasd/pump-arena', 48, 470);

    const a = document.createElement('a');
    a.download = `pump-arena-flex-${Date.now()}.png`;
    a.href = c.toDataURL('image/png');
    a.click();
    toast('📸 Flex PnL Card downloaded!');
  }

  async function initPlayer() {
    const r = await fetch('/api/player/init', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ player_id: playerId, name: playerName }),
    });
    const d = await r.json();
    if (d.state) renderState(d.state);
  }

  function bindUI() {
    document.querySelectorAll('.btn-q').forEach((b) => {
      b.addEventListener('click', () => { document.getElementById('crashBetAmt').value = b.dataset.bet; });
    });

    document.getElementById('btnCrashAction').addEventListener('click', async () => {
      if (!st.crash) return;
      if (st.crash.phase === 'BETTING') {
        const amount = parseFloat(document.getElementById('crashBetAmt').value) || 1.0;
        const auto_cashout = parseFloat(document.getElementById('crashAutoOut').value) || 0.0;
        const r = await fetch('/api/crash/bet', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ player_id: playerId, name: playerName, amount, auto_cashout }),
        });
        const d = await r.json();
        if (d.ok) { ArenaSFX.play('buy'); toast(`Bet placed: ${amount.toFixed(2)} SOL`); }
        else toast(d.error || 'Bet rejected', true);
      } else if (st.crash.phase === 'RUNNING') {
        const r = await fetch('/api/crash/cashout', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ player_id: playerId }),
        });
        const d = await r.json();
        if (d.ok) { ArenaSFX.play('win'); toast(`💰 Cashed out ${d.mult}x (+${d.profit} SOL)!`); }
        else toast(d.error || 'Cannot cash out', true);
      }
    });

    document.querySelectorAll('.btn-ape.btn-buy').forEach((b) => {
      b.addEventListener('click', async () => {
        const sol_amount = parseFloat(b.dataset.sol);
        const r = await fetch('/api/meme/buy', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ player_id: playerId, name: playerName, sol_amount }),
        });
        const d = await r.json();
        if (d.ok) { ArenaSFX.play('buy'); toast(`Aped ${sol_amount} SOL!`); }
        else toast(d.error || 'Buy failed', true);
      });
    });

    const sellMeme = async (fraction) => {
      const r = await fetch('/api/meme/sell', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: playerId, fraction }),
      });
      const d = await r.json();
      if (d.ok) {
        ArenaSFX.play(d.profit >= 0 ? 'win' : 'buy');
        toast(`Sold for ${d.sol_out} SOL (${d.profit >= 0 ? '+' : ''}${d.profit})`);
      } else toast(d.error || 'Sell failed', true);
    };
    document.getElementById('btnSell50').addEventListener('click', () => sellMeme(0.5));
    document.getElementById('btnSell100').addEventListener('click', () => sellMeme(1.0));

    document.getElementById('btnFaucet').addEventListener('click', async () => {
      const r = await fetch('/api/player/faucet', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: playerId }),
      });
      const d = await r.json();
      toast(d.ok ? d.message : d.error, !d.ok);
    });

    // Chat
    const sendChat = async () => {
      const inp = document.getElementById('chatInput');
      const text = inp.value.trim();
      if (!text) return;
      inp.value = '';
      await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: playerId, name: playerName, text }),
      });
    };
    document.getElementById('btnSendChat').addEventListener('click', sendChat);
    document.getElementById('chatInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') sendChat(); });

    // Auto-Sniper Bot Toggle
    document.getElementById('btnAutoSniper').addEventListener('click', async () => {
      const next = !st.autoSniper;
      const r = await fetch('/api/player/sniper', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: playerId, enabled: next }),
      });
      const d = await r.json();
      if (d.ok) {
        ArenaSFX.play('buy');
        toast(d.auto_sniper ? '🤖 AI Auto-Sniper ACTIVATED!' : '🤖 AI Auto-Sniper paused.');
      }
    });

    // 3-Minute Battle Rooms Modal
    const bModal = document.getElementById('battleModal');
    document.getElementById('btnBattleModal').addEventListener('click', () => bModal.classList.remove('hidden'));
    document.getElementById('closeBattleBtn').addEventListener('click', () => bModal.classList.add('hidden'));

    const enterRoom = (code) => {
      activeRoom = code.toUpperCase();
      const url = `${location.origin}${location.pathname}?room=${encodeURIComponent(activeRoom)}`;
      history.replaceState(null, '', `?room=${encodeURIComponent(activeRoom)}`);
      bModal.classList.add('hidden');
      connectWS();
      navigator.clipboard?.writeText(url).catch(() => {});
      toast(`⚔️ Joined ${activeRoom}! Invite link copied.`);
    };

    document.getElementById('btnCreateBattle').addEventListener('click', async () => {
      const r = await fetch('/api/room/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: playerId, name: playerName }),
      });
      const d = await r.json();
      if (d.ok) { ArenaSFX.play('win'); enterRoom(d.code); }
    });

    document.getElementById('btnJoinBattle').addEventListener('click', async () => {
      const code = document.getElementById('inpRoomCode').value.trim().toUpperCase();
      if (!code) return;
      const r = await fetch('/api/room/join', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ room_code: code, player_id: playerId, name: playerName }),
      });
      const d = await r.json();
      if (d.ok) { ArenaSFX.play('buy'); enterRoom(d.code); }
      else toast(d.error || 'Room not found', true);
    });

    document.getElementById('btnCopyRoomLink').addEventListener('click', () => {
      const url = `${location.origin}${location.pathname}?room=${encodeURIComponent(activeRoom)}`;
      navigator.clipboard?.writeText(url).catch(() => {});
      toast('📋 Battle Invite URL copied!');
    });

    // Sound toggle & Flex Card
    document.getElementById('btnFlexCard').addEventListener('click', downloadFlexCard);
    const sBtn = document.getElementById('btnSound');
    sBtn.addEventListener('click', () => {
      ArenaSFX.enabled = !ArenaSFX.enabled;
      sBtn.classList.toggle('active', ArenaSFX.enabled);
      sBtn.textContent = ArenaSFX.enabled ? '🔊 SFX' : '🔇 MUTE';
    });

    // Fair Modal
    document.getElementById('btnFairModal').addEventListener('click', () => document.getElementById('fairModal').classList.remove('hidden'));
    document.getElementById('closeFairBtn').addEventListener('click', () => document.getElementById('fairModal').classList.add('hidden'));
    document.getElementById('btnRunVerify').addEventListener('click', async () => {
      const body = {
        server_seed: document.getElementById('vfServerSeed').value.trim(),
        server_seed_hash: document.getElementById('vfServerHash').value.trim(),
        client_seed: document.getElementById('vfClientSeed').value.trim(),
        nonce: parseInt(document.getElementById('vfNonce').value, 10) || 1,
      };
      const r = await fetch('/api/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      const d = await r.json();
      const resEl = document.getElementById('vfResult');
      if (d.hash_matches) {
        resEl.innerHTML = `<span class="green">✅ VERIFIED FAIR!</span><br/>Crash Point: <strong>${d.crash_point}x</strong><br/>SHA-256 Match: <code>${d.computed_hash.slice(0, 32)}...</code>`;
      } else {
        resEl.innerHTML = `<span class="pink">❌ HASH MISMATCH</span><br/>Computed: <code>${d.computed_hash}</code>`;
      }
    });

    // Web3 Wallet Connect (Phantom Solana Devnet & MetaMask Testnet)
    const wModal = document.getElementById('walletModal');
    const wInfo = document.getElementById('walletInfoBox');
    document.getElementById('btnWallet').addEventListener('click', () => wModal.classList.remove('hidden'));
    document.getElementById('closeWalletBtn').addEventListener('click', () => wModal.classList.add('hidden'));

    document.getElementById('btnConnectPhantom').addEventListener('click', async () => {
      if (!window.solana || !window.solana.isPhantom) {
        wInfo.innerHTML = '<span class="pink">Phantom Wallet not detected.</span> Install Phantom browser extension to connect Solana Devnet.';
        return;
      }
      try {
        const resp = await window.solana.connect();
        const pub = resp.publicKey.toString();
        const shortAddr = `${pub.slice(0, 4)}..${pub.slice(-4)}`;
        playerName = `👻 ${shortAddr}`;
        localStorage.setItem('pump_arena_name', playerName);
        document.getElementById('btnWallet').textContent = `${shortAddr} • DEVNET`;
        // Fetch Solana Devnet balance (read-only public RPC)
        let devSol = '--';
        try {
          const rpc = await fetch('https://api.devnet.solana.com', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'getBalance', params: [pub] }),
          });
          const rj = await rpc.json();
          if (rj.result?.value !== undefined) devSol = (rj.result.value / 1e9).toFixed(3);
        } catch (_) {}
        wInfo.innerHTML = `<span class="green">✅ Connected Phantom:</span> ${pub}<br/>Solana Devnet Balance: <strong class="cyan">${devSol} SOL</strong>`;
        await initPlayer();
        toast(`Connected Phantom (${shortAddr})`);
      } catch (e) {
        wInfo.innerHTML = `<span class="pink">Connection cancelled: ${e.message}</span>`;
      }
    });

    document.getElementById('btnConnectMetaMask').addEventListener('click', async () => {
      if (!window.ethereum) {
        wInfo.innerHTML = '<span class="pink">MetaMask not detected.</span> Install MetaMask browser extension to connect.';
        return;
      }
      try {
        const accts = await window.ethereum.request({ method: 'eth_requestAccounts' });
        const addr = accts[0];
        const shortAddr = `${addr.slice(0, 6)}..${addr.slice(-4)}`;
        playerName = `🦊 ${shortAddr}`;
        localStorage.setItem('pump_arena_name', playerName);
        document.getElementById('btnWallet').textContent = `${shortAddr} • EVM`;
        wInfo.innerHTML = `<span class="green">✅ Connected MetaMask:</span> ${addr}`;
        await initPlayer();
        toast(`Connected MetaMask (${shortAddr})`);
      } catch (e) {
        wInfo.innerHTML = `<span class="pink">Connection cancelled: ${e.message}</span>`;
      }
    });
  }

  document.addEventListener('DOMContentLoaded', async () => {
    bindUI();
    await initPlayer();
    if (activeRoom) {
      await fetch('/api/room/join', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ room_code: activeRoom, player_id: playerId, name: playerName }),
      }).catch(() => {});
    }
    connectWS();
  });
})();
