"use strict";
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const code = fs.readFileSync("docs/assets/js/award-countdown.js", "utf8");
const deadline = Date.parse("2027-01-04T12:00:00-05:00");
function scenario(now) {
  let tick, cleared = false;
  const units = Object.fromEntries(["days","hours","minutes","seconds"].map(u=>[u,{textContent:""}]));
  const timer = {dataset:{countdown:"2027-01-04T12:00:00-05:00"},hidden:true,querySelector:s=>units[s.match(/"([^"]+)"/)[1]]};
  const after = {hidden:true};
  const ctx = {document:{querySelector:s=>s===".vote-after"?after:timer},
    Date:{parse:Date.parse,now:()=>now},setInterval:f=>{tick=f;return 1;},clearInterval:()=>{cleared=true;}};
  vm.runInNewContext(code,ctx);
  return {timer,after,units,step:t=>{now=t;tick();},cleared:()=>cleared};
}
let x = scenario(deadline - (2*86400+3*3600+4*60+5)*1000);
assert.equal(x.timer.hidden,false);
assert.deepEqual(Object.values(x.units).map(u=>u.textContent),["02","03","04","05"]);
x.step(deadline - 500);
assert.equal(x.units.seconds.textContent,"01");
x.step(deadline);
assert.equal(x.timer.hidden,true);assert.equal(x.after.hidden,false);assert.equal(x.cleared(),true);
x=scenario(deadline+86400000);assert.equal(x.timer.hidden,true);assert.equal(x.after.hidden,false);
console.log("Countdown: before, exact deadline, and after tests passed");
