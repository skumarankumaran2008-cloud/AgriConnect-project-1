/* AgriConnect – Shared Accessible Interactions (No AI / No External Dependencies) */
(function () {
  'use strict';

  var STORAGE_KEY = 'agriconnect_users';

  function getSavedUsers() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }

  function saveUser(user) {
    try {
      var users = getSavedUsers().filter(function (u) {
        return u.mobile !== user.mobile;
      });
      users.push(user);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(users));
    } catch (e) {
      /* Ignore storage quota or privacy-mode errors */
    }
  }

  /* 1. Mobile navigation menu */
  var menuBtn = document.getElementById('mobile-menu-btn');
  var mobileMenu = document.getElementById('mobile-menu');
  if (menuBtn && mobileMenu) {
    var menuLabel = menuBtn.querySelector('.menu-toggle-label');

    function setMenuOpen(isOpen) {
      if (isOpen) {
        mobileMenu.removeAttribute('hidden');
        menuBtn.setAttribute('aria-expanded', 'true');
        if (menuLabel) menuLabel.textContent = 'Close';
      } else {
        mobileMenu.setAttribute('hidden', '');
        menuBtn.setAttribute('aria-expanded', 'false');
        if (menuLabel) menuLabel.textContent = 'Menu';
      }
    }

    menuBtn.addEventListener('click', function () {
      setMenuOpen(mobileMenu.hasAttribute('hidden'));
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !mobileMenu.hasAttribute('hidden')) {
        setMenuOpen(false);
        menuBtn.focus();
      }
    });
  }

  /* 2. Password show / hide toggle */
  document.querySelectorAll('[data-toggle-password]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var targetId = btn.getAttribute('data-toggle-password');
      var input = document.getElementById(targetId);
      if (!input) return;

      var showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      btn.setAttribute('aria-pressed', showing ? 'false' : 'true');
      btn.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');

      var labelSpan = btn.querySelector('.toggle-text');
      if (labelSpan) labelSpan.textContent = showing ? 'Show' : 'Hide';

      var eyeOpen = btn.querySelector('.icon-eye-open');
      var eyeClosed = btn.querySelector('.icon-eye-closed');
      if (eyeOpen && eyeClosed) {
        if (showing) {
          eyeOpen.removeAttribute('hidden');
          eyeClosed.setAttribute('hidden', '');
        } else {
          eyeOpen.setAttribute('hidden', '');
          eyeClosed.removeAttribute('hidden');
        }
      }
    });
  });

  /* 3. Home page: District filter & reset */
  var searchForm = document.getElementById('district-search-form');
  var districtSelect = document.getElementById('district-filter');
  var resetBtn = document.getElementById('reset-filter-btn');
  var jobCards = Array.prototype.slice.call(document.querySelectorAll('.job-card'));
  var jobsCount = document.getElementById('jobs-count');
  var emptyState = document.getElementById('jobs-empty-state');

  function applyDistrictFilter(shouldScroll) {
    if (!districtSelect || jobCards.length === 0) return;

    var selected = districtSelect.value;
    var visibleCount = 0;

    jobCards.forEach(function (card) {
      var matches = selected === 'all' || card.getAttribute('data-district') === selected;
      if (matches) {
        card.removeAttribute('hidden');
        visibleCount++;
      } else {
        card.setAttribute('hidden', '');
      }
    });

    if (jobsCount) {
      jobsCount.textContent =
        visibleCount === 1 ? 'Showing 1 job' : 'Showing ' + visibleCount + ' jobs';
    }

    if (emptyState) {
      if (visibleCount === 0) {
        emptyState.removeAttribute('hidden');
      } else {
        emptyState.setAttribute('hidden', '');
      }
    }

    if (resetBtn) {
      if (selected === 'all') {
        resetBtn.setAttribute('hidden', '');
      } else {
        resetBtn.removeAttribute('hidden');
      }
    }

    if (shouldScroll) {
      var jobsSection = document.getElementById('latest-jobs');
      if (jobsSection) {
        jobsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }
  }

  if (searchForm && districtSelect) {
    searchForm.addEventListener('submit', function (e) {
      e.preventDefault();
      applyDistrictFilter(true);
    });

    districtSelect.addEventListener('change', function () {
      applyDistrictFilter(false);
    });
  }

  if (resetBtn && districtSelect) {
    resetBtn.addEventListener('click', function () {
      districtSelect.value = 'all';
      applyDistrictFilter(false);
    });
  }

  var showAllEmptyBtn = document.getElementById('empty-show-all');
  if (showAllEmptyBtn && districtSelect) {
    showAllEmptyBtn.addEventListener('click', function () {
      districtSelect.value = 'all';
      applyDistrictFilter(false);
    });
  }

  /* 4. Home page: Apply for job dialog (shows farmer phone directly) */
  var jobModal = document.getElementById('job-modal');
  var lastTriggerBtn = null;

  if (jobModal) {
    var modalTitle = document.getElementById('modal-job-title');
    var modalLocation = document.getElementById('modal-job-location');
    var modalPay = document.getElementById('modal-job-pay');
    var modalFarmer = document.getElementById('modal-farmer-name');
    var modalPhoneText = document.getElementById('modal-farmer-phone');
    var modalCallLink = document.getElementById('modal-call-link');
    var modalCloseBtn = document.getElementById('modal-close-btn');

    function closeModal() {
      jobModal.setAttribute('hidden', '');
      if (lastTriggerBtn) {
        lastTriggerBtn.focus();
        lastTriggerBtn = null;
      }
    }

    document.querySelectorAll('.apply-job-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        lastTriggerBtn = btn;
        var title = btn.getAttribute('data-title') || 'Farm job';
        var location = btn.getAttribute('data-location') || '';
        var pay = btn.getAttribute('data-pay') || '';
        var farmer = btn.getAttribute('data-farmer') || 'Local farmer';
        var phone = btn.getAttribute('data-phone') || '98765 43210';
        var phoneHref = 'tel:+91' + phone.replace(/\D/g, '');

        if (modalTitle) modalTitle.textContent = title;
        if (modalLocation) modalLocation.textContent = location;
        if (modalPay) modalPay.textContent = pay;
        if (modalFarmer) modalFarmer.textContent = farmer;
        if (modalPhoneText) modalPhoneText.textContent = '+91 ' + phone;
        if (modalCallLink) modalCallLink.setAttribute('href', phoneHref);

        jobModal.removeAttribute('hidden');
        if (modalCloseBtn) modalCloseBtn.focus();
      });
    });

    if (modalCloseBtn) {
      modalCloseBtn.addEventListener('click', closeModal);
    }

    jobModal.addEventListener('click', function (e) {
      if (e.target === jobModal) closeModal();
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !jobModal.hasAttribute('hidden')) {
        closeModal();
      }
    });
  }

  /* 5. Register page: Role selection & friendly validation */
  var roleButtons = document.querySelectorAll('.role-card');
  var roleInput = document.getElementById('selected-role');
  var registerSubmitText = document.getElementById('register-submit-text');

  if (roleButtons.length > 0 && roleInput) {
    roleButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var role = btn.getAttribute('data-role') || 'farmer';
        roleInput.value = role;

        roleButtons.forEach(function (other) {
          other.classList.remove('is-selected');
          other.setAttribute('aria-pressed', 'false');
        });
        btn.classList.add('is-selected');
        btn.setAttribute('aria-pressed', 'true');

        if (registerSubmitText) {
          registerSubmitText.textContent =
            role === 'farmer' ? 'Create Farmer account' : 'Create Worker account';
        }
      });
    });
  }

  var registerForm = document.getElementById('register-form');
  if (registerForm) {
    var regAlert = document.getElementById('register-alert');
    var regAlertTitle = document.getElementById('register-alert-title');
    var regAlertBody = document.getElementById('register-alert-body');
    var regSuccess = document.getElementById('register-success');
    var regSuccessMsg = document.getElementById('register-success-msg');

    function showRegError(message, fieldEl) {
      if (regAlert && regAlertTitle && regAlertBody) {
        regAlertTitle.textContent = 'Please check your details';
        regAlertBody.textContent = message;
        regAlert.removeAttribute('hidden');
      }
      if (fieldEl) {
        fieldEl.classList.add('is-invalid');
        fieldEl.focus();
      }
    }

    registerForm.addEventListener('input', function (e) {
      if (e.target && e.target.classList) {
        e.target.classList.remove('is-invalid');
      }
      if (regAlert) regAlert.setAttribute('hidden', '');
    });

    registerForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (regAlert) regAlert.setAttribute('hidden', '');

      var role = roleInput ? roleInput.value : 'farmer';
      var nameEl = document.getElementById('reg-name');
      var mobileEl = document.getElementById('reg-mobile');
      var districtEl = document.getElementById('reg-district');
      var villageEl = document.getElementById('reg-village');
      var passwordEl = document.getElementById('reg-password');

      var name = nameEl ? nameEl.value.trim() : '';
      var mobileDigits = mobileEl ? mobileEl.value.replace(/\D/g, '') : '';
      var district = districtEl ? districtEl.value : '';
      var village = villageEl ? villageEl.value.trim() : '';
      var password = passwordEl ? passwordEl.value : '';

      if (name.length < 2) {
        showRegError('Please enter your full name.', nameEl);
        return;
      }
      if (mobileDigits.length !== 10) {
        showRegError('Please enter a valid 10-digit mobile number.', mobileEl);
        return;
      }
      if (!district) {
        showRegError('Please choose your district from the list.', districtEl);
        return;
      }
      if (village.length < 2) {
        showRegError('Please enter your village or town name.', villageEl);
        return;
      }
      if (password.length < 4) {
        showRegError('Please enter a password with at least 4 letters or numbers.', passwordEl);
        return;
      }

      saveUser({
        role: role,
        name: name,
        mobile: mobileDigits,
        district: district,
        village: village,
        password: password
      });

      registerForm.setAttribute('hidden', '');
      if (regSuccess && regSuccessMsg) {
        var roleLabel = role === 'farmer' ? 'Farmer' : 'Worker';
        regSuccessMsg.textContent =
          'Welcome, ' + name + '. Your ' + roleLabel + ' account for mobile number ' +
          mobileDigits + ' is ready. You can now login to continue.';
        regSuccess.removeAttribute('hidden');
        regSuccess.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  }

  /* 6. Login page: Friendly validation & local demo login */
  var loginForm = document.getElementById('login-form');
  if (loginForm) {
    var loginAlert = document.getElementById('login-alert');
    var loginAlertTitle = document.getElementById('login-alert-title');
    var loginAlertBody = document.getElementById('login-alert-body');
    var loginSuccess = document.getElementById('login-success');
    var loginSuccessMsg = document.getElementById('login-success-msg');

    function showLoginError(message, fieldEl) {
      if (loginAlert && loginAlertTitle && loginAlertBody) {
        loginAlertTitle.textContent = 'Could not login';
        loginAlertBody.textContent = message;
        loginAlert.removeAttribute('hidden');
      }
      if (fieldEl) {
        fieldEl.classList.add('is-invalid');
        fieldEl.focus();
      }
    }

    loginForm.addEventListener('input', function (e) {
      if (e.target && e.target.classList) {
        e.target.classList.remove('is-invalid');
      }
      if (loginAlert) loginAlert.setAttribute('hidden', '');
    });

    loginForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (loginAlert) loginAlert.setAttribute('hidden', '');

      var mobileEl = document.getElementById('login-mobile');
      var passwordEl = document.getElementById('login-password');
      var mobileDigits = mobileEl ? mobileEl.value.replace(/\D/g, '') : '';
      var password = passwordEl ? passwordEl.value : '';

      if (mobileDigits.length !== 10) {
        showLoginError('Please enter your 10-digit mobile number.', mobileEl);
        return;
      }
      if (password.length < 4) {
        showLoginError('Please enter your password (at least 4 letters or numbers).', passwordEl);
        return;
      }

      var users = getSavedUsers();
      var matched = users.find(function (u) {
        return u.mobile === mobileDigits;
      });

      if (matched && matched.password !== password) {
        showLoginError('The password does not match this mobile number. Please try again.', passwordEl);
        return;
      }

      loginForm.setAttribute('hidden', '');
      if (loginSuccess && loginSuccessMsg) {
        if (matched) {
          var roleText = matched.role === 'farmer' ? 'Farmer' : 'Worker';
          loginSuccessMsg.textContent =
            'Welcome back, ' + matched.name + ' (' + roleText + ', ' + matched.village + ').';
        } else {
          loginSuccessMsg.textContent =
            'You are signed in with mobile number ' + mobileDigits + '. (Demo mode — no server connected.)';
        }
        loginSuccess.removeAttribute('hidden');
      }
    });
  }
})();
