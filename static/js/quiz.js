(() => {
  const timer = document.getElementById('timer');
  const form = document.getElementById('answer-form');
  if (!timer || !form) return;
  let remaining = Number(timer.dataset.seconds || 0);
  const output = document.getElementById('time-text');
  const render = () => {
    const m = Math.floor(remaining / 60).toString().padStart(2, '0');
    const s = (remaining % 60).toString().padStart(2, '0');
    output.textContent = `${m}:${s}`;
    if (remaining <= 60) timer.classList.add('urgent');
  };
  render();
  const interval = setInterval(() => {
    remaining -= 1;
    render();
    if (remaining <= 0) {
      clearInterval(interval);
      const finish = document.createElement('input');
      finish.type = 'hidden'; finish.name = 'action'; finish.value = 'finish';
      form.appendChild(finish); form.submit();
    }
  }, 1000);
})();
