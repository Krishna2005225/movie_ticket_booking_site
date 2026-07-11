// ==================== API HELPERS ====================

function getToken() {
  return localStorage.getItem('token');
}

function apiGet(url) {
  const token = getToken();
  return fetch(url, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': 'Bearer ' + token } : {})
    }
  }).then(function (res) {
    return res.json().then(function (data) {
      if (!res.ok) {
        return Promise.reject(data);
      }
      return data;
    });
  });
}

function apiPost(url, data) {
  const token = getToken();
  return fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': 'Bearer ' + token } : {})
    },
    body: JSON.stringify(data)
  }).then(function (res) {
    return res.json().then(function (body) {
      if (!res.ok) {
        return Promise.reject(body);
      }
      return body;
    });
  });
}

function apiPut(url, data) {
  const token = getToken();
  return fetch(url, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': 'Bearer ' + token } : {})
    },
    body: JSON.stringify(data)
  }).then(function (res) {
    return res.json().then(function (body) {
      if (!res.ok) {
        return Promise.reject(body);
      }
      return body;
    });
  });
}

function apiDelete(url) {
  const token = getToken();
  return fetch(url, {
    method: 'DELETE',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': 'Bearer ' + token } : {})
    }
  }).then(function (res) {
    return res.json().then(function (body) {
      if (!res.ok) {
        return Promise.reject(body);
      }
      return body;
    });
  });
}

// ==================== AUTH FUNCTIONS ====================

function saveAuth(token, user) {
  localStorage.setItem('token', token);
  localStorage.setItem('user', JSON.stringify(user));
}

function getUser() {
  var raw = localStorage.getItem('user');
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch (e) {
    return null;
  }
}

function isLoggedIn() {
  return !!getToken() && !!getUser();
}

function isAdmin() {
  var user = getUser();
  return user && user.role === 'admin';
}

function logout() {
  var token = getToken();
  if (token) {
    apiPost('/api/logout', {}).catch(function () {});
  }
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  window.location.href = '/login/';
}

// ==================== TOAST NOTIFICATIONS ====================

function showToast(message, type) {
  type = type || 'info';
  var container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  var icons = {
    success: '\u2714',
    error: '\u2718',
    info: '\u2139'
  };

  var toast = document.createElement('div');
  toast.className = 'toast ' + type;
  toast.innerHTML =
    '<span class="toast-icon">' + (icons[type] || icons.info) + '</span>' +
    '<span class="toast-message">' + escapeHtml(message) + '</span>' +
    '<button class="toast-close" onclick="this.parentElement.remove()">&times;</button>';

  container.appendChild(toast);

  setTimeout(function () {
    if (toast.parentElement) {
      toast.remove();
    }
  }, 4000);
}

// ==================== URL PARAM HELPERS ====================

function getUrlParam(name) {
  var params = new URLSearchParams(window.location.search);
  return params.get(name);
}

// ==================== TEMPLATE HELPERS ====================

function escapeHtml(str) {
  if (!str) return '';
  var div = document.createElement('div');
  div.appendChild(document.createTextNode(str));
  return div.innerHTML;
}

function formatDate(dateStr) {
  if (!dateStr) return 'N/A';
  var d = new Date(dateStr);
  if (isNaN(d.getTime())) return dateStr;
  var months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
}

function formatDateTime(dateStr) {
  if (!dateStr) return 'N/A';
  var d = new Date(dateStr);
  if (isNaN(d.getTime())) return dateStr;
  var months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var h = d.getHours();
  var m = d.getMinutes();
  var ampm = h >= 12 ? 'PM' : 'AM';
  h = h % 12;
  if (h === 0) h = 12;
  return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear() + ' ' +
    h + ':' + (m < 10 ? '0' : '') + m + ' ' + ampm;
}

function formatPrice(amount) {
  if (amount == null || isNaN(amount)) return '\u20B90';
  return '\u20B9' + Number(amount).toLocaleString('en-IN');
}

function getInitials(name) {
  if (!name) return '?';
  var parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0].charAt(0).toUpperCase();
  return parts[0].charAt(0).toUpperCase() + parts[parts.length - 1].charAt(0).toUpperCase();
}

function statusBadge(status) {
  var cls = 'badge-customer';
  if (status === 'Confirmed') cls = 'badge-confirmed';
  else if (status === 'Pending') cls = 'badge-pending';
  else if (status === 'Cancelled') cls = 'badge-cancelled';
  else if (status === 'active') cls = 'badge-active';
  else if (status === 'blocked') cls = 'badge-blocked';
  else if (status === 'admin') cls = 'badge-admin';
  return '<span class="badge ' + cls + '">' + escapeHtml(status) + '</span>';
}

