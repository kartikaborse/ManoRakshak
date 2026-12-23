(function () {
  if (document.getElementById('mk-mobile-nav')) return;
  const path = window.location.pathname || '/';
  const isUserPage = !path.startsWith('/auth') && !path.startsWith('/admin');
  if (!isUserPage) return;

  const isActive = (p) => (p === '/' ? path === '/' : path.startsWith(p));

  const nav = document.createElement('nav');
  nav.id = 'mk-mobile-nav';
  nav.className = 'mk-mobile-nav';
  nav.setAttribute('aria-label', 'Mobile navigation');
  nav.innerHTML = `
    <a href="/" class="mk-mnav-item ${isActive('/') ? 'active' : ''}"><span class="mk-mnav-pip"></span>Home</a>
    <a href="/diary" class="mk-mnav-item ${isActive('/diary') ? 'active' : ''}"><span class="mk-mnav-pip"></span>Diary</a>
    <a href="/chatbot" class="mk-mnav-item ${isActive('/chatbot') ? 'active' : ''}"><span class="mk-mnav-pip"></span>Chat</a>
    <a href="/clinical" class="mk-mnav-item ${isActive('/clinical') ? 'active' : ''}"><span class="mk-mnav-pip"></span>Check-in</a>
    <button type="button" class="mk-mnav-item" id="mk-more-btn"><span class="mk-mnav-pip"></span>More</button>
  `;

  const backdrop = document.createElement('div');
  backdrop.className = 'mk-mobile-drawer-backdrop';
  backdrop.id = 'mk-mobile-drawer';
  backdrop.innerHTML = `
    <div class="mk-mobile-drawer" role="dialog" aria-label="More pages">
      <div class="mk-drawer-head">
        <h4>Explore ManoKart</h4>
        <button type="button" class="mk-drawer-close" id="mk-drawer-close" aria-label="Close">&times;</button>
      </div>
      <div class="mk-drawer-grid">
        <a href="/games" class="mk-drawer-link">Mindful Games<span>7 calming exercises</span></a>
        <a href="/music" class="mk-drawer-link">Mood Music<span>Curated soundscapes</span></a>
        <a href="/voice" class="mk-drawer-link">Voice Journal<span>Speak & reflect</span></a>
        <a href="/therapists" class="mk-drawer-link">Support & Help<span>Helplines & waitlist</span></a>
        <a href="/profile" class="mk-drawer-link">Your Profile<span>Stats & preferences</span></a>
        <a href="/privacy" class="mk-drawer-link">Privacy & Safety<span>Your data rights</span></a>
      </div>
      <button type="button" class="mk-drawer-logout" id="mk-mobile-logout">Sign Out</button>
    </div>
  `;

  document.body.appendChild(nav);
  document.body.appendChild(backdrop);

  const closeDrawer = () => backdrop.classList.remove('open');
  document.getElementById('mk-more-btn').addEventListener('click', () => backdrop.classList.add('open'));
  document.getElementById('mk-drawer-close').addEventListener('click', closeDrawer);
  backdrop.addEventListener('click', (e) => { if (e.target === backdrop) closeDrawer(); });
  document.getElementById('mk-mobile-logout').addEventListener('click', () => {
    fetch('/api/auth/logout', { method: 'POST' }).then(() => { window.location.href = '/auth'; });
  });
})();
