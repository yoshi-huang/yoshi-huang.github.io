/**
 * ui.js — 視圖層
 *
 * 不做任何 TCP 計算；只讀取 tcpSession.snapshot 和 session.getPacket()。
 *
 * 功能：
 *  - 封包段時序圖（滑鼠拖曳與右鍵、觸控點選編輯）
 *  - 依選取時間同步更新傳送端、接收端、視窗歷史與事件紀錄
 */

'use strict';

(function () {

// ── DOM refs ─────────────────────────────────────────────
const $ = id => document.getElementById(id);
const dispCwnd     = $('disp-cwnd');
const dispSsthresh = $('disp-ssthresh');
const dispNextAck  = $('disp-nextack');
const dispDupAck   = $('disp-dupack');
const dispState    = $('disp-state');
const eventLogEl   = $('event-log');
const analysisPanel = $('analysis-panel');
const analysisButton = $('btn-analysis');
const analysisTime = $('analysis-time');
const analysisReadout = $('analysis-readout');
const toast        = $('explanation-toast');
const btnReset     = $('btn-reset');
const initialSsthreshInput = $('initial-ssthresh');
const btnApplySsthresh = $('btn-apply-ssthresh');
const initialRtoInput = $('initial-rto');
const btnApplyRto = $('btn-apply-rto');
const totalPacketsInput = $('total-packets');
const btnApplyPackets = $('btn-apply-packets');
const rwndInput = $('rwnd-input');
const rwndValue = $('rwnd-value');
const sheet = $('seq-sheet');
const axis = $('seq-axis');
const canvas = $('seq-canvas');
const ctx = canvas.getContext('2d');
const timeScrubber = $('time-scrubber');
const timeReadout = $('time-readout');
const eventStepBtn = $('event-step');
const eventPlayBtn = $('event-play');
const eventPauseBtn = $('event-pause');
const eventCaption = $('event-caption');
const analysisNote = $('analysis-note');
const seqScroll    = $('seq-scroll');
const tooltipEl    = $('seq-tooltip');
let eventLogSource = null;
let eventLogRows = [];
let visibleLogCount = -1;
let currentLogIndex = -1;

// 窗口面板 DOM
const wndSenderTime  = $('wnd-sender-time');
const [senderCwnd, senderPending, senderEnd] = $('wnd-sender-meta').querySelectorAll('strong');
const wndSenderList  = $('wnd-sender-list');
const wndRecvTime    = $('wnd-receiver-time');
const [receiverNext, receiverAck, receiverRwnd] = $('wnd-receiver-meta').querySelectorAll('strong');
const wndRecvList    = $('wnd-receiver-list');

// ── 模組依賴（只讀）──────────────────────────────────────
const session = window.tcpSession;
const RTT     = window.RTT_UNIT;
const PROP    = window.PROP_DELAY;
const theme   = getComputedStyle(document.documentElement);
const fontFamily = theme.fontFamily;
const dataColor = theme.getPropertyValue('--blue').trim();
const ackColor = theme.getPropertyValue('--ack').trim();
const retxColor = theme.getPropertyValue('--purple').trim();
const dupColor = theme.getPropertyValue('--amber').trim();
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const senderSquares = document.querySelectorAll('#wnd-sender .packet-flow rect');
const receiverSquares = document.querySelectorAll('#wnd-receiver .packet-flow rect');

// ── Canvas ───────────────────────────────────────────────
let chart;

// ─────────────────────────────────────────────────────────
// 時間向右遞增，每個封包段的 DATA 與 ACK 共用一條水平線。
// ─────────────────────────────────────────────────────────
const LABEL_COL = 42;
const LABEL_W = LABEL_COL + 22;
const PAD_RIGHT = 30;
let ROW_H = 20;
const AXIS_H = 43;
const PAD_BOT = 6;
let TIME_SCALE = 1;
let viewLeft = 0;
let CANVAS_W = 0;
let CANVAS_H = 0;
let MAX_TIME = 0;
const tracks = [];
const transmissions = new Map();

// ── 命中偵測 ─────────────────────────────────────────────
let hitTargets = [];   // { seq, kind, tipX, tipY, r }

// ── 拖曳狀態 ─────────────────────────────────────────────
let drag = null;   // { seq, startMouseX, startArrivalTime, timeScale }

// ── 檢查模式 ─────────────────────────────────────────────
// 滑鼠在 Canvas 上移動時，我們追蹤游標的「時間座標」
// 並在兩側時間線上繪製當時的窗口高亮
let hoverTime = null;   // 點選、拖曳時間軸或播放選定的時間，null 表示最終狀態
let tracedSeq = null;
let animationFrame = 0;
let chartFrame = 0;
let playbackTimer = 0;
let playingEvents = false;
let playbackUnit = 'event';
let chartUnit = 'event';
let playbackTime = -1;
let playbackIndex = 0;
let eventSequence = [];
let eventSequenceSnapshot = null;
let lastCompletedEventCursor = null;
let activeAnimationEvents = [];
let activeAnimationProgress = 0;
let activeAnimationStartTime = -1;
let lastSenderRowsSignature = null;
let lastReceiverRowsSignature = null;

// ─────────────────────────────────────────────────────────
//  初始化
// ─────────────────────────────────────────────────────────
function init() {
  bindTermTips();
  chart = new window.CwndChart('cwnd-chart');
  $('playback-unit').querySelector('[data-unit="rtt"]').title = `每步前進一個基準 RTT（${RTT} ms）`;
  bindUnitSwitch('playback-unit', unit => {
    stopEventPlayback();
    playbackUnit = unit;
    refreshEventSequence(session.snapshot);
    eventCaption.textContent = unit === 'rtt' ? 'RTT 是送出資料到收到 ACK 的往返時間' : analysisNote.textContent;
  });
  bindUnitSwitch('chart-unit', unit => {
    chartUnit = unit;
    chart.canvas.style.cursor = unit === 'rtt' ? 'pointer' : '';
    drawAnalysis(session.snapshot, hoverTime, true);
  });
  analysisButton.addEventListener('click', () => {
    analysisPanel.showModal();
    analysisButton.setAttribute('aria-expanded', 'true');
    chart.resize();
    drawAnalysis(session.snapshot, hoverTime, true);
  });
  $('close-analysis').addEventListener('click', closeAnalysis);
  analysisPanel.addEventListener('cancel', e => {
    e.preventDefault();
    closeAnalysis();
  });
  analysisPanel.addEventListener('close', () => analysisButton.setAttribute('aria-expanded', 'false'));
  analysisPanel.addEventListener('click', e => {
    if (e.target !== analysisPanel) return;
    const {left, right, top, bottom} = analysisPanel.getBoundingClientRect();
    if (e.clientX < left || e.clientX > right || e.clientY < top || e.clientY > bottom) closeAnalysis();
  });

  bindCanvasInput(seekTime);
  for (const list of [wndSenderList, wndRecvList]) {
    list.addEventListener('mouseover', e => tracePacket(Number(e.target.dataset.seq) || null));
    list.addEventListener('mouseleave', () => tracePacket(null));
  }
  btnReset.addEventListener('click', () => {
    resetPlayhead();
    session.reset();
    initialSsthreshInput.value = session.getInitialSsthresh();
    initialRtoInput.value = session.getInitialRto();
    totalPacketsInput.value = session.getMaxPackets();
    renderAll();
    _hideTooltip();
  });

  const applyInitialSsthresh = () => {
    if (!initialSsthreshInput.reportValidity()) return;
    const value = Number(initialSsthreshInput.value);
    if (!session.setInitialSsthresh(value)) return;
    initialSsthreshInput.value = session.getInitialSsthresh();
    resetPlayhead();
    renderAll();
    showToast(`模擬已重置，初始 ssthresh = ${session.getInitialSsthresh()} MSS。`);
  };
  btnApplySsthresh.addEventListener('click', applyInitialSsthresh);
  initialSsthreshInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') applyInitialSsthresh();
  });

  const applyInitialRto = () => {
    if (!initialRtoInput.reportValidity()) return;
    const value = Number(initialRtoInput.value);
    if (!session.setInitialRto(value)) return;
    initialRtoInput.value = session.getInitialRto();
    resetPlayhead();
    renderAll();
    showToast(`模擬已重置，初始 RTO = ${session.getInitialRto()} ms。`);
  };
  btnApplyRto.addEventListener('click', applyInitialRto);
  initialRtoInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') applyInitialRto();
  });

  const applyMaxPackets = () => {
    if (!totalPacketsInput.reportValidity()) return;
    if (!session.setMaxPackets(Number(totalPacketsInput.value))) return;
    totalPacketsInput.value = session.getMaxPackets();
    syncRwndControl();
    resetPlayhead();
    renderAll();
    showToast(`模擬已重置，總封包段數設為 ${session.getMaxPackets()}。`);
  };
  btnApplyPackets.addEventListener('click', applyMaxPackets);
  totalPacketsInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') applyMaxPackets();
  });

  syncRwndControl();
  rwndInput.addEventListener('input', () => {
    stopEventPlayback();
    session.setRwnd(Number(rwndInput.value));
    syncRwndControl();
    renderAll();
  });

  function seekTime(time) {
    stopEventPlayback();
    lastCompletedEventCursor = null;
    hoverTime = Math.max(0, Math.min(MAX_TIME, Math.round(time)));
    playbackTime = hoverTime;
    refreshEventSequence(session.snapshot);
    revealTimelineTime(hoverTime);
    drawDiagram(session.snapshot);
    renderTimeViews(session.snapshot, hoverTime);
  }
  for (const input of [timeScrubber, analysisTime]) {
    input.addEventListener('input', () => seekTime(input.valueAsNumber));
    input.addEventListener('keydown', event => {
      // 即使滑桿已經在端點，也能用 Home / End 將畫面捲回該時刻。
      if (event.key !== 'Home' && event.key !== 'End') return;
      event.preventDefault();
      seekTime(event.key === 'Home' ? 0 : MAX_TIME);
    });
  }
  chart.canvas.addEventListener('click', event => {
    const time = chart.timeAtTick(event.offsetX);
    if (time !== null) {
      seekTime(time);
      eventLogEl.scrollTop = 0;
    }
  });
  axis.title = `點選刻度檢視時間，1 個基準 RTT = ${RTT} ms`;
  axis.addEventListener('click', event => {
    if (event.offsetX < LABEL_COL) return;
    const time = xt(event.offsetX);
    seekTime(event.offsetY < AXIS_H / 2 ? time : Math.round(time / RTT) * RTT);
  });

  eventStepBtn.addEventListener('click', () => {
    stopEventPlayback();
    playNextEvent(false);
  });
  eventPlayBtn.addEventListener('click', () => {
    stopEventPlayback();
    if (playbackTime < 0 || playbackIndex >= eventSequence.length) {
      playbackTime = -1; playbackIndex = 0; lastCompletedEventCursor = null;
    }
    playingEvents = true;
    eventPlayBtn.disabled = true;
    eventPauseBtn.disabled = false;
    playNextEvent(true);
  });
  eventPauseBtn.addEventListener('click', pauseEventPlayback);

  window.addEventListener('resize', () => {
    if (analysisPanel.open) chart.resize();
    renderAll();
  });
  renderAll();
}

