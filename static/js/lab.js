/* =====================================================================
   JS-лаборатория (контрольная, задание 3: пункты 7, 9, 10, 11)
   Использует функции checkBirthDate и ageWord из main.js
   ===================================================================== */
'use strict';

/* =================== п.7 Возраст и день недели =================== */
(function ageTask() {
    const form = document.getElementById('age-form');
    const input = document.getElementById('age-date');
    const out = document.getElementById('age-output');
    input.max = new Date().toISOString().slice(0, 10);

    form.addEventListener('submit', (e) => {
        e.preventDefault();
        const res = checkBirthDate(input.value);
        if (!res) return;
        if (res.error) { out.value = res.error; return; }
        if (res.adult) {
            out.value = `Вам ${res.age} ${ageWord(res.age)}. Дата рождения пришлась на ${res.weekday}.`;
        } else {
            out.value = `Вам ${res.age} ${ageWord(res.age)} — нужно разрешение родителей.`;
            alert('Вы несовершеннолетний. Для использования сайта необходимо разрешение родителей.');
        }
    });
})();

/* =================== п.9 Квадратная таблица =================== */
(function matrixTask() {
    const wrap = document.getElementById('matrix-wrap');
    const msg = document.getElementById('matrix-msg');
    const sizeInput = document.getElementById('matrix-size');
    const limitInput = document.getElementById('matrix-limit');
    let data = [];       // значения
    let selected = [];   // выделение (true/false)

    const rnd = () => Math.floor(Math.random() * 100) + 1;

    function generate(n) {
        data = Array.from({ length: n }, () => Array.from({ length: n }, rnd));
        selected = Array.from({ length: n }, () => Array(n).fill(false));
        render();
    }

    function render() {
        const table = document.createElement('table');
        table.className = 'matrix';
        const tbody = table.createTBody();
        data.forEach((row, i) => {
            const tr = tbody.insertRow();
            row.forEach((value, j) => {
                const td = tr.insertCell();
                td.textContent = value;
                td.dataset.row = i;
                td.dataset.col = j;
                if (selected[i][j]) td.classList.add(value % 2 === 0 ? 'is-even' : 'is-odd');
            });
        });
        wrap.replaceChildren(table);
    }

    // проверка ограничений: не более n в ряду/столбце и нельзя выделить соседей слева и справа
    function canSelect(i, j) {
        const limit = Number(limitInput.value) || 1;
        if (selected[i][j - 1] || selected[i][j + 1]) {
            return 'Нельзя выделить ячейку рядом с уже выделенной (слева или справа).';
        }
        const inRow = selected[i].filter(Boolean).length;
        const inCol = selected.filter((r) => r[j]).length;
        if (inRow >= limit) return `В этом ряду уже выделено максимальное число ячеек (${limit}).`;
        if (inCol >= limit) return `В этом столбце уже выделено максимальное число ячеек (${limit}).`;
        return '';
    }

    wrap.addEventListener('click', (e) => {
        const td = e.target.closest('td');
        if (!td) return;
        const i = +td.dataset.row, j = +td.dataset.col;
        if (selected[i][j]) {
            selected[i][j] = false;
            msg.value = '';
        } else {
            const error = canSelect(i, j);
            if (error) { msg.value = error; return; }
            selected[i][j] = true;
            msg.value = `Выделена ячейка [${i + 1}; ${j + 1}] = ${data[i][j]} (${data[i][j] % 2 === 0 ? 'чётное' : 'нечётное'})`;
        }
        render();
    });

    const transpose = (m) => m[0].map((_, j) => m.map((row) => row[j]));

    document.getElementById('matrix-transpose').addEventListener('click', () => {
        if (!data.length) return;
        data = transpose(data);
        selected = transpose(selected);
        msg.value = 'Таблица транспонирована.';
        render();
    });
    document.getElementById('matrix-add-row').addEventListener('click', () => {
        const cols = data[0] ? data[0].length : 1;
        data.push(Array.from({ length: cols }, rnd));
        selected.push(Array(cols).fill(false));
        render();
    });
    document.getElementById('matrix-add-col').addEventListener('click', () => {
        if (!data.length) { data = [[]]; selected = [[]]; }
        data.forEach((row) => row.push(rnd()));
        selected.forEach((row) => row.push(false));
        render();
    });
    document.getElementById('matrix-form').addEventListener('submit', (e) => {
        e.preventDefault();
        generate(Number(sizeInput.value));
        msg.value = '';
    });
    generate(Number(sizeInput.value));
})();

