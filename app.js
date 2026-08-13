const STAGES = ['Новый лид', 'Квалифицирован', 'Назначена консультация', 'Отказ'];

async function loadLeads() {
    try {
        const res = await fetch('/api/leads');
        if (!res.ok) {
            throw new Error('HTTP ' + res.status);
        }
        return await res.json();
    } catch (e) {
        console.error('Ошибка загрузки лидов:', e);
        return [];
    }
}

async function saveLead(data) {
    const res = await fetch('/api/leads', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok) {
        throw new Error(json.errors?.join(' ') || 'Ошибка ' + res.status);
    }
    return json;
}

async function updateStage(id, stage) {
    const res = await fetch('/api/leads/' + id + '/stage', {
        method: 'PATCH',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({stage: stage})
    });
    if (!res.ok) {
        throw new Error('Не удалось изменить этап');
    }
}

function showError(msg) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = msg;
    errorDiv.style.display = 'block';
    setTimeout(() => errorDiv.style.display = 'none', 4000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function renderLeads(leads) {
    const list = document.getElementById('leadsList');
    const count = document.getElementById('count');
    count.textContent = leads.length;

    if (leads.length === 0) {
        list.innerHTML = '<div class="empty">Нет лидов</div>';
        return;
    }

    list.innerHTML = leads.map(lead => `
        <div class="lead-card" data-id="${lead.id}">
            <div class="lead-info">
                <h3>${escapeHtml(lead.name)}</h3>
                <p>📞 ${escapeHtml(lead.phone)}</p>
                <p>
                    <span class="badge ${lead.source === 'Тёплый' ? 'badge-warm' : 'badge-cold'}">
                        ${escapeHtml(lead.source)}
                    </span>
                    <span>${escapeHtml(lead.owner)}</span>
                    ${lead.tzRequested ? '<span class="badge badge-tz">ТЗ запрошено</span>' : ''}
                </p>
            </div>
            <select class="stage-select" onchange="changeStage('${lead.id}', this.value)">
                ${STAGES.map(s => `<option value="${s}" ${s === lead.stage ? 'selected' : ''}>${s}</option>`).join('')}
            </select>
        </div>
    `).join('');
}

async function changeStage(id, stage) {
    try {
        await updateStage(id, stage);
    } catch (e) {
        showError(e.message);
        // Возвращаем старое значение
        const leads = await loadLeads();
        renderLeads(leads);
    }
}

document.getElementById('leadForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const data = {
        name: document.getElementById('name').value.trim(),
        phone: document.getElementById('phone').value.trim(),
        source: document.getElementById('source').value,
        owner: document.getElementById('owner').value,
        stage: document.getElementById('stage').value,
        tzRequested: document.getElementById('tzRequested').checked
    };

    if (!data.name || !data.phone) {
        showError('Заполните имя и телефон');
        return;
    }

    try {
        await saveLead(data);
        e.target.reset();
        const leads = await loadLeads();
        renderLeads(leads);
    } catch (err) {
        showError(err.message);
    }
});

loadLeads().then(renderLeads);