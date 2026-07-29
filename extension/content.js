// Navigation clavier haut/bas entre les catégories de contenu
// (Netflix / Disney+ / Prime Video)

let currentCategoryIndex = 0;

function moveFocusToCategory(e, direction) {
  const categoryElements = document.querySelectorAll(
    '#nav-list, [data-set-style="brand"], [data-testid="set"]'
  );
  if (categoryElements.length === 0) return;

  if (direction === "down") {
    currentCategoryIndex = Math.min(currentCategoryIndex + 1, categoryElements.length - 1);
  } else if (direction === "up") {
    currentCategoryIndex = Math.max(currentCategoryIndex - 1, 0);
  }

  const nextCategory = categoryElements[currentCategoryIndex];
  if (nextCategory) {
    const firstElement = nextCategory.querySelector("[aria-label]");
    if (firstElement) {
      firstElement.focus();
      e.preventDefault();
    }
  }
}

function handleArrowKeys(e) {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
  }
  if (e.key === "ArrowDown") {
    moveFocusToCategory(e, "down");
  } else if (e.key === "ArrowUp") {
    moveFocusToCategory(e, "up");
  }
}

let navigationInitialized = false;

function initializeNavigation() {
  const categoryElements = document.querySelectorAll(
    '[data-testid="set"], #nav-list, [data-set-style="brand"]'
  );
  if (categoryElements.length === 0) return;

  categoryElements.forEach(category => category.setAttribute("tabindex", "0"));

  if (!navigationInitialized) {
    const firstElement = categoryElements[0].querySelector("[aria-label]");
    if (firstElement) firstElement.focus();
    document.addEventListener("keydown", handleArrowKeys);
    navigationInitialized = true;
  }

  // Le nombre de catégories a pu changer (page différente) : on recale
  // l'index courant pour éviter un focus hors limites.
  currentCategoryIndex = Math.min(currentCategoryIndex, categoryElements.length - 1);
}

// Netflix / Disney+ / Prime Video sont des SPA : la navigation interne ne
// déclenche jamais un nouveau "load". Sans ça, le script ne fonctionnait
// qu'une fois sur la toute première page vue après ouverture de l'onglet.
// On observe donc les changements du DOM (avec un debounce pour ne pas
// spammer initializeNavigation à chaque micro-changement) et on réattache
// tabindex aux nouvelles catégories dès qu'elles apparaissent.
let debounceTimer = null;
function scheduleReinit() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(initializeNavigation, 400);
}

window.addEventListener("load", initializeNavigation);

const observer = new MutationObserver(scheduleReinit);
observer.observe(document.body, { childList: true, subtree: true });
