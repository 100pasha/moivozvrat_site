(() => {
  if (!["moivozvrat.ru", "www.moivozvrat.ru"].includes(location.hostname) || !crypto.randomUUID) return;

  const api = "https://app.moivozvrat.ru/attribution";
  const storageKey = "moivozvrat.visit";
  const sessionLength = 30 * 60 * 1000;
  const counter = Number(document.querySelector("script[data-counter]")?.dataset.counter) || 114915150;
  const params = new URLSearchParams(location.search);
  const incoming = Array.from(params).filter(
    ([key, value]) => /^utm_[a-z0-9_.-]{1,76}$/i.test(key) && value.length <= 2048,
  ).slice(0, 64);
  // Метка клика Директа: по ней Метрика привязывает офлайн-конверсию, если нет ClientID.
  const incomingYclid = /^\d{1,64}$/.test(params.get("yclid") || "") ? params.get("yclid") : "";
  const links = document.querySelectorAll('a[data-goal="telegram_open"]');
  const now = Date.now();

  let visit;
  try {
    visit = JSON.parse(sessionStorage.getItem(storageKey));
  } catch {
    // The visit can still be counted when browser storage is disabled.
  }
  const newClick = (incoming.length && JSON.stringify(incoming) !== JSON.stringify(visit?.utm)) ||
    (incomingYclid && incomingYclid !== visit?.yclid);
  if (!visit || now - visit.lastSeen >= sessionLength || !/^[a-f0-9]{32}$/.test(visit.id) ||
      !Array.isArray(visit.utm) || newClick) {
    visit = { id: crypto.randomUUID().replaceAll("-", ""), utm: incoming };
  }
  if (incomingYclid) visit.yclid = incomingYclid;
  if (typeof visit.yclid !== "string") visit.yclid = "";
  if (typeof visit.cid !== "string") visit.cid = "";
  visit.lastSeen = now;

  const save = () => {
    try {
      sessionStorage.setItem(storageKey, JSON.stringify(visit));
    } catch {
      // The current page can use its in-memory visit.
    }
  };

  // ClientID Метрики: сначала кука _ym_uid (она есть сразу), иначе спрашиваем счётчик.
  const cookieClientId = () => {
    const match = document.cookie.match(/(?:^|;\s*)_ym_uid=(\d{1,32})(?:;|$)/);
    return match ? match[1] : "";
  };
  const askCounter = () => new Promise((resolve) => {
    const started = Date.now();
    const poll = () => {
      const fromCookie = cookieClientId();
      if (fromCookie) return resolve(fromCookie);
      if (typeof window.ym === "function" && !poll.asked) {
        poll.asked = true;
        try {
          window.ym(counter, "getClientID", (id) => resolve(/^\d{1,32}$/.test(String(id)) ? String(id) : ""));
        } catch {
          // Blocked or broken counter: keep polling the cookie until the deadline.
        }
      }
      if (Date.now() - started >= 1500) return resolve("");
      setTimeout(poll, 100);
    };
    poll();
  });

  if (!visit.cid) visit.cid = cookieClientId();
  save();

  const send = (body) => fetch(api + "/visit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    credentials: "omit",
    keepalive: true,
  });
  const payload = () => {
    const body = { id: visit.id, utm: visit.utm };
    if (visit.cid) body.ym_client_id = visit.cid;
    if (visit.yclid) body.yclid = visit.yclid;
    return body;
  };

  let pending = true;
  let registered = false;
  const ready = send(payload()).then((response) => {
    if (response.ok) {
      registered = true;
      for (const link of links) link.href = api + "/telegram/" + visit.id;
    }
  }).catch(() => {
    // Leave the direct Telegram links available.
  }).finally(() => { pending = false; });

  // ClientID появился позже первой отправки: дополняем тот же визит вторым запросом.
  // Кнопки этого не ждут, keepalive доставит запрос и после перехода в мессенджер.
  if (!visit.cid) {
    askCounter().then((cid) => {
      if (!cid) return;
      visit.cid = cid;
      save();
      ready.then(() => send(payload())).catch(() => {});
    });
  }

  window.moivozvratAttribution = {
    get pending() { return pending; },
    get registered() { return registered; },
    id: visit.id,
    ready,
  };
})();
