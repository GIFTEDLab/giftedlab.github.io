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
  for (const link of document.querySelectorAll("[data-zoom]")) {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      image.src = link.href;
      image.alt = link.querySelector("img").alt;
      caption.textContent = link.dataset.caption || "";
      caption.hidden = !caption.textContent;
      credit.hidden = !link.dataset.source;
      credit.querySelector("a").href = link.dataset.source || "#";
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
