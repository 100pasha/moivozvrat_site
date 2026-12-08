(() => {
  // Одна кнопка «Начать возврат» везде; выбор мессенджера — в маленьком окне после нажатия.
  // Без JavaScript кнопка по-прежнему ведёт в Telegram.
  const buttons = document.querySelectorAll('a[data-goal="telegram_open"]');
  if (!buttons.length || typeof HTMLDialogElement !== "function") return;

  const api = "https://app.moivozvrat.ru/attribution";
  const direct = { telegram: "https://t.me/moivozvrat_bot", max: "https://max.ru/id771888304488_bot" };
  const counter = Number(document.querySelector("script[data-counter]")?.dataset.counter);
  const goal = (name, placement) => {
    if (counter && window.ym) window.ym(counter, "reachGoal", name, { placement });
  };

  const dialog = document.createElement("dialog");
  dialog.className = "messenger-dialog";
  dialog.setAttribute("aria-labelledby", "messenger-title");
  dialog.innerHTML = `
    <form method="dialog" class="messenger-box">
      <div class="messenger-head">
        <h2 id="messenger-title">Где вам удобнее продолжить?</h2>
        <button class="messenger-close" value="close" aria-label="Закрыть">×</button>
      </div>
      <a class="messenger-choice" data-messenger="telegram" rel="noopener"><i class="messenger-logo" aria-hidden="true"></i><strong>Telegram</strong><span>Откроется бот «Мой Возврат»</span></a>
      <a class="messenger-choice" data-messenger="max" rel="noopener"><i class="messenger-logo" aria-hidden="true"></i><strong>Max</strong><span>Откроется бот «Мой Возврат»</span></a>
      <p>Везде один и тот же помощник. Предварительный расчёт бесплатный.</p>
    </form>`;
  document.body.appendChild(dialog);

  let placement = "";
  let opener = null;
  const choices = dialog.querySelectorAll(".messenger-choice");

  // Видимая ссылка ведёт прямо в мессенджер — так клик видит автоцель Метрики «Переход в мессенджер».
  // Сам переход идёт через сервер атрибуции, если визит зарегистрирован (адрес в data-target).
  const fill = () => {
    const attribution = window.moivozvratAttribution;
    for (const choice of choices) {
      const name = choice.dataset.messenger;
      choice.href = direct[name];
      choice.dataset.target = attribution?.id && attribution.registered ? `${api}/${name}/${attribution.id}` : direct[name];
    }
  };

  for (const button of buttons) {
    button.addEventListener("click", (event) => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      placement = button.dataset.placement || "";
      opener = button;
      goal("start_open", placement);
      fill();
      try {
        dialog.showModal();
      } catch {
        // Окно не открылось: не теряем человека, ведём в Telegram.
        location.assign(choices[0].dataset.target || choices[0].href);
      }
    }, true);
  }

  for (const choice of choices) {
    choice.addEventListener("click", (event) => {
      goal(choice.dataset.messenger + "_open", placement);
      // Открытие в новой вкладке (Ctrl/Cmd/колёсико) — оставляем прямую ссылку как есть.
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const attribution = window.moivozvratAttribution;
      const go = () => { fill(); location.assign(choice.dataset.target || choice.href); };
      if (!attribution?.pending) return go();
      // Визит ещё регистрируется: ждём не дольше 0,75 с, чтобы метка источника не потерялась.
      Promise.race([attribution.ready, new Promise((resolve) => setTimeout(resolve, 750))]).then(go);
    });
  }

  dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener("close", () => opener?.focus());
})();
