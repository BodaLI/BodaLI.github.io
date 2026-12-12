// Filter the archive by keyword and keep the section counts in step.
(function () {
  var input = document.getElementById('filter');
  var status = document.getElementById('filter-status');
  if (!input) return;

  var groups = Array.prototype.slice.call(document.querySelectorAll('[data-group]'));
  var entries = Array.prototype.slice.call(document.querySelectorAll('.entry[data-search]'));
  var total = entries.length;

  function apply() {
    var terms = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    var shown = 0;
    entries.forEach(function (el) {
      var text = el.getAttribute('data-search');
      var match = terms.every(function (t) { return text.indexOf(t) !== -1; });
      el.hidden = !match;
      if (match) shown++;
    });
    groups.forEach(function (g) {
      var n = g.querySelectorAll('.entry[data-search]:not([hidden])').length;
      var key = g.getAttribute('data-group');
      document.querySelectorAll('[data-count-for="' + key + '"]').forEach(function (c) { c.textContent = n; });
      var empty = g.querySelector(':scope > .entries-empty');
      if (empty) empty.hidden = n !== 0;
    });
    status.textContent = terms.length ? shown + ' of ' + total + ' entries match.' : '';
  }

  input.addEventListener('input', apply);
  var q = new URLSearchParams(location.search).get('q');
  if (q) { input.value = q; apply(); }
})();
