(function () {
  'use strict';
  const scene = document.getElementById('connection-scene');
  const lanes = document.getElementById('packet-lanes');
  const title = document.getElementById('connection-title');
  const caption = document.getElementById('connection-caption');
  const status = document.getElementById('connection-status-text');
  const skip = document.getElementById('connection-skip');
  const reset = document.getElementById('btn-reset');
  const dashboard = document.getElementById('main-content');
  const header = document.querySelector('.site-header');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const card = scene.querySelector('.connection-card');
  const nextFrame = () => new Promise(resolve => requestAnimationFrame(resolve));
  let runId = 0;

  // 左邊的伺服器負責傳送資料。右邊的筆電是發起連線的用戶端。
  const steps = {
    handshake: [
      ['client', 'SYN', '用戶端提出連線請求'],
      ['server', 'SYN + ACK', '伺服器確認並回應'],
      ['client', 'ACK', '用戶端確認，連線建立'],
    ],
    teardown: [
      ['client', 'FIN', '用戶端請求結束連線'],
      ['server', 'ACK', '伺服器確認收到'],
      ['server', 'FIN', '伺服器請求結束連線'],
      ['client', 'ACK', '用戶端確認，連線關閉'],
    ],
  };

  function svgEl(tag, attrs) {
    const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
    return el;
  }

  function drawRows(phase) {
    const narrow = window.innerWidth < 650;
    const width = narrow ? 800 : 1000;
    const height = narrow ? 840 : 710;
    const left = 142, right = width - left;
    const svg = svgEl('svg', {
      class: 'connection-diagram-svg', viewBox: `0 0 ${width} ${height}`,
      role: 'img', 'aria-label': '時間向下的 TCP 封包段時序圖',
    });
    for (const [x, role, device] of [[left, 'SERVER', 'server'], [right, 'CLIENT', 'laptop']]) {
      const label = svgEl('text', {class: 'endpoint-name', x, y: 177, 'text-anchor': 'middle'});
      label.textContent = role;
      svg.append(
        svgEl('image', {href: `assets/img/${device}.svg`, x: x - 112, y: 0, width: 224, height: 145}),
        label,
        svgEl('line', {class: 'endpoint-life', x1: x, y1: 199, x2: x, y2: height - 8}),
        svgEl('path', {d: `M${x - 9} 199h18 M${x - 9} ${height - 8}h18`, stroke: '#81a4c6', 'stroke-width': 2}),
      );
    }

    const gap = (height - 238) / steps[phase].length;
    const movers = steps[phase].map(([source, label], index) => {
      const sx = source === 'server' ? left : right;
      const ex = width - sx;
      const sy = 229 + index * gap;
      const ey = sy + gap * .59;
      const color = label === 'ACK' ? 'var(--ack)' : label === 'FIN' ? '#b5740f' : 'var(--blue)';
      const half = label === 'SYN + ACK' ? (narrow ? 106 : 76) : 52;
      const angle = Math.atan2(ey - sy, ex - sx) * 180 / Math.PI;
      const box = svgEl('g', {class: 'packet-mover', transform: `translate(${sx} ${sy})`});
      const text = svgEl('text', {
        class: 'packet-label-text', x: 0, y: narrow ? 9 : 6, 'text-anchor': 'middle', fill: color,
      });
      text.textContent = label;
      box.append(svgEl('rect', {
        class: 'packet-label-box', x: -half, y: -24, width: half * 2, height: 48, rx: 7, stroke: color,
      }), text);
      svg.append(
        svgEl('path', {class: 'packet-arrow', d: `M${sx} ${sy} L${ex} ${ey}`, stroke: color}),
        svgEl('path', {
          d: 'M-10 -8 L10 0 -10 8 -6 0Z', fill: color,
          transform: `translate(${width/2} ${(sy + ey)/2}) rotate(${angle})`,
        }),
        svgEl('circle', {cx: sx, cy: sy, r: 5, fill: color}),
        svgEl('circle', {cx: ex, cy: ey, r: 5, stroke: color, 'stroke-width': 2, fill: '#fff'}),
        box,
      );
      return {box, sx, sy, ex, ey};
    });
    lanes.replaceChildren(svg);
    return movers;
  }

  // 只移動封包標籤，線、裝置和背景保持靜止。交由瀏覽器補間以避免逐幀重寫 SVG。
  function movePacket({box, sx, sy, ex, ey}, index) {
    const duration = 460;
    return box.animate([
      {transform: `translate(${sx}px, ${sy}px)`},
      {transform: `translate(${ex}px, ${ey}px)`},
    ], {duration, delay: index * duration, easing: 'cubic-bezier(.32,.12,.5,1)', fill: 'both'});
  }

  // 直接等待實際的轉場，避免以定時器估算的結束時間和畫面不同步。
  async function waitForTransition(element) {
    await Promise.allSettled(element.getAnimations().map(a => a.finished));
  }

  // 新分頁的字型和裝置圖可能佔用最初幾幀。等連續兩幀穩定後再送出 SYN，
  // 低更新率裝置最多多等八幀，略過動畫時可立即離開。
  async function waitForFirstPaint(run) {
    await document.fonts.ready;
    let previous = await nextFrame();
    let stable = 0;
    for (let i = 0; i < 8 && stable < 2 && run === runId; i++) {
      const now = await nextFrame();
      stable = now - previous < 42 && performance.now() - now < 42 ? stable + 1 : 0;
      previous = now;
    }
  }

  async function finish() {
    if (scene.hidden || scene.classList.contains('leaving')) return;
    const run = ++runId;
    scene.classList.add('leaving');
    document.body.classList.remove('connection-intro');
    status.textContent = '連線已就緒';
    header.inert = dashboard.inert = false;
    if (document.activeElement === skip) reset.focus({preventScroll: true});
    scene.inert = true;
    await waitForTransition(scene);
    if (run === runId) scene.hidden = true;
  }

  async function playPhase(phase, run) {
    scene.dataset.phase = phase;
    const closing = phase === 'teardown';
    title.textContent = closing ? '關閉連線' : '建立連線';
    caption.textContent = closing ? 'TCP 四次揮手' : 'TCP 三次握手';
    const movers = drawRows(phase);
    status.textContent = closing ? '準備關閉連線' : '準備建立連線';
    if (scene.classList.contains('entering') || scene.classList.contains('phase-enter')) {
      await waitForTransition(card);
    } else {
      await waitForFirstPaint(run);
    }
    if (run !== runId) return;
    // 同一幀排定整個握手流程，更新說明文字不會延遲下一個封包。
    const motions = movers.map(movePacket);
    for (const [i, motion] of motions.entries()) {
      if (run !== runId) return;
      status.textContent = steps[phase][i][2];
      await motion.finished;
    }
  }

  async function play(reconnect) {
    const run = ++runId;
    document.body.classList.add('connection-intro');
    scene.className = 'connection-scene';
    scene.inert = scene.hidden = false;
    if (reducedMotion.matches) return finish();
    if (reconnect) skip.focus({preventScroll: true});
    header.inert = dashboard.inert = true;
    if (reconnect) {
      scene.classList.add('entering');
      await playPhase('teardown', run);
      if (run !== runId) return;
      scene.classList.replace('entering', 'phase-switch');
      await waitForTransition(card);
      if (run !== runId) return;
      scene.classList.replace('phase-switch', 'phase-enter');
    }
    await playPhase('handshake', run);
    if (run === runId) finish();
  }

  skip.addEventListener('click', finish);
  document.addEventListener('keydown', event => { if (event.key === 'Escape') finish(); });
  reset.addEventListener('click', () => play(true));
  play(false);
})();
