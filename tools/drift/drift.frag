// The builder supplies the legacy/core GLSL declarations. KWin gives us the
// window's premultiplied texture, including transparent margins around its shadow.
uniform sampler2D sampler;
uniform int textureWidth;
uniform int textureHeight;
uniform float animationProgress;
uniform float uSpeed; // filtered scalar speed, normalized to [0,1]
uniform vec2 uGrab;   // original grip in the window texture, top-left origin
uniform vec3 uCanvas; // KWin scale pivot (xy) and paint-only enlargement (z)
uniform vec4 uTrail1, uTrail2, uTrail3, uTrail4; // pairs of past grip offsets

// A fixed pattern in window coordinates keeps each tile stable as the mouse moves.
float tileNoise(vec2 cell) {
    vec3 p = fract(vec3(cell.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p += dot(p, p.yzx + 33.33);
    return fract((p.x + p.y) * p.z);
}

const float tileSize = 8.0;
const int layers = 8;

// Walk the same polyline when input stops, rather than taking a shortcut from
// a past location directly to the pointer. Each step is one recorded interval.
vec2 flightPath(float age) {
    if (age < 1.0) return uTrail1.xy * age;
    if (age < 2.0) return mix(uTrail1.xy, uTrail1.zw, age - 1.0);
    if (age < 3.0) return mix(uTrail1.zw, uTrail2.xy, age - 2.0);
    if (age < 4.0) return mix(uTrail2.xy, uTrail2.zw, age - 3.0);
    if (age < 5.0) return mix(uTrail2.zw, uTrail3.xy, age - 4.0);
    if (age < 6.0) return mix(uTrail3.xy, uTrail3.zw, age - 5.0);
    if (age < 7.0) return mix(uTrail3.zw, uTrail4.xy, age - 6.0);
    return mix(uTrail4.xy, uTrail4.zw, age - 7.0);
}

void main() {
    vec2 size = vec2(float(textureWidth), float(textureHeight));
    vec2 uv = vec2(texcoord0.x, 1.0 - texcoord0.y);
    // Undo the paint-only scale in texture space. This leaves a transparent
    // border for stragglers, without changing window geometry or the grab point.
    vec2 px = (uCanvas.xy + (uv - uCanvas.xy) * uCanvas.z) * size;
    vec2 offset = px - uGrab * size;
    float catchUp = clamp((animationProgress - 0.12) / 0.76, 0.0, 1.0);
    float energy = uSpeed * (1.0 - smoothstep(0.18, 1.0, animationProgress));
    // Ease into separation so a small positioning adjustment stays readable.
    float cohesion = smoothstep(0.06, 1.0, energy);
    float block = exp2(floor(3.5 * energy));
    float separation = 0.85 * smoothstep(0.15, 1.0, energy);
    vec2 gripCell = floor(uGrab * size / tileSize);
    vec2 centerOffset = (uCanvas.xy - uGrab) * size;

    // A tile always flies with the same cohort. Each cohort contracts toward
    // its own delayed grip, keeping the flock together through changes of course.
    OUTPUT = vec4(0.0);
    for (int i = 0; i < layers; ++i) {
        float lag = float(i) / float(layers - 1);
        // Shift the middle groups toward the tail without moving the leader
        // or extending the route beyond the oldest recorded point.
        float delay = lag + 0.55 * lag * (1.0 - lag);
        float age = max(0.0, delay - catchUp) * 8.0;
        vec2 trail = flightPath(age) * size * smoothstep(0.02, 0.34, uSpeed);
        float contraction = cohesion * (0.24 + 1.55 * lag);
        // Align the rear cohorts' centers with the bend itself. Without this
        // shift, grabbing a corner sends most of the flock beside the path.
        float alignment = cohesion * smoothstep(0.0, 0.65, lag);
        vec2 source = px - trail + (offset - trail) * contraction + centerOffset * alignment;
        if (any(lessThan(source, vec2(0.0))) || any(greaterThanEqual(source, size))) continue;
        vec2 cell = floor(source / tileSize);
        if (all(equal(cell, gripCell))) {
            if (i != 0) continue;
            vec2 gripUv = source / size;
            OUTPUT = SAMPLE(sampler, vec2(gripUv.x, 1.0 - gripUv.y));
            break;
        }
        if (floor(tileNoise(cell) * float(layers)) != float(i)) continue;
        vec2 edge = abs(source - (cell + 0.5) * tileSize);
        if (max(edge.x, edge.y) > tileSize * 0.5 - separation) continue;

        // Quantize within a tile, never across its edge into an unrelated tile.
        vec2 sampleUv = (floor(source / block) * block + floor(block * 0.5) + 0.5) / size;
        OUTPUT = SAMPLE(sampler, vec2(sampleUv.x, 1.0 - sampleUv.y));
        break;
    }
}
