const programsUrl = '/api/programs';
const searchUrl = '/api/search';
const chatUrl = '/api/chat';
const notificationsUrl = '/api/admin/notifications';

const programCards = document.getElementById('programCards');
const calendarCards = document.getElementById('calendarCards');
const favoriteList = document.getElementById('favoriteList');
const favCount = document.getElementById('favCount');
const notificationList = document.getElementById('notificationList');
const notificationCount = document.getElementById('notificationCount');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const chatFrame = document.getElementById('chatFrame');
const chatInput = document.getElementById('chatInput');
const sendChat = document.getElementById('sendChat');
const themeToggle = document.getElementById('themeToggle');
const adminForm = document.getElementById('adminForm');
const adminReset = document.getElementById('adminReset');

const favoritesKey = 'infobotFavorites';
let favorites = JSON.parse(localStorage.getItem(favoritesKey) || '[]');
let currentPrograms = [];

function scrollToSection(id) {
    document.getElementById(id).scrollIntoView({ behavior: 'smooth', block: 'start' });
}

async function fetchPrograms(query = '') {
    const url = query ? `${searchUrl}?q=${encodeURIComponent(query)}` : programsUrl;
    const response = await fetch(url);
    const programs = await response.json();
    currentPrograms = programs;
    renderPrograms(programs);
    renderCalendar(programs);
}

async function fetchNotifications() {
    const response = await fetch(notificationsUrl);
    const notifications = await response.json();
    notificationList.innerHTML = notifications.map(n => `
        <div class="notification-item">
            <strong>${n.message}</strong>
            <div>${n.timestamp}</div>
        </div>
    `).join('');
    notificationCount.textContent = `${notifications.length} nuevas`;
}

function renderPrograms(programs) {
    if (!programs.length) {
        programCards.innerHTML = '<p class="empty-state">No se encontraron programas con esa búsqueda.</p>';
        return;
    }
    programCards.innerHTML = programs.map(program => `
        <article class="program-card">
            <div class="tag">${program.category}</div>
            <h3>${program.title}</h3>
            <div class="meta"><span>${program.schedule}</span><span>${program.location}</span></div>
            <p>${program.description}</p>
            <div class="program-actions">
                <button class="save-btn" onclick="toggleFavorite(${program.id})">${favorites.includes(program.id) ? 'Guardado' : 'Favorito'}</button>
                <button class="details-btn" onclick="showProgramDetails(${program.id})">Detalles</button>
            </div>
        </article>
    `).join('');
}

function renderCalendar(programs) {
    const events = programs.slice(0, 6).map((program, index) => ({
        title: program.title,
        date: program.schedule,
        category: program.category,
        id: program.id,
        highlight: index % 2 === 0,
    }));
    calendarCards.innerHTML = events.map(event => `
        <article class="calendar-card">
            <h4>${event.title}</h4>
            <p>${event.category}</p>
            <div class="tag">${event.date}</div>
        </article>
    `).join('');
}

function renderFavorites() {
    const favoritePrograms = currentPrograms.filter(program => favorites.includes(program.id));
    favCount.textContent = favoritePrograms.length;
    if (!favoritePrograms.length) {
        favoriteList.innerHTML = '<p class="empty-state">Aún no tienes programas guardados. Usa el botón Favorito para agregar uno.</p>';
        return;
    }
    favoriteList.innerHTML = favoritePrograms.map(program => `
        <div class="favorite-item">
            <div>
                <strong>${program.title}</strong>
                <div>${program.category}</div>
            </div>
            <button onclick="toggleFavorite(${program.id})">Quitar</button>
        </div>
    `).join('');
}

function toggleFavorite(id) {
    const index = favorites.indexOf(id);
    if (index >= 0) {
        favorites.splice(index, 1);
    } else {
        favorites.push(id);
    }
    localStorage.setItem(favoritesKey, JSON.stringify(favorites));
    renderPrograms(currentPrograms);
    renderFavorites();
}

function showProgramDetails(id) {
    const program = currentPrograms.find(item => item.id === id);
    if (!program) return;
    chatFrame.innerHTML += `
        <div class="message user-message">Muéstrame detalles de ${program.title}</div>
        <div class="message bot-message">${program.title} - ${program.description} Horario: ${program.schedule}. Ubicación: ${program.location}. Beneficios: ${program.benefits}.</div>
    `;
    chatFrame.scrollTop = chatFrame.scrollHeight;
}

async function sendChatMessage() {
    const text = chatInput.value.trim();
    if (!text) return;
    chatFrame.innerHTML += `<div class="message user-message">${text}</div>`;
    chatInput.value = '';
    chatFrame.scrollTop = chatFrame.scrollHeight;
    const response = await fetch(chatUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
    });
    const result = await response.json();
    chatFrame.innerHTML += `<div class="message bot-message">${result.reply}</div>`;
    chatFrame.scrollTop = chatFrame.scrollHeight;
}

function toggleTheme() {
    document.body.classList.toggle('dark');
    const activeTheme = document.body.classList.contains('dark') ? 'Oscuro' : 'Claro';
    themeToggle.textContent = `Modo ${activeTheme}`;
    localStorage.setItem('infobotTheme', activeTheme);
}

function loadTheme() {
    const saved = localStorage.getItem('infobotTheme');
    if (saved === 'Oscuro') {
        document.body.classList.add('dark');
        themeToggle.textContent = 'Modo Claro';
    }
}

async function initAdmin() {
    adminForm.addEventListener('submit', async event => {
        event.preventDefault();
        const payload = {
            title: document.getElementById('adminTitle').value,
            category: document.getElementById('adminCategory').value,
            schedule: document.getElementById('adminSchedule').value,
            location: document.getElementById('adminLocation').value,
            description: document.getElementById('adminDescription').value,
            benefits: document.getElementById('adminBenefits').value,
        };
        const response = await fetch('/api/admin/programs', {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
        });
        if (response.ok) {
            await fetchPrograms();
            adminForm.reset();
            alert('Programa agregado con éxito');
        }
    });
    adminReset.addEventListener('click', () => adminForm.reset());
}

searchBtn.addEventListener('click', () => fetchPrograms(searchInput.value));
searchInput.addEventListener('keyup', e => { if (e.key === 'Enter') fetchPrograms(searchInput.value); });
sendChat.addEventListener('click', sendChatMessage);
chatInput.addEventListener('keydown', e => { if (e.key === 'Enter') sendChatMessage(); });
themeToggle.addEventListener('click', toggleTheme);

window.addEventListener('DOMContentLoaded', async () => {
    loadTheme();
    await fetchPrograms();
    await fetchNotifications();
    renderFavorites();
    initAdmin();
});

window.scrollToSection = scrollToSection;
window.toggleFavorite = toggleFavorite;
window.showProgramDetails = showProgramDetails;