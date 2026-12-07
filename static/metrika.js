(() => {
  const id = Number(document.currentScript.dataset.counter);
  if (!id || !["http:", "https:"].includes(location.protocol) ||
      ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname)) return;
  window.ym = window.ym || function () { (window.ym.a ||= []).push(arguments); };
  window.ym.l = Date.now();
  const script = document.createElement("script");
  script.async = true;
  script.src = "https://mc.yandex.ru/metrika/tag.js?id=" + id;
  document.head.appendChild(script);
  window.ym(id, "init", { clickmap: true, accurateTrackBounce: true, trackLinks: true });

  for (const link of document.querySelectorAll("a[data-goal]")) {
    link.addEventListener("click", (event) => {
      if (event.defaultPrevented) return;
      const { goal, placement } = link.dataset;
      const attribution = window.moivozvratAttribution;
      const canWait = event.button === 0 && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey;
      const waitForAnalytics = !window.ym.a;
      if (canWait && (waitForAnalytics || attribution?.pending)) {
        event.preventDefault();
        const analyticsDone = new Promise((resolve) => {
          window.ym(id, "reachGoal", goal, { placement }, resolve);
          if (!waitForAnalytics) resolve();
        });
        const deadline = new Promise((resolve) => setTimeout(resolve, attribution?.pending ? 750 : 240));
        Promise.race([Promise.all([analyticsDone, attribution?.ready]), deadline])
          .then(() => location.assign(link.href));
        return;
      }
      window.ym(id, "reachGoal", goal, { placement });
    });
  }
})();
