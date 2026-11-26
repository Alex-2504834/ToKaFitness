const dropdown = document.querySelector(".account-dropdown");

if (dropdown) {
    dropdown.open = sessionStorage.getItem("accountDropdownOpen") === "true";

    dropdown.addEventListener("toggle", () => {
        sessionStorage.setItem("accountDropdownOpen", dropdown.open);
    });

    document.addEventListener("click", (event) => {
        if (!dropdown.contains(event.target)) {
            dropdown.open = false;
        }
    });

    dropdown.addEventListener("mouseleave", () => {
        dropdown.open = false;
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && dropdown.open) {
            dropdown.open = false;
            dropdown.querySelector("summary").focus();
        }
    });
}