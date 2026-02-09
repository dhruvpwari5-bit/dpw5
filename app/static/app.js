const navItems = document.querySelectorAll('.nav-item');
const views = document.querySelectorAll('.view');

navItems.forEach((item) => {
  item.addEventListener('click', () => {
    navItems.forEach((btn) => btn.classList.remove('active'));
    item.classList.add('active');
    const target = item.dataset.view;
    views.forEach((view) => {
      view.classList.toggle('active', view.id === target);
    });
  });
});

const leaderboardData = [
  { pos: 1, kart: '07', driver: 'L. Navarro', laps: 18, best: '53.902', gap: '—' },
  { pos: 2, kart: '22', driver: 'S. Patel', laps: 18, best: '54.103', gap: '+1.2' },
  { pos: 3, kart: '11', driver: 'M. Rossi', laps: 17, best: '54.221', gap: '+1 lap' },
];

const leaderboardBody = document.getElementById('leaderboard-body');
leaderboardData.forEach((row) => {
  const tr = document.createElement('tr');
  tr.innerHTML = `
    <td>${row.pos}</td>
    <td>${row.kart}</td>
    <td>${row.driver}</td>
    <td>${row.laps}</td>
    <td>${row.best}</td>
    <td>${row.gap}</td>
  `;
  leaderboardBody.appendChild(tr);
});

const liveGaps = document.getElementById('live-gaps');
['Kart 07 +0.0s', 'Kart 22 +1.2s', 'Kart 11 +1 lap'].forEach((gap) => {
  const li = document.createElement('li');
  li.innerHTML = `<span>${gap}</span><span class="badge">LIVE</span>`;
  liveGaps.appendChild(li);
});

const aiQueue = document.getElementById('ai-queue');
['Kart 11 • 0.61 confidence', 'Kart 22 • duplicate'].forEach((item) => {
  const li = document.createElement('li');
  li.innerHTML = `<span>${item}</span><button class="primary">Confirm</button>`;
  aiQueue.appendChild(li);
});

const sessionList = document.getElementById('session-list');
['Qualifying • 16:30', 'Race 1 • 17:15', 'Final • 18:00'].forEach((session) => {
  const li = document.createElement('li');
  li.textContent = session;
  sessionList.appendChild(li);
});

const penaltyList = document.getElementById('penalty-list');
['Kart 11 • Jump start • +5s', 'Kart 22 • Track limits • Warning'].forEach((penalty) => {
  const li = document.createElement('li');
  li.textContent = penalty;
  penaltyList.appendChild(li);
});

const auditList = document.getElementById('audit-list');
['16:04 • Organiser issued penalty to Kart 11', '15:59 • Race session started'].forEach((log) => {
  const li = document.createElement('li');
  li.textContent = log;
  auditList.appendChild(li);
});
