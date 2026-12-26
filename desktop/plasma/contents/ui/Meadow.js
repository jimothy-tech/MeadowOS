// This renderer is shared by the offline HTML demo and the Plasma Canvas.
// Time in seconds, positions in native art pixels. No frame history required.
const names = ["spring", "summer", "autumn", "winter"];

function seasonFor(month, southern) {
    return names[(Math.floor((month + 1) / 3) + (southern ? 1 : 3)) % 4];
}

// Each row takes 4.5 seconds. The last 6 seconds are the walk back to the cottage.
const tripSeconds = 26;
function gardenFrame(stage, trip) {
    if (stage !== 4 || trip < 6.5) return String(stage);
    return "pick" + Math.min(18, 1 + Math.floor((trip - 6.5) / .75));
}

function bed(index) {
    const row = Math.floor(index/6);
    const col = row === 1 ? index%6 : 5-index%6;
    return [184+21*col-6*row, 278+17*row];
}

// Coordinates are feet, not sprite centers. Stay on the uphill side of the postbox.
function farmer(ctx, seconds, dark) {
    if (seconds < 0 || seconds >= tripSeconds) return;
    const door = [455,221], bend = [435,242], gate = [343,255];
    const waypoints = [[0,door],[1,bend],[4,gate],[6,bed(0)]];
    for (let i=0; i<18; i++) {
        const spot = bed(i);
        waypoints.push([6.5+i*.75,spot]);
    }
    waypoints.push([20,[333,312]],[22,[367,282]],[24,[414,267]],[25,bend],[26,door]);
    let n=1;
    while (seconds>waypoints[n][0]) n++;
    const [start,a]=waypoints[n-1], [end,b]=waypoints[n];
    const picking=seconds>=6 && seconds<19.5;
    const progress=(seconds-start)/(end-start);
    const step=picking ? Math.min(1,progress*2) : progress;
    const x=Math.round(a[0]+(b[0]-a[0])*step);
    const y=Math.round(a[1]+(b[1]-a[1])*step);
    const lean=picking && progress>.55;
    const stride=!lean && Math.floor(seconds*4)%2;
    const ink="#583547", straw="#ffc758", skin="#ffb484";
    ctx.save();
    ctx.translate(x,y);
    ctx.scale(b[0]>a[0]? -1 : 1,1);
    function block(u,v,w,h,color) {
        ctx.fillStyle=color;
        ctx.fillRect(u,v,w,h);
    }
    block(-7,0,15,2,"#44274455");
    block(-4,-4,3,4,ink);
    block(stride?2:1,-4,3,stride?3:4,ink);
    ctx.translate(lean?-2:0,lean?3:stride?1:0);
    block(-5,-11,10,9,ink);
    block(-4,-10,8,5,"#ec6758");
    block(-3,-8,6,5,"#366c99");
    block(-2,-8,2,2,"#70c3d9");
    block(-6,lean?-6:-9,3,4,skin);
    block(-6,-18,12,9,ink);
    block(-5,-16,8,6,skin);
    block(-4,-14,1,2,ink);
    block(-2,-12,2,1,"#f07c68");
    block(2,-16,3,6,"#94462f");
    block(-9,-19,18,3,ink);
    block(-6,-23,12,5,ink);
    block(-5,-22,10,3,straw);
    block(-5,-19,10,1,"#eb6352");
    block(-8,-18,16,1,"#ffe894");
    block(4,-20,2,2,"#fff5cc");
    block(3,-9,8,7,ink);
    if (seconds>=6.5) {
        block(4,-11,4,3,"#fb6052");
        block(7,-12,3,4,"#ff9a3d");
        block(5,-13,3,2,"#7cbc47");
    }
    block(4,-8,6,5,"#b66440");
    block(3,-8,8,1,straw);
    block(5,-6,4,1,straw);
    if (dark) {
        ctx.globalAlpha=.18;
        block(-5,-21,10,17,"#392a69");
    }
    ctx.restore();
}

function draw(ctx, season, dark, t, trip=-1) {
    ctx.clearRect(0, 0, 640, 360);
    farmer(ctx, trip, dark);
    function dot(x, y, w, h, color, alpha) {
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha === undefined ? 1 : alpha;
        ctx.fillRect(Math.round(x), Math.round(y), w, h);
    }
    const wind = 5 * Math.sin(t * .54) + 3 * Math.cos(t * .87);
    // Glints fade rather than flashing at randomly chosen points each tick.
    for (let i=0; i<24; i++) {
        const light = Math.sin(i * 4.3 + t * 1.6);
        if (light < .3) continue;
        const x = 165 + (i * 113 % 105) + Math.sin(t + i) * 3;
        const y = 192 + i * 47 % 33;
        dot(x, y, 2 + i%5, 1, dark ? "#ffde98" : "#fffcea", light*.85);
        if (light > .92) dot(x+1, y-1, 1, 3, "#fffddd", .75);
    }
    for (let i=0; i<5; i++) {
        const age = (t*.17+i/5)%1;
        const x = 510 - age * (16+wind) + Math.sin(t+age*8)*2;
        const size = 3+Math.floor(age*8);
        const y = 97-age*40;
        dot(x-size/2, y-size, size, size, "#fff3de", (.47-age*.47)*(dark ? .55 : 1));
        dot(x-size/2+1, y-size-1, size-2, 1, "#fff3de", .35-age*.35);
    }
    const snow=season==="winter";
    const autumn=season==="autumn";
    if (season==="summer" && !dark) {
        for (let i=0; i<6; i++) {
            const x=88+i*82+Math.cos(t*.7+i)*24+wind;
            const y=251+Math.sin(t*.8+i*7)*22+Math.sin(t*2+i)*4;
            const wings=Math.sin(t*11+i)>0?2:1;
            const color=i%2?"#fff197":"#ff99d2";
            dot(x,y,1,3,"#594064");
            dot(x-wings,y-1,wings,3,color);
            dot(x+1,y-1,wings,3,color);
        }
    } else if (season!=="summer") {
        const count=snow?100:26;
        for (let i=0; i<count; i++) {
            const v=7+(i*7%11);
            const y=(t*v+i*137.3)%368-4;
            const x=(i*203.7+6800+wind+Math.sin(t*.9+i)*7-y*(snow?.12:.61))%660-10;
            const a=(.46+i%4*.13)*(dark && !snow ? .58 : 1);
            const color=snow?"#fffaff":autumn?(i%2?"#f78c29":"#cc471e"):(i%2?"#ff93af":"#fff0e6");
            dot(x,y,i%3===0?1:2,1,color,a);
            if (!snow) dot(x+Math.round(Math.sin(t*3+i)),y-1,2,1,color,a);
            else if (i%6===0) dot(x,y-1,1,3,color,a);
        }
    }
    if (dark && !snow) {
        for (let i=0; i<(season==="summer"?42:17); i++) {
            const x=10+i*161%616+Math.cos(t*.47+i)*9;
            const y=200+i*73%121+Math.sin(t*.72+i)*5;
            const a=Math.max(0, Math.sin(i*21+t*1.25));
            dot(x-2,y-2,5,5,"#ffeb5c",a*.16);
            dot(x,y,1,1,"#fffda9",a);
        }
    }
    ctx.globalAlpha=1;
}
