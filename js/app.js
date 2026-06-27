/* ==========================================
   Frontal Sinus Surgery - App JavaScript
   ========================================== */

// ===== Search Functionality =====
let allChaptersData = [];

async function loadSearchData() {
  try {
    const resp = await fetch('data/chapters.json');
    allChaptersData = await resp.json();
  } catch(e) {
    console.warn('Search data not available', e);
  }
}

function performSearch(query) {
  if (!query.trim() || !allChaptersData.length) {
    document.getElementById('searchResults').classList.remove('active');
    return;
  }

  const q = query.toLowerCase();
  const results = [];

  for (const ch of allChaptersData) {
    // Search in title
    if (ch.title.toLowerCase().includes(q)) {
      results.push({ num: ch.num, title: ch.title, text: ch.title, type: 'title' });
      if (results.length >= 20) break;
    }
    // Search in content (first 500 chars of each chapter)
    const contentText = ch.content.replace(/<[^>]+>/g, ' ').toLowerCase();
    const idx = contentText.indexOf(q);
    if (idx >= 0) {
      const start = Math.max(0, idx - 80);
      const end = Math.min(contentText.length, idx + 120);
      let snippet = contentText.substring(start, end);
      if (start > 0) snippet = '...' + snippet;
      if (end < contentText.length) snippet += '...';
      results.push({ num: ch.num, title: ch.title, text: snippet, type: 'content' });
    }
    if (results.length >= 20) break;
  }

  const container = document.getElementById('searchResults');
  if (!results.length) {
    container.innerHTML = '<div class="no-results">No results found for "' + query + '"</div>';
    container.classList.add('active');
    return;
  }

  container.innerHTML = results.map(r => {
    const chapterUrl = 'chapter-' + r.num + '.html';
    return '<a href="' + chapterUrl + '" class="result-item">' +
      '<div class="result-chapter">Chapter ' + r.num + ': ' + escapeHtml(r.title.substring(0, 60)) + '</div>' +
      '<div class="result-text">' + escapeHtml(r.text.substring(0, 150)) + '</div>' +
      '</a>';
  }).join('');
  container.classList.add('active');
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// ===== Sidebar Toggle (Mobile) =====
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sidebarOverlay').classList.toggle('active');
}

function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebarOverlay').classList.remove('active');
}

// ===== Back to Top =====
function initBackToTop() {
  const btn = document.getElementById('backToTop');
  if (!btn) return;
  window.addEventListener('scroll', () => {
    if (window.scrollY > 400) {
      btn.classList.add('visible');
    } else {
      btn.classList.remove('visible');
    }
  });
  btn.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
}

// ===== Reading Progress =====
function initReadingProgress() {
  const bar = document.getElementById('readingProgress');
  if (!bar) return;
  window.addEventListener('scroll', () => {
    const scrollTop = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
    bar.style.width = progress + '%';
  });
}

// ===== Auto-highlight Current Chapter =====
function highlightCurrentChapter() {
  const path = window.location.pathname;
  const match = path.match(/chapter-(\d+)/);
  if (match) {
    const num = match[1];
    document.querySelectorAll('.sidebar-nav a').forEach(a => {
      a.classList.toggle('active', a.getAttribute('data-ch') === num);
    });
  }
}

// ===== Initialize =====
document.addEventListener('DOMContentLoaded', function() {
  loadSearchData();
  initBackToTop();
  initReadingProgress();
  highlightCurrentChapter();

  // Search input handler
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    let searchTimer;
    searchInput.addEventListener('input', function() {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => performSearch(this.value), 300);
    });
    document.addEventListener('click', function(e) {
      if (!e.target.closest('.search-box') && !e.target.closest('.search-results')) {
        document.getElementById('searchResults').classList.remove('active');
      }
    });
  }

  // Sidebar overlay click
  document.getElementById('sidebarOverlay')?.addEventListener('click', closeSidebar);
});
