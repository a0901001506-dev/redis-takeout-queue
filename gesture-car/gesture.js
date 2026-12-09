// 手勢判斷與左右輪速度換算（不依賴瀏覽器，可在 Node 測試）

// MediaPipe 手部 21 個關鍵點的編號
const WRIST = 0;
const FINGERS = {
  index: { mcp: 5, pip: 6, tip: 8 },
  middle: { mcp: 9, pip: 10, tip: 12 },
  ring: { mcp: 13, pip: 14, tip: 16 },
  pinky: { mcp: 17, pip: 18, tip: 20 },
};

const DEAD_ZONE = Math.sin((8 * Math.PI) / 180); // 約 8 度內視為正方向

function dist(a, b, w, h) {
  return Math.hypot((a.x - b.x) * w, (a.y - b.y) * h);
}

// 手指伸直：指尖離手腕比第二關節離手腕遠，不受手的朝向影響
function isExtended(lm, f, w, h) {
  const wrist = lm[WRIST];
  return dist(lm[f.tip], wrist, w, h) > dist(lm[f.pip], wrist, w, h) * 1.1;
}

/**
 * 判斷手勢。
 * lm: 21 個 {x, y}（0~1 的影像座標）
 * w, h: 影像寬高（像素），讓角度不受畫面比例影響
 * mirror: 畫面是否左右鏡像（前鏡頭為 true）
 * 回傳 { kind: 'point' | 'palm' | 'fist' | 'other', angle }
 * angle 以度為單位：0 = 上、90 = 右、-90 = 左、±180 = 下（以使用者看到的畫面為準）
 */
export function classify(lm, w = 1, h = 1, mirror = true) {
  const ext = {};
  for (const [name, f] of Object.entries(FINGERS)) ext[name] = isExtended(lm, f, w, h);
  const count = Object.values(ext).filter(Boolean).length;

  if (count === 4) return { kind: 'palm' };
  if (count === 0) return { kind: 'fist' };
  if (ext.index && !ext.middle && !ext.ring && !ext.pinky) {
    const base = lm[FINGERS.index.mcp];
    const tip = lm[FINGERS.index.tip];
    let vx = (tip.x - base.x) * w;
    const vy = -(tip.y - base.y) * h; // 影像 y 往下，轉成往上為正
    if (mirror) vx = -vx;
    const angle = (Math.atan2(vx, vy) * 180) / Math.PI;
    return { kind: 'point', angle };
  }
  return { kind: 'other' };
}

/**
 * 依食指角度算左右輪目標速度（-1 ~ 1）。
 * 指上前進、指下後退、指左右原地轉，斜向則一邊走一邊轉。
 * 倒車時像汽車一樣：指左斜後 = 車尾往左後方退。
 * turnGain：轉向靈敏度，1 = 指斜 45° 時內側輪停住（急轉），越小轉得越緩。
 */
export function wheelsFromAngle(angleDeg, turnGain = 1) {
  const a = (angleDeg * Math.PI) / 180;
  let fwd = Math.cos(a);
  let turn = Math.sin(a);
  if (Math.abs(fwd) < DEAD_ZONE) fwd = 0;
  if (Math.abs(turn) < DEAD_ZONE) turn = 0;
  turn *= turnGain;
  if (fwd < 0) turn = -turn;

  let left = fwd + turn;
  let right = fwd - turn;
  const m = Math.max(1, Math.abs(left), Math.abs(right));
  left /= m;
  right /= m;
  return { left, right };
}

/** 手勢 → 目標速度。停止類手勢回傳 0。 */
export function targetFromGesture(g, turnGain = 1) {
  if (!g || g.kind !== 'point') return { left: 0, right: 0, stop: true };
  return { ...wheelsFromAngle(g.angle, turnGain), stop: false };
}

/** 傳給小車的指令："M,左,右\n"，數值 -100 ~ 100 的整數 */
export function encodeCommand(left, right) {
  const clamp = (v) => Math.max(-100, Math.min(100, Math.round(v)));
  return `M,${clamp(left)},${clamp(right)}\n`;
}
