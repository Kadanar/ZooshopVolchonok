/* =====================================================================
   Зоомагазин «Волчонок» — интерактивность сайта (контрольная, задание 3)
   ===================================================================== */
'use strict';

/* Безопасная работа с localStorage (может быть недоступен) */
const store = {
    get(key, fallback = null) {
        try {
            const v = localStorage.getItem(key);
            return v === null ? fallback : JSON.parse(v);
        } catch (e) { return fallback; }
    },
    set(key, value) {
        try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* игнорируем */ }
    },
};

/* ---------- п.1 Мобильное меню ---------- */
function initNav() {
    const btn = document.getElementById('nav-toggle');
    const menu = document.getElementById('nav-menu');
    if (!btn || !menu) return;
    btn.addEventListener('click', () => {
        const open = menu.classList.toggle('is-open');
        btn.setAttribute('aria-expanded', String(open));
    });
    // подсветка текущего пункта меню
    document.querySelectorAll('.main-nav a').forEach((a) => {
        if (a.pathname === location.pathname) a.setAttribute('aria-current', 'page');
    });
}

/* ---------- п.2 Ротация баннеров ---------- */
function initBanner() {
    const root = document.getElementById('banner');
    if (!root) return;
    const slides = [...root.querySelectorAll('.banner__slide')];
    const dots = [...root.querySelectorAll('.banner__dot')];
    const input = document.getElementById('banner-interval');   // есть только у администратора
    const state = document.getElementById('banner-state');
    let current = 0;
    let timer = null;
    let interval = store.get('bannerInterval', 5);

    if (input) input.value = interval;

    function show(index) {
        current = (index + slides.length) % slides.length;
        slides.forEach((s, i) => s.classList.toggle('is-active', i === current));
        dots.forEach((d, i) => d.classList.toggle('is-active', i === current));
    }
    function start() {
        stop();
        timer = setInterval(() => show(current + 1), interval * 1000);
        if (state) state.value = `ротация идёт (каждые ${interval} с)`;
    }
    function stop() {
        clearInterval(timer);
        timer = null;
        if (state) state.value = 'ротация остановлена (страница без фокуса)';
    }

    dots.forEach((d) => d.addEventListener('click', () => { show(+d.dataset.index); start(); }));

    if (input) {
        input.addEventListener('change', () => {
            const v = Number(input.value);
            if (!input.checkValidity() || !v) { input.reportValidity(); return; }
            interval = v;
            store.set('bannerInterval', v);
            start();
        });
    }

    // запуск и остановка по наличию фокуса страницы
    window.addEventListener('focus', start);
    window.addEventListener('blur', stop);
    document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
    if (document.hasFocus()) start(); else stop();
}

/* ---------- п.3 Анимация при прокрутке ---------- */
function initReveal() {
    const items = document.querySelectorAll('.reveal');
    if (!items.length) return;
    if (!('IntersectionObserver' in window)) {
        items.forEach((el) => el.classList.add('is-visible'));
        return;
    }
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            // элемент появляется при прокрутке вниз и прячется, когда уходит с экрана
            entry.target.classList.toggle('is-visible', entry.isIntersecting);
        });
    }, { threshold: 0.2 });
    items.forEach((el) => observer.observe(el));
}

/* ---------- п.4 Карточки с эффектом объёма ---------- */
function initTilt() {
    document.querySelectorAll('.tilt').forEach((card) => {
        card.addEventListener('mousemove', (e) => {
            const r = card.getBoundingClientRect();
            const x = (e.clientX - r.left) / r.width - 0.5;    // от -0.5 до 0.5
            const y = (e.clientY - r.top) / r.height - 0.5;
            card.classList.add('is-tilting');
            card.style.transform = `perspective(700px) rotateY(${x * 18}deg) rotateX(${-y * 18}deg) scale(1.04)`;
        });
        card.addEventListener('mouseleave', () => {
            card.classList.remove('is-tilting');
            card.style.transform = '';
        });
    });
}

