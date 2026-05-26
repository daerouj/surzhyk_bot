<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Суржикобот — корекція суржику</title>
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@400;600;700&family=Manrope:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #0f0f0f;
    --bg2: #1a1a1a;
    --bg3: #242424;
    --border: #2e2e2e;
    --accent: #c8f549;
    --accent2: #a8d93a;
    --text: #f0ede6;
    --text2: #9a9790;
    --text3: #6b6864;
    --red: #ff5252;
    --green: #c8f549;
    --badge: #1e2a00;
    --badge-text: #c8f549;
    --radius: 12px;
    --radius-sm: 8px;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Manrope', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  /* HEADER */
  header {
    padding: 1.25rem 2rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    background: var(--bg);
    z-index: 10;
  }
  .logo {
    font-family: 'Unbounded', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: -0.02em;
  }
  .logo span { color: var(--text); }

  .mode-pills {
    display: flex;
    gap: 6px;
  }
  .pill {
    font-size: 12px;
    font-weight: 600;
    padding: 6px 14px;
    border-radius: 99px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text2);
    cursor: pointer;
    transition: all 0.15s;
    font-family: 'Manrope', sans-serif;
  }
  .pill:hover { border-color: var(--accent); color: var(--accent); }
  .pill.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #0f0f0f;
  }

  /* MAIN */
  main {
    flex: 1;
    display: flex;
    flex-direction: column;
    max-width: 860px;
    width: 100%;
    margin: 0 auto;
    padding: 2rem 1.5rem 1rem;
    gap: 1.5rem;
  }

  /* STATS BAR */
  .stats-bar {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }
  .stat-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 0.75rem 1rem;
    text-align: center;
  }
  .stat-num {
    font-family: 'Unbounded', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--accent);
    line-height: 1;
  }
  .stat-label {
    font-size: 11px;
    color: var(--text3);
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  /* CHAT MESSAGES */
  .messages {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 1rem;
    min-height: 280px;
    max-height: 420px;
    overflow-y: auto;
    padding-right: 4px;
  }
  .messages::-webkit-scrollbar { width: 4px; }
  .messages::-webkit-scrollbar-track { background: transparent; }
  .messages::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

  .msg {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    animation: fadeUp 0.2s ease;
  }
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(6px); }
    to   { opacity: 1; transform: translateY(0); }
  }
  .msg.user { flex-direction: row-reverse; }

  .avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    flex-shrink: 0;
    font-family: 'Unbounded', sans-serif;
    font-weight: 700;
  }
  .avatar.bot { background: var(--accent); color: #0f0f0f; }
  .avatar.user { background: var(--bg3); color: var(--text2); }

  .bubble {
    max-width: 78%;
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.75rem 1rem;
    font-size: 14px;
    line-height: 1.6;
    color: var(--text);
  }
  .msg.user .bubble {
    background: var(--bg3);
    border-color: #363636;
  }

  .corrected-text {
    background: #1a2500;
    border: 1px solid #3a5a00;
    border-radius: var(--radius-sm);
    padding: 0.75rem 1rem;
    margin: 0.75rem 0 0.5rem;
    font-size: 14px;
    line-height: 1.7;
    color: #e0f0b0;
  }

  .replacements-list {
    margin-top: 0.75rem;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .replacement-item {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    font-size: 13px;
    padding: 6px 10px;
    background: var(--bg3);
    border-radius: var(--radius-sm);
    border-left: 3px solid var(--accent);
  }
  .rep-arrow { color: var(--text3); flex-shrink: 0; margin-top: 1px; }
  .rep-orig { color: var(--red); text-decoration: line-through; }
  .rep-corr { color: var(--accent); font-weight: 600; }
  .rep-expl { color: var(--text2); font-size: 12px; margin-top: 2px; display: block; }

  .tag-count {
    display: inline-block;
    background: var(--badge);
    color: var(--badge-text);
    font-size: 11px;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 99px;
    margin-right: 6px;
  }

  /* INPUT */
  .input-area {
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.75rem 1rem;
    transition: border-color 0.15s;
  }
  .input-area:focus-within { border-color: var(--accent); }

  textarea {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    resize: none;
    font-family: 'Manrope', sans-serif;
    font-size: 14px;
    color: var(--text);
    line-height: 1.6;
    min-height: 72px;
    max-height: 200px;
  }
  textarea::placeholder { color: var(--text3); }

  .input-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .char-count { font-size: 12px; color: var(--text3); }

  .send-btn {
    font-family: 'Unbounded', sans-serif;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 8px 20px;
    background: var(--accent);
    color: #0f0f0f;
    border: none;
    border-radius: 99px;
    cursor: pointer;
    transition: background 0.15s, transform 0.1s;
    text-transform: uppercase;
  }
  .send-btn:hover { background: var(--accent2); }
  .send-btn:active { transform: scale(0.97); }
  .send-btn:disabled { background: var(--bg3); color: var(--text3); cursor: default; }

  /* Typing indicator */
  .typing-indicator {
    display: flex;
    gap: 4px;
    padding: 6px 0 2px;
    align-items: center;
  }
  .typing-indicator span {
    width: 6px; height: 6px;
    background: var(--text3);
    border-radius: 50%;
    animation: bounce 1.2s infinite;
  }
  .typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
  .typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
  @keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); }
    30% { transform: translateY(-5px); }
  }

  /* WELCOME EMPTY STATE */
  .empty-state {
    text-align: center;
    padding: 2rem 1rem;
    color: var(--text3);
  }
  .empty-state h2 {
    font-family: 'Unbounded', sans-serif;
    font-size: 1rem;
    color: var(--text2);
    margin-bottom: 0.5rem;
    font-weight: 600;
  }
  .empty-state p { font-size: 13px; line-height: 1.6; }
  .examples {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    margin-top: 1.25rem;
  }
  .example-chip {
    font-size: 12px;
    padding: 6px 14px;
    border: 1px solid var(--border);
    border-radius: 99px;
    color: var(--text2);
    cursor: pointer;
    background: var(--bg2);
    transition: all 0.15s;
    font-family: 'Manrope', sans-serif;
  }
  .example-chip:hover { border-color: var(--accent); color: var(--accent); }

  @media (max-width: 580px) {
    header { padding: 1rem; }
    main { padding: 1rem; }
    .mode-pills .pill { padding: 5px 10px; font-size: 11px; }
    .stats-bar { grid-template-columns: repeat(3, 1fr); gap: 6px; }
    .stat-num { font-size: 1.2rem; }
  }