function renderPagination(total, perPage, currentPage, onPageClick) {
  var totalPages = Math.ceil(total / perPage);
  if (totalPages <= 1) return '';
  var html = '<div class="flex justify-center gap-1 mt-3">';
  for (var i = 1; i <= totalPages; i++) {
    var cls = i === currentPage ? 'btn btn-primary btn-sm' : 'btn btn-outline btn-sm';
    html += '<button class="' + cls + '" onclick="' + onPageClick + '(' + i + ')">' + i + '</button>';
  }
  html += '</div>';
  return html;
}

// ==================== NAVIGATION ====================

function updateNavigation() {
  var navAuth = document.getElementById('nav-auth');
  var navUser = document.getElementById('nav-user');
  var navUserBtn = document.getElementById('nav-user-btn');
  var navDropdown = document.getElementById('nav-dropdown');
  var navAdminLink = document.getElementById('nav-admin-link');

  if (!navAuth && !navUser) return;

  if (isLoggedIn()) {
    var user = getUser();
    if (navAuth) navAuth.style.display = 'none';
    if (navUser) navUser.style.display = 'flex';
    if (navUserBtn) {
      var avatarEl = navUserBtn.querySelector('.avatar');
      var nameEl = navUserBtn.querySelector('.user-name');
      if (avatarEl) avatarEl.textContent = getInitials(user.name);
      if (nameEl) nameEl.textContent = user.name;
    }
    if (navAdminLink) {
      navAdminLink.style.display = isAdmin() ? 'block' : 'none';
    }
  } else {
    if (navAuth) navAuth.style.display = 'flex';
    if (navUser) navUser.style.display = 'none';
  }
}

function setupDropdown() {
  var btn = document.getElementById('nav-user-btn');
  var dropdown = document.getElementById('nav-dropdown');
  if (!btn || !dropdown) return;

  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    dropdown.classList.toggle('show');
  });

  document.addEventListener('click', function () {
    dropdown.classList.remove('show');
  });
}

function setupMobileNav() {
  var toggle = document.getElementById('nav-mobile-toggle');
  var links = document.getElementById('nav-links');
  if (!toggle || !links) return;

  toggle.addEventListener('click', function () {
    links.classList.toggle('open');
  });

  document.addEventListener('click', function (e) {
    if (!links.contains(e.target) && !toggle.contains(e.target)) {
      links.classList.remove('open');
    }
  });
}

// ==================== SCROLL EFFECTS ====================

function setupScrollEffects() {
  var navbar = document.querySelector('.navbar');
  if (!navbar) return;

  function onScroll() {
    if (window.scrollY > 50) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}

// ==================== MODAL HELPERS ====================

function openModal(id) {
  var el = document.getElementById(id);
  if (el) {
    el.classList.add('show');
    document.body.style.overflow = 'hidden';
  }
}

function closeModal(id) {
  var el = document.getElementById(id);
  if (el) {
    el.classList.remove('show');
    document.body.style.overflow = '';
  }
}

function closeAllModals() {
  var modals = document.querySelectorAll('.modal-overlay.show');
  modals.forEach(function (m) {
    m.classList.remove('show');
  });
  document.body.style.overflow = '';
}

// ==================== SPINNER HELPERS ====================

function showSpinner() {
  var el = document.getElementById('spinner-overlay');
  if (el) el.classList.add('show');
}

function hideSpinner() {
  var el = document.getElementById('spinner-overlay');
  if (el) el.classList.remove('show');
}

function renderPageLoader() {
  return '<div class="page-loader"><div class="spinner"></div></div>';
}

// ==================== TRAILER HELPERS ====================

function embedTrailer(url) {
  if (!url) return '';
  var ytMatch = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/))([^&?#]+)/);
  if (ytMatch) {
    return '<iframe src="https://www.youtube-nocookie.com/embed/' + ytMatch[1] +
      '?rel=0" frameborder="0" allowfullscreen allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe>';
  }
  return '<iframe src="' + escapeHtml(url) + '" frameborder="0" allowfullscreen></iframe>';
}

// ==================== INIT ====================

document.addEventListener('DOMContentLoaded', function () {
  updateNavigation();
  setupDropdown();
  setupMobileNav();
  setupScrollEffects();
});

// Make modals close on overlay click
document.addEventListener('click', function (e) {
  if (e.target.classList.contains('modal-overlay') && e.target.classList.contains('show')) {
    e.target.classList.remove('show');
    document.body.style.overflow = '';
  }
});

// Make modals close on Escape key
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') {
    closeAllModals();
  }
});
