// Meadow Drift, a KWin 6 move-only effect. Geometry and pointer events stay with KWin.
"use strict";

const shader = effect.addFragmentShader(Effect.MapTexture, "drift.frag");
const settleMs = animationTime(400);
const deadZone = 40;       // Logical pixels per second: ignore precise placement.
const fullSpeed = 1150;
const smoothingMs = 48;
const sampleMs = 8;
// Keep 224 ms of the route without adding more shader samples per fragment.
const trailSpacingMs = 28;
const trailPoints = 8;
const canvasScale = 1.6;  // Extend KWin's paint quad for followers outside the frame.
let drag = null;
let painting = null;

function clearPaint(window) {
    if (painting && painting.window === window) {
        cancel(painting.ids);
        painting = null;
    }
}

// Freeze the grab in normalized texture coordinates. The window-local origin
// includes KWin's shadow, and either output may use fractional scaling.
function grabPoint(window) {
    const bounds = window.expandedGeometry;
    const cursor = effects.cursorPos;
    const x = (cursor.x - bounds.x) / bounds.width;
    const y = (cursor.y - bounds.y) / bounds.height;
    // Keyboard-initiated moves can start with the pointer outside the window.
    return x >= 0 && x <= 1 && y >= 0 && y <= 1 ? [x, y] : [0.5, 0.5];
}

function beginMove(window) {
    if (!window.move || window.fullScreen || effects.hasActiveFullScreenEffect || !settleMs) {
        return;
    }
    // KWin can interactively drag only one window at a time. Never apply the new
    // direction to a previous window that is still completing its short fade.
    if (painting) clearPaint(painting.window);
    const rect = window.geometry;
    const bounds = window.expandedGeometry;
    const now = Date.now();
    effect.setUniform(shader, "uGrab", grabPoint(window));
    // Scale is centered on the frame rather than the possibly asymmetric shadow.
    effect.setUniform(shader, "uCanvas", [
        (rect.x + rect.width / 2 - bounds.x) / bounds.width,
        (rect.y + rect.height / 2 - bounds.y) / bounds.height, canvasScale
    ]);
    drag = {
        window, width: bounds.width, height: bounds.height, speed: 0,
        path: [{x: rect.x, y: rect.y, time: now}]
    };
}

// Resample actual positions, not headings. At a corner the front of the flock
// turns immediately while its tail is still arriving along the previous leg.
function sendFlightPath(path, head) {
    let index = path.length - 1;
    let pair = [];
    for (let i = 1; i <= trailPoints; ++i) {
        const time = head.time - i * trailSpacingMs;
        while (index > 0 && path[index].time > time) --index;
        const a = path[index];
        const b = path[index + 1];
        const t = Math.max(0, (time - a.time) / (b.time - a.time));
        pair.push((a.x - head.x + (b.x - a.x) * t) / drag.width,
                  (a.y - head.y + (b.y - a.y) * t) / drag.height);
        if (pair.length === 4) {
            effect.setUniform(shader, "uTrail" + (i / 2), pair);
            pair = [];
        }
    }
}

function moveStep(window, rect) {
    if (!drag || drag.window !== window || !window.move) return;
    const now = Date.now();
    const path = drag.path;
    const last = path[path.length - 1];
    let elapsed = now - last.time;
    if (elapsed < 0) {
        beginMove(window);
        return;
    }
    // Accumulate very frequent pointer events rather than dividing by tiny deltas.
    if (elapsed < sampleMs) return;
    const dx = rect.x - last.x;
    const dy = rect.y - last.y;
    if (!dx && !dy) return;
    if (elapsed > smoothingMs * 2) {
        // A held pause is stationary time, not one long slow move.
        drag.speed = 0;
        elapsed = trailSpacingMs;
        path.push({x: last.x, y: last.y, time: now - elapsed});
    }
    const head = {x: rect.x, y: rect.y, time: now};
    path.push(head);
    const cutoff = now - trailPoints * trailSpacingMs;
    while (path[1].time <= cutoff) path.shift();

    // Smooth the scalar speed so a reversal doesn't make the flock flash solid.
    const weight = 1 - Math.exp(-elapsed / smoothingMs);
    const speed = Math.sqrt(dx * dx + dy * dy) * 1000 / elapsed;
    drag.speed += (speed - drag.speed) * weight;
    if (drag.speed <= deadZone) return;

    const strength = Math.min(1, (drag.speed - deadZone) / (fullSpeed - deadZone));
    effect.setUniform(shader, "uSpeed", strength);
    sendFlightPath(path, head);

    // Retarget resets KWin's animationProgress clock without reallocating a
    // redirected window. No more movement means that clock runs all the way to 1,
    // even with the button held. The finish signal is not the trigger for recovery.
    if (painting && retarget(painting.ids, canvasScale, settleMs)) return;
    const ids = animate({
        window: window, duration: settleMs, curve: QEasingCurve.Linear, keepAlive: false,
        animations: [
            {type: Effect.Scale, from: canvasScale, to: canvasScale},
            // The shader reads animationProgress, independently of its numeric target.
            {type: Effect.Shader, fragmentShader: shader, from: 0, to: canvasScale}
        ]
    });
    painting = {window, ids};
}

function endMove(window) {
    if (drag && drag.window === window) drag = null;
}

function detach(window) {
    endMove(window);
    clearPaint(window);
}

function watch(window) {
    if (!(window.normalWindow || window.dialog) || window.popupWindow || window.lockScreen) return;
    window.windowStartUserMovedResized.connect(beginMove);
    window.windowStepUserMovedResized.connect(moveStep);
    window.windowFinishUserMovedResized.connect(endMove);
    window.minimizedChanged.connect(() => {
        if (window.minimized) detach(window);
    });
}

effect.animationEnded.connect(window => {
    if (painting && painting.window === window) painting = null;
});
effects.windowClosed.connect(detach);
effects.windowAdded.connect(watch);
for (const window of effects.stackingOrder) watch(window);
