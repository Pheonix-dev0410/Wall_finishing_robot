const API_URL = 'http://localhost:8000';

const canvas = document.getElementById('wallCanvas');
const ctx = canvas.getContext('2d');

let currentPath = [];
let currentObstacles = [];
let wallWidth = 5;
let wallHeight = 5;
let scale = 80;
let animationIndex = 0;
let isPlaying = false;
let animationId = null;

function init() {
    document.getElementById('addObstacleBtn').addEventListener('click', addObstacle);
    document.getElementById('generateBtn').addEventListener('click', generate);
    document.getElementById('playBtn').addEventListener('click', togglePlay);
    document.getElementById('resetBtn').addEventListener('click', reset);
    addObstacle(null, 2, 2, 0.25, 0.25);
    loadHistory();
}

function addObstacle(e, x = 1, y = 1, w = 0.5, h = 0.5) {
    const list = document.getElementById('obstaclesList');
    const div = document.createElement('div');
    div.className = 'obstacle-item';
    div.innerHTML = `
        <span class="remove-obs">×</span>
        <div class="input-row">
            <div class="input-wrapper"><label>X</label><input type="number" class="obs-x" value="${x}" step="0.1"></div>
            <div class="input-wrapper"><label>Y</label><input type="number" class="obs-y" value="${y}" step="0.1"></div>
        </div>
        <div class="input-row" style="margin-top:0.5rem">
            <div class="input-wrapper"><label>W</label><input type="number" class="obs-w" value="${w}" step="0.1"></div>
            <div class="input-wrapper"><label>H</label><input type="number" class="obs-h" value="${h}" step="0.1"></div>
        </div>
    `;
    div.querySelector('.remove-obs').onclick = () => div.remove();
    list.appendChild(div);
}

function getObstacles() {
    return [...document.querySelectorAll('.obstacle-item')].map(el => ({
        x: +el.querySelector('.obs-x').value,
        y: +el.querySelector('.obs-y').value,
        w: +el.querySelector('.obs-w').value,
        h: +el.querySelector('.obs-h').value
    }));
}

async function generate() {
    wallWidth = +document.getElementById('wallWidth').value;
    wallHeight = +document.getElementById('wallHeight').value;
    currentObstacles = getObstacles();

    document.getElementById('statusText').textContent = 'Generating...';

    try {
        const res = await fetch(`${API_URL}/plan`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ width: wallWidth, height: wallHeight, obstacles: currentObstacles })
        });
        const data = await res.json();
        currentPath = data.path;

        scale = Math.min(600 / wallWidth, 450 / wallHeight);
        canvas.width = wallWidth * scale;
        canvas.height = wallHeight * scale;

        draw();

        document.getElementById('playBtn').disabled = false;
        document.getElementById('resetBtn').disabled = false;
        document.getElementById('statusText').textContent = currentPath.length + ' pts';
        animationIndex = 0;
        loadHistory();
    } catch (e) {
        console.error(e);
        document.getElementById('statusText').textContent = 'Error';
    }
}

function draw() {
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = '#1a1a1a';
    ctx.lineWidth = 1;
    for (let x = 0; x <= wallWidth; x += 0.5) {
        ctx.beginPath();
        ctx.moveTo(x * scale, 0);
        ctx.lineTo(x * scale, canvas.height);
        ctx.stroke();
    }
    for (let y = 0; y <= wallHeight; y += 0.5) {
        ctx.beginPath();
        ctx.moveTo(0, canvas.height - y * scale);
        ctx.lineTo(canvas.width, canvas.height - y * scale);
        ctx.stroke();
    }

    if (currentPath.length >= 2) {
        ctx.strokeStyle = '#3b82f6';
        ctx.lineWidth = 2;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.beginPath();

        let p = currentPath[0];
        ctx.moveTo(p[0] * scale, canvas.height - p[1] * scale);

        for (let i = 1; i < currentPath.length; i++) {
            p = currentPath[i];
            ctx.lineTo(p[0] * scale, canvas.height - p[1] * scale);
        }
        ctx.stroke();
    }

    ctx.fillStyle = '#dc2626';
    currentObstacles.forEach(o => {
        ctx.fillRect(o.x * scale, canvas.height - (o.y + o.h) * scale, o.w * scale, o.h * scale);
    });

    ctx.strokeStyle = '#333';
    ctx.lineWidth = 2;
    ctx.strokeRect(0, 0, canvas.width, canvas.height);
}

