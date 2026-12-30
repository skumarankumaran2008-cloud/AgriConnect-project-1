// Mobile menu
const menuButton = document.querySelector(".menu-btn");
const navLinks = document.querySelector(".nav-links");
if (menuButton && navLinks) {
  menuButton.addEventListener("click", () => {
    const open = navLinks.classList.toggle("open");
    menuButton.setAttribute("aria-expanded", open);
  });
}

// Ask before deleting
document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  });
});

// Prevent accidental double-click submits on POST forms
document.querySelectorAll("form[method='post']").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (event.defaultPrevented) return;
    const btn = form.querySelector("button:not([type='button'])");
    if (btn) btn.disabled = true;
  });
});

// Re-enable submit buttons if the page is restored from browser back/forward cache
window.addEventListener("pageshow", () => {
  document.querySelectorAll("form[method='post'] button:disabled").forEach((btn) => {
    btn.disabled = false;
  });
});

// Live "passwords do not match" check on the registration form
const password = document.getElementById("password");
const confirmPassword = document.getElementById("confirm_password");
if (password && confirmPassword) {
  const check = () => {
    const same = password.value === confirmPassword.value;
    confirmPassword.setCustomValidity(same ? "" : "Passwords do not match");
  };
  password.addEventListener("input", check);
  confirmPassword.addEventListener("input", check);
}

// Clear error message if someone manually types a past job date
const jobDate = document.querySelector("input[name='job_date']");
if (jobDate && jobDate.min) {
  const checkDate = () => {
    const past = jobDate.value && jobDate.value < jobDate.min;
    jobDate.setCustomValidity(past ? "Job date cannot be in the past." : "");
  };
  jobDate.addEventListener("input", checkDate);
  jobDate.addEventListener("change", checkDate);
}
