/** cwnd / ssthresh 歷史圖。橫軸可按視窗事件或基準 RTT 排列。 */
'use strict';

class CwndChart {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    this.ctx = this.canvas.getContext('2d');
    const style = getComputedStyle(this.canvas);
    this.blue = style.getPropertyValue('--blue').trim();
    this.fontFamily = style.fontFamily;
  }

  resize() {
    // 進場動畫會縮放外層面板，取版面尺寸可避免動畫結束後畫布模糊。
    const width = this.canvas.clientWidth;
    const height = this.canvas.clientHeight;
    const dpr = window.devicePixelRatio || 1;
    if (this._w === width && this._h === height && this._dpr === dpr) return;
    this._w = width;
    this._h = height;
    this._dpr = dpr;
    this.canvas.width = Math.round(this._w * dpr);
    this.canvas.height = Math.round(this._h * dpr);
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  // 滑鼠和觸控共用繪圖時的比例。最後不足一個 RTT 仍可選到傳輸終點。
  timeAtTick(offsetX) {
    if (!this.rttAxis) return null;
    const {left, width, endTime, rtt} = this.rttAxis;
    const time = Math.max(0, (offsetX - left) * endTime / width);
    const tick = Math.round(time / rtt) * rtt;
    return Math.abs(time - endTime) < Math.abs(time - tick) ? endTime : Math.min(tick, endTime);
  }

  draw(history, time = null, unit = 'event', endTime = history?.at(-1)?.time, reveal = 1) {
    const ctx = this.ctx;
    const blue = this.blue;
    const amber = '#d58a12';
    const ink = '#526e91';
    ctx.clearRect(0, 0, this._w, this._h);
    this.rttAxis = null;
    if (!history?.length) return;

    // 事件軸逐筆展示視窗紀錄。時間軸以基準 RTT 輸出，同時刻只畫最後的狀態。
    const byRtt = unit === 'rtt';
    const rtt = window.RTT_UNIT;
    const points = byRtt ? history.filter((p, i) => p.time !== history[i + 1]?.time) : history;
    const left = 38, right = this._w - (byRtt ? 29 : 15), top = 9, bottom = this._h - 34;
    const width = right - left, height = bottom - top;
    if (width < 1 || height < 1) return;
    if (byRtt) this.rttAxis = {left, width, endTime, rtt};
    const last = points.length - 1;
    let active = last;
    while (time != null && active > 0 && points[active].time > time) active--;

    // 數值與格線共用整數間距，避免標籤四捨五入後偏離資料點。
    const maxValue = Math.max(...points.map(p => Math.max(p.cwnd, p.ssthresh)), 1);
    const yTicks = Math.max(2, Math.min(6, Math.floor(height / 18)));
    const yStep = [1, 2, 3, 4, 5, 8, 10, 15, 20, 25, 30, 40, 50].find(n => n * yTicks >= maxValue)
      ?? Math.ceil(maxValue / yTicks);
    const yMax = Math.ceil(maxValue / yStep) * yStep;
    const xMax = byRtt ? endTime / rtt : last;
    const xStep = [1, 2, 5, 10, 15, 20, 25, 50, 100, 200, 500, 1000].find(n => n * width >= xMax * 42)
      ?? Math.ceil(xMax * 42 / width);
    const plotX = value => left + value * width / (xMax || 1);
    const x = i => plotX(byRtt ? points[i].time / rtt : i);
    const y = v => bottom - (v / yMax) * height;
    const position = byRtt ? (time ?? endTime) / rtt : active;
    const cursor = plotX(position);

    ctx.save();
    ctx.font = `11px ${this.fontFamily}`;
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'right';
    ctx.fillStyle = ink;
    const major = '#d6e3ee', minor = '#eef3f8';
    const yDivision = yStep % 2 === 0 ? yStep / 2 : yStep;
    for (let v = 0; v <= yMax; v += yDivision) {
      const row = Math.round(y(v));
      ctx.fillStyle = v % yStep === 0 ? major : minor;
      ctx.fillRect(left, row, width, 1);
      if (v % yStep === 0) {
        ctx.fillStyle = ink;
        ctx.fillText(v, left - 7, row);
      }
    }
    ctx.save();
    ctx.translate(7, (top + bottom) / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.textAlign = 'center';
    ctx.fillText('MSS', 0, 0);
    ctx.restore();

    ctx.textAlign = 'center';
    const xDivision = byRtt && xStep === 1 ? .25 : xStep % 5 === 0 ? xStep / 5 : 1;
    for (let i = 0; i <= xMax; i += xDivision) {
      const col = Math.round(plotX(i));
      ctx.fillStyle = i % xStep === 0 ? major : minor;
      ctx.fillRect(col, top, 1, height);
      if (i % xStep === 0 && Math.abs(col - cursor) > (byRtt ? 37 : 23)) {
        ctx.fillStyle = ink;
        ctx.fillText(i, col, bottom + 11);
      }
    }
    ctx.fillStyle = ink;
    ctx.fillText(byRtt ? `1 RTT = ${rtt} ms · 點選刻度檢視` : '事件序號 · 同一時刻可有多筆更新', (left + right) / 2, this._h - 7);

    // 進場與切換刻度時只展開曲線，刻度和網格保持固定。
    if (reveal < 1) {
      ctx.beginPath();
      ctx.rect(left - 8, 0, (width + 16) * reveal, this._h);
      ctx.clip();
    }
    const windowLine = new Path2D();
    const threshold = new Path2D();
    points.forEach((p, i) => {
      windowLine.lineTo(x(i), y(p.cwnd));
      threshold.lineTo(x(i), y(p.ssthresh));
    });
    if (byRtt) {
      windowLine.lineTo(right, y(points[last].cwnd));
      threshold.lineTo(right, y(points[last].ssthresh));
    }
    const area = new Path2D(windowLine);
    area.lineTo(byRtt ? right : x(last), bottom);
    area.lineTo(left, bottom);
    area.closePath();
    const fade = ctx.createLinearGradient(0, top, 0, bottom);
    fade.addColorStop(0, blue + '24');
    fade.addColorStop(1, blue + '04');
    ctx.fillStyle = fade;
    ctx.fill(area);

    ctx.lineJoin = 'round';
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = amber;
    ctx.setLineDash([5, 4]);
    ctx.stroke(threshold);
    ctx.setLineDash([]);
    ctx.lineWidth = 2;
    ctx.strokeStyle = blue;
    ctx.stroke(windowLine);

    const point = (cx, cy, radius, color) => {
      ctx.beginPath();
      ctx.arc(cx, cy, radius, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
    };
    points.forEach((p, i) => {
      // 密集資料只在視窗變化的位置加點。
      if (!i || x(i) - x(i - 1) >= 7 || p.cwnd !== points[i - 1].cwnd) {
        point(x(i), y(p.cwnd), 2.2, blue);
      }
    });

    // 同一時間可能有多個 ACK，標出當時最後一筆事件。
    ctx.strokeStyle = '#759bbc';
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(cursor, top);
    ctx.lineTo(cursor, bottom);
    ctx.stroke();
    const current = points[active];
    point(x(active), y(current.ssthresh), 2.8, amber);
    point(x(active), y(current.cwnd), 7, blue + '26');
    point(x(active), y(current.cwnd), 4.8, '#fff');
    point(x(active), y(current.cwnd), 3.4, blue);
    ctx.fillStyle = blue;
    ctx.font = `bold 11px ${this.fontFamily}`;
    ctx.fillText(Number(position.toFixed(2)), cursor, bottom + 11);
    ctx.restore();
  }
}

window.CwndChart = CwndChart;