function animateStep() {
    if (!isPlaying || animationIndex >= currentPath.length - 1) {
        isPlaying = false;
        document.getElementById('playBtn').textContent = '▶ Play';
        document.getElementById('statusText').textContent = 'Done';
        return;
    }

    animationIndex++;

    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = '#1a1a1a';
    ctx.lineWidth = 1;
    for (let x = 0; x <= wallWidth; x += 0.5) {
        ctx.beginPath();
        ctx.moveTo(x * scale, 0);
        ctx.lineTo(x * scale, canvas.height);
        ctx.stroke();
    }
    for (let y = 0; y <= wallHeight; y += 0.5) {
        ctx.beginPath();
        ctx.moveTo(0, canvas.height - y * scale);
        ctx.lineTo(canvas.width, canvas.height - y * scale);
        ctx.stroke();
    }

    ctx.strokeStyle = '#3b82f6';
    ctx.lineWidth = 2;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    let p = currentPath[0];
    ctx.moveTo(p[0] * scale, canvas.height - p[1] * scale);
    for (let i = 1; i <= animationIndex; i++) {
        p = currentPath[i];
        ctx.lineTo(p[0] * scale, canvas.height - p[1] * scale);
    }
    ctx.stroke();

    ctx.fillStyle = '#dc2626';
    currentObstacles.forEach(o => {
        ctx.fillRect(o.x * scale, canvas.height - (o.y + o.h) * scale, o.w * scale, o.h * scale);
    });

    p = currentPath[animationIndex];
    ctx.beginPath();
    ctx.fillStyle = '#fff';
    ctx.arc(p[0] * scale, canvas.height - p[1] * scale, 4, 0, Math.PI * 2);
    ctx.fill();

    animationId = requestAnimationFrame(animateStep);
}

function togglePlay() {
    if (isPlaying) {
        isPlaying = false;
        cancelAnimationFrame(animationId);
        document.getElementById('playBtn').textContent = '▶ Play';
    } else {
        if (animationIndex >= currentPath.length - 1) animationIndex = 0;
        isPlaying = true;
        document.getElementById('playBtn').textContent = '⏸ Pause';
        animateStep();
    }
}

function reset() {
    isPlaying = false;
    cancelAnimationFrame(animationId);
    animationIndex = 0;
    document.getElementById('playBtn').textContent = '▶ Play';
    draw();
}

async function loadHistory() {
    try {
        const res = await fetch(`${API_URL}/trajectories`);
        const data = await res.json();
        const list = document.getElementById('historyList');
        list.innerHTML = '';
        data.forEach(item => {
            const li = document.createElement('li');
            li.textContent = `#${item.id} · ${new Date(item.created_at).toLocaleString()}`;
            li.onclick = () => loadPlan(item);
            list.appendChild(li);
        });
    } catch (e) { }
}

function loadPlan(plan) {
    document.getElementById('wallWidth').value = plan.width;
    document.getElementById('wallHeight').value = plan.height;
    wallWidth = plan.width;
    wallHeight = plan.height;

    document.getElementById('obstaclesList').innerHTML = '';
    plan.obstacles.forEach(o => addObstacle(null, o.x, o.y, o.w, o.h));

    currentPath = plan.path;
    currentObstacles = plan.obstacles;

    scale = Math.min(600 / wallWidth, 450 / wallHeight);
    canvas.width = wallWidth * scale;
    canvas.height = wallHeight * scale;

    animationIndex = 0;
    document.getElementById('playBtn').disabled = false;
    document.getElementById('resetBtn').disabled = false;
    document.getElementById('statusText').textContent = `Plan #${plan.id}`;
    draw();
}

init();
