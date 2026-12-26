// Replay KWin's move signals against the actual effect, with a deterministic clock.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import vm from "node:vm";

function signal() {
    const listeners = [];
    return {
        connect(fn) { listeners.push(fn); },
        emit(...args) { for (const fn of listeners) fn(...args); }
    };
}

function client() {
    return {
        normalWindow: true, move: true, geometry: {x: 0, y: 0, width: 1120, height: 728},
        expandedGeometry: {x: -40, y: -36, width: 1200, height: 800},
        windowStartUserMovedResized: signal(), windowStepUserMovedResized: signal(),
        windowFinishUserMovedResized: signal(), minimizedChanged: signal()
    };
}

const win = client();
const effects = {
    stackingOrder: [win], windowAdded: signal(), windowClosed: signal(),
    cursorPos: {x: 80, y: 12}
};
let now = 0, active = null, strength, grip;
const trail = [];
const effect = {
    animationEnded: signal(),
    addFragmentShader() { return 1; },
    setUniform(shader, name, vector) {
        if (name === "uSpeed") strength = vector;
        if (name.startsWith("uTrail")) {
            const start = (Number(name.slice(-1)) - 1) * 2;
            for (let j = 0; j < 2; ++j) {
                trail[start+j] = [Math.round(vector[2*j] * 1200), Math.round(vector[2*j+1] * 800)];
            }
        }
        if (name === "uGrab") grip = [...vector];
    }
};
function advance(ms) {
    now += ms;
    if (active && now >= active.until) {
        const finished = active.window;
        active = null;
        effect.animationEnded.emit(finished, 0);
    }
}
function step(delta, ms=16, target=win, dy=0) {
    advance(ms);
    target.geometry.x += delta;
    target.geometry.y += dy;
    target.windowStepUserMovedResized.emit(target, target.geometry);
}
vm.runInNewContext(readFileSync(new URL("drift/main.js", import.meta.url), "utf8"), {
    effects, effect, Date: {now: () => now}, Effect: {MapTexture: 1, Shader: 2, Scale: 3},
    QEasingCurve: {Linear: 0}, animationTime: ms => ms * .8,
    animate(options) {
        assert(!active, "only one window may use the motion shader");
        active = {window: options.window, until: now + options.duration};
        return [7];
    },
    retarget(ids, value, duration) {
        if (!active) return false;
        active.until = now + duration;
        return true;
    },
    cancel(ids) { active = null; }
});

win.windowStartUserMovedResized.emit(win);
assert.deepEqual(grip, [.1, .06], "the grip must account for the shadow margin");
effects.cursorPos = {x: 1040, y: 364};
for (let i=0; i<8; i++) step(1, 32);
assert(!active, "precise positioning should stay sharp");
for (let i=0; i<10; i++) step(2, 16);
assert(active && strength > .06, "a gentle drag should leave a trail");
for (let i=0; i<8; i++) step(4);
assert(active && strength > 0);
const slow = strength;
for (let i=0; i<12; i++) step(30);
assert(strength > slow * 2 && strength <= 1, "faster movement must break up more");
for (let i=0; i<4; i++) step(0, 28, win, 42);
assert.deepEqual(trail[0], [0, -42], "leaders follow the new vertical leg");
assert.deepEqual(trail[3], [0, -168], "the corner remains on the route");
assert.deepEqual(trail[7], [-210, -168], "followers stay on the earlier horizontal leg");
step(0, 28, win, -42);
assert(strength > .9, "reversing direction at speed must not collapse the flock");
advance(240);
assert(active, "the tail should still be catching up after a short pause");
advance(80);
assert(!active, "a held window must reassemble without a release event");
step(-20);
assert.deepEqual(trail[7], [20, 0], "resume must not bring back the old route");
for (let i=0; i<6; i++) step(-20);
assert(active && trail[0][0]>0, "dragging again in reverse must resume the effect");
assert.deepEqual(grip, [.1, .06], "pause and reversal must keep the original grip");
win.windowFinishUserMovedResized.emit(win);
assert(active, "release should allow a smooth finish");
advance(320);
assert(!active);
const other = client();
effects.windowAdded.emit(other);
other.move = false;
other.windowStartUserMovedResized.emit(other);
step(50, 20, other);
assert(!active, "resize must stay sharp");
other.move = true;
other.windowStartUserMovedResized.emit(other);
assert.deepEqual(grip, [.9, .5], "a new drag must pick up its own grip");
step(30, 20, other);
assert(active);
step(60, 40, other);
assert.deepEqual(trail[0], [-42, 0], "an input gap must interpolate positions by time");
assert.deepEqual(trail[1], [-84, 0]);
assert.deepEqual(trail[7], [-90, 0], "a short drag starts with followers at the grip");
effects.windowClosed.emit(other);
assert(!active, "closing a moving window must hand off to Pixelate");
console.log("Grab point, velocity, corner following, pause, reverse, release, resize and close passed.");
