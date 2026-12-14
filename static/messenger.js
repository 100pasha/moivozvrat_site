(() => {
  // Одна кнопка «Начать возврат» везде; выбор мессенджера — в маленьком окне после нажатия.
  // Без JavaScript кнопка по-прежнему ведёт в Telegram.
  const buttons = document.querySelectorAll('a[data-goal="telegram_open"]');
  if (!buttons.length || typeof HTMLDialogElement !== "function") return;

  const api = "https://app.moivozvrat.ru/attribution";
  const direct = { telegram: "https://t.me/moivozvrat_bot", max: "https://max.ru/id771888304488_bot" };
  const counter = Number(document.querySelector("script[data-counter]")?.dataset.counter);
  // Ошибка счётчика или аналитики не должна мешать переходу: всё необязательное обёрнуто в try.
  const goal = (name, placement) => {
    try {
      if (counter && window.ym) window.ym(counter, "reachGoal", name, { placement });
    } catch {
      // Счётчик сломан или заблокирован: идём дальше.
    }
  };
  // Шаги окна выбора считаются на нашем сервере (без персональных данных): по ним видно, где теряются люди.
  const step = (name) => {
    try {
      navigator.sendBeacon(`${api}/step`, new Blob([JSON.stringify({ step: name })], { type: "text/plain" }));
    } catch {
      // Не удалось отправить: не важно.
    }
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
  let chosen = false;
  const choices = dialog.querySelectorAll(".messenger-choice");

  const fill = () => {
    const attribution = window.moivozvratAttribution;
    for (const choice of choices) {
      const name = choice.dataset.messenger;
      choice.href = attribution?.id && attribution.registered ? `${api}/${name}/${attribution.id}` : direct[name];
    }
  };

  for (const button of buttons) {
    button.addEventListener("click", (event) => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      placement = button.dataset.placement || "";
      opener = button;
      chosen = false;
      step("opener_click");
      goal("start_open", placement);
      try {
        fill();
        dialog.showModal();
        step("dialog_shown");
      } catch {
        // Окно не открылось: не теряем человека, ведём в Telegram.
        step("dialog_failed");
        location.assign(direct.telegram);
      }
    }, true);
  }

  for (const choice of choices) {
    choice.addEventListener("click", (event) => {
      chosen = true;
      step("choice_" + choice.dataset.messenger);
      goal(choice.dataset.messenger + "_open", placement);
      // Общая цель «Переход в мессенджер»: одна на все мессенджеры, в том числе будущие.
      goal("messenger_open", placement);
      const attribution = window.moivozvratAttribution;
      if (!attribution?.pending) { step("navigate"); return; }
      // Визит ещё регистрируется: ждём не дольше 0,75 с, чтобы метка источника не потерялась.
      event.preventDefault();
      Promise.race([attribution.ready, new Promise((resolve) => setTimeout(resolve, 750))]).then(() => {
        fill();
        step("navigate");
        location.assign(choice.href);
      });
    });
  }

  dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener("close", () => {
    if (!chosen) step("dialog_closed");
    opener?.focus();
  });
})();
