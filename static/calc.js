(() => {
  // Предварительный расчёт на посадочных страницах. Точную сумму считает бот по документам.
  const fmt = (n) => Math.round(n).toLocaleString("ru-RU").replace(/,/g, " ") + " ₽";
  const num = (el) => Number(String(el?.value || "").replace(/[^\d.,]/g, "").replace(",", ".")) || 0;
  const counter = Number(document.querySelector("script[data-counter]")?.dataset.counter);
  let reported = false;

  for (const box of document.querySelectorAll(".calc[data-mode]")) {
    const mode = box.dataset.mode;
    const f = (name) => box.querySelector(`[name="${name}"]`);
    const out = box.querySelector(".calc-out");
    const head = out.querySelector("small");
    const big = out.querySelector("strong");
    const text = out.querySelector("span");

    const show = (label, value, note) => { head.textContent = label; big.textContent = value; text.textContent = note; };

    const daysSince = (value) => {
      if (!value) return null;
      const d = new Date(value + "T00:00:00");
      if (Number.isNaN(d.getTime())) return null;
      return Math.floor((Date.now() - d.getTime()) / 86400000);
    };

    const update = (initial) => {
      if (mode === "prop") {
        const premium = num(f("premium"));
        const total = num(f("total"));
        const used = num(f("used"));
        if (!premium || !total) return show("Введите данные", "—", "Сумма страховки и срок полиса есть в полисе или кредитном договоре.");
        if (used >= total) return show("Оценка возврата", "0 ₽", "Полис уже отработал весь срок. Проверим другие основания: навязанную услугу или ошибку в расчёте.");
        const refund = premium * (total - used) / total;
        show("Можно вернуть примерно", fmt(refund), `За ${total - used} из ${total} мес. неиспользованной защиты. Точную сумму бот посчитает по датам из договора.`);
      } else {
        const amount = num(f("amount"));
        const days = daysSince(f("date")?.value);
        if (days === null) return show("Укажите дату", "—", "Дата — в полисе, заявлении о подключении или договоре услуги.");
        if (days < 0) return show("Проверьте дату", "—", "Дата не может быть в будущем.");
        const left = 30 - days;
        if (mode === "cool") {
          if (left >= 0) show(`Вы в сроке: осталось ${left} дн.`, amount ? fmt(amount) : "вся премия", "В период охлаждения возвращают всю уплаченную сумму, если не было страхового случая. Срок идёт со дня заключения полиса или согласия на подключение.");
          else show("30 дней уже прошли", "есть варианты", "Можно вернуть часть премии при досрочном погашении или оспорить навязанную услугу. Бот проверит, что подходит.");
        } else {
          if (left >= 0) show(`Вы в сроке: осталось ${left} дн.`, amount ? "до " + fmt(amount) : "почти всю сумму", "В первые 30 дней возвращают плату за вычетом фактически оказанной части услуги.");
          else show("30 дней прошли — не страшно", amount ? "часть из " + fmt(amount) : "часть суммы", "От услуги можно отказаться и позже, оплатив только фактические расходы исполнителя. Бот подготовит заявление.");
        }
      }
      if (initial !== true && !reported && counter && window.ym) { reported = true; window.ym(counter, "reachGoal", "calc_used", { placement: box.dataset.placement || "" }); }
    };
    box.addEventListener("input", () => update(false));
    update(true);
  }
})();
