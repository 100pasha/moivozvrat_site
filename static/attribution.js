(() => {
  if (!["moivozvrat.ru", "www.moivozvrat.ru"].includes(location.hostname) || !crypto.randomUUID) return;

  const api = "https://app.moivozvrat.ru/attribution";
  const storageKey = "moivozvrat.visit";
  const sessionLength = 30 * 60 * 1000;
  const incoming = Array.from(new URLSearchParams(location.search)).filter(
    ([key, value]) => /^utm_[a-z0-9_.-]{1,76}$/i.test(key) && value.length <= 2048,
  ).slice(0, 64);
  const links = document.querySelectorAll('a[data-goal="telegram_open"]');
  const now = Date.now();

  let visit;
  try {
    visit = JSON.parse(sessionStorage.getItem(storageKey));
  } catch {
    // The visit can still be counted when browser storage is disabled.
  }
  if (!visit || now - visit.lastSeen >= sessionLength || !/^[a-f0-9]{32}$/.test(visit.id) ||
      !Array.isArray(visit.utm) || (incoming.length && JSON.stringify(incoming) !== JSON.stringify(visit.utm))) {
    visit = { id: crypto.randomUUID().replaceAll("-", ""), utm: incoming };
  }
  visit.lastSeen = now;
  try {
    sessionStorage.setItem(storageKey, JSON.stringify(visit));
  } catch {
    // The current page can use its in-memory visit.
  }

  let pending = true;
  let registered = false;
  const ready = fetch(api + "/visit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id: visit.id, utm: visit.utm }),
    credentials: "omit",
    keepalive: true,
  }).then((response) => {
    if (response.ok) {
      registered = true;
      for (const link of links) link.href = api + "/telegram/" + visit.id;
    }
  }).catch(() => {
    // Leave the direct Telegram links available.
  }).finally(() => { pending = false; });

  window.moivozvratAttribution = {
    get pending() { return pending; },
    get registered() { return registered; },
    id: visit.id,
    ready,
  };
})();
