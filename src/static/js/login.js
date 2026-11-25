const form = document.getElementById("login-form");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");
const loginButton = document.getElementById("login-button");

function validateForm() {

    const password = passwordInput.value.trim().length > 0;
    const emailValid = emailInput.validity.valid && emailInput.value.length > 0;

    loginButton.disabled = !(password && emailValid);
}

form.addEventListener("input", validateForm);


validateForm();