/* =================== п.10 Классы и наследование =================== */

/* Декоратор: журналирует вызов функции, аргументы и результат */
function logged(fn, log) {
    return function (...args) {
        const result = fn.apply(this, args);
        log(`[декоратор] ${fn.name}(${args.join(', ')}) → ${result}`);
        return result;
    };
}

/* ----- Вариант 1: функциональный стиль, прототипное наследование ----- */
function ProductProto(name, price) {
    this._name = name;
    this._price = price;
}
Object.defineProperties(ProductProto.prototype, {
    name: {                                           // геттер и сеттер
        get() { return this._name; },
        set(v) { if (!String(v).trim()) throw new Error('Название не может быть пустым'); this._name = String(v).trim(); },
    },
    price: {
        get() { return this._price; },
        set(v) { if (!(v >= 0)) throw new Error('Цена должна быть неотрицательной'); this._price = +v; },
    },
});
ProductProto.prototype.applyDiscount = function applyDiscount(percent) {
    return +(this._price * (100 - percent) / 100).toFixed(2);
};
ProductProto.prototype.getInfo = function () {
    return `Товар «${this.name}», цена ${this.price.toFixed(2)} руб.`;
};

function PetFoodProto(name, price, weight, animal) {
    ProductProto.call(this, name, price);            // вызов конструктора родителя
    this._weight = weight;
    this.animal = animal;
}
PetFoodProto.prototype = Object.create(ProductProto.prototype);
PetFoodProto.prototype.constructor = PetFoodProto;
Object.defineProperty(PetFoodProto.prototype, 'weight', {
    get() { return this._weight; },
    set(v) { if (!(v > 0)) throw new Error('Вес должен быть больше нуля'); this._weight = +v; },
});
PetFoodProto.prototype.pricePerKg = function () {
    return +(this.price / this.weight).toFixed(2);
};
PetFoodProto.prototype.portions = function (gramsPerDay) {
    return Math.floor(this.weight * 1000 / gramsPerDay);
};
PetFoodProto.prototype.getInfo = function () {          // переопределение метода
    return ProductProto.prototype.getInfo.call(this) + `, корм для ${this.animal}, ${this.weight} кг`;
};

/* ----- Вариант 2: конструкция class / extends ----- */
class Product {
    #name;
    #price;

