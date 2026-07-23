const screenTabs = Array.from(document.querySelectorAll("[data-screen]"));
const screenPanels = Array.from(document.querySelectorAll("[data-panel]"));
const closetFilters = Array.from(document.querySelectorAll("[data-filter]"));
const clothingCards = Array.from(document.querySelectorAll("[data-category]"));

function showScreen(screenName) {
  screenTabs.forEach((tab) => {
    const isActive = tab.dataset.screen === screenName;
    tab.classList.toggle("active", isActive);
    tab.setAttribute("aria-selected", String(isActive));
  });

  screenPanels.forEach((panel) => {
    const isActive = panel.dataset.panel === screenName;
    panel.classList.toggle("active", isActive);
    panel.hidden = !isActive;
  });
}

screenTabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    showScreen(tab.dataset.screen);
  });
});

closetFilters.forEach((filterButton) => {
  filterButton.addEventListener("click", () => {
    const selectedFilter = filterButton.dataset.filter;

    closetFilters.forEach((button) => {
      button.classList.toggle("active", button === filterButton);
    });

    clothingCards.forEach((card) => {
      const shouldShow =
        selectedFilter === "all" || card.dataset.category === selectedFilter;
      card.classList.toggle("is-hidden", !shouldShow);
    });
  });
});

const yearElement = document.querySelector("#year");
if (yearElement) {
  yearElement.textContent = String(new Date().getFullYear());
}
