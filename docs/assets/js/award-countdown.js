/* Public announcement countdown; never publishes or implies an award result. */
(() => {
  "use strict";
  const timer = document.querySelector("[data-countdown]");
  if (!timer) return;
  const deadline = Date.parse(timer.dataset.countdown);
  if (!Number.isFinite(deadline)) return;
  const after = document.querySelector(".vote-after");
  let interval;
  function update() {
    const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    if (seconds === 0) {
      timer.hidden = true;
      if (after) after.hidden = false;
      if (interval !== undefined) clearInterval(interval);
      return;
    }
    const values = {
      days: Math.floor(seconds / 86400),
      hours: Math.floor(seconds / 3600) % 24,
      minutes: Math.floor(seconds / 60) % 60,
      seconds: seconds % 60
    };
    for (const [unit, value] of Object.entries(values)) {
      timer.querySelector('[data-unit="' + unit + '"]').textContent = String(value).padStart(2, "0");
    }
    timer.hidden = false;
  }
  interval = setInterval(update, 1000);
  update();
})();