/* ---------- п.5 Настройки отображения ---------- */
function initSettings() {
    const toggle = document.getElementById('settings-toggle');
    const panel = document.getElementById('settings-panel');
    if (!toggle || !panel) return;
    const defaults = { size: 16, color: '#24303d', bg: '#fbf8f1' };
    const saved = Object.assign({}, defaults, store.get('displaySettings', {}));

    function apply(s) {
        const root = document.documentElement;
        root.style.setProperty('--base-size', s.size + 'px');   // картинки заданы в px/% и не меняются
        root.style.setProperty('--ink', s.color);
        document.body.style.backgroundColor = s.bg;
    }
    apply(saved);

    toggle.addEventListener('change', () => {
        if (!toggle.checked) {           // при снятии флажка элементы формы удаляются
            panel.hidden = true;
            panel.replaceChildren();
            return;
        }
        // элементы формы генерируются при выборе флажка
        const form = document.createElement('form');
        form.className = 'settings-form';
        form.innerHTML = `
            <label>Размер шрифта: <input type="range" name="size" min="12" max="24" value="${saved.size}">
                <output name="sizeOut">${saved.size}px</output></label>
            <label>Цвет текста: <input type="color" name="color" value="${saved.color}"></label>
            <label>Цвет фона: <input type="color" name="bg" value="${saved.bg}"></label>
            <button type="button" class="btn btn--small" data-action="reset">Сбросить</button>`;
        form.addEventListener('input', () => {
            saved.size = Number(form.size.value);
            saved.color = form.color.value;
            saved.bg = form.bg.value;
            form.sizeOut.value = saved.size + 'px';
            apply(saved);
            store.set('displaySettings', saved);
        });
        form.querySelector("[data-action=reset]").addEventListener('click', () => {
            Object.assign(saved, defaults);
            form.size.value = saved.size; form.color.value = saved.color; form.bg.value = saved.bg;
            form.sizeOut.value = saved.size + 'px';
            apply(saved);
            store.set('displaySettings', saved);
        });
        panel.replaceChildren(form);
        panel.hidden = false;
    });
}

/* ---------- п.6 Промокоды в корзине ---------- */
function initPromo() {
    const dataEl = document.getElementById('promo-data');
    const input = document.getElementById('promo-input');
    if (!dataEl || !input) return;
    const promos = JSON.parse(dataEl.textContent);
    const totalEl = document.getElementById('cart-total');
    const total = parseFloat(totalEl.dataset.total);
    const result = document.getElementById('promo-result');
    const toPay = document.getElementById('promo-to-pay');

    function calc() {
        const code = input.value.trim().toUpperCase();
        const discount = promos[code] || 0;
        const sum = Math.round(total * (100 - discount)) / 100;
        toPay.textContent = sum.toFixed(2);
        if (!code) {
            result.textContent = '';
        } else if (discount) {
            result.textContent = `✔ Промокод ${code}: скидка ${discount}% (−${(total - sum).toFixed(2)} руб.)`;
            result.style.color = 'var(--green)';
        } else {
            result.textContent = `✖ Промокод «${code}» не найден или не действует`;
            result.style.color = 'var(--danger)';
        }
        return discount;
    }
    document.getElementById('promo-apply').addEventListener('click', calc);
    input.addEventListener('input', calc);
    document.getElementById('promo-form').addEventListener('submit', (e) => {
        if (input.value.trim() && !calc()) {
            e.preventDefault();
            input.focus();
        }
    });
}

/* Копирование промокода */
function initCopyCode() {
    document.querySelectorAll('.copy-code').forEach((btn) => {
        btn.addEventListener('click', async () => {
            try {
                await navigator.clipboard.writeText(btn.dataset.code);
                btn.textContent = 'Скопировано ✔';
            } catch (e) {
                btn.textContent = btn.dataset.code;
            }
        });
    });
}

/* ---------- п.7 Возраст (используется на регистрации и в лаборатории) ---------- */
// дни недели в винительном падеже: «родились в субботу»
const WEEKDAYS = ['воскресенье', 'понедельник', 'вторник', 'среду', 'четверг', 'пятницу', 'субботу'];

