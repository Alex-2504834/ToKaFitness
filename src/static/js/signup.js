const form = document.getElementById("signup-form");

const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");
const confirmInput = document.getElementById("confirm-password");

const upperCheck = document.getElementById("upper-check");
const lowerCheck = document.getElementById("lower-check");
const specialCheck = document.getElementById("special-check");
const numberCheck = document.getElementById("number-check");
const lengthCheck = document.getElementById("length-check");
const matchCheck = document.getElementById("match-check");

const signupButton = document.getElementById("signup-button");


function updateCheck(element, valid, text) {
    element.textContent = (valid ? "✓ " : "✕ ") + text;
    element.classList.toggle("valid", valid);
}



function validateForm() {


    const hasUpper = /[A-Z]/.test(passwordInput.value)
    const hasLower = /[a-z]/.test(passwordInput.value)
    const hasNumeric = /\d/.test(passwordInput.value)
    const hasSpecial = /[!-\/:-@[-`{-~]/.test(passwordInput.value)

    const longEnough = passwordInput.value.length >= 12;
    const passwordsMatch = confirmInput.value.length > 0 && passwordInput.value === confirmInput.value;

    updateCheck(upperCheck, hasUpper, "At least 1 upper character");
    updateCheck(lowerCheck, hasLower, "At least 1 lower character");
    updateCheck(specialCheck, hasSpecial, "At least 1 special character");
    updateCheck(numberCheck, hasNumeric, "At least 1 number");

    updateCheck(lengthCheck, longEnough, "At least 12 characters");
    updateCheck(matchCheck, passwordsMatch, "Passwords match");

    const nameValid = nameInput.value.trim().length > 0;
    const emailValid = emailInput.validity.valid && emailInput.value.length > 0;

    signupButton.disabled = !(nameValid && emailValid && hasUpper && hasLower && hasNumeric && hasSpecial && longEnough && passwordsMatch);
}

form.addEventListener("input", validateForm);


validateForm();
