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

const search = document.querySelector(".paper-controls");
if (search) {
  const form = search.querySelector("form");
  const results = search.querySelector("[role=status]");
  const groups = [...document.querySelectorAll(".paper-group")];
  const papers = [...document.querySelectorAll(".paper-group .paper")];
  const empty = document.querySelector(".no-results");
  const searchText = new Map(papers.map((paper) => [paper, normalize(paper.querySelector(".paper-content").textContent)]));

  function normalize(value) {
    return value.toLocaleLowerCase().normalize("NFD").replace(/\p{Mark}/gu, "");
  }

  function filterPapers() {
    const fields = new FormData(form);
    const query = normalize(fields.get("query")).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const paper of papers) {
      const matchesText = query.every((word) => searchText.get(paper).includes(word));
      const matchesYear = !fields.get("year") || fields.get("year") === paper.dataset.year;
      const matchesType = !fields.get("type") || fields.get("type") === paper.dataset.type;
      paper.hidden = !(matchesText && matchesYear && matchesType);
      if (!paper.hidden) count++;
    }
    for (const group of groups) group.hidden = !group.querySelector(".paper:not([hidden])");
    results.textContent = `${count} of ${papers.length} works`;
    empty.hidden = count > 0;
  }

  form.addEventListener("input", filterPapers);
  form.addEventListener("change", filterPapers);
  form.addEventListener("submit", (event) => event.preventDefault());
  form.addEventListener("reset", () => window.requestAnimationFrame(filterPapers));
  search.hidden = false;
  filterPapers();
}

const viewer = document.querySelector(".image-viewer");
if (typeof viewer?.showModal === "function") {
  const image = viewer.querySelector("img");
  const caption = viewer.querySelector(".image-caption");
  const credit = viewer.querySelector(".image-credit");
  const source = credit.querySelector("a");
  const license = credit.querySelector(".image-license");
  for (const link of document.querySelectorAll("[data-zoom]")) {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      image.src = link.href;
      const thumbnail = link.querySelector("img") || link.closest(".topic-card")?.querySelector("img");
      image.alt = thumbnail?.alt || link.dataset.caption || "";
      caption.textContent = link.dataset.caption || "";
      caption.hidden = !caption.textContent;
      credit.hidden = !link.dataset.source;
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