</style>
</head>
<body>

<header>
  <div class="logo">Суржи<span>КО</span>бот</div>
  <div class="mode-pills">
    <button class="pill active" data-mode="correct" onclick="setMode('correct')">Виправити</button>
    <button class="pill" data-mode="learn" onclick="setMode('learn')">Навчання</button>
    <button class="pill" data-mode="stats" onclick="setMode('stats')">Статистика</button>
  </div>
</header>

<main>
  <div class="stats-bar">
    <div class="stat-card">
      <div class="stat-num" id="stat-msgs">0</div>
      <div class="stat-label">Повідомлень</div>
    </div>
    <div class="stat-card">
      <div class="stat-num" id="stat-total">0</div>
      <div class="stat-label">Суржикізмів</div>
    </div>
    <div class="stat-card">
      <div class="stat-num" id="stat-top">—</div>
      <div class="stat-label">Топ помилка</div>
    </div>
  </div>

  <div class="messages" id="messages">
    <div class="empty-state" id="empty-state">
      <h2>Надішліть текст для перевірки</h2>
      <p>Знаходжу суржикові конструкції та виправляю<br>їх до норм сучасної літературної мови.</p>
      <div class="examples">
        <span class="example-chip" onclick="useExample(this)">Я устав і хочу спати</span>
        <span class="example-chip" onclick="useExample(this)">Прийміть участь в заходу</span>
        <span class="example-chip" onclick="useExample(this)">Спасибі, всьо хорошо</span>
        <span class="example-chip" onclick="useExample(this)">Позвоніть мені по питанню</span>
        <span class="example-chip" onclick="useExample(this)">Да, я понімаю тебе</span>
      </div>
    </div>
  </div>

  <div class="input-area">
    <textarea id="input" placeholder="Введіть текст для перевірки..." rows="3"
      onkeydown="handleKey(event)" oninput="updateCount()"></textarea>
    <div class="input-footer">
      <span class="char-count" id="char-count">0 символів</span>
      <button class="send-btn" id="send-btn" onclick="sendMessage()">Перевірити →</button>
    </div>
  </div>
</main>

