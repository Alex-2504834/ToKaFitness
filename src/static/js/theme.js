const tokaThemes = ["olive", "dark", "navy", "oxblood", "concrete"];

function setTheme(theme) {
    if (!tokaThemes.includes(theme)) theme = "olive";
    document.documentElement.dataset.theme = theme;
    try {
        localStorage.setItem("theme", theme);
    } catch (error) {
        //Theme still works when browser storage is not there
    }
}

function loadTheme() {
    let theme = "olive";
    try {
        theme = localStorage.getItem("theme") || "olive";
    } catch (error) {}
    setTheme(theme);
}

loadTheme();

document.addEventListener("DOMContentLoaded", () => {
    const themeSelector = document.getElementById("themeSelector");
    if (themeSelector) {
        themeSelector.value = document.documentElement.dataset.theme;
        themeSelector.addEventListener("change", () => setTheme(themeSelector.value));
    }
});
