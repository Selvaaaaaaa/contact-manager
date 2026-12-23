const search = document.querySelector("#search");
const contacts = document.querySelectorAll(".contact");
const noResults = document.querySelector("#no-results");

function filterContacts() {
    const query = search.value.trim().toLowerCase();
    let matches = 0;

    for (const contact of contacts) {
        const name = contact.querySelector("h3").textContent.toLowerCase();
        const phone = contact.querySelector(".phone").textContent.toLowerCase();
        contact.hidden = !name.includes(query) && !phone.includes(query);
        if (!contact.hidden) matches++;
    }
    noResults.hidden = matches > 0 || contacts.length === 0;
}

search.addEventListener("input", filterContacts);
filterContacts();

for (const contact of contacts) {
    contact.querySelector("form").addEventListener("submit", (event) => {
        const name = contact.querySelector("h3").textContent;
        if (!window.confirm(`Delete ${name} from your contacts?`)) {
            event.preventDefault();
        }
    });
}