<script>
const SYNTAX_PATTERNS = [
  [/приймати\s+участь/gi, "брати участь", "Калька з рос. 'принимать участие'. Норма: 'брати участь'"],
  [/по\s+вулиці/gi, "на вулиці", "Невідповідний прийменник. Норма: 'на вулиці'"],
  [/по\s+питанню/gi, "щодо питання", "Калька з рос. 'по вопросу'. Норма: 'щодо питання'"],
  [/у\s+відповідності\s+(?:до|з)/gi, "відповідно до", "Канцелярська калька. Норма: 'відповідно до'"],
  [/на\s+протязі/gi, "протягом", "Калька з рос. 'на протяжении'. Норма: 'протягом'"],
  [/відноситись\s+до/gi, "стосуватися", "Калька з рос. 'относиться к'. Норма: 'стосуватися'"],
  [/підіймати\s+питання/gi, "порушувати питання", "Калька з рос. 'поднимать вопрос'. Норма: 'порушувати питання'"],
  [/в\s+першу\s+чергу/gi, "передусім", "Калька з рос. 'в первую очередь'. Норма: 'передусім'"],
  [/на\s+слідуючий\s+тиждень/gi, "наступного тижня", "Калька з рос. 'на следующей неделе'. Норма: 'наступного тижня'"],
  [/по\s+крайній\s+мірі/gi, "принаймні", "Калька з рос. 'по крайней мере'. Норма: 'принаймні'"],
];

const LEXICON = {
  "відкривати": ["відчиняти", "Рос. 'открывать' → укр. 'відчиняти' (двері, вікно)"],
  "закривати":  ["зачиняти",  "Рос. 'закрывать' → укр. 'зачиняти' (двері, вікно)"],
  "слідуючий":  ["наступний", "Рос. 'следующий' → укр. 'наступний'"],
  "любий":      ["будь-який", "Рос. 'любой' → укр. 'будь-який'"],
  "устав":      ["стомився",  "Рос. 'устал' → укр. 'стомився'"],
  "устала":     ["стомилася", "Рос. 'устала' → укр. 'стомилася'"],
  "устати":     ["стомитися", "Рос. 'устать' → укр. 'стомитися'"],
  "ізвіняйтесь":["вибачте",  "Рос. 'извините' → укр. 'вибачте'"],
  "получити":   ["отримати",  "Рос. 'получить' → укр. 'отримати'"],
  "получив":    ["отримав",   "Рос. 'получил' → укр. 'отримав'"],
  "взнати":     ["дізнатися", "Рос. 'узнать' → укр. 'дізнатися'"],
  "спасибі":    ["дякую",     "Рос. 'спасибо' → укр. 'дякую'"],
  "пожалуйста": ["будь ласка","Рос. 'пожалуйста' → укр. 'будь ласка'"],
  "понімати":   ["розуміти",  "Рос. 'понимать' → укр. 'розуміти'"],
  "понімаю":    ["розумію",   "Рос. 'понимаю' → укр. 'розумію'"],
  "рєшати":     ["вирішувати","Рос. 'решать' → укр. 'вирішувати'"],
  "рєшив":      ["вирішив",   "Рос. 'решил' → укр. 'вирішив'"],
  "вопрос":     ["питання",   "Рос. 'вопрос' → укр. 'питання'"],
  "обратно":    ["назад",     "Рос. 'обратно' → укр. 'назад'"],
  "сєйчас":     ["зараз",     "Рос. 'сейчас' → укр. 'зараз'"],
  "тогда":      ["тоді",      "Рос. 'тогда' → укр. 'тоді'"],
  "кончено":    ["звичайно",  "Рос. 'конечно' → укр. 'звичайно'"],
  "конечно":    ["звичайно",  "Рос. 'конечно' → укр. 'звичайно'"],
  "всьо":       ["все",       "Рос. 'всё' → укр. 'все'"],
  "хорошо":     ["добре",     "Рос. 'хорошо' → укр. 'добре'"],
  "хороший":    ["гарний",    "Рос. 'хороший' → укр. 'гарний'"],
  "плохо":      ["погано",    "Рос. 'плохо' → укр. 'погано'"],
  "трошки":     ["трохи",     "Помилкове написання: норма 'трохи'"],
  "чуть":       ["трохи",     "Рос. 'чуть' → укр. 'трохи'"],
  "много":      ["багато",    "Рос. 'много' → укр. 'багато'"],
  "нада":       ["треба",     "Рос. 'надо' → укр. 'треба'"],
  "надо":       ["треба",     "Рос. 'надо' → укр. 'треба'"],
  "можно":      ["можна",     "Рос. 'можно' → укр. 'можна'"],
  "нельзя":     ["не можна",  "Рос. 'нельзя' → укр. 'не можна'"],
  "почему":     ["чому",      "Рос. 'почему' → укр. 'чому'"],
  "потому":     ["тому",      "Рос. 'потому' → укр. 'тому'"],
  "зачем":      ["навіщо",    "Рос. 'зачем' → укр. 'навіщо'"],
  "когда":      ["коли",      "Рос. 'когда' → укр. 'коли'"],
  "куда":       ["куди",      "Рос. 'куда' → укр. 'куди'"],
  "відкуда":    ["звідки",    "Рос. 'откуда' → укр. 'звідки'"],
  "іще":        ["ще",        "Діалектне 'іще' → літературне 'ще'"],
  "ладно":      ["гаразд",    "Рос. 'ладно' → укр. 'гаразд'"],
  "пока":       ["поки що",   "Рос. 'пока' → укр. 'поки що'"],
  "прівєт":     ["привіт",    "Рос. 'привет' → укр. 'привіт'"],
  "здрастуй":   ["добридень", "Рос. 'здравствуй' → укр. 'добридень'"],
  "пасіба":     ["дякую",     "Розм. рос. 'спасибо' → укр. 'дякую'"],
  "нє":         ["ні",        "Рос. 'нет' → укр. 'ні'"],
  "да":         ["так",       "Рос. 'да' → укр. 'так'"],
  "щас":        ["зараз",     "Рос. розм. 'щас' → укр. 'зараз'"],
  "вобщем":     ["загалом",   "Рос. 'в общем' → укр. 'загалом'"],
  "короче":     ["коротко",   "Рос. 'короче' → укр. 'коротко кажучи'"],
  "позвоніть":  ["зателефонуйте","Рос. 'позвоните' → укр. 'зателефонуйте'"],
  "позвонити":  ["зателефонувати","Рос. 'позвонить' → укр. 'зателефонувати'"],
};

