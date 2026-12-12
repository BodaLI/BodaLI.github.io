// Energise the busbar once, when it scrolls into view.
(function () {
  var bus = document.querySelector('.busbar');
  if (!bus) return;
  if (!('IntersectionObserver' in window)) { bus.classList.add('is-live'); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { bus.classList.add('is-live'); io.disconnect(); }
    });
  }, { threshold: 0.35 });
  io.observe(bus);
})();
