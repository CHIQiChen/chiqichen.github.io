const filters = document.querySelector(".filters");

if (filters) {
  const buttons = Array.from(filters.querySelectorAll("button"));
  const groups = document.querySelectorAll(".project-group");
  const status = document.querySelector("#project-count");
  const empty = document.querySelector("#empty-state");
  filters.hidden = false;

  function filterProjects(selected) {
    let total = 0;
    for (const group of groups) {
      let count = 0;
      for (const card of group.querySelectorAll("[data-categories]")) {
        const shown = selected.dataset.filter === "All"
          || card.dataset.categories.split("|").includes(selected.dataset.filter);
        card.hidden = !shown;
        if (shown) count += 1;
      }
      group.hidden = count === 0;
      total += count;
    }
    for (const button of buttons) button.setAttribute("aria-pressed", String(button === selected));
    status.textContent = total === 1 ? "1 project" : total + " projects";
    empty.hidden = total > 0;
  }

  for (const button of buttons) button.addEventListener("click", () => filterProjects(button));
}
