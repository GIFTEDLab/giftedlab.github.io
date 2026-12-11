"use strict";

const navigation = document.querySelector(".site-nav");
const toggle = document.querySelector(".nav-toggle");
const more = document.querySelector(".nav-more");

function closeNavigation() {
  navigation.classList.remove("is-open");
  toggle.setAttribute("aria-expanded", "false");
}

toggle?.removeAttribute("hidden");
toggle?.addEventListener("click", () => {
  const open = navigation.classList.toggle("is-open");
  toggle.setAttribute("aria-expanded", String(open));
});

document.addEventListener("click", (event) => {
  if (more?.open && !more.contains(event.target)) more.open = false;
  if (navigation?.classList.contains("is-open") && !event.target.closest(".site-header")) {
    closeNavigation();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape" || document.querySelector("dialog[open]")) return;
  if (more?.open) {
    more.open = false;
    more.querySelector("summary").focus();
  } else if (navigation?.classList.contains("is-open")) {
    closeNavigation();
    toggle.focus();
  }
});

const banner = document.querySelector(".publication-banner");
if (banner) {
  const strip = banner.querySelector(".banner-slides");
  const slides = [...strip.querySelectorAll(".banner-slide")];
  const counter = banner.querySelector(".banner-counter");
  const pause = banner.querySelector(".banner-toggle");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let current = 0;
  let paused = reducedMotion.matches;
  let inView = true;
  let hovering = false;
  let timer;

  function scheduleSlide() {
    window.clearTimeout(timer);
    if (paused || hovering || !inView || document.hidden || slides.length < 2) return;
    timer = window.setTimeout(() => showSlide(1), 7000);
  }

  function showSlide(step) {
    slides[current].hidden = true;
    current = (current + step + slides.length) % slides.length;
    slides[current].hidden = false;
    counter.textContent = `${current + 1} / ${slides.length}`;
    slides[(current + 1) % slides.length].querySelector("img").loading = "eager";
    scheduleSlide();
  }

  function setPaused(value) {
    paused = value;
    pause.setAttribute("aria-label", paused ? "Play slideshow" : "Pause slideshow");
    pause.classList.toggle("paused", paused);
    strip.setAttribute("aria-live", paused ? "polite" : "off");
    scheduleSlide();
  }

  if (slides.length > 1) {
    banner.querySelector(".banner-controls").hidden = false;
    slides[1].querySelector("img").loading = "eager";
    for (const control of banner.querySelectorAll("[data-step]")) {
      control.addEventListener("click", () => {
        setPaused(true);
        showSlide(Number(control.dataset.step));
      });
    }
    pause.addEventListener("click", () => setPaused(!paused));
    strip.addEventListener("focusin", () => setPaused(true));
    strip.addEventListener("pointerenter", (event) => {
      hovering = event.pointerType === "mouse";
      scheduleSlide();
    });
    strip.addEventListener("pointerleave", () => {
      hovering = false;
      scheduleSlide();
    });
    reducedMotion.addEventListener("change", () => {
      if (reducedMotion.matches) setPaused(true);
    });
    document.addEventListener("visibilitychange", scheduleSlide);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([entry]) => {
        inView = entry.isIntersecting;
        scheduleSlide();
      }).observe(banner);
    }
    setPaused(paused);
  }
}

const search = document.querySelector(".paper-controls, .software-controls");
if (search) {
  const form = search.querySelector("form");
  const results = search.querySelector("[role=status]");
  const software = search.classList.contains("software-controls");
  const groups = document.querySelectorAll(software ? ".software-group" : ".paper-group");
  const itemSelector = software ? ".software-card" : ".paper";
  const items = [...document.querySelectorAll(software ? ".software-card" : ".paper-group .paper")];
  const filters = [...form.querySelectorAll("select")];
  const empty = document.querySelector(".no-results");
  const searchText = new Map(items.map((item) => {
    const text = software
      ? item.dataset.keywords + " " + item.textContent
      : item.querySelector(".paper-content").textContent;
    return [item, normalize(text)];
  }));

  function normalize(value) {
    const lower = value.toLocaleLowerCase().normalize("NFD").replace(/\p{Mark}/gu, "");
    return software ? lower.replace(/[-_–—]/g, " ").replace(/σ/g, "sigma") : lower;
  }

  function filterItems() {
    const query = normalize(form.elements.query.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const item of items) {
      const matchesText = query.every((word) => searchText.get(item).includes(word));
      const matchesFilters = filters.every((field) => !field.value || field.value === item.dataset[field.name]);
      item.hidden = !(matchesText && matchesFilters);
      if (!item.hidden) count++;
    }
    for (const group of groups) group.hidden = !group.querySelector(itemSelector + ":not([hidden])");
    results.textContent = `${count} of ${items.length} ${software ? "projects" : "works"}`;
    empty.hidden = count > 0;
  }

  form.addEventListener("input", filterItems);
  form.addEventListener("change", filterItems);
  form.addEventListener("submit", (event) => event.preventDefault());
  form.addEventListener("reset", () => window.requestAnimationFrame(filterItems));
  search.hidden = false;
  filterItems();
}

const viewer = document.querySelector(".image-viewer");
if (typeof viewer?.showModal === "function") {
  const image = viewer.querySelector("img");
  const caption = viewer.querySelector(".image-caption");
  const credit = viewer.querySelector(".image-credit");
  const source = credit.querySelector("a");
  const license = credit.querySelector(".image-license");
  const fullSize = document.createElement("a");
  const separator = document.createTextNode("");
  fullSize.textContent = "Full-size image";
  credit.append(separator, fullSize);
  for (const link of document.querySelectorAll("[data-zoom]")) {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      image.src = link.href;
      fullSize.href = link.href;
      const thumbnail = link.querySelector("img") || link.closest(".topic-card")?.querySelector("img");
      image.alt = thumbnail?.alt || link.dataset.caption || "";
      caption.textContent = link.dataset.caption || "";
      caption.hidden = !caption.textContent;
      credit.hidden = false;
      source.hidden = !link.dataset.source;
      separator.textContent = link.dataset.source || link.dataset.license ? " · " : "";
      source.href = link.dataset.source || "#";
      source.textContent = link.dataset.sourceLabel || "Original figure";
      license.hidden = !link.dataset.license;
      license.querySelector("a").href = link.dataset.licenseUrl || "#";
      license.querySelector("a").textContent = link.dataset.license || "";
      viewer.showModal();
    });
  }
  viewer.addEventListener("click", (event) => {
    if (event.target === viewer) {
      const bounds = viewer.getBoundingClientRect();
      if (event.clientX < bounds.left || event.clientX > bounds.right ||
          event.clientY < bounds.top || event.clientY > bounds.bottom) viewer.close();
    }
  });
}
