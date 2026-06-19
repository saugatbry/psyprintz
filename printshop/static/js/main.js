document.addEventListener('DOMContentLoaded', function () {
  initTheme();
  initSidebar();
  initJobForm();
  initConfirmModal();
  initCharts();
  initCustomerSearch();
  updateDateTime();
});

function initTheme() {
  const html = document.documentElement;
  const stored = localStorage.getItem('theme');
  if (stored) {
    html.setAttribute('data-bs-theme', stored);
  }

  function toggleTheme() {
    const current = html.getAttribute('data-bs-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-bs-theme', next);
    localStorage.setItem('theme', next);
    updateIcon(next);
  }

  function updateIcon(theme) {
    const icon = document.getElementById('darkModeIcon') || document.querySelector('#darkModeToggleLogin i');
    if (icon) {
      icon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    }
  }

  const toggle = document.getElementById('darkModeToggle');
  const toggleLogin = document.getElementById('darkModeToggleLogin');
  if (toggle) toggle.addEventListener('click', toggleTheme);
  if (toggleLogin) toggleLogin.addEventListener('click', toggleTheme);

  updateIcon(html.getAttribute('data-bs-theme'));
}

function initSidebar() {
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  if (toggle && sidebar) {
    toggle.addEventListener('click', function () {
      sidebar.classList.toggle('show');
    });
    document.addEventListener('click', function (e) {
      if (window.innerWidth < 768 && !sidebar.contains(e.target) && e.target !== toggle && !toggle.contains(e.target)) {
        sidebar.classList.remove('show');
      }
    });
  }
}

function initJobForm() {
  const pages = document.getElementById('pages');
  const copies = document.getElementById('copies');
  const price = document.getElementById('pricePerPage');
  const total = document.getElementById('totalAmount');

  function calcTotal() {
    const p = parseInt(pages?.value) || 0;
    const c = parseInt(copies?.value) || 1;
    const pr = parseFloat(price?.value) || 0;
    if (total) {
      total.value = (p * c * pr).toFixed(2);
    }
  }

  if (pages || copies || price) {
    [pages, copies, price].forEach(el => {
      if (el) el.addEventListener('input', calcTotal);
    });
    calcTotal();
  }
}

function initConfirmModal() {
  const modal = document.getElementById('confirmModal');
  if (!modal) return;

  const body = document.getElementById('confirmModalBody');
  const confirmBtn = document.getElementById('confirmModalBtn');

  modal.addEventListener('show.bs.modal', function (event) {
    const btn = event.relatedTarget;
    if (btn) {
      const message = btn.getAttribute('data-message') || 'Are you sure?';
      const action = btn.getAttribute('data-action') || '#';
      body.textContent = message;
      confirmBtn.onclick = function () {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = action;
        document.body.appendChild(form);
        form.submit();
      };
    }
  });
}

function initCharts() {
  const ctx1 = document.getElementById('revenueChart');
  if (ctx1 && typeof revenueData !== 'undefined') {
    new Chart(ctx1, {
      type: 'line',
      data: {
        labels: labels30,
        datasets: [{
          label: 'Revenue',
          data: revenueData,
          borderColor: '#4f46e5',
          backgroundColor: 'rgba(79, 70, 229, 0.1)',
          fill: true,
          tension: 0.4,
          pointRadius: 3
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, ticks: { callback: v => '$' + v } }
        }
      }
    });
  }

  const ctx2 = document.getElementById('pagesChart');
  if (ctx2 && typeof pagesData !== 'undefined' && pagesData.length > 0) {
    new Chart(ctx2, {
      type: 'bar',
      data: {
        labels: pagesLabels,
        datasets: [{
          label: 'Pages',
          data: pagesData,
          backgroundColor: '#4f46e5',
          borderRadius: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, ticks: { stepSize: 1 } },
          x: { ticks: { maxRotation: 0, font: { size: 9 } } }
        }
      }
    });
  }

  const ctx3 = document.getElementById('dailyRevenueChart');
  if (ctx3 && typeof dailyData !== 'undefined') {
    new Chart(ctx3, {
      type: 'bar',
      data: {
        labels: dailyLabels,
        datasets: [{
          label: 'Daily Revenue',
          data: dailyData,
          backgroundColor: '#4f46e5',
          borderRadius: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, ticks: { callback: v => '$' + v } },
          x: { ticks: { maxRotation: 45, font: { size: 9 } } }
        }
      }
    });
  }

  const ctx4 = document.getElementById('monthlyRevenueChart');
  if (ctx4 && typeof monthlyData !== 'undefined') {
    const monthNames = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    const labels = monthlyLabels.map(m => monthNames[m - 1] || m);
    new Chart(ctx4, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{
          label: 'Monthly Revenue',
          data: monthlyData,
          borderColor: '#10b981',
          backgroundColor: 'rgba(16, 185, 129, 0.1)',
          fill: true,
          tension: 0.4,
          pointRadius: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, ticks: { callback: v => '$' + v } }
        }
      }
    });
  }

  const ctx5 = document.getElementById('serviceChart');
  if (ctx5 && typeof serviceData !== 'undefined') {
    const colors = ['#4f46e5', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'];
    new Chart(ctx5, {
      type: 'doughnut',
      data: {
        labels: serviceLabels,
        datasets: [{
          data: serviceData,
          backgroundColor: colors.slice(0, serviceData.length),
          borderWidth: 0
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'bottom', labels: { boxWidth: 12, padding: 12 } }
        }
      }
    });
  }
}

function initCustomerSearch() {
  const input = document.querySelector('input[list="customerList"]');
  if (input) {
    fetch('/customers/?search=')
      .then(r => r.text())
      .then(html => {
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, 'text/html');
        const names = [...doc.querySelectorAll('.customer-card h6')].map(h => h.textContent.trim());
        const datalist = document.getElementById('customerList');
        if (datalist) {
          datalist.innerHTML = names.map(n => `<option value="${n}">`).join('');
        }
      })
      .catch(() => {});
  }
}

function updateDateTime() {
  const el = document.getElementById('currentDateTime');
  if (!el) return;
  function tick() {
    const now = new Date();
    el.textContent = now.toLocaleDateString('en-US', {
      weekday: 'long', year: 'numeric', month: 'long', day: 'numeric',
      hour: '2-digit', minute: '2-digit'
    });
  }
  tick();
  setInterval(tick, 60000);
}
