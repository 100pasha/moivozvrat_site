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
      if (!window.ym.a && event.button === 0 && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
        event.preventDefault();
        let followed = false;
        const follow = () => {
          if (followed) return;
          followed = true;
          location.assign(link.href);
        };
        setTimeout(follow, 240);
        window.ym(id, "reachGoal", goal, { placement }, follow);
        return;
      }
      window.ym(id, "reachGoal", goal, { placement });
    });
  }
})();
