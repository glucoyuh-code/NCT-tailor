/*
  Menu và ô tìm kiếm trên header.
  Không dùng thư viện. Nếu JavaScript tắt, link Search vẫn mở trang /search/.
*/
(function () {
  var header = document.getElementById("site-header");
  var menuToggle = document.getElementById("menu-toggle");
  var drawer = document.getElementById("nav-drawer");
  var searchToggle = document.getElementById("search-toggle");
  var searchPanel = document.getElementById("search-panel");
  var searchInput = document.getElementById("site-search");

  if (!header || !menuToggle || !drawer || !searchToggle || !searchPanel) {
    return;
  }

  function setMenu(open) {
    menuToggle.setAttribute("aria-expanded", open ? "true" : "false");
    menuToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    menuToggle.classList.toggle("is-open", open);
    drawer.hidden = !open;
    document.body.classList.toggle("nav-open", open);
    if (open) {
      setSearch(false);
    }
  }

  function setSearch(open) {
    searchToggle.setAttribute("aria-expanded", open ? "true" : "false");
    searchPanel.hidden = !open;
    if (open) {
      setMenu(false);
      window.setTimeout(function () {
        searchInput.focus();
      }, 30);
    }
  }

  menuToggle.addEventListener("click", function () {
    var open = menuToggle.getAttribute("aria-expanded") === "true";
    setMenu(!open);
  });

  searchToggle.addEventListener("click", function (event) {
    event.preventDefault();
    var open = searchToggle.getAttribute("aria-expanded") === "true";
    setSearch(!open);
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      setMenu(false);
      setSearch(false);
    }
  });

  drawer.addEventListener("click", function (event) {
    if (event.target.closest("a")) {
      setMenu(false);
    }
  });

  window.addEventListener("scroll", function () {
    header.classList.toggle("is-scrolled", window.scrollY > 8);
  }, { passive: true });
})();
