(function () {
  "use strict";

  /* Mobile disclosure navigation (< 640px) */
  var header = document.querySelector(".site-header");
  var menuToggle = document.querySelector(".menu-toggle");
  var primaryNav = document.getElementById("primary-nav");

  if (header && menuToggle && primaryNav) {
    header.setAttribute("data-nav", "ready");
    header.setAttribute("data-menu-open", "false");
    menuToggle.hidden = false;

    function setMenuOpen(open, returnFocus) {
      menuToggle.setAttribute("aria-expanded", open ? "true" : "false");
      header.setAttribute("data-menu-open", open ? "true" : "false");
      if (!open && returnFocus) {
        menuToggle.focus({ preventScroll: true });
      }
    }

    menuToggle.addEventListener("click", function () {
      var isOpen = menuToggle.getAttribute("aria-expanded") === "true";
      setMenuOpen(!isOpen, false);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
        setMenuOpen(false, true);
      }
    });

    Array.prototype.slice.call(primaryNav.querySelectorAll("a")).forEach(function (link) {
      link.addEventListener("click", function () {
        if (menuToggle.getAttribute("aria-expanded") === "true") {
          setMenuOpen(false, false);
        }
      });
    });
  }

  /* Install tabs (WAI-ARIA Tabs Pattern with progressive enhancement) */
  var tablist = document.querySelector(".install-tablist");
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".install-tab"));
  var panels = Array.prototype.slice.call(document.querySelectorAll(".install-panel"));
  var announcer = document.getElementById("copy-status");

  if (tablist && tabs.length && panels.length) {
    tablist.hidden = false;

    panels.forEach(function (panel) {
      var tabId = panel.getAttribute("data-tab-id");
      panel.setAttribute("role", "tabpanel");
      panel.tabIndex = 0;
      if (tabId) {
        panel.setAttribute("aria-labelledby", tabId);
      }
    });

    function activateTab(nextTab, moveFocus) {
      var targetId = nextTab.getAttribute("aria-controls");
      tabs.forEach(function (tab) {
        var selected = tab === nextTab;
        tab.setAttribute("aria-selected", selected ? "true" : "false");
        tab.tabIndex = selected ? 0 : -1;
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.id !== targetId;
      });
      if (moveFocus) {
        nextTab.focus();
        if (typeof nextTab.scrollIntoView === "function") {
          nextTab.scrollIntoView({ block: "nearest", inline: "nearest" });
        }
      }
    }

    var initialTab = tabs.find(function (t) {
      return t.getAttribute("aria-selected") === "true";
    }) || tabs[0];
    activateTab(initialTab, false);

    tabs.forEach(function (tab, index) {
      tab.addEventListener("click", function () {
        activateTab(tab, false);
      });

      tab.addEventListener("keydown", function (event) {
        var nextIndex = null;
        if (event.key === "ArrowRight") {
          nextIndex = (index + 1) % tabs.length;
        } else if (event.key === "ArrowLeft") {
          nextIndex = (index - 1 + tabs.length) % tabs.length;
        } else if (event.key === "Home") {
          nextIndex = 0;
        } else if (event.key === "End") {
          nextIndex = tabs.length - 1;
        }
        if (nextIndex !== null) {
          event.preventDefault();
          activateTab(tabs[nextIndex], true);
        }
      });
    });
  }

  /* Copy buttons with clipboard-unavailable fallback */
  function setButtonIcon(btn, symbolId) {
    var useEl = btn.querySelector("use");
    if (useEl) {
      useEl.setAttribute("href", "./img/icons.svg#" + symbolId);
    }
  }

  function ensureFallbackElement(btn) {
    var container = btn.closest(".panel-cmd-box, .frame");
    if (!container) {
      return null;
    }
    var existing = container.parentElement ? container.parentElement.querySelector(".copy-fallback") : null;
    if (existing) {
      return existing;
    }
    var el = document.createElement("p");
    el.className = "copy-fallback";
    el.hidden = true;
    if (container.classList.contains("frame")) {
      container.querySelector(".frame-body").appendChild(el);
    } else {
      container.insertAdjacentElement("afterend", el);
    }
    return el;
  }

  var copyButtons = Array.prototype.slice.call(document.querySelectorAll(".copy-btn"));
  copyButtons.forEach(function (btn) {
    btn.hidden = false;
    var defaultLabel = btn.getAttribute("data-label") || "Copy";
    var timerId = null;

    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("data-copy-target");
      var target = targetId ? document.getElementById(targetId) : null;
      var explicitText = btn.getAttribute("data-copy-text");
      var text = explicitText || (target ? target.textContent.trim() : "");
      if (!text) {
        return;
      }

      var fallbackEl = ensureFallbackElement(btn);
      if (fallbackEl) {
        fallbackEl.hidden = true;
      }

      function markCopied(message) {
        var labelNode = btn.querySelector(".copy-label");
        if (labelNode) {
          labelNode.textContent = "Copied";
        }
        setButtonIcon(btn, "af-check");
        btn.setAttribute("data-copied", "true");
        if (announcer) {
          announcer.textContent = message;
        }
        if (timerId) {
          window.clearTimeout(timerId);
        }
        timerId = window.setTimeout(function () {
          if (labelNode) {
            labelNode.textContent = defaultLabel;
          }
          setButtonIcon(btn, "af-copy");
          btn.removeAttribute("data-copied");
        }, 2000);
      }

      function showManualFallback() {
        var selectionNode = target;
        if (fallbackEl) {
          fallbackEl.textContent = "";
          fallbackEl.appendChild(document.createTextNode("Clipboard unavailable. Press Ctrl+C or Cmd+C to copy: "));
          var codeEl = document.createElement("code");
          codeEl.textContent = text;
          fallbackEl.appendChild(codeEl);
          fallbackEl.hidden = false;
          if (!selectionNode || explicitText) {
            selectionNode = codeEl;
          }
        }
        if (selectionNode && window.getSelection) {
          var selection = window.getSelection();
          var range = document.createRange();
          range.selectNodeContents(selectionNode);
          selection.removeAllRanges();
          selection.addRange(range);
        }
        if (announcer) {
          announcer.textContent = "Text selected. Press Ctrl+C or Cmd+C to copy.";
        }
      }

      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(
          function () {
            markCopied("Copied to clipboard.");
          },
          function () {
            showManualFallback();
          }
        );
      } else {
        try {
          if (target && !explicitText && window.getSelection) {
            var sel = window.getSelection();
            var rng = document.createRange();
            rng.selectNodeContents(target);
            sel.removeAllRanges();
            sel.addRange(rng);
          }
          var copied = document.execCommand && document.execCommand("copy");
          if (copied && !explicitText) {
            markCopied("Copied to clipboard.");
          } else {
            showManualFallback();
          }
        } catch (_err) {
          showManualFallback();
        }
      }
    });
  });
})();