    constructor(name, price) {
        this.name = name;
        this.price = price;
    }
    get name() { return this.#name; }
    set name(v) {
        if (!String(v).trim()) throw new Error('Название не может быть пустым');
        this.#name = String(v).trim();
    }
    get price() { return this.#price; }
    set price(v) {
        if (!(v >= 0)) throw new Error('Цена должна быть неотрицательной');
        this.#price = +v;
    }
    applyDiscount(percent) {
        return +(this.#price * (100 - percent) / 100).toFixed(2);
    }
    getInfo() {
        return `Товар «${this.name}», цена ${this.price.toFixed(2)} руб.`;
    }
}

class PetFood extends Product {
    #weight;

    constructor(name, price, weight, animal) {
        super(name, price);
        this.weight = weight;
        this.animal = animal;
    }
    get weight() { return this.#weight; }
    set weight(v) {
        if (!(v > 0)) throw new Error('Вес должен быть больше нуля');
        this.#weight = +v;
    }
    pricePerKg() { return +(this.price / this.weight).toFixed(2); }
    portions(gramsPerDay) { return Math.floor(this.weight * 1000 / gramsPerDay); }
    getInfo() { return `${super.getInfo()}, корм для ${this.animal}, ${this.weight} кг`; }
}

(function classTask() {
    const form = document.getElementById('class-form');
    const logEl = document.getElementById('class-log');
    const lines = [];
    const log = (s) => { lines.push(s); logEl.textContent = lines.join('\n'); };

    form.addEventListener('submit', (e) => {
        e.preventDefault();
        lines.length = 0;
        const mode = document.getElementById('cl-mode').value;
        const Ctor = mode === 'class' ? PetFood : PetFoodProto;
        const Base = mode === 'class' ? Product : ProductProto;
        try {
            const food = new Ctor(
                document.getElementById('cl-name').value,
                Number(document.getElementById('cl-price').value),
                Number(document.getElementById('cl-weight').value),
                document.getElementById('cl-animal').value,
            );
            log(`Реализация: ${mode === 'class' ? 'class / extends' : 'прототипы (Object.create)'}`);
            log(`instanceof PetFood: ${food instanceof Ctor}, instanceof Product: ${food instanceof Base}`);
            log('1) getInfo(): ' + food.getInfo());
            log('2) pricePerKg(): ' + food.pricePerKg() + ' руб./кг');
            log('3) portions(150): ' + food.portions(150) + ' порций по 150 г');
            // декоратор для метода applyDiscount
            food.applyDiscount = logged(food.applyDiscount, log);
            log('4) applyDiscount(20) с декоратором:');
            food.applyDiscount(20);
            log('5) сеттер price = 39.9 → геттер: ' + ((food.price = 39.9), food.price));
            log('   сеттер weight = 2.5 → геттер: ' + ((food.weight = 2.5), food.weight));
            try { food.price = -5; } catch (err) { log('   сеттер price = -5 → ошибка: ' + err.message); }
            log('Базовый класс: ' + new Base('Ошейник', 15).getInfo());
        } catch (err) {
            log('Ошибка: ' + err.message);
        }
    });
    form.requestSubmit();
})();

/* =================== п.11 Вариант 4: экспорт товаров =================== */
(function exportTask() {
    // ассоциативный массив: ключ — номер записи, значение — сведения о поставке
    const exportsData = {
        1: { product: 'Корм для собак', country: 'Россия', volume: 1200 },
        2: { product: 'Корм для кошек', country: 'Казахстан', volume: 800 },
        3: { product: 'Корм для собак', country: 'Польша', volume: 450 },
        4: { product: 'Ошейник', country: 'Литва', volume: 300 },
        5: { product: 'Корм для собак', country: 'Россия', volume: 700 },
        6: { product: 'Игрушка-мяч', country: 'Армения', volume: 150 },
        7: { product: 'Корм для кошек', country: 'Россия', volume: 950 },
        8: { product: 'Ошейник', country: 'Латвия', volume: 220 },
    };
    let nextId = 9;

    const tbody = document.querySelector('#export-table tbody');
    const datalist = document.getElementById('ex-products');
    const result = document.getElementById('export-result');

    function render() {
        tbody.replaceChildren();
        for (const [id, rec] of Object.entries(exportsData)) {
            const tr = tbody.insertRow();
            [id, rec.product, rec.country, rec.volume].forEach((v) => { tr.insertCell().textContent = v; });
        }
        const names = new Set(Object.values(exportsData).map((r) => r.product));
        datalist.replaceChildren(...[...names].map((n) => new Option(n)));
    }

    // Поиск стран и общего объёма экспорта для товара
    function findExport(productName) {
        const key = productName.trim().toLowerCase();
        const byCountry = {};           // ассоциативный массив: страна → объём
        let total = 0;
        for (const rec of Object.values(exportsData)) {
            if (rec.product.toLowerCase() === key) {
                byCountry[rec.country] = (byCountry[rec.country] || 0) + rec.volume;
                total += rec.volume;
            }
        }
        return { byCountry, total };
    }

    document.getElementById('export-add').addEventListener('submit', (e) => {
        e.preventDefault();
        const product = document.getElementById('ex-product').value.trim();
        const country = document.getElementById('ex-country').value.trim();
        const volume = parseInt(document.getElementById('ex-volume').value, 10);
        if (!product || !country || !(volume > 0)) return;
        exportsData[nextId++] = { product, country, volume };
        e.target.reset();
        render();
    });

    document.getElementById('export-search').addEventListener('submit', (e) => {
        e.preventDefault();
        const name = document.getElementById('ex-query').value;
        const { byCountry, total } = findExport(name);
        const countries = Object.entries(byCountry);
        if (!countries.length) {
            result.value = `Товар «${name}» не экспортируется.`;
            return;
        }
        result.value = `Товар «${name}» экспортируется в: `
            + countries.map(([c, v]) => `${c} (${v} шт.)`).join(', ')
            + `. Общий объём экспорта: ${total} шт.`;
    });

    render();
})();
