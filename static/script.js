const search = document.querySelector("#search");
const contacts = document.querySelectorAll(".contact");
const favorites = document.querySelector("#favorites");
const filter = document.querySelector("#filter");

function filterContacts() {
    const query = search.value.trim().toLowerCase();
    const starredOnly = favorites?.getAttribute("aria-pressed") === "true";
    let matches = 0;

    for (const contact of contacts) {
        const details = contact.querySelector(".details").textContent.toLowerCase();
        contact.hidden = !details.includes(query)
            || (starredOnly && contact.dataset.favorite !== "1")
            || (filter?.value && contact.dataset.group !== filter.value);
        if (!contact.hidden) matches++;
    }
    document.querySelector("#count").textContent = matches;
    document.querySelector("#no-results").hidden = matches > 0 || contacts.length === 0;
}

search.addEventListener("input", filterContacts);
filter?.addEventListener("change", filterContacts);
favorites?.addEventListener("click", () => {
    favorites.setAttribute("aria-pressed", favorites.getAttribute("aria-pressed") !== "true");
    filterContacts();
});
filterContacts();

for (const contact of contacts) {
    contact.querySelector(".delete").addEventListener("submit", (event) => {
        const name = contact.querySelector("h3").textContent;
        if (!window.confirm(`Delete ${name} from your contacts?`)) {
            event.preventDefault();
        }
    });
}
