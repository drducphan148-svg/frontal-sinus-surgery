/* ===== Frontal Sinus Surgery — Site JS ===== */

// --- TOC toggle ---
document.addEventListener('DOMContentLoaded', function() {
  var tocHeader = document.querySelector('.toc-header');
  var tocBody = document.querySelector('.toc-body');
  var tocToggle = document.querySelector('.toc-toggle');

  if (tocHeader && tocBody) {
    // Start collapsed on mobile
    var isMobile = window.innerWidth < 700;
    if (isMobile) {
      tocBody.classList.add('closed');
      if (tocToggle) tocToggle.className = 'toc-toggle closed';
    }

    tocHeader.addEventListener('click', function() {
      var isOpen = !tocBody.classList.contains('closed');
      tocBody.classList.toggle('closed');
      if (tocToggle) {
        tocToggle.className = isOpen ? 'toc-toggle closed' : 'toc-toggle open';
      }
    });
  }

  // --- Back to top ---
  var backTop = document.getElementById('backTop');
  if (backTop) {
    window.addEventListener('scroll', function() {
      if (window.scrollY > 400) {
        backTop.classList.add('visible');
      } else {
        backTop.classList.remove('visible');
      }
    });
    backTop.addEventListener('click', function() {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
});

// ===== SEARCH =====
// Load chapters data
var chaptersData = [];

function loadSearchData() {
  if (chaptersData.length > 0) return Promise.resolve(chaptersData);
  return fetch('data/chapters.json')
    .then(function(r) { return r.json(); })
    .then(function(data) {
      chaptersData = data;
      return data;
    })
    .catch(function() {
      // Fallback: inline minimal data
      chaptersData = [];
    });
}

function openSearch() {
  loadSearchData().then(function() {
    document.getElementById('searchOverlay').classList.add('active');
    document.getElementById('searchPanel').classList.add('active');
    var input = document.getElementById('searchInputMain');
    input.value = '';
    input.focus();
    document.getElementById('searchResultsPanel').innerHTML =
      '<div class="search-empty">Start typing to search across all chapters...</div>';
  });
}

function closeSearch() {
  document.getElementById('searchOverlay').classList.remove('active');
  document.getElementById('searchPanel').classList.remove('active');
}

function performSearch() {
  var query = document.getElementById('searchInputMain').value.trim().toLowerCase();
  var resultsPanel = document.getElementById('searchResultsPanel');

  if (!query || query.length < 2) {
    resultsPanel.innerHTML = '<div class="search-empty">Type at least 2 characters to search...</div>';
    return;
  }

  var results = [];
  chaptersData.forEach(function(ch) {
    // Search in content for the query
    var content = (ch.content || '');
    var idx = content.toLowerCase().indexOf(query);
    if (idx === -1) return;

    // Get surrounding context
    var start = Math.max(0, idx - 60);
    var end = Math.min(content.length, idx + query.length + 120);
    var context = (start > 0 ? '...' : '') +
      content.substring(start, end).replace(/<[^>]+>/g, '') +
      (end < content.length ? '...' : '');

    // Check how many matches
    var count = (content.toLowerCase().match(new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g')) || []).length;

    results.push({
      num: ch.num,
      title: ch.title,
      context: context,
      count: count
    });
  });

  if (results.length === 0) {
    resultsPanel.innerHTML = '<div class="search-empty">No results found for "' + query + '"</div>';
    return;
  }

  // Limit to top 20 results
  results = results.slice(0, 20);

  var html = results.map(function(r) {
    return '<a href="chapter-' + r.num + '.html" class="search-result-item" onclick="closeSearch()">' +
      '<div class="sr-title">Ch ' + r.num + ': ' + escapeHtml(r.title.substring(0, 80)) +
      ' <span style="color:var(--text-muted);font-size:11px;">(' + r.count + ' matches)</span></div>' +
      '<div class="sr-context">' + escapeHtml(r.context.substring(0, 200)) + '</div>' +
      '</a>';
  }).join('');

  resultsPanel.innerHTML = html;
}

function escapeHtml(text) {
  var div = document.createElement('div');
  div.appendChild(document.createTextNode(text));
  return div.innerHTML;
}

// ===== LIGHTBOX =====
document.addEventListener('DOMContentLoaded', function() {
  // Create lightbox elements
  var lb = document.createElement('div');
  lb.className = 'lightbox';
  lb.id = 'lightbox';
  lb.innerHTML = '<img src="" alt=""><div class="lb-caption"></div>';
  document.body.appendChild(lb);
  
  var lbImg = lb.querySelector('img');
  var lbCap = lb.querySelector('.lb-caption');
  
  // Open lightbox on image link click
  document.addEventListener('click', function(e) {
    var link = e.target.closest('.fig-link');
    if (!link) return;
    e.preventDefault();
    lbImg.src = link.getAttribute('href');
    var label = link.getAttribute('data-label') || '';
    lbCap.textContent = label;
    lb.classList.add('active');
    document.body.style.overflow = 'hidden';
  });
  
  // Close on click outside image
  lb.addEventListener('click', function(e) {
    if (e.target === lb) {
      lb.classList.remove('active');
      document.body.style.overflow = '';
    }
  });
  
  // Close on Escape
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && lb.classList.contains('active')) {
      lb.classList.remove('active');
      document.body.style.overflow = '';
    }
  });
});

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
  // Ctrl+K or Cmd+K to open search
  if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
    e.preventDefault();
    openSearch();
  }
  // Escape to close search
  if (e.key === 'Escape') {
    var panel = document.getElementById('searchPanel');
    if (panel && panel.classList.contains('active')) {
      closeSearch();
    }
  }
});

// Search input real-time
document.addEventListener('DOMContentLoaded', function() {
  var input = document.getElementById('searchInputMain');
  if (input) {
    input.addEventListener('input', performSearch);
  }
  // Overlay click to close
  var overlay = document.getElementById('searchOverlay');
  if (overlay) {
    overlay.addEventListener('click', closeSearch);
  }
});