// STATE
let mode = "correct";
let stats = { messages: 0, total: 0, topMap: {} };

function setMode(m) {
  mode = m;
  document.querySelectorAll('.pill').forEach(p => {
    p.classList.toggle('active', p.dataset.mode === m);
  });
  if (m === "stats") showStatsMessage();
}

function updateCount() {
  const val = document.getElementById('input').value;
  document.getElementById('char-count').textContent = val.length + " символів";
}

function handleKey(e) {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) sendMessage();
}

function useExample(el) {
  document.getElementById('input').value = el.textContent;
  updateCount();
  document.getElementById('input').focus();
}

function sendMessage() {
  const input = document.getElementById('input');
  const text = input.value.trim();
  if (!text) return;

  hideEmpty();

  appendMsg('user', escHtml(text));
  input.value = '';
  updateCount();

  const typingId = appendTyping();

  setTimeout(() => {
    removeTyping(typingId);
    const result = correctText(text);
    stats.messages++;
    stats.total += result.replacements.length;
    result.replacements.forEach(r => {
      stats.topMap[r.original] = (stats.topMap[r.original] || 0) + 1;
    });
    updateStatsBar();
    renderResult(result);
  }, 600 + Math.random() * 400);
}

function correctText(text) {
  const replacements = [];
  let corrected = text;

  // 1. Syntax patterns
  SYNTAX_PATTERNS.forEach(([pattern, replacement, explanation]) => {
    corrected = corrected.replace(pattern, (match) => {
      replacements.push({ original: match, corrected: matchCase(match, replacement), explanation });
      return matchCase(match, replacement);
    });
  });

  // 2. Lexical corrections (word by word)
  corrected = corrected.replace(/([А-ЯҐЄІЇа-яґєіїʼ'\u2019-]+)/gu, (word) => {
    const lower = word.toLowerCase();
    if (LEXICON[lower]) {
      const [norm, expl] = LEXICON[lower];
      const result = matchCase(word, norm);
      replacements.push({ original: word, corrected: result, explanation: expl });
      return result;
    }
    return word;
  });

  return { original: text, corrected, replacements };
}

function matchCase(original, replacement) {
  if (!original || !replacement) return replacement;
  if (original[0] === original[0].toUpperCase() && original[0] !== original[0].toLowerCase()) {
    return replacement[0].toUpperCase() + replacement.slice(1);
  }
  return replacement;
}

function renderResult(result) {
  if (!result.replacements.length) {
    appendMsg('bot', `<span style="color:var(--accent)">✓</span> Суржику не виявлено. Текст відповідає нормам літературної мови.`);
    return;
  }

  let html = `<span class="tag-count">${result.replacements.length} замін</span>`;
  
  if (mode === 'correct') {
    html += `<strong style="font-size:12px;color:var(--text3);text-transform:uppercase;letter-spacing:.05em;display:block;margin:10px 0 6px">Виправлений текст</strong>`;
    html += `<div class="corrected-text">${escHtml(result.corrected)}</div>`;
    html += `<div class="replacements-list">`;
    result.replacements.forEach(r => {
      html += `<div class="replacement-item">
        <div>
          <span class="rep-orig">${escHtml(r.original)}</span>
          <span class="rep-arrow"> → </span>
          <span class="rep-corr">${escHtml(r.corrected)}</span>
        </div>
      </div>`;
    });
    html += `</div>`;
  } else {
    // learn mode
    html += `<strong style="font-size:12px;color:var(--text3);text-transform:uppercase;letter-spacing:.05em;display:block;margin:10px 0 6px">Виправлений текст</strong>`;
    html += `<div class="corrected-text">${escHtml(result.corrected)}</div>`;
    html += `<strong style="font-size:12px;color:var(--text3);text-transform:uppercase;letter-spacing:.05em;display:block;margin:10px 0 6px">Пояснення замін</strong>`;
    html += `<div class="replacements-list">`;
    result.replacements.forEach((r, i) => {
      html += `<div class="replacement-item">
        <div>
          <span style="color:var(--text3);font-size:11px;">${i+1}.</span>
          <span class="rep-orig"> ${escHtml(r.original)}</span>
          <span class="rep-arrow"> → </span>
          <span class="rep-corr">${escHtml(r.corrected)}</span>
          <span class="rep-expl">${escHtml(r.explanation)}</span>
        </div>
      </div>`;
    });
    html += `</div>`;
  }

  appendMsg('bot', html);
}

function showStatsMessage() {
  hideEmpty();
  const top = getTopError();
  const html = `<strong style="font-size:12px;color:var(--text3);text-transform:uppercase;letter-spacing:.05em;display:block;margin:0 0 10px">Ваша статистика</strong>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:4px">
      <div style="background:var(--bg3);padding:10px 12px;border-radius:8px">
        <div style="font-size:22px;font-family:'Unbounded',sans-serif;font-weight:700;color:var(--accent)">${stats.messages}</div>
        <div style="font-size:11px;color:var(--text3);margin-top:2px">Перевірено повідомлень</div>
      </div>
      <div style="background:var(--bg3);padding:10px 12px;border-radius:8px">
        <div style="font-size:22px;font-family:'Unbounded',sans-serif;font-weight:700;color:var(--accent)">${stats.total}</div>
        <div style="font-size:11px;color:var(--text3);margin-top:2px">Знайдено суржикізмів</div>
      </div>
    </div>
    <div style="font-size:13px;color:var(--text2);margin-top:8px">
      Найчастіша помилка: <strong style="color:var(--accent)">${top || 'ще немає даних'}</strong>
    </div>`;
  appendMsg('bot', html);
}

function getTopError() {
  let top = null, max = 0;
  for (const [k, v] of Object.entries(stats.topMap)) {
    if (v > max) { max = v; top = k; }
  }
  return top;
}

function updateStatsBar() {
  document.getElementById('stat-msgs').textContent = stats.messages;
  document.getElementById('stat-total').textContent = stats.total;
  const top = getTopError();
  document.getElementById('stat-top').textContent = top ? top.slice(0, 8) : '—';
}

// ── DOM helpers ──────────────────────────────────────────────────────────
function hideEmpty() {
  const el = document.getElementById('empty-state');
  if (el) el.remove();
}

function appendMsg(role, html) {
  const msgs = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  const initials = role === 'bot' ? 'С' : 'Я';
  div.innerHTML = `
    <div class="avatar ${role}">${initials}</div>
    <div class="bubble">${html}</div>
  `;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function appendTyping() {
  const msgs = document.getElementById('messages');
  const id = 'typing-' + Date.now();
  const div = document.createElement('div');
  div.className = 'msg bot';
  div.id = id;
  div.innerHTML = `
    <div class="avatar bot">С</div>
    <div class="bubble">
      <div class="typing-indicator"><span></span><span></span><span></span></div>
    </div>
  `;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
  return id;
}

function removeTyping(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function escHtml(str) {
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
</script>
</body>
</html>