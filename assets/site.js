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
  let visibleSlide = slides[0];
  let paused = reducedMotion.matches;
  let inView = true;
  let hovering = false;
  let timer;

  function scheduleSlide() {
    window.clearTimeout(timer);
    if (paused || hovering || !inView || document.hidden || slides.length < 2) return;
    timer = window.setTimeout(() => showSlide(1), 7000);
  }

  async function showSlide(step) {
    current = (current + step + slides.length) % slides.length;
    const nextSlide = slides[current];
    const image = nextSlide.querySelector("img");
    image.loading = "eager";
    // Keep the last illustration in view while a large figure is decoded.
    if (image.decode) {
      try { await image.decode(); } catch { /* Leave the linked caption and alt text available. */ }
    }
    if (nextSlide !== slides[current]) return;
    if (visibleSlide !== nextSlide) {
      visibleSlide.inert = true;
      visibleSlide.hidden = true;
      nextSlide.inert = false;
      nextSlide.hidden = false;
      visibleSlide = nextSlide;
    }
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

const search = document.querySelector(".paper-controls, .software-controls, .research-controls");
if (search) {
  const form = search.querySelector("form");
  const results = search.querySelector("[role=status]");
  const software = search.classList.contains("software-controls");
  const research = search.classList.contains("research-controls");
  const groups = document.querySelectorAll(software ? ".software-group" : research ? ".research-topic" : ".paper-group");
  const itemSelector = software ? ".software-card" : ".paper";
  const items = [...document.querySelectorAll(itemSelector)];
  const filters = [...form.querySelectorAll("select")];
  const empty = document.querySelector(".no-results");
  const topicLinks = new Map([...document.querySelectorAll(".research .topic-index a")].map(link =>
    [document.getElementById(link.hash.slice(1)), link]
  ));
  const sidebar = document.querySelector(".research-sidebar, .paper-controls");
  const list = document.querySelector(".research-sections, .publication-results");
  const searchText = new Map(items.map((item) => {
    let text = software
      ? item.dataset.keywords + " " + item.textContent
      : item.querySelector(".paper-content").textContent;
    if (research) {
      const topic = item.closest(".research-topic");
      text += " " + topic.querySelector("h2").textContent + " " + topicLinks.get(topic).firstElementChild.textContent;
    }
    return [item, normalize(text)];
  }));

  function normalize(value) {
    const lower = value.toLocaleLowerCase().normalize("NFD").replace(/\p{Mark}/gu, "");
    return software ? lower.replace(/[-_–—]/g, " ").replace(/σ/g, "sigma") : lower;
  }

  function markTopic() {
    const line = Math.max(120, innerHeight * 0.28);
    let current;
    for (const [topic, link] of topicLinks) {
      if (topic.hidden) continue;
      if (!current || topic.getBoundingClientRect().top <= line) current = link;
    }
    for (const link of topicLinks.values()) {
      if (link === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }

  function filterItems(event) {
    const query = normalize(form.elements.query.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const item of items) {
      const matchesText = query.every((word) => searchText.get(item).includes(word));
      const matchesFilters = filters.every((field) => !field.value || field.value === item.dataset[field.name]);
      item.hidden = !(matchesText && matchesFilters);
      if (!item.hidden) count++;
    }
    for (const group of groups) {
      const visible = group.querySelectorAll(itemSelector + ":not([hidden])").length;
      group.hidden = visible === 0;
      if (research) {
        const link = topicLinks.get(group);
        link.hidden = group.hidden;
        link.querySelector(".count-value").textContent = String(visible);
      }
    }
    if (research) {
      form.querySelector(".research-status").hidden = !query.length;
      markTopic();
    }
    results.textContent = `${count} of ${items.length} ${software ? "projects" : "works"}`;
    empty.hidden = count > 0;
    // Make the first result visible when filtering partway down a long list.
    if (event && sidebar && getComputedStyle(sidebar).position === "sticky" &&
        list.getBoundingClientRect().top < document.querySelector(".site-header").offsetHeight) {
      list.scrollIntoView({behavior: "instant"});
    }
  }

  if (research) {
    window.addEventListener("scroll", markTopic, {passive: true});
    window.addEventListener("resize", markTopic);
  }
  form.addEventListener("input", filterItems);
  form.addEventListener("change", filterItems);
  form.addEventListener("submit", (event) => event.preventDefault());
  form.addEventListener("reset", event => {
    window.requestAnimationFrame(() => filterItems(event));
    if (research) form.elements.query.focus({preventScroll: true});
  });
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