async function closeAnalysis() {
  if (!analysisPanel.open || analysisPanel.classList.contains('closing')) return;
  cancelAnimationFrame(chartFrame);
  analysisPanel.classList.add('closing');
  const motion = analysisPanel.getAnimations().find(a => a.animationName === 'panelExit');
  if (motion) await motion.finished.catch(() => {});
  analysisPanel.close();
  analysisPanel.classList.remove('closing');
}

// 狀態列與側欄會裁切溢出的內容，用頂層提示讓彈窗內外都能讀到同一份解說。
function bindTermTips() {
  let trigger, tip;
  function hide() {
    if (!tip) return;
    tip.hidePopover();
    trigger = tip = null;
  }
  function show(event) {
    const target = event.target.closest('[aria-describedby^="tcp-tip-"]');
    if (target === trigger) return;
    hide();
    if (!target) return;
    trigger = target;
    tip = $(target.getAttribute('aria-describedby'));
    tip.showPopover();
    const rect = target.getBoundingClientRect();
    const left = rect.left + (rect.width - tip.offsetWidth) / 2;
    const above = rect.top - tip.offsetHeight - 5;
    const below = rect.bottom + 5;
    const preferAbove = target.control === initialSsthreshInput || below + tip.offsetHeight > window.innerHeight - 8;
    tip.style.left = Math.max(8, Math.min(left, document.documentElement.clientWidth - tip.offsetWidth - 8)) + 'px';
    tip.style.top = (preferAbove && above >= 8 ? above : below) + 'px';
  }
  document.addEventListener('pointerover', show);
  document.addEventListener('pointerout', event => {
    if (event.pointerType !== 'touch' && !trigger?.contains(event.relatedTarget)) hide();
  });
  document.addEventListener('focusin', event => {
    if (event.target !== trigger?.control && event.target.matches(':focus-visible')) show(event);
  });
  document.addEventListener('focusout', event => {
    // 點擊標籤會把焦點交給對應的輸入欄，保留剛顯示的提示。
    if (event.target === trigger && event.relatedTarget === trigger.control) return;
    if (event.target === trigger || event.target === trigger?.control) hide();
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') hide(); });
  window.addEventListener('scroll', hide, true);
  window.addEventListener('resize', hide);
}

function bindUnitSwitch(id, select) {
  const buttons = $(id).querySelectorAll('button');
  for (const button of buttons) {
    button.addEventListener('click', () => {
      if (button.getAttribute('aria-pressed') === 'true') return;
      for (const item of buttons) item.setAttribute('aria-pressed', item === button);
      select(button.dataset.unit);
    });
  }
}

function drawAnalysis(snap, t, reveal = false) {
  if (!analysisPanel.open || analysisPanel.classList.contains('closing')) return;
  cancelAnimationFrame(chartFrame);
  analysisTime.value = timeScrubber.value;
  analysisReadout.value = timeReadout.value;
  analysisTime.setAttribute('aria-valuetext', timeReadout.value);
  fillTrack(analysisTime);
  renderEventLog(snap, t);
  if (!reveal || reducedMotion.matches) {
    chart.draw(snap.history, t, chartUnit, MAX_TIME);
    return;
  }
  const start = performance.now();
  const drawFrame = now => {
    const progress = Math.min(1, Math.max(0, (now - start) / 420));
    chart.draw(snap.history, t, chartUnit, MAX_TIME, 1 - (1 - progress) ** 2);
    if (progress < 1) chartFrame = requestAnimationFrame(drawFrame);
  };
  drawFrame(start);
}

// ─────────────────────────────────────────────────────────
//  全量渲染
// ─────────────────────────────────────────────────────────
function renderAll() {
  clearArrivalWaves();
  const snap = session.snapshot;
  layoutCanvas(snap);
  if (hoverTime !== null && hoverTime > MAX_TIME) playbackTime = hoverTime = MAX_TIME;
  for (const input of [timeScrubber, analysisTime]) {
    input.max = String(MAX_TIME);
    input.step = '1';
  }
  drawDiagram(snap);
  renderTimeViews(snap, hoverTime);
  timeScrubber.title = `累積確認 ${session.getMaxPackets()} 個封包段後停止`;
  refreshEventSequence(snap);
}

function formatRwnd(value) {
  return value === session.getMaxPackets() + 1 ? '無上限' : `${value} MSS`;
}

function fillTrack(input) {
  const fraction = (input.valueAsNumber - Number(input.min)) / (Number(input.max) - Number(input.min));
  input.style.setProperty('--progress', `${100 * fraction}%`);
}

function syncRwndControl() {
  rwndInput.max = String(session.getMaxPackets() + 1);
  rwndInput.value = String(session.getRwnd());
  rwndValue.value = formatRwnd(session.getRwnd());
  rwndInput.setAttribute('aria-valuetext', rwndValue.value);
  fillTrack(rwndInput);
}

function refreshEventSequence(snap) {
  if (snap !== eventSequenceSnapshot) {
    eventSequenceSnapshot = snap;
    lastCompletedEventCursor = null;
  }
  eventSequence = snap.drawEvents.flatMap((ev, sourceIndex) => {
    if (ev.kind === 'send' && ev.dropped) {
      const pkt = session.getPacket(ev.seq);
      const end = pkt?.arrivalTime ?? ev.t + PROP;
      return [{ ev: { ...ev, kind: 'loss' }, sourceIndex, time: lossPoint(ev.t, end) }];
    }
    if (ev.kind === 'ack' && ev.dropped) {
      return [{ ev: { ...ev, kind: 'ack-loss' }, sourceIndex, time: lossPoint(ev.tSend, ev.tArrive) }];
    }
    if (ev.kind === 'retx' && ev.dropped) {
      return [{ ev: { ...ev, kind: 'retx-loss' }, sourceIndex, time: lossPoint(ev.tSend, ev.tArrive) }];
    }
    return [{ ev, sourceIndex, time: ev.tArrive ?? ev.tSend ?? ev.t ?? 0 }];
  })
    .sort((a, b) => a.time - b.time || a.sourceIndex - b.sourceIndex);
  playbackIndex = eventSequence.findIndex(item => item.time > playbackTime + 0.001
    || (lastCompletedEventCursor
      && Math.abs(item.time - lastCompletedEventCursor.time) <= 0.001
      && item.sourceIndex > lastCompletedEventCursor.sourceIndex));
  if (playbackIndex < 0) playbackIndex = eventSequence.length;
}

// 播放時附上這一步的事件數或封包編號，解說仍跟隨當下的 TCP 狀態。
function stepLabel(events, byRtt) {
  if (byRtt || events.length !== 1) return `${events.length} 個事件`;
  const [ev] = events;
  if (ev.kind === 'timeout') return 'RTO';
  if (ev.kind === 'ack' || ev.kind === 'ack-loss') return `ACK ${ev.ackNum}`;
  return `P${ev.seq}`;
}

function playNextEvent(continuePlaying) {
  // Keep the cursor advanced by the previous event. Recomputing it from
  // playbackTime here skips sibling events that share the same timestamp.
  if (playbackIndex >= eventSequence.length) {
    if (continuePlaying) stopEventPlayback();
    eventCaption.textContent = analysisNote.textContent;
    return;
  }
  const firstItem = eventSequence[playbackIndex];
  const byRtt = playbackUnit === 'rtt';
  const from = Math.max(0, playbackTime);
  const batchTime = byRtt ? Math.min(from + RTT, eventSequence.at(-1).time) : firstItem.time;
  let batchEnd = playbackIndex;
  while (batchEnd < eventSequence.length && eventSequence[batchEnd].time <= batchTime + 0.001) batchEnd++;
  const batch = eventSequence.slice(playbackIndex, batchEnd);
  const batchEvents = batch.map(item => item.ev);
  // 播放到下方的封包段時，讓整批事件盡量同時出現在視野中。
  const rows = batchEvents.map(ev => trackY(ev) - ROW_H / 2);
  if (rows.length) {
    const top = Math.min(...rows);
    const bottom = Math.max(...rows) + ROW_H;
    const height = seqScroll.clientHeight - AXIS_H;
    if (top < seqScroll.scrollTop || bottom > seqScroll.scrollTop + height) {
      seqScroll.scrollTop = Math.max(0, Math.min(top, bottom - height + ROW_H));
    }
  }
  const label = stepLabel(batchEvents, byRtt);
  let nextCue = 0;
  activeAnimationStartTime = from;
  const start = performance.now();
  const duration = byRtt ? 1050 : batchEvents.some(ev => ev.kind === 'timeout') ? 1100
    : batchEvents.some(ev => ev.kind === 'ack' || ev.kind === 'ack-loss') ? 650 : 580;
  const animate = now => {
    const progress = Math.min(1, (now - start) / duration);
    activeAnimationEvents = byRtt ? [] : batchEvents;
    activeAnimationProgress = progress;
    playbackTime = from + (batchTime - from) * (progress * progress * (3 - 2 * progress));
    hoverTime = playbackTime;
    revealTimelineTime(playbackTime);
    drawDiagram(session.snapshot);
    // 一個 RTT 內可能有多批抵達事件，依實際抵達時間各播放一次。
    while (nextCue < batch.length && batch[nextCue].time <= playbackTime + 0.001) {
      pulseArrival(batch[nextCue++]);
    }
    renderTimeViews(session.snapshot, playbackTime, label);
    if (progress < 1) animationFrame = requestAnimationFrame(animate);
    else {
      playbackTime = batchTime;
      lastCompletedEventCursor = batch.length ? { time: batchTime, sourceIndex: batch.at(-1).sourceIndex } : null;
      playbackIndex = batchEnd;
      activeAnimationEvents = [];
      activeAnimationProgress = 0;
      drawDiagram(session.snapshot);
      renderTimeViews(session.snapshot, playbackTime, continuePlaying ? label : '');
      if (continuePlaying && playingEvents) playbackTimer = setTimeout(() => playNextEvent(true), 180);
      else if (!continuePlaying) eventPauseBtn.disabled = true;
    }
  };
  animationFrame = requestAnimationFrame(animate);
}

function resetPlayhead() {
  stopEventPlayback(false);
  playbackTime = -1;
  hoverTime = null;
  seqScroll.scrollTop = seqScroll.scrollLeft = 0;
  wndSenderList.scrollTop = wndRecvList.scrollTop = eventLogEl.scrollTop = 0;
}

function stopEventPlayback(redraw = true) {
  clearArrivalWaves();
  playingEvents = false;
  clearTimeout(playbackTimer);
  cancelAnimationFrame(animationFrame);
  eventPlayBtn.disabled = false;
  eventPauseBtn.disabled = true;
  activeAnimationEvents = [];
  if (redraw) drawDiagram(session.snapshot);
  activeAnimationStartTime = -1;
}

function pauseEventPlayback() {
  playingEvents = false;
  clearTimeout(playbackTimer);
  cancelAnimationFrame(animationFrame);
  eventPlayBtn.disabled = false;
  eventPauseBtn.disabled = true;
  eventCaption.textContent = analysisNote.textContent;
}

// 只解釋目前選定的時刻，不提前顯示後續的重傳或確認。
function explainTcp(snap, state) {
  const {tcpPhase, cwnd, ssthresh, rwnd, dupAckCount, sndUna} = state;
  if (tcpPhase === 'Fast Recovery') {
    if (dupAckCount === 3) return `3 個重複 ACK 暗示缺包，快速重傳 P${sndUna}`;
    if (dupAckCount > 3) return '快速恢復中，每個重複 ACK 讓 cwnd 增加 1 MSS';
    return `只確認了部分資料，繼續重傳 P${sndUna}`;
  }
  const latest = snap.history.findLast(point => point.time <= state.t);
  if (latest?.label === 'RTO') return '確認逾時，cwnd 降至 1 MSS，重回慢啟動';
  if (dupAckCount > 0) return `ACK 重複 ${dupAckCount} 次，P${sndUna} 可能延遲或遺失`;
  if (state.receiverPackets.some(p => p.receiverState === 'arrived-ooo')) {
    return `還缺 P${state.receiverNextExpAck}，接收端只能確認到 ACK ${state.receiverCumAck}`;
  }
  const waiting = transmissions.get(transmissionKey({seq: sndUna}));
  if (waiting) {
    const {pkt, ack} = waiting;
    if (pkt.dropped && state.t >= lossPoint(pkt.sendTime, pkt.arrivalTime)) {
      return `P${sndUna} 遺失，傳送端仍要等重複 ACK 或逾時`;
    }
    if (ack?.dropped && state.t >= lossPoint(ack.tSend, ack.tArrive)) {
      return `ACK ${ack.ackNum} 遺失，後續 ACK 仍可累積確認`;
    }
  }
  if (rwnd < cwnd) return `rwnd < cwnd，最多可有 ${rwnd} MSS 等待確認`;
  if (state.receiverCumAck > state.senderCumAck && state.receiverCumAck > 1) {
    return `ACK ${state.receiverCumAck} 累積確認了 P1 到 P${state.receiverCumAck}`;
  }
  if (tcpPhase === 'Slow Start') return '慢啟動時，新 ACK 讓 cwnd 每 RTT 約翻倍';
  if (cwnd === ssthresh && latest) {
    const previous = snap.stateTimeline.findLast(point => point.time < latest.time);
    if (previous?.tcpPhase === 'Fast Recovery') return `缺口補齊，cwnd 回到門檻 ${ssthresh} MSS`;
    return `cwnd 達到門檻 ${ssthresh} MSS，轉入壅塞避免`;
  }
  return '壅塞避免時，cwnd 每 RTT 約增加 1 MSS';
}

function renderTimeViews(snap, t, label = '') {
  const selectedTime = Math.max(0, Math.min(MAX_TIME, t ?? MAX_TIME));
  timeScrubber.value = String(Math.round(selectedTime));
  fillTrack(timeScrubber);
  timeReadout.value = formatTime(selectedTime);
  timeScrubber.setAttribute('aria-valuetext', timeReadout.value);
  const state = session.queryAt(selectedTime);
  const note = explainTcp(snap, state);
  if (analysisNote.textContent !== note) analysisNote.textContent = note;
  const caption = label ? `${label} · ${note}` : note;
  if (eventCaption.textContent !== caption) eventCaption.textContent = caption;
  renderVars(t == null ? snap.finalState : state);
  drawAnalysis(snap, t);
  renderWindowPanels(t, state, !!label && !reducedMotion.matches);
}

function formatTime(t) {
  return `${Math.round(t)} ms · ${Number((t / RTT).toFixed(2))} RTT`;
}

// ─────────────────────────────────────────────────────────
//  Canvas 尺寸
// ─────────────────────────────────────────────────────────
function layoutCanvas(snap) {
  const packets = snap.packets;
  const maxEvent = Math.max(...snap.drawEvents.map(ev => ev.tArrive ?? ev.tSend ?? ev.t ?? 0));
  MAX_TIME = Math.ceil(Math.max(1, maxEvent, ...packets.map(p => p.arrivalTime)));

  // 捲動區保留完整時間長度，Canvas 只畫可見的橫向範圍。
  // 即使等待 RTO 很久，也不縮短正常的資料線段，或配置數萬像素寬的畫布。
  const leftTime = seqScroll.scrollLeft / TIME_SCALE;
  CANVAS_W = seqScroll.clientWidth;
  const available = CANVAS_W - LABEL_W - PAD_RIGHT;
  const legWidth = Math.min(54, Math.max(32, Math.round(available / 11)));
  TIME_SCALE = legWidth / PROP;
  const sheetWidth = Math.max(CANVAS_W, Math.ceil(MAX_TIME * TIME_SCALE) + LABEL_W + PAD_RIGHT);
  sheet.style.width = sheetWidth + 'px';
  const viewportH = seqScroll.clientHeight - AXIS_H;
  layoutTracks(snap);
  const rowCount = Math.max(1, tracks.length);
  ROW_H = Math.max(20, Math.min(26, Math.floor((viewportH - PAD_BOT) / rowCount)));
  CANVAS_H = Math.max(viewportH, rowCount * ROW_H + PAD_BOT);

  const dpr = window.devicePixelRatio || 1;
  for (const [el, height] of [[canvas, CANVAS_H], [axis, AXIS_H]]) {
    el.width = Math.round(CANVAS_W * dpr);
    el.height = Math.round(height * dpr);
    el.style.width = CANVAS_W + 'px';
    el.style.height = height + 'px';
    el.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  seqScroll.scrollLeft = leftTime * TIME_SCALE;
  viewLeft = seqScroll.scrollLeft;
  drawAxis();
}

function tx(t) { return LABEL_W + t * TIME_SCALE - viewLeft; }
function xt(x) { return Math.min(MAX_TIME, Math.max(0, (x - LABEL_W + viewLeft) / TIME_SCALE)); }
// 一次傳送占用同一列，直到 ACK 抵達或封包遺失。新一輪 RTX 若與舊資料或 ACK 重疊，
// 只在這個序號下方增列。沒有重疊的後續嘗試可以沿用空出的列。
function transmissionKey({seq, attempt = 0}) { return `${seq}:${attempt}`; }

function layoutTracks(snap) {
  tracks.length = 0;
  transmissions.clear();
  const acks = new Map();
  for (const ev of snap.drawEvents) {
    if (ev.kind === 'ack') acks.set(transmissionKey(ev), ev);
  }
  const packets = [...snap.packets].sort((a, b) => a.seq - b.seq || a.attempt - b.attempt);
  let first = 0;
  for (const pkt of packets) {
    const key = transmissionKey(pkt);
    const ack = acks.get(key);
    const start = ack ? ack.tSend : pkt.sendTime;
    const end = ack ? ack.tArrive : pkt.arrivalTime;
    const until = (ack ?? pkt).dropped ? lossPoint(start, end) : end;
    if (tracks[first]?.seq !== pkt.seq) first = tracks.length;
    let index = first;
    // 線段之外多留出端點、逾時記號的空間。
    while (index < tracks.length && (pkt.sendTime - tracks[index].until) * TIME_SCALE < 12) index++;
    if (index === tracks.length) tracks.push({seq: pkt.seq, extra: index > first});
    tracks[index].until = until;
    transmissions.set(key, {pkt, ack, index});
  }
}

function trackY(ev) {
  // 逾時事件沒有 attempt，與同一時刻開始的重傳對齊。
  if (ev.kind === 'timeout') {
    ev = session.snapshot.packets.find(p => p.seq === ev.seq && p.isRetx && p.sendTime === ev.t) ?? ev;
  }
  return (transmissions.get(transmissionKey(ev)).index + 0.5) * ROW_H;
}

function lossPoint(start, end) { return start + (end - start) * 0.55; }

function revealTimelineTime(t) {
  const x = LABEL_W + t * TIME_SCALE;
  const left = seqScroll.scrollLeft;
  if (x < left + LABEL_W + 12) seqScroll.scrollLeft = x - LABEL_W - 12;
  else if (x > left + CANVAS_W - 40) seqScroll.scrollLeft = x - CANVAS_W + 40;
}

// 尺規和網格共用 1/4 RTT 刻度，將基準 RTT 與絕對毫秒分列。
function visibleTicks(draw) {
  const step = RTT / 4;
  const first = Math.ceil(xt(LABEL_COL) / step);
  const last = Math.floor((CANVAS_W - LABEL_W + viewLeft) / (TIME_SCALE * step));
  for (let i = first; i <= last; i++) {
    draw(Math.round(tx(i * step)), i * step, i % 4 === 0);
  }
}

function drawAxis() {
  const g = axis.getContext('2d');
  g.fillStyle = '#f3f7fa';
  g.fillRect(0, 0, CANVAS_W, AXIS_H);
  g.textAlign = 'center';
  g.font = `600 11px ${fontFamily}`;
  g.fillStyle = '#405d76';
  g.fillText('ms', LABEL_COL / 2, 15);
  g.fillStyle = dataColor;
  g.fillText('RTT', LABEL_COL / 2, 31);

  visibleTicks((x, t, major) => {
    g.fillStyle = major ? '#83a5c0' : '#bfd2e2';
    g.fillRect(x, AXIS_H, 1, major ? -7 : -3);
    const halfLabel = String(t).length * 3.5 + 2;
    if (!major || t > MAX_TIME || x < LABEL_COL + halfLabel || x > CANVAS_W - halfLabel) return;
    g.fillStyle = '#344f69';
    g.fillText(t, x, 15);
    g.fillStyle = dataColor;
    g.fillText(t / RTT, x, 31);
  });
  g.fillStyle = '#cbdde9';
  g.fillRect(LABEL_COL - 1, 0, 1, AXIS_H);
  g.fillRect(0, AXIS_H - 1, CANVAS_W, 1);
}

function drawDiagram(snap) {
  if (viewLeft !== seqScroll.scrollLeft) {
    viewLeft = seqScroll.scrollLeft;
    drawAxis();
  }
  const W = CANVAS_W;
  const H = CANVAS_H;
  ctx.fillStyle = '#fff';
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#f7fafc';
  ctx.fillRect(0, 0, LABEL_COL, H);
  ctx.textAlign = 'center';
  ctx.font = `11px ${fontFamily}`;
  for (const [index, {seq, extra}] of tracks.entries()) {
    const y = index * ROW_H;
    if (seq === tracedSeq || extra) {
      ctx.fillStyle = seq === tracedSeq ? '#e6f0f8' : '#faf8ff';
      ctx.fillRect(0, y, W, ROW_H);
    }
    ctx.fillStyle = seq % 5 ? '#ebf1f6' : '#d8e6ef';
    const inset = tracks[index + 1]?.extra ? LABEL_COL : 0;
    ctx.fillRect(inset, y + ROW_H - 1, W - inset, 1);
    if (extra) {
      ctx.fillStyle = '#926fc3';
      ctx.fillRect(7, y + 1, 1, ROW_H / 2);
      ctx.fillRect(7, y + ROW_H / 2, 5, 1);
      ctx.fillText('RTX', LABEL_COL / 2 + 4, y + ROW_H / 2 + 3.5);
    } else {
      ctx.fillStyle = '#44647d';
      ctx.fillText(`P${seq}`, LABEL_COL / 2, y + ROW_H / 2 + 3.5);
    }
  }
  ctx.fillStyle = '#cbdde9';
  ctx.fillRect(LABEL_COL - 1, 0, 1, H);
  ctx.save();
  ctx.beginPath();
  ctx.rect(LABEL_COL, 0, W - LABEL_COL, H);
  ctx.clip();
  visibleTicks((x, t, major) => {
    ctx.fillStyle = major ? '#d1e1ee' : '#eef4f8';
    ctx.fillRect(x, 0, 1, H);
  });

  hitTargets = [];
  for (const ev of snap.drawEvents) {
    if (ev.kind === 'send' || ev.kind === 'retx') drawDataArrow(ev);
    if (ev.kind === 'timeout') drawTimeoutMarker(ev);
    if (ev.kind === 'ack') drawAckArrow(ev);
  }

  if (hoverTime !== null && hoverTime >= 0) drawInspectOverlay(hoverTime, H);
  ctx.restore();
}

function drawTimeoutMarker(ev) {
  const x = tx(ev.t), y = trackY(ev);
  ctx.save();
  ctx.strokeStyle = '#cf5c5c'; ctx.fillStyle = '#fff'; ctx.lineWidth = 1.4;
  ctx.beginPath(); ctx.arc(x, y, 4.2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - 2.5); ctx.moveTo(x, y); ctx.lineTo(x + 2, y + 1); ctx.stroke();
  ctx.restore();
}

// ─────────────────────────────────────────────────────────
//  檢查模式 overlay
// ─────────────────────────────────────────────────────────
function drawInspectOverlay(t, H) {
  const x = tx(t);
  ctx.save();
  ctx.fillStyle = dataColor + '12'; ctx.fillRect(x - 5, 0, 10, H);
  ctx.strokeStyle = dataColor + 'bb'; ctx.lineWidth = 1.3; ctx.setLineDash([4, 3]);
  ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H - PAD_BOT); ctx.stroke(); ctx.setLineDash([]);
  ctx.restore();
  drawInFlightPackets(t);
  drawAnimatedEventPacket();
}

function drawInFlightPackets(t) {
  const drawPacket = (x, y, color, label, lost = false) => {
    ctx.save();
    if (lost) {
      ctx.strokeStyle = '#c84f4f'; ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.moveTo(x - 4, y - 4); ctx.lineTo(x + 4, y + 4); ctx.moveTo(x + 4, y - 4); ctx.lineTo(x - 4, y + 4); ctx.stroke();
    } else {
      ctx.shadowColor = `${color}70`; ctx.shadowBlur = 8;
      ctx.fillStyle = color; ctx.beginPath(); ctx.roundRect(x - 18, y - 6, 36, 12, 3); ctx.fill();
      ctx.shadowBlur = 0; ctx.fillStyle = '#fff'; ctx.font = `600 9px ${fontFamily}`; ctx.textAlign = 'center'; ctx.fillText(label, x, y + 3);
    }
    ctx.restore();
  };

  // 同一次傳送的資料和 ACK 首尾相接，選取時間 t 時只有其中一段在路上。
  for (const {pkt, ack} of transmissions.values()) {
    if (t < pkt.sendTime) continue;
    const returning = ack && t >= ack.tSend;
    const end = returning ? ack.tArrive : pkt.arrivalTime;
    const dropped = returning ? ack.dropped : pkt.dropped;
    if (dropped) {
      const kind = returning ? 'ack-loss' : pkt.isRetx ? 'retx-loss' : 'loss';
      if (activeAnimationEvents.some(ev => ev.kind === kind && ev.seq === pkt.seq && ev.attempt === pkt.attempt)) continue;
      const lossTime = lossPoint(returning ? ack.tSend : pkt.sendTime, end);
      if (t >= lossTime) {
        if (t < lossTime + 24) drawPacket(tx(lossTime), trackY(pkt), '#c84f4f', '', true);
        continue;
      }
    }
    if (t >= end) continue;
    const y = trackY(pkt);
    if (returning) drawPacket(tx(t), y, ack.isDup ? '#c68b24' : ackColor, `ACK ${ack.ackNum}`);
    else if (pkt.isRetx) drawPacket(tx(t), y, retxColor, `RTX #${pkt.attempt}`);
    else drawPacket(tx(t), y, dataColor, `SEQ ${pkt.seq}`);
  }
}

// 特效隨時序圖捲動，不改變模擬時間，也不需要在單步結束後持續重畫整張圖。
function clearArrivalWaves() {
  sheet.querySelectorAll('.arrival-wave').forEach(wave => wave.remove());
}

function pulseArrival({ev, time}) {
  if (reducedMotion.matches || (ev.kind !== 'arrive' && ev.kind !== 'ack')) return;
  const x = LABEL_W + time * TIME_SCALE;
  const received = ev.kind === 'arrive';
  const radius = received ? 22 : 9;
  if (x - viewLeft < LABEL_COL + radius || x - viewLeft > CANVAS_W - radius) return;
  const wave = document.createElement('i');
  // 資料抵達時 ACK 標籤已經在同一個位置，讓波紋沿標籤外緣展開。
  wave.className = received ? 'arrival-wave received' : 'arrival-wave';
  wave.setAttribute('aria-hidden', 'true');
  wave.style.left = x + 'px';
  wave.style.top = (AXIS_H + trackY(ev)) + 'px';
  wave.style.color = received ? (ev.attempt ? retxColor : dataColor) : (ev.isDup ? dupColor : ackColor);
  sheet.append(wave);
  const motion = wave.animate([
    { transform: received ? 'scale(.88)' : 'scale(.4)', opacity: .95 },
    { transform: 'scale(1)', opacity: 0 },
  ], {duration: 360, easing: 'ease-out'});
  motion.onfinish = motion.oncancel = () => wave.remove();
}

function drawAnimatedEventPacket() {
  for (const ev of activeAnimationEvents) {
    if (['loss', 'ack-loss', 'retx-loss'].includes(ev.kind)) {
      drawLossBurst(ev, activeAnimationProgress, activeAnimationStartTime, playbackTime);
    } else if (ev.kind === 'timeout') {
      const cx = tx(ev.t), cy = trackY(ev);
      ctx.save(); ctx.strokeStyle = '#e0a24d'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(cx, cy, 8, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - activeAnimationProgress)); ctx.stroke();
      ctx.restore();
    }
  }
}

function drawLossBurst(ev, progress, animationStartTime, playheadTime) {
  const y = trackY(ev);
  let lossTime, sendTime, packetColor, label;
  if (ev.kind === 'loss') {
    const pkt = session.getPacket(ev.seq);
    sendTime = ev.t;
    const end = pkt?.arrivalTime ?? sendTime + PROP;
    lossTime = lossPoint(sendTime, end);
    packetColor = dataColor; label = `SEQ ${ev.seq}`;
  } else if (ev.kind === 'retx-loss') {
    sendTime = ev.tSend;
    lossTime = lossPoint(sendTime, ev.tArrive);
    packetColor = retxColor; label = `RTX #${ev.attempt}`;
  } else {
    sendTime = ev.tSend;
    lossTime = lossPoint(sendTime, ev.tArrive);
    packetColor = ev.isDup ? '#c68b24' : ackColor; label = `ACK ${ev.ackNum}`;
  }

  const startTime = Math.max(sendTime, Math.min(lossTime, animationStartTime));
  const currentTime = Math.max(startTime, Math.min(lossTime, playheadTime));
  const x = tx(lossTime);
  const packetX = tx(currentTime);
  ctx.save();
  const impactProgress = Math.max(0, Math.min(1, (progress - 0.78) / 0.22));
  const burstAlpha = Math.max(0, 1 - impactProgress);
  if (progress < 0.96) {
    const scale = Math.max(0.35, 1 - impactProgress * 0.65);
    ctx.globalAlpha = progress < 0.78 ? 1 : burstAlpha;
    ctx.shadowColor = '#db4f4f'; ctx.shadowBlur = 12;
    ctx.fillStyle = packetColor;
    ctx.beginPath(); ctx.roundRect(packetX - 18 * scale, y - 6 * scale, 36 * scale, 12 * scale, 3); ctx.fill();
    ctx.shadowBlur = 0; ctx.fillStyle = '#fff'; ctx.font = `600 9px ${fontFamily}`; ctx.textAlign = 'center';
    ctx.fillText(label, packetX, y + 2.5 * scale);
  }

  if (progress >= 0.78) {
    const ringRadius = 3 + impactProgress * 18;
    ctx.globalAlpha = burstAlpha * 0.8;
    ctx.strokeStyle = '#dc4d4d'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(x, y, ringRadius, 0, Math.PI * 2); ctx.stroke();
    const particles = 9;
    for (let i = 0; i < particles; i++) {
      const angle = (Math.PI * 2 * i) / particles - Math.PI / 2;
      const distance = 4 + impactProgress * (12 + (i % 3) * 4);
      const px = x + Math.cos(angle) * distance;
      const py = y + Math.sin(angle) * distance + impactProgress * impactProgress * 13;
      const size = Math.max(1, 3.2 * (1 - impactProgress * 0.7));
      ctx.save(); ctx.translate(px, py); ctx.rotate(angle + impactProgress * 2.2);
      ctx.globalAlpha = burstAlpha;
      ctx.fillStyle = i % 3 === 0 ? '#f08b63' : '#d74747';
      ctx.fillRect(-size / 2, -size / 2, size, size);
      ctx.restore();
    }
  }
  ctx.restore();
}

function drawDataArrow(ev) {
  const {pkt, index} = transmissions.get(transmissionKey(ev));
  const {seq, attempt, arrivalTime, isRetx} = pkt;
  const x1 = tx(pkt.sendTime), x2 = tx(arrivalTime), y = trackY(ev);
  const kind = isRetx ? 'retx' : 'arrow-body';
  if (pkt.dropped) {
    drawDrop(x1, x2, y, {seq, attempt, kind});
    return;
  }
  const color = isRetx ? retxColor : dataColor;
  ctx.save();
  ctx.strokeStyle = ctx.fillStyle = color;
  ctx.lineWidth = 1.8;
  if (isRetx) ctx.setLineDash([6, 2]);
  ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x2, y); ctx.stroke();
  ctx.beginPath(); ctx.arc(x1, y, 2.3, 0, Math.PI * 2); ctx.fill();
  // 箭頭指向抵達豎線，空心圓留給回程 ACK。短線保留可拖曳的豎線。
  if (x2 - x1 >= 12) {
    ctx.setLineDash([]);
    ctx.lineWidth = 1.6; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(x2 - 7, y - 3); ctx.lineTo(x2 - 2.8, y); ctx.lineTo(x2 - 7, y + 3);
    ctx.stroke();
  }
  ctx.fillRect(x2 - 1, y - 4.5, 2, 9);
  if (isRetx && !tracks[index].extra && x2 - x1 > 30) {
    ctx.fillStyle = '#68458f'; ctx.font = `bold 9px ${fontFamily}`; ctx.textAlign = 'center';
    ctx.fillText('RTX', (x1 + x2) / 2, y - 2);
  }
  ctx.restore();
  hitTargets.push({ seq, attempt, arrivalTime, kind: isRetx ? 'retx-tip' : 'send-tip', tipX: x2, tipY: y, r: 8 });
  hitTargets.push({ seq, attempt, kind, x1, x2, lineY: y, r: 8 });
}