function calcAge(birth, today = new Date()) {
    let age = today.getFullYear() - birth.getFullYear();
    const m = today.getMonth() - birth.getMonth();
    if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) age--;
    return age;
}

function ageWord(n) {
    const a = n % 100, b = n % 10;
    if (a >= 11 && a <= 14) return 'лет';
    if (b === 1) return 'год';
    if (b >= 2 && b <= 4) return 'года';
    return 'лет';
}

/* Возвращает объект с результатом проверки даты рождения */
function checkBirthDate(value) {
    if (!value) return null;
    const birth = new Date(value + 'T00:00:00');
    const today = new Date();
    if (isNaN(birth) || birth > today) return { error: 'Дата рождения не может быть в будущем.' };
    const age = calcAge(birth, today);
    return { age, adult: age >= 18, weekday: WEEKDAYS[birth.getDay()] };
}

function initRegisterAge() {
    const form = document.getElementById('register-form');
    if (!form) return;
    const input = document.getElementById('r-birth');
    const out = document.getElementById('age-result');
    const consent = document.getElementById('parent-consent');
    const consentBox = document.getElementById('r-parent');
    input.max = new Date().toISOString().slice(0, 10);

    input.addEventListener('change', () => {
        const res = checkBirthDate(input.value);
        if (!res) return;
        if (res.error) { out.value = res.error; return; }
        if (res.adult) {
            out.value = `Вам ${res.age} ${ageWord(res.age)}. Вы родились ${res.weekday === 'вторник' ? 'во' : 'в'} ${res.weekday}.`;
            consent.hidden = true;
            consentBox.required = false;
        } else {
            out.value = `Вам ${res.age} ${ageWord(res.age)}.`;
            consent.hidden = false;
            consentBox.required = true;
            alert('Вам меньше 18 лет. Для использования сайта необходимо разрешение родителей.');
        }
    });
    form.addEventListener('submit', (e) => {
        const p1 = document.getElementById('r-pass1');
        const p2 = document.getElementById('r-pass2');
        p2.setCustomValidity(p1.value === p2.value ? '' : 'Пароли не совпадают');
        if (!form.checkValidity()) { e.preventDefault(); form.reportValidity(); }
    });
}

/* ---------- п.8 Обратный отсчёт на 1 час (сохраняется между обновлениями) ---------- */
function initCountdown() {
    const el = document.getElementById('countdown-value');
    if (!el) return;
    let deadline = store.get('countdownDeadline');
    if (!deadline || deadline < Date.now()) {
        deadline = Date.now() + 60 * 60 * 1000;   // через час от момента захода
        store.set('countdownDeadline', deadline);
    }
    const pad = (n) => String(n).padStart(2, '0');
    function tick() {
        const left = Math.max(0, deadline - Date.now());
        const h = Math.floor(left / 3600000);
        const m = Math.floor(left % 3600000 / 60000);
        const s = Math.floor(left % 60000 / 1000);
        el.textContent = `${pad(h)}:${pad(m)}:${pad(s)}`;
        el.dateTime = `PT${h}H${m}M${s}S`;
        if (left === 0) {
            clearInterval(id);
            el.parentElement.textContent = 'Время персональной скидки истекло.';
        }
    }
    const id = setInterval(tick, 1000);
    tick();
}

/* ---------- Отзывы: показать форму и счётчик символов ---------- */
function initReviews() {
    const btn = document.getElementById('review-open');
    const wrap = document.getElementById('review-form');
    if (btn && wrap) {
        const open = () => { wrap.hidden = false; wrap.querySelector('textarea').focus(); };
        btn.addEventListener('click', (e) => { e.preventDefault(); open(); });
        if (location.hash === '#review-form') open();
    }
    const text = document.getElementById('id_text');
    const counter = document.getElementById('text-counter');
    if (text && counter) {
        const update = () => { counter.textContent = text.value.length; };
        text.addEventListener('input', update);
        update();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initNav();
    initBanner();
    initReveal();
    initTilt();
    initSettings();
    initPromo();
    initCopyCode();
    initRegisterAge();
    initCountdown();
    initReviews();
});
