/* Vanilla lightbox for product covers and "A look inside" previews. No external libraries. */
(function () {
  "use strict";

  var lightbox = document.getElementById("product-lightbox");
  if (!lightbox) return;

  var image = lightbox.querySelector(".lightbox-image");
  var caption = document.getElementById("lightbox-caption");
  var closeBtn = lightbox.querySelector(".lightbox-close");
  var prevBtn = lightbox.querySelector(".lightbox-prev");
  var nextBtn = lightbox.querySelector(".lightbox-next");
  var status = lightbox.querySelector(".lightbox-status");
  var lastFocus = null;
  var items = [];
  var index = 0;

  function cardTitle(trigger) {
    if (trigger.getAttribute("data-caption")) {
      return trigger.getAttribute("data-caption");
    }
    var card = trigger.closest("article.card");
    var heading = card && card.querySelector("h3");
    if (heading) return heading.textContent.trim();
    var figure = trigger.closest("figure");
    var figcaption = figure && figure.querySelector("figcaption");
    return figcaption ? figcaption.textContent.trim() : "";
  }

  function triggerImage(trigger) {
    return trigger.matches("img") ? trigger : trigger.querySelector("img");
  }

  function fullSrc(trigger) {
    var listed = trigger.getAttribute("data-full-src");
    if (listed) return listed;
    var img = triggerImage(trigger);
    return img ? img.getAttribute("src") : "";
  }

  function imageAlt(trigger) {
    var img = triggerImage(trigger);
    return (img && img.getAttribute("alt")) || cardTitle(trigger);
  }

  function isTrigger(el) {
    return !!(el && (el.classList.contains("card-image") || el.classList.contains("preview-zoom")));
  }

  function groupOf(trigger) {
    var name = trigger.getAttribute("data-lightbox-group");
    if (name) {
      return Array.prototype.filter.call(
        document.querySelectorAll("[data-lightbox-group]"),
        function (el) {
          return isTrigger(el) && el.getAttribute("data-lightbox-group") === name && !lightbox.contains(el);
        }
      );
    }
    var card = trigger.closest("article.card");
    if (card) {
      var inCard = Array.prototype.filter.call(
        card.querySelectorAll(".card-image, .preview-zoom"),
        function (el) { return !lightbox.contains(el); }
      );
      if (inCard.length) return inCard;
    }
    return [trigger];
  }

  function focusables() {
    return Array.prototype.filter.call(
      lightbox.querySelectorAll("button, [href], input, select, textarea, [tabindex]:not([tabindex='-1'])"),
      function (el) { return !el.hidden && !el.disabled; }
    );
  }

  function render() {
    var trigger = items[index];
    if (!trigger) return;
    var src = fullSrc(trigger);
    if (!src) return;
    image.src = src;
    image.alt = imageAlt(trigger);
    caption.textContent = cardTitle(trigger);
    var multi = items.length > 1;
    if (prevBtn) prevBtn.hidden = !multi;
    if (nextBtn) nextBtn.hidden = !multi;
    if (status) {
      status.textContent = multi ? ("Image " + (index + 1) + " of " + items.length) : "";
    }
  }

  function open(trigger) {
    var src = fullSrc(trigger);
    if (!src) return;
    items = groupOf(trigger);
    index = items.indexOf(trigger);
    if (index < 0) index = 0;
    lastFocus = trigger;
    render();
    lightbox.hidden = false;
    document.body.classList.add("lightbox-open");
    closeBtn.focus();
  }

  function step(delta) {
    if (items.length < 2) return;
    index = (index + delta + items.length) % items.length;
    render();
  }

  function close() {
    if (lightbox.hidden) return;
    lightbox.hidden = true;
    document.body.classList.remove("lightbox-open");
    image.removeAttribute("src");
    image.alt = "";
    caption.textContent = "";
    if (status) status.textContent = "";
    items = [];
    index = 0;
    if (prevBtn) prevBtn.hidden = true;
    if (nextBtn) nextBtn.hidden = true;
    if (lastFocus && typeof lastFocus.focus === "function") {
      lastFocus.focus();
    }
    lastFocus = null;
  }

  document.addEventListener("click", function (event) {
    var trigger = event.target.closest(".card-image, .preview-zoom");
    if (trigger && !lightbox.contains(trigger)) {
      event.preventDefault();
      open(trigger);
      return;
    }
    var nav = event.target.closest("[data-lightbox-nav]");
    if (nav && !lightbox.hidden) {
      event.preventDefault();
      step(nav.getAttribute("data-lightbox-nav") === "next" ? 1 : -1);
      return;
    }
    if (event.target.closest("[data-lightbox-close]")) {
      event.preventDefault();
      close();
    }
  });

  document.addEventListener("keydown", function (event) {
    if (lightbox.hidden) return;
    if (event.key === "Escape") {
      event.preventDefault();
      close();
      return;
    }
    if (event.key === "ArrowLeft") {
      if (items.length > 1) {
        event.preventDefault();
        step(-1);
      }
      return;
    }
    if (event.key === "ArrowRight") {
      if (items.length > 1) {
        event.preventDefault();
        step(1);
      }
      return;
    }
    if (event.key !== "Tab") return;
    var focusItems = focusables();
    if (!focusItems.length) return;
    var first = focusItems[0];
    var last = focusItems[focusItems.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
})();
