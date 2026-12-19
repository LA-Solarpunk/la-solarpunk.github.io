// The light/dark switch in the status bar.
//
// The site follows the device's setting until someone presses the switch.
// Their choice is kept in localStorage and put on <html> as data-scheme
// (the inline script in base.html does that early, so the page doesn't
// flash). Choosing the mode the device already uses forgets the choice, so
// the site goes back to following the device.
(function () {
  var button = document.querySelector(".scheme-toggle");
  if (!button) return;

  var root = document.documentElement;
  var deviceDark = window.matchMedia("(prefers-color-scheme: dark)");

  function device() {
    return deviceDark.matches ? "dark" : "light";
  }

  function current() {
    return root.dataset.scheme || device();
  }

  function label() {
    button.textContent = current() === "dark" ? "Light mode" : "Dark mode";
  }

  function remember(scheme) {
    try {
      if (scheme) localStorage.setItem("scheme", scheme);
      else localStorage.removeItem("scheme");
    } catch (e) {
      // Storage blocked: the choice lasts until the page is left.
    }
  }

  button.addEventListener("click", function () {
    var next = current() === "dark" ? "light" : "dark";
    if (next === device()) {
      delete root.dataset.scheme;
      remember(null);
    } else {
      root.dataset.scheme = next;
      remember(next);
    }
    label();
  });

  // If the device changes mode while the page is open, keep the label right.
  deviceDark.addEventListener("change", label);

  label();
  button.hidden = false;
})();
