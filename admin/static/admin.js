const TOKEN_COOKIE = 'satc_admin_token';

function getCookie(name) {
  const match = document.cookie.match(new RegExp('(?:^|; )' + name.replace(/[.$?*|{}()[\]\\/+^]/g, '\\$&') + '=([^;]*)'));
  return match ? decodeURIComponent(match[1]) : '';
}

function getToken() {
  const input = document.getElementById('token');
  const manual = input ? input.value.trim() : '';
  if (manual) return manual;
  return getCookie(TOKEN_COOKIE) || localStorage.getItem('satc_admin_token') || '';
}

function loadSavedToken() {
  const cookieToken = getCookie(TOKEN_COOKIE);
  const input = document.getElementById('token');
  if (input && cookieToken && !input.value) input.value = cookieToken;
}

function authHeaders() {
  const token = getToken();
  if (!token) throw new Error('로그인이 필요합니다. /admin/login 으로 이동하세요.');
  return { 'Authorization': `Bearer ${token}` };
}

function fetchOptions(extra = {}) {
  return {
    credentials: 'same-origin',
    ...extra,
    headers: {
      ...(extra.headers || {}),
    },
  };
}

async function ensureAuthenticated() {
  const res = await fetch('/admin/api/me', fetchOptions());
  const data = await res.json();
  if (!res.ok || data.status !== 'success') {
    const next = encodeURIComponent(window.location.pathname + window.location.search);
    window.location.href = `/admin/login?next=${next}`;
    return null;
  }
  updateUserBar(data);
  return data;
}

function updateUserBar(user) {
  const bar = document.getElementById('userBar');
  if (!bar || !user) return;
  bar.innerHTML = `
    <span>로그인: <strong>${user.username}</strong> (${user.role})</span>
    <button type="button" class="secondary" onclick="logoutAdmin()">로그아웃</button>
  `;
}

async function logoutAdmin() {
  await fetch('/admin/api/logout', { method: 'POST', credentials: 'same-origin' });
  window.location.href = '/admin/login';
}

function setDefaultDates(startId = 'startDate', endId = 'endDate', days = 30) {
  const end = new Date();
  const start = new Date();
  start.setDate(end.getDate() - days);
  const startEl = document.getElementById(startId);
  const endEl = document.getElementById(endId);
  if (startEl) startEl.value = start.toISOString().slice(0, 10);
  if (endEl) endEl.value = end.toISOString().slice(0, 10);
}

function renderLinks(refs) {
  if (!refs || !refs.length) return '-';
  return refs.map(ref => {
    const label = ref.link_label || ref.title || ref.key || ref.filename || ref.id || 'Link';
    if (ref.url) return `<a href="${ref.url}" target="_blank" rel="noopener noreferrer">${label}</a>`;
    return label;
  }).join(', ');
}

function renderUsageTable(records, tbodyId) {
  const tbody = document.getElementById(tbodyId);
  if (!records.length) {
    tbody.innerHTML = '<tr><td colspan="6">검색 결과가 없습니다.</td></tr>';
    return;
  }
  tbody.innerHTML = records.map(item => `
    <tr>
      <td>${item.timestamp || ''}</td>
      <td>${item.username || ''}</td>
      <td>${item.tool_name || item.action || ''}</td>
      <td class="${item.status === 'success' ? 'status-ok' : 'status-fail'}">${item.status || ''}</td>
      <td>${renderLinks(item.referenced_documents)}</td>
      <td><code>${JSON.stringify(item.parameters || {})}</code></td>
    </tr>
  `).join('');
}

function renderSummaryChips(summary, containerId) {
  const el = document.getElementById(containerId);
  if (!el || !summary) { if (el) el.innerHTML = ''; return; }
  const chips = [];
  (summary.top_users || []).forEach(u => chips.push(`User: ${u.username} (${u.count})`));
  (summary.top_tools || []).forEach(t => chips.push(`Tool: ${t.tool} (${t.count})`));
  el.innerHTML = chips.map(c => `<span class="chip">${c}</span>`).join('');
}

async function apiGet(path, params = {}) {
  const qs = new URLSearchParams(params).toString();
  const url = qs ? `${path}?${qs}` : path;
  const headers = {};
  const token = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;
  const res = await fetch(url, fetchOptions({ headers }));
  const data = await res.json();
  if (res.status === 403 && data.message && data.message.includes('인증')) {
    window.location.href = '/admin/login?next=' + encodeURIComponent(window.location.pathname);
    throw new Error(data.message);
  }
  if (!res.ok || data.status === 'error') throw new Error(data.message || 'Request failed');
  return data;
}

function setActiveNav(page) {
  document.querySelectorAll('.nav a').forEach(a => {
    a.classList.toggle('active', a.dataset.page === page);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  loadSavedToken();
  const tokenInput = document.getElementById('token');
  if (tokenInput) tokenInput.addEventListener('change', () => {});
  if (document.getElementById('userBar')) ensureAuthenticated();
});