function drawDrop(x1, x2, y, target) {
  const x = lossPoint(x1, x2);
  ctx.save(); ctx.strokeStyle = '#de4752'; ctx.lineWidth = 1.8;
  const start = target.kind === 'ack' ? x1 + 1 : x1;
  if (target.kind !== 'ack') ctx.setLineDash([3, 2]);
  if (x > start + 4) {
    ctx.beginPath(); ctx.moveTo(start, y); ctx.lineTo(x - 4, y); ctx.stroke();
  }
  ctx.setLineDash([]);
  ctx.beginPath(); ctx.moveTo(x - 3, y - 3); ctx.lineTo(x + 3, y + 3);
  ctx.moveTo(x - 3, y + 3); ctx.lineTo(x + 3, y - 3); ctx.stroke(); ctx.restore();
  hitTargets.push({ ...target, tipX: x, tipY: y, r: 9 });
}

function drawAckArrow(ev) {
  const {seq, attempt} = ev;
  const x1 = tx(ev.tSend), x2 = tx(ev.tArrive), y = trackY(ev);
  if (ev.dropped) {
    drawDrop(x1, x2, y, {seq, attempt, kind: 'ack'});
    return;
  }
  ctx.save(); ctx.strokeStyle = ev.isDup ? dupColor : ackColor; ctx.lineWidth = 1.8;
  if (x2 - x1 > 4) {
    ctx.beginPath(); ctx.moveTo(x1 + 1, y); ctx.lineTo(x2 - 3.2, y); ctx.stroke();
  }
  ctx.fillStyle = '#fff'; ctx.lineWidth = 1.4;
  ctx.beginPath(); ctx.arc(x2, y, 3.2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  if (ev.isDup && x2 - x1 > 38) {
    ctx.fillStyle = '#85570c'; ctx.font = `bold 9px ${fontFamily}`; ctx.textAlign = 'center';
    ctx.fillText('DUP ACK', (x1 + x2) / 2, y - 2);
  }
  ctx.restore();
  hitTargets.push({ seq, attempt, arrivalTime: ev.tArrive, kind: 'ack-tip', tipX: x2, tipY: y, r: 7 });
  hitTargets.push({ seq, attempt, kind: 'ack', x1, x2, lineY: y, r: 8 });
}

// ─────────────────────────────────────────────────────────
//  觸控點按與滑鼠操作
// ─────────────────────────────────────────────────────────
function bindCanvasInput(seekTime) {
  const editor = $('packet-editor');
  const openEditor = bindPacketEditor(editor);
  let touch = null;

  seqScroll.addEventListener('scroll', () => {
    if (!drag && !editor.matches(':popover-open')) {
      _hideTooltip();
      canvas.style.cursor = '';
      tracePacket(null);
    }
    if (viewLeft !== seqScroll.scrollLeft) drawDiagram(session.snapshot);
  }, {passive: true});

  // 不攔截手勢。瀏覽器接手捲動或縮放時會觸發 pointercancel。
  canvas.addEventListener('pointerdown', e => {
    touch = e.pointerType !== 'mouse' && e.isPrimary ? {clientX: e.clientX, clientY: e.clientY} : null;
    if (e.pointerType === 'mouse') onMouseDown(e);
  });
  canvas.addEventListener('pointercancel', () => { touch = null; });
  // 等待瀏覽器確認為點按，避免 pointerup 的預設行為立刻關閉浮窗。
  canvas.addEventListener('click', () => {
    if (!touch) return;
    const {x, y} = _cvPos(touch);
    const {clientY} = touch;
    touch = null;
    _hideTooltip();
    if (x < LABEL_COL) {
      // 短線段也可以從左側固定的封包編號開啟。
      const row = Math.floor(y / ROW_H);
      const entry = [...transmissions.values()].find(item => item.index === row);
      if (!entry) return;
      const {seq, attempt, sendTime} = entry.pkt;
      seekTime(sendTime);
      openEditor({seq, attempt, kind: attempt ? 'retx' : 'arrow-body'}, clientY);
      return;
    }
    const hit = _findHit(x, y, 4);
    seekTime(xt(x));
    if (hit) openEditor(hit, clientY);
  });

  canvas.addEventListener('pointermove', e => {
    if (e.pointerType === 'mouse') onMouseMoveCanvas(e);
  });
  canvas.addEventListener('pointerleave', e => {
    if (e.pointerType === 'mouse') onMouseLeaveCanvas();
  });
  canvas.addEventListener('contextmenu', e => {
    e.preventDefault();
    if (!touch && e.pointerType !== 'touch') onContextMenu(e);
  });
  window.addEventListener('pointermove', e => {
    if (e.pointerType === 'mouse') onMouseMoveWindow(e);
  });
  window.addEventListener('pointerup', onMouseUp);
  window.addEventListener('pointercancel', onMouseUp);
}

function bindPacketEditor(editor) {
  const data = $('packet-data');
  const ack = $('packet-ack');
  const drop = $('packet-drop');
  const delay = $('delay-ms');
  const range = $('delay-range');
  const less = $('delay-less');
  const more = $('delay-more');
  let selected = null;

  // 編輯後模擬器會重算封包與 ACK，永遠用序號及重傳次數查詢最新結果。
  function refresh() {
    const info = selected && packetInfo(selected);
    if (!info) {
      editor.hidePopover();
      return;
    }
    const {isAck, isDup, dataLabel, ackLabel, start, end, dropped, timing} = info;
    const leg = isAck ? 'ACK' : selected.attempt ? 'RTX' : 'DATA';
    editor.dataset.leg = isAck && isDup ? 'DUP' : leg;
    $('packet-title').textContent = `P${selected.seq}`;
    $('packet-timing').textContent = timing;
    data.textContent = dataLabel;
    ack.textContent = ackLabel || 'ACK';
    ack.disabled = !ackLabel;
    data.setAttribute('aria-pressed', !isAck);
    ack.setAttribute('aria-pressed', isAck);
    drop.textContent = (dropped ? '恢復 ' : '丟棄 ') + leg;
    drop.classList.toggle('restore', dropped);
    const ms = Math.max(1, Math.round(end - start));
    delay.value = ms;
    range.max = Math.max(Number(range.max), Math.ceil(ms / RTT) * RTT);
    range.value = ms;
    fillTrack(range);
    less.disabled = dropped || ms <= 1;
    more.disabled = delay.disabled = range.disabled = dropped;
  }

  function setDelay(ms) {
    const info = selected && packetInfo(selected);
    if (info && !info.dropped && Number.isSafeInteger(ms) && ms >= 1) {
      setPacketArrival(selected, info.start + ms);
    }
    refresh();
  }

  function select({seq, attempt, kind}) {
    selected = {seq, attempt, kind};
    range.max = 5 * RTT;
    refresh();
  }
  data.addEventListener('click', () => select({...selected, kind: selected.attempt ? 'retx' : 'arrow-body'}));
  ack.addEventListener('click', () => select({...selected, kind: 'ack'}));
  range.addEventListener('input', () => setDelay(range.valueAsNumber));
  delay.addEventListener('change', () => setDelay(delay.valueAsNumber));
  delay.addEventListener('keydown', e => { if (e.key === 'Enter') delay.blur(); });
  less.addEventListener('click', () => setDelay(delay.valueAsNumber - 1));
  more.addEventListener('click', () => setDelay(delay.valueAsNumber + 1));
  drop.addEventListener('click', () => {
    togglePacketDrop(selected);
    refresh();
  });
  editor.addEventListener('toggle', () => {
    if (!editor.matches(':popover-open')) {
      selected = null;
      tracePacket(null);
    }
  });

  return (hit, y) => {
    select(hit);
    tracePacket(hit.seq);
    editor.showPopover();
    editor.classList.toggle('at-top', y > window.innerHeight / 2 && y > window.innerHeight - editor.offsetHeight - 30);
  };
}

// ─────────────────────────────────────────────────────────
//  滑鼠事件
// ─────────────────────────────────────────────────────────
function onMouseDown(e) {
  if (e.button !== 0) return;
  e.preventDefault();
  const pos = _cvPos(e);
  if (pos.x < LABEL_COL) return;
  const hit = _findHit(pos.x, pos.y);
  stopEventPlayback();
  if (!hit?.kind.endsWith('-tip')) {
    hoverTime = xt(pos.x);
    playbackTime = hoverTime;
    lastCompletedEventCursor = null;
    refreshEventSequence(session.snapshot);
    revealTimelineTime(hoverTime);
    drawDiagram(session.snapshot);
    renderTimeViews(session.snapshot, hoverTime);
    _showTimeTooltip(e.clientX, e.clientY, hoverTime);
    return;
  }
  drag = {
    seq: hit.seq, attempt: hit.attempt ?? 0, kind: hit.kind,
    startMouseX: e.clientX + seqScroll.scrollLeft, startArrivalTime: hit.arrivalTime, timeScale: TIME_SCALE,
  };
  _showTooltip(e.clientX, e.clientY, hit);
}

// 游標只連動同一個序號，不移動播放時間。
function tracePacket(seq) {
  if (tracedSeq === seq) return;
  tracedSeq = seq;
  for (const list of [wndSenderList, wndRecvList]) {
    list.querySelector('.is-traced')?.classList.remove('is-traced');
    if (seq) list.querySelector(`[data-seq="${seq}"]`)?.classList.add('is-traced');
  }
  drawDiagram(session.snapshot);
}

function onMouseMoveCanvas(e) {
  const pos = _cvPos(e);

  if (!drag) {
    if (pos.x < LABEL_COL) {
      _hideTooltip();
      canvas.style.cursor = 'default';
      tracePacket(tracks[Math.floor(pos.y / ROW_H)]?.seq ?? null);
      return;
    }
    const hit = _findHit(pos.x, pos.y);
    if (hit) {
      _showTooltip(e.clientX, e.clientY, hit);
      canvas.style.cursor = hit.kind.endsWith('-tip') ? 'ew-resize' : 'pointer';
    } else {
      _showTimeTooltip(e.clientX, e.clientY, xt(pos.x));
      canvas.style.cursor = '';
    }
    tracePacket(hit?.seq ?? tracks[Math.floor(pos.y / ROW_H)]?.seq ?? null);
  }
}

function onMouseLeaveCanvas() {
  if (!drag) {
    tracePacket(null);
    _hideTooltip();
  }
}

// 滑鼠與觸控共用同一組傳輸更新，重傳須保留 attempt。
function setPacketArrival({seq, attempt, kind}, time) {
  if (kind.startsWith('ack')) session.setAckArrival(seq, attempt, time);
  else if (attempt) session.setRetxArrival(seq, attempt, time);
  else session.setArrival(seq, time);
  renderAll();
}

function onMouseMoveWindow(e) {
  if (!drag) return;
  const dtUnits    = (e.clientX + seqScroll.scrollLeft - drag.startMouseX) / drag.timeScale;
  setPacketArrival(drag, drag.startArrivalTime + dtUnits);
  _showTooltip(e.clientX, e.clientY, drag);
}

function onMouseUp() {
  if (!drag) return;
  drag = null;
  _hideTooltip();
  canvas.style.cursor = '';
}

function onContextMenu(e) {
  const pos = _cvPos(e);
  const hit = _findHit(pos.x, pos.y, 4);
  if (!hit) return;
  stopEventPlayback();
  _hideTooltip();
  showToast(togglePacketDrop(hit));
}

function togglePacketDrop({seq, attempt, kind}) {
  let message;
  if (kind.startsWith('ack')) {
    const dropped = session.toggleAckDrop(seq, attempt);
    message = dropped ? `P${seq} 的 ACK 遺失 · 後續 ACK 仍可累積確認` : `P${seq} 的 ACK 已恢復`;
  } else if (attempt) {
    const dropped = session.toggleRetxDrop(seq, attempt);
    message = `P${seq} 第 ${attempt} 次重傳已${dropped ? '丟棄' : '恢復'}`;
  } else {
    session.toggleDrop(seq);
    message = session.getPacket(seq)?.dropped
      ? `P${seq} 遺失 · 傳送端靠重複 ACK 或逾時察覺`
      : `P${seq} 恢復正常傳送`;
  }
  renderAll();
  return message;
}

// ─────────────────────────────────────────────────────────
//  命中偵測
// ─────────────────────────────────────────────────────────
function _findHit(mx, my, extra = 0) {
  if (mx < LABEL_COL) return null;
  const row = Math.floor(my / ROW_H);
  // DATA 與 ACK 共用同一列，延遲很短時優先取最近的端點。
  let nearest = null;
  let distance = Infinity;
  for (const h of hitTargets) {
    if (!h.kind.endsWith('-tip') || Math.floor(h.tipY / ROW_H) !== row) continue;
    const d = _d(mx, my, h.tipX, h.tipY);
    if (d < h.r + extra && d < distance) {
      nearest = h;
      distance = d;
    }
  }
  if (nearest) return nearest;
  for (const h of hitTargets) {
    if (h.kind.endsWith('-tip') || Math.floor((h.tipY ?? h.lineY) / ROW_H) !== row) continue;
    if (h.x1 !== undefined && h.x2 !== undefined) {
      if (mx >= Math.min(h.x1, h.x2) - extra && mx <= Math.max(h.x1, h.x2) + extra && Math.abs(my - h.lineY) <= h.r + extra) return h;
      continue;
    }
    if (_d(mx, my, h.tipX, h.tipY) < h.r + extra) return h;
  }
  return null;
}

function _d(ax, ay, bx, by) { return Math.hypot(ax - bx, ay - by); }
function _cvPos(e) {
  const r = canvas.getBoundingClientRect();
  return { x: e.clientX - r.left, y: e.clientY - r.top };
}

// ─────────────────────────────────────────────────────────
//  TCP 變數面板
// ─────────────────────────────────────────────────────────
function renderVars(fs) {
  updateMetric(dispCwnd, fs.cwnd);
  updateMetric(dispSsthresh, fs.ssthresh);
  updateMetric(dispNextAck, fs.nextExpAck);
  updateMetric(dispDupAck, fs.dupAckCount);

  const phases = {
    'Slow Start':           ['slow-start',    'Slow Start'],
    'Congestion Avoidance': ['cong-avoid',     'Cong. Avoidance'],
    'Fast Recovery':        ['fast-recovery',  'Fast Recovery'],
  };
  const [cls, label] = phases[fs.tcpPhase] ?? ['slow-start', fs.tcpPhase];
  if (label !== dispState.textContent) {
    dispState.className = 'state-badge ' + cls;
    updateMetric(dispState, label);
  }
}

function updateMetric(el, value) {
  const previous = el.textContent;
  if (String(value) === previous) return;
  el.textContent = value;
  if (reducedMotion.matches || document.body.classList.contains('connection-intro')) return;
  const offset = value < Number(previous) ? -5 : 5;
  el.getAnimations().forEach(a => a.cancel());
  el.animate([
    { transform: `translateY(${offset}px)`, opacity: .45 },
    { transform: 'translateY(0)', opacity: 1 },
  ], {duration: 240, easing: 'cubic-bezier(.18,.8,.25,1)'});
}

// ─────────────────────────────────────────────────────────
//  事件日誌
// ─────────────────────────────────────────────────────────
function renderEventLog(snap, t = null) {
  if (eventLogSource !== snap.log) {
    eventLogEl.replaceChildren();
    eventLogSource = snap.log;
    eventLogRows = new Array(snap.log.length);
    visibleLogCount = -1;
    currentLogIndex = -1;
    const fragment = document.createDocumentFragment();
    for (let i = snap.log.length - 1; i >= 0; i--) {
      const row = createLogRow(snap.log[i]);
      row.hidden = true;
      eventLogRows[i] = row;
      fragment.appendChild(row);
    }
    eventLogEl.appendChild(fragment);
  }

  let nextVisibleCount = snap.log.length;
  if (t !== null && t !== undefined) {
    let low = 0, high = snap.log.length;
    while (low < high) {
      const mid = (low + high) >> 1;
      if (snap.log[mid].time <= t) low = mid + 1;
      else high = mid;
    }
    nextVisibleCount = low;
  }

  if (nextVisibleCount > visibleLogCount) {
    for (let i = Math.max(0, visibleLogCount); i < nextVisibleCount; i++) eventLogRows[i].hidden = false;
  } else if (nextVisibleCount < visibleLogCount) {
    for (let i = nextVisibleCount; i < visibleLogCount; i++) eventLogRows[i].hidden = true;
  }

  const nextCurrentIndex = nextVisibleCount - 1;
  if (currentLogIndex !== nextCurrentIndex) {
    if (currentLogIndex >= 0) eventLogRows[currentLogIndex].classList.remove('is-current');
    if (nextCurrentIndex >= 0) eventLogRows[nextCurrentIndex].classList.add('is-current');
    currentLogIndex = nextCurrentIndex;
  }
  visibleLogCount = nextVisibleCount;
}

const logSymbols = {
  normal: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  init: '<path d="M5 4v16M5 5h14l-4 5 4 5H5"/>',
  timeout: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
  loss: '<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6m-6 0 6-6"/>',
  dup: '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2"/>',
  retx: '<path d="M3.5 11a8.5 8.5 0 1 1 1.8 6.2M3.5 4.5V11H10"/>',
};

function createLogRow(e) {
    let deltaHtml = '';
    if (e.delta) {
      const { cwnd: c, ssthresh: s } = e.delta;
      const cDir = c.to > c.from ? 'inc' : c.to < c.from ? 'dec' : 'same';
      const sDir = s.to > s.from ? 'inc' : s.to < s.from ? 'dec' : 'same';
      const ca = cDir === 'inc' ? '↑' : cDir === 'dec' ? '↓' : '→';
      const sa = sDir === 'inc' ? '↑' : sDir === 'dec' ? '↓' : '→';
      deltaHtml = `<div class="log-delta">
        cwnd <span class="${cDir}">${c.from} ${ca} ${c.to} MSS</span>
        &nbsp;|&nbsp;
        ssthresh <span class="${sDir}">${s.from} ${sa} ${s.to} MSS</span>
      </div>`;
    }
    const el = document.createElement('div');
    el.className = `log-entry log-${e.type}`;
    el.innerHTML = `
      <span class="event-time">${Math.round(e.time ?? 0)} ms</span>
      <svg class="icon log-icon" viewBox="0 0 24 24" aria-hidden="true">${logSymbols[e.type] ?? logSymbols.retx}</svg>
      <div class="log-body">
        <span class="log-summary">${e.summary}</span>
        <span class="log-detail">${e.detail || ''}</span>
        ${deltaHtml}
      </div>`;
    return el;
}

// ─────────────────────────────────────────────────────────
//  Tooltip
// ─────────────────────────────────────────────────────────
function packetInfo(hit) {
  const entry = transmissions.get(transmissionKey(hit));
  if (!entry) return null;
  const {pkt, ack} = entry;
  const isAck = hit.kind.startsWith('ack');
  if (isAck && !ack) return null;
  const dataLabel = pkt.attempt ? `RTX #${pkt.attempt}` : 'DATA';
  const ackLabel = ack ? `${ack.isDup ? 'DUP ACK' : 'ACK'} ${ack.ackNum}` : null;
  const start = isAck ? ack.tSend : pkt.sendTime;
  const end = isAck ? ack.tArrive : pkt.arrivalTime;
  const dropped = isAck ? ack.dropped : pkt.dropped;
  const timing = dropped ? `${Math.round(start)} ms → LOSS` : `${Math.round(start)} → ${Math.round(end)} ms`;
  const rtt = ack && !ack.dropped ? ` · RTT ${Math.round(ack.tArrive - pkt.sendTime)} ms` : '';
  return {isAck, isDup: ack?.isDup, dataLabel, ackLabel, start, end, dropped, timing: timing + rtt};
}

function _showTooltip(mx, my, hit) {
  const info = packetInfo(hit);
  if (!info) return _hideTooltip();
  const label = info.isAck ? info.ackLabel : info.dataLabel;
  tooltipEl.innerHTML = `<strong>P${hit.seq} · ${label}</strong><br>${info.timing}`;
  positionTooltip(mx, my);
}

function _showTimeTooltip(mx, my, time) {
  tooltipEl.textContent = formatTime(time);
  positionTooltip(mx, my);
}

function positionTooltip(mx, my) {
  const x = Math.min(mx + 14, window.innerWidth - tooltipEl.offsetWidth - 8);
  const y = my + 12 + tooltipEl.offsetHeight > window.innerHeight - 8 ? my - tooltipEl.offsetHeight - 12 : my + 12;
  tooltipEl.style.left = Math.max(8, x) + 'px';
  tooltipEl.style.top = Math.max(8, y) + 'px';
  tooltipEl.classList.add('visible');
}

function _hideTooltip() {
  tooltipEl.classList.remove('visible');
}

// ─────────────────────────────────────────────────────────
//  Toast
// ─────────────────────────────────────────────────────────
let _toastTimer;
function showToast(msg) {
  toast.textContent = msg;
  toast.classList.add('visible');
  clearTimeout(_toastTimer);
  _toastTimer = setTimeout(() => toast.classList.remove('visible'), 3200);
}

// ─────────────────────────────────────────────────────────
//  窗口狀態面板
//  資料來源：session.queryAt(t)（委派給 TCPReno.queryAt，純函數）
// ─────────────────────────────────────────────────────────

// 狀態文字對照
const SENDER_LABEL = {
  'acked':       '已確認',
  'in-flight':   '已送出，未確認',
  'retx-flight': '重傳中',
  'dropped':     '遺失',
  'not-sent':    '尚未送出',
};
const RECEIVER_LABEL = {
  'acked':       '已確認',
  'arrived-ooo': '收到（亂序/緩衝）',
  'not-arrived': '尚未收到',
  'dropped':     '遺失',
};
const SENDER_CSS = {
  'acked':       's-acked-row',
  'in-flight':   's-in-flight-row',
  'retx-flight': 's-retx-row',
  'dropped':     's-dropped-row',
  'not-sent':    's-notsent-row',
};
const RECEIVER_CSS = {
  'acked':       'r-acked-row',
  'arrived-ooo': 'r-ooo-row',
  'not-arrived': '',
  'dropped':     'r-dropped-row',
};

function renderWindowPanels(t, state, animate) {
  const label = t == null ? '最終狀態' : `${Math.max(0, Math.round(t))} ms`;
  wndSenderTime.textContent = label;
  wndRecvTime.textContent = label;

  const senderSignature = `${state.cwnd}:${state.sndUna}:${state.senderWndEnd}|` + state.senderPackets
    .map(p => `${p.seq}:${p.senderState}`).join('|');
  if (senderSignature !== lastSenderRowsSignature) {
    senderCwnd.textContent = `${state.cwnd} MSS`;
    senderPending.textContent = `P${state.sndUna}`;
    senderEnd.textContent = `P${state.senderWndEnd}`;
    renderCells(wndSenderList, state.senderPackets, true, state, animate);
    lastSenderRowsSignature = senderSignature;
  }

  const receiverSignature = `${state.receiverNextExpAck}:${state.rwnd}|` + state.receiverPackets
    .map(p => `${p.seq}:${p.receiverState}`).join('|');
  if (receiverSignature !== lastReceiverRowsSignature) {
    receiverNext.textContent = `P${state.receiverNextExpAck}`;
    receiverAck.textContent = state.receiverCumAck ? 'P' + state.receiverCumAck : '—';
    receiverRwnd.textContent = state.rwnd === Infinity ? '∞' : state.rwnd + ' MSS';
    renderCells(wndRecvList, state.receiverPackets, false, state, animate);
    lastReceiverRowsSignature = receiverSignature;
  }
}

function pulseDevice(squares, outbound, color, delay = 0) {
  // SVG 的順序是由外到內，送出時反向點亮。
  squares.forEach((square, i) => {
    const step = outbound ? squares.length - i - 1 : i;
    square.animate([
      { opacity: 0, fill: color },
      { opacity: 1, fill: color, offset: .3 },
      { opacity: 0, fill: color },
    ], {duration: 230, delay: delay + 55 * step, easing: 'ease-out'});
  });
}

function renderCells(list, packets, sender, state, animate) {
  const rebuild = list.childElementCount !== packets.length;
  const fragment = rebuild ? document.createDocumentFragment() : null;
  const styles = sender ? SENDER_CSS : RECEIVER_CSS;
  const labels = sender ? SENDER_LABEL : RECEIVER_LABEL;
  const changes = new Set();
  let count = 0;
  for (const [i, p] of packets.entries()) {
    const status = sender ? p.senderState : p.receiverState;
    const selected = sender ? p.inSendWindow : p.seq === state.receiverNextExpAck;
    const cell = rebuild ? document.createElement('div') : list.children[i];
    const changed = cell.dataset.status !== status;
    if (!changed && cell.classList.contains(sender ? 'in-window' : 'is-expected') === selected) continue;
    if (rebuild) {
      cell.dataset.seq = p.seq;
      cell.textContent = 'P' + p.seq;
      fragment.appendChild(cell);
    }
    cell.dataset.status = status;
    cell.className = 'wnd-row ' + styles[status];
    if (tracedSeq === p.seq) cell.classList.add('is-traced');
    if (selected) cell.classList.add(sender ? 'in-window' : 'is-expected');
    cell.title = `P${p.seq} · ${labels[status]}` + (selected ? (sender ? ' · 傳送範圍' : ' · 下一個預期') : '');
    cell.setAttribute('aria-label', cell.title);
    if (animate && changed && !rebuild && status !== 'not-sent' && status !== 'not-arrived') {
      changes.add(status);
      cell.animate([
        {transform: 'scale(.92)'}, {transform: 'scale(1.05)'}, {transform: 'scale(1)'},
      ], {duration: 260, delay: Math.min(count++, 5) * 14, easing: 'ease-out'});
    }
  }
  if (rebuild) list.replaceChildren(fragment);
  if (sender) {
    if (changes.has('acked')) pulseDevice(senderSquares, false, ackColor);
    if (changes.has('retx-flight') || changes.has('in-flight')) {
      pulseDevice(senderSquares, true, changes.has('retx-flight') ? retxColor : dataColor, changes.has('acked') ? 190 : 0);
    }
  } else if (changes.has('acked') || changes.has('arrived-ooo')) {
    pulseDevice(receiverSquares, false, dataColor);
    pulseDevice(receiverSquares, true, changes.has('arrived-ooo') ? dupColor : ackColor, 190);
  }
}

// ── 啟動 ──────────────────────────────────────────────────
if (document.readyState !== 'loading') init();
else document.addEventListener('DOMContentLoaded', init);

})();
