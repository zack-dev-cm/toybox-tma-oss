/* Toybox Mini — Mini App
   toddler-first: tap-first, big targets, calm motion, clean endings
   dual layer: Kid Mode + Parent area behind a simple gate
*/

(function () {
  "use strict";

  function $(id) {
    return document.getElementById(id);
  }

  function clamp(x, a, b) {
    return Math.max(a, Math.min(b, x));
  }

  function int(v) {
    return parseInt(v || 0, 10) || 0;
  }

  function nowMs() {
    return Date.now();
  }

  function yyyyMmDd(tsMs) {
    const d = new Date(tsMs);
    const y = String(d.getFullYear());
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const da = String(d.getDate()).padStart(2, "0");
    return `${y}${m}${da}`;
  }

  function safeJsonParse(s, fallback) {
    try {
      return JSON.parse(s);
    } catch {
      return fallback;
    }
  }

  function getTg() {
    try {
      return window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
    } catch {
      return null;
    }
  }

  function getQueryParam(name) {
    try {
      const u = new URL(window.location.href);
      return String(u.searchParams.get(name) || "");
    } catch {
      return "";
    }
  }

  function sanitizeSrc(raw) {
    const s = String(raw || "").trim();
    return s.replace(/[^a-z0-9_.-]/gi, "").slice(0, 64);
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function isProbablyTelegramWebView(tg) {
    if (!tg) return false;
    try {
      return !!String(tg.initData || "");
    } catch {
      return true;
    }
  }

  /* ---------------- i18n (minimal) ---------------- */

  const STR = {
    en: {
      subtitle: "Calm mini games for toddlers",
      parent: "Parent",
      soundOn: "Sound",
      soundOff: "Muted",
      today: "Today",
      stickers: "Stickers",
      best: "Best",
      back: "Back",
      continue: "Continue",
      start: "Start",
      skip: "Skip",

      welcomeKicker: "For parents",
      welcomeTitle: "Calm, toddler-first mini games",
      welcomeLead: "Big tap targets, gentle feedback, clean endings. Best inside Telegram.",
      pillNoAds: "No ads",
      pillKidMode: "Kid Mode",
      pillShort: "2-5 min",

      setupKicker: "Setup",
      setupTitle: "Make it right for your child",
      ageLabel: "Age band",
      langLabel: "Language",
      audioLabel: "Audio",
      audioOff: "Off",
      audioGentle: "Gentle",
      audioFull: "Full",
      audioHint: "You can change this anytime in the Parent area.",

      privacyKicker: "Privacy",
      privacyTitle: "Kids-first by default",
      privacyNoAdsK: "No ads",
      privacyNoAdsV: "Kid Mode avoids external links and keeps controls simple.",
      privacyDataK: "Minimal data",
      privacyDataV: "We store anonymous scores to show progress and (optionally) a leaderboard.",
      privacyTelegramK: "Best inside Telegram",
      privacyTelegramV: "Outside Telegram, you can still play, and optionally log in to save scores.",

      toyboxTitle: "Toybox",
      tileColors: "Colors",
      tileShapes: "Shapes",
      tileSounds: "Sounds",
      tileBuild: "Build",
      tileStories: "Stories",
      stickerBook: "Sticker Book",

      introKicker: "Mini game",
      introTapToBegin: "Tap to begin",

      playTap: "Tap",
      playCollected: "Collected",
      playTime: "Time",
      playToybox: "Toybox",
      playDone: "Done",

      rewardKicker: "Sticker",
      rewardTitle: "Nice work",
      rewardToybox: "Toybox",
      rewardReplay: "Play again",
      rewardDescNew: "You earned a new sticker.",
      rewardDescView: "Your sticker book.",

      gateKicker: "Parent gate",
      gateTitle: "Quick check",
      gateDesc: "Answer to open the Parent area.",
      gateBack: "Back",

      parentKicker: "Parent area",
      parentTitle: "Settings and progress",
      parentSettingsH: "Settings",
      parentProgressH: "Progress",
      parentBoardH: "Leaderboard (optional)",
      parentAgeK: "Age",
      parentLangK: "Language",
      parentSessionK: "Session",
      parentKidModeK: "Kid Mode",
      parentClose: "Back to Kid Mode",
      progressHint: "Progress is stored anonymously. Best UX is inside Telegram.",
      boardTitle: "Top scores",
      boardRange: "7 days",
      boardHint: "Works best inside Telegram.",

      kidModeOn: "ON",
      kidModeOff: "OFF",

      activity: {
        colors: { title: "Honey Pop", desc: "Tap the honey drops of the right color.", targetWord: (t) => `${t}` },
        shapes: { title: "Shape Parade", desc: "Tap the shape we ask for.", targetWord: (t) => `${t}` },
        sounds: { title: "Sound Garden", desc: "Tap for gentle sounds. Any tap is a good tap.", targetWord: () => "ANY" },
        build: { title: "Block Builder", desc: "Tap the block we ask for.", targetWord: (t) => `${t}` },
        stories: { title: "Story Stars", desc: "Tap the sun, moon, or star we ask for.", targetWord: (t) => `${t}` },
      },
    },
    ru: {
      subtitle: "Спокойные мини-игры для малышей",
      parent: "Родители",
      soundOn: "Звук",
      soundOff: "Без звука",
      today: "Сегодня",
      stickers: "Стикеры",
      best: "Рекорд",
      back: "Назад",
      continue: "Далее",
      start: "Начать",
      skip: "Пропустить",

      welcomeKicker: "Для родителей",
      welcomeTitle: "Спокойные мини-игры для малышей",
      welcomeLead: "Крупные цели, мягкая обратная связь, чистое завершение. Лучше в Telegram.",
      pillNoAds: "Без рекламы",
      pillKidMode: "Детский режим",
      pillShort: "2-5 мин",

      setupKicker: "Настройка",
      setupTitle: "Подберите под ребенка",
      ageLabel: "Возраст",
      langLabel: "Язык",
      audioLabel: "Аудио",
      audioOff: "Выкл",
      audioGentle: "Мягко",
      audioFull: "Полностью",
      audioHint: "Можно поменять в разделе для родителей.",

      privacyKicker: "Приватность",
      privacyTitle: "Безопасно по умолчанию",
      privacyNoAdsK: "Без рекламы",
      privacyNoAdsV: "В детском режиме нет внешних ссылок и сложных настроек.",
      privacyDataK: "Минимум данных",
      privacyDataV: "Храним анонимные результаты для прогресса и (по желанию) таблицы.",
      privacyTelegramK: "Лучше в Telegram",
      privacyTelegramV: "Вне Telegram тоже можно играть и (по желанию) войти для сохранения.",

      toyboxTitle: "Игрушки",
      tileColors: "Цвета",
      tileShapes: "Фигуры",
      tileSounds: "Звуки",
      tileBuild: "Строим",
      tileStories: "Истории",
      stickerBook: "Стикеры",

      introKicker: "Мини-игра",
      introTapToBegin: "Нажми, чтобы начать",

      playTap: "Нажми",
      playCollected: "Собрано",
      playTime: "Время",
      playToybox: "Домой",
      playDone: "Готово",

      rewardKicker: "Стикер",
      rewardTitle: "Отлично",
      rewardToybox: "Домой",
      rewardReplay: "Еще раз",
      rewardDescNew: "Новый стикер получен.",
      rewardDescView: "Ваши стикеры.",

      gateKicker: "Родительский доступ",
      gateTitle: "Быстрая проверка",
      gateDesc: "Ответьте, чтобы открыть раздел для родителей.",
      gateBack: "Назад",

      parentKicker: "Для родителей",
      parentTitle: "Настройки и прогресс",
      parentSettingsH: "Настройки",
      parentProgressH: "Прогресс",
      parentBoardH: "Таблица (необязательно)",
      parentAgeK: "Возраст",
      parentLangK: "Язык",
      parentSessionK: "Сессия",
      parentKidModeK: "Детский режим",
      parentClose: "Назад в детский режим",
      progressHint: "Прогресс хранится анонимно. Лучший опыт внутри Telegram.",
      boardTitle: "Лучшие",
      boardRange: "7 дней",
      boardHint: "Лучше работает в Telegram.",

      kidModeOn: "ВКЛ",
      kidModeOff: "ВЫКЛ",

      activity: {
        colors: { title: "Медовый бум", desc: "Нажимай на капли нужного цвета.", targetWord: (t) => `${t}` },
        shapes: { title: "Парад фигур", desc: "Нажимай на нужную фигуру.", targetWord: (t) => `${t}` },
        sounds: { title: "Сад звуков", desc: "Нажимай и слушай мягкие звуки.", targetWord: () => "ЛЮБОЙ" },
        build: { title: "Строим блоки", desc: "Нажимай на нужный блок.", targetWord: (t) => `${t}` },
        stories: { title: "Звездные истории", desc: "Нажимай на солнце, луну или звезду.", targetWord: (t) => `${t}` },
      },
    },
    es: {
      subtitle: "Mini juegos calmados",
      parent: "Padres",
      soundOn: "Sonido",
      soundOff: "Mudo",
      today: "Hoy",
      stickers: "Pegatinas",
      best: "Mejor",
      back: "Atras",
      continue: "Seguir",
      start: "Empezar",
      skip: "Saltar",

      welcomeKicker: "Para padres",
      welcomeTitle: "Mini juegos calmados",
      welcomeLead: "Objetos grandes, feedback suave, finales limpios. Mejor en Telegram.",
      pillNoAds: "Sin anuncios",
      pillKidMode: "Modo nino",
      pillShort: "2-5 min",

      setupKicker: "Config",
      setupTitle: "Ajusta para tu hijo",
      ageLabel: "Edad",
      langLabel: "Idioma",
      audioLabel: "Audio",
      audioOff: "Off",
      audioGentle: "Suave",
      audioFull: "Full",
      audioHint: "Se puede cambiar en el area de padres.",

      privacyKicker: "Privacidad",
      privacyTitle: "Seguro por defecto",
      privacyNoAdsK: "Sin anuncios",
      privacyNoAdsV: "Modo nino evita links externos y mantiene controles simples.",
      privacyDataK: "Datos minimos",
      privacyDataV: "Guardamos puntos anonimos para progreso y (opcional) ranking.",
      privacyTelegramK: "Mejor en Telegram",
      privacyTelegramV: "Fuera de Telegram tambien puedes jugar y (opcional) iniciar sesion.",

      toyboxTitle: "Juguetes",
      tileColors: "Colores",
      tileShapes: "Formas",
      tileSounds: "Sonidos",
      tileBuild: "Construir",
      tileStories: "Historias",
      stickerBook: "Pegatinas",

      introKicker: "Mini juego",
      introTapToBegin: "Toca para empezar",

      playTap: "Toca",
      playCollected: "Juntado",
      playTime: "Tiempo",
      playToybox: "Inicio",
      playDone: "Listo",

      rewardKicker: "Pegatina",
      rewardTitle: "Muy bien",
      rewardToybox: "Inicio",
      rewardReplay: "Otra vez",
      rewardDescNew: "Nueva pegatina.",
      rewardDescView: "Tus pegatinas.",

      gateKicker: "Puerta padres",
      gateTitle: "Check rapido",
      gateDesc: "Responde para abrir el area de padres.",
      gateBack: "Atras",

      parentKicker: "Area padres",
      parentTitle: "Config y progreso",
      parentSettingsH: "Config",
      parentProgressH: "Progreso",
      parentBoardH: "Ranking (opcional)",
      parentAgeK: "Edad",
      parentLangK: "Idioma",
      parentSessionK: "Sesion",
      parentKidModeK: "Modo nino",
      parentClose: "Volver",
      progressHint: "Progreso anonimo. Mejor en Telegram.",
      boardTitle: "Top",
      boardRange: "7 dias",
      boardHint: "Mejor en Telegram.",

      kidModeOn: "ON",
      kidModeOff: "OFF",

      activity: {
        colors: { title: "Honey Pop", desc: "Toca las gotas del color correcto.", targetWord: (t) => `${t}` },
        shapes: { title: "Formas", desc: "Toca la forma correcta.", targetWord: (t) => `${t}` },
        sounds: { title: "Sonidos", desc: "Toca para sonidos suaves.", targetWord: () => "ANY" },
        build: { title: "Bloques", desc: "Toca el bloque correcto.", targetWord: (t) => `${t}` },
        stories: { title: "Estrellas", desc: "Toca sol, luna o estrella.", targetWord: (t) => `${t}` },
      },
    },
  };

  function strFor(lang) {
    return STR[lang] || STR.en;
  }

  /* ---------------- Storage ---------------- */

  const SETTINGS_KEY = "toybox.settings.v1";
  const CLIENT_ID_KEY = "toybox.clientId";
  const SRC_KEY = "toybox.src";
  const STATS_KEY = "toybox.stats.v1";

  const DEFAULT_SETTINGS = {
    v: 1,
    onboardingDone: false,
    lang: "en",
    age: "2-3", // 1-2 / 2-3 / 3-4
    audio: "gentle", // off / gentle / full
    kidMode: true,
    sessionSec: 180, // 3 minutes (suggested 2-5)
    stickers: {}, // { [stickerId]: 1 }
  };

  function loadSettings() {
    const parsed = safeJsonParse(localStorage.getItem(SETTINGS_KEY) || "", null);
    const s = parsed && typeof parsed === "object" ? parsed : {};
    const out = { ...DEFAULT_SETTINGS, ...s };
    if (!STR[out.lang]) out.lang = "en";
    if (!["1-2", "2-3", "3-4"].includes(String(out.age))) out.age = DEFAULT_SETTINGS.age;
    if (!["off", "gentle", "full"].includes(String(out.audio))) out.audio = DEFAULT_SETTINGS.audio;
    out.kidMode = !!out.kidMode;
    out.sessionSec = clamp(int(out.sessionSec || DEFAULT_SETTINGS.sessionSec) || DEFAULT_SETTINGS.sessionSec, 60, 600);
    out.stickers = out.stickers && typeof out.stickers === "object" ? out.stickers : {};
    return out;
  }

  function saveSettings(settings) {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
  }

  function loadStats() {
    const parsed = safeJsonParse(localStorage.getItem(STATS_KEY) || "", null);
    const s = parsed && typeof parsed === "object" ? parsed : {};
    const day = yyyyMmDd(nowMs());
    const daily = s.daily && typeof s.daily === "object" ? s.daily : { day, best: 0 };
    if (String(daily.day || "") !== day) {
      daily.day = day;
      daily.best = 0;
    }
    return {
      best: clamp(int(s.best || 0), 0, 9999),
      daily: { day: String(daily.day || day), best: clamp(int(daily.best || 0), 0, 9999) },
    };
  }

  function saveStats(stats) {
    localStorage.setItem(STATS_KEY, JSON.stringify(stats));
  }

  function ensureClientId() {
    let clientId = String(localStorage.getItem(CLIENT_ID_KEY) || "");
    if (clientId) return clientId;
    const c = typeof globalThis !== "undefined" ? globalThis.crypto : null;
    const uuid = c && typeof c.randomUUID === "function" ? c.randomUUID() : String(Math.random());
    clientId = String(uuid).replace(/[^a-z0-9-]/gi, "");
    localStorage.setItem(CLIENT_ID_KEY, clientId);
    return clientId;
  }

  function updateSrcFromUrlOrTg(tg) {
    const srcFromUrl = getQueryParam("src");
    let srcFromTg = "";
    try {
      srcFromTg =
        tg && tg.initDataUnsafe && tg.initDataUnsafe.start_param ? String(tg.initDataUnsafe.start_param) : "";
    } catch {
      srcFromTg = "";
    }
    const srcSafe = sanitizeSrc(srcFromUrl || srcFromTg || "");
    if (srcSafe) localStorage.setItem(SRC_KEY, srcSafe);
    return String(localStorage.getItem(SRC_KEY) || "");
  }

  /* ---------------- Stickers ---------------- */

  const STICKERS = [
    { id: "bee" },
    { id: "star" },
    { id: "heart" },
    { id: "flower" },
    { id: "sun" },
    { id: "moon" },
    { id: "cloud" },
    { id: "leaf" },
    { id: "block" },
    { id: "note" },
    { id: "honeyjar" },
    { id: "spark" },
  ];

  function stickerSrc(id) {
    return `./assets/stickers/${encodeURIComponent(String(id || ""))}.png`;
  }

  /* ---------------- Activities ---------------- */

  const COLOR_TOKENS = [
    { id: "red", fill: "#ff4d4d", name: { en: "RED", ru: "КРАСНЫЙ", es: "ROJO" } },
    { id: "yellow", fill: "#ffcc2f", name: { en: "YELLOW", ru: "ЖЕЛТЫЙ", es: "AMARILLO" } },
    { id: "blue", fill: "#2f80ff", name: { en: "BLUE", ru: "СИНИЙ", es: "AZUL" } },
    { id: "green", fill: "#23c26b", name: { en: "GREEN", ru: "ЗЕЛЕНЫЙ", es: "VERDE" } },
  ];

  const SHAPE_TOKENS = [
    { id: "circle", fill: "#6ecbff", name: { en: "CIRCLE", ru: "КРУГ", es: "CIRCULO" } },
    { id: "square", fill: "#ffd06a", name: { en: "SQUARE", ru: "КВАДРАТ", es: "CUADRADO" } },
    { id: "triangle", fill: "#ff8a9a", name: { en: "TRIANGLE", ru: "ТРЕУГОЛЬНИК", es: "TRIANGULO" } },
    { id: "star", fill: "#7ee8a6", name: { en: "STAR", ru: "ЗВЕЗДА", es: "ESTRELLA" } },
  ];

  const BUILD_TOKENS = [
    { id: "block1", fill: "#ffd06a", name: { en: "BLOCK", ru: "БЛОК", es: "BLOQUE" } },
    { id: "block2", fill: "#6ecbff", name: { en: "BLOCK", ru: "БЛОК", es: "BLOQUE" } },
    { id: "block3", fill: "#ffb4c6", name: { en: "BLOCK", ru: "БЛОК", es: "BLOQUE" } },
  ];

  const STORY_TOKENS = [
    { id: "sun", fill: "#ffd06a", name: { en: "SUN", ru: "СОЛНЦЕ", es: "SOL" } },
    { id: "moon", fill: "#6ecbff", name: { en: "MOON", ru: "ЛУНА", es: "LUNA" } },
    { id: "star", fill: "#ffb4c6", name: { en: "STAR", ru: "ЗВЕЗДА", es: "ESTRELLA" } },
  ];

  const ACTIVITIES = {
    colors: { id: "colors", kind: "target", gameId: "honey_pop", mode: "standard", tokenSet: "colors", style: "honey" },
    shapes: { id: "shapes", kind: "target", gameId: "shape_parade", mode: "standard", tokenSet: "shapes", style: "shapes" },
    sounds: { id: "sounds", kind: "free", gameId: "sound_garden", mode: "standard", tokenSet: "", style: "petals" },
    build: { id: "build", kind: "target", gameId: "block_builder", mode: "standard", tokenSet: "build", style: "blocks" },
    stories: { id: "stories", kind: "target", gameId: "story_stars", mode: "standard", tokenSet: "stories", style: "stars" },
  };

  function tokensForSet(setId) {
    if (setId === "colors") return COLOR_TOKENS;
    if (setId === "shapes") return SHAPE_TOKENS;
    if (setId === "build") return BUILD_TOKENS;
    if (setId === "stories") return STORY_TOKENS;
    return [];
  }

  function tokenName(token, lang) {
    const v = token && token.name ? token.name : null;
    if (!v || typeof v !== "object") return String(token && token.id ? token.id : "");
    return String(v[lang] || v.en || token.id || "");
  }

  /* ---------------- Telegram cosmetics ---------------- */

  const tg = getTg();
  if (tg) {
    try {
      tg.ready();
      tg.expand();
    } catch {
      // ignore
    }
  }

  /* ---------------- State ---------------- */

  const state = {
    tg,
    inTelegram: isProbablyTelegramWebView(tg),
    initData: tg ? String(tg.initData || "") : "",
    clientId: ensureClientId(),
    src: updateSrcFromUrlOrTg(tg),
    settings: loadSettings(),
    stats: loadStats(),
    screen: "welcome",
    activityId: "colors",
    parentUnlockedUntil: 0,
    gate: { a: 0, b: 0, correctKey: "a" },
    webLogin: { enabled: false, botUsername: "", me: null },
  };

  /* ---------------- API helpers ---------------- */

  async function fetchJson(url, opts) {
    const r = await fetch(url, {
      method: (opts && opts.method) || "GET",
      headers: { "content-type": "application/json" },
      body: opts && opts.body ? JSON.stringify(opts.body) : undefined,
      credentials: "include",
    });
    let data = null;
    try {
      data = await r.json();
    } catch {
      data = null;
    }
    if (!r.ok) {
      const msg = (data && (data.detail || data.error || data.message)) || `http ${r.status}`;
      throw new Error(String(msg));
    }
    return data;
  }

  async function loadWebLoginConfig() {
    try {
      const cfg = await fetchJson("/api/config");
      const wl = cfg && cfg.webLogin ? cfg.webLogin : {};
      state.webLogin.enabled = !!wl.enabled;
      state.webLogin.botUsername = String(wl.botUsername || "").replace(/^@/, "");
    } catch {
      state.webLogin.enabled = false;
      state.webLogin.botUsername = "";
    }
  }

  async function loadWebMe() {
    try {
      const me = await fetchJson("/api/me");
      state.webLogin.me = me || null;
    } catch {
      state.webLogin.me = null;
    }
  }

  async function submitScore({ gameId, mode, score, durationMs }) {
    const body = {
      initData: String(state.initData || ""),
      clientId: String(state.clientId || ""),
      src: String(state.src || ""),
      gameId: String(gameId || ""),
      mode: String(mode || "standard"),
      score: int(score),
      durationMs: int(durationMs),
      lang: String(state.settings.lang || "en"),
      clientTs: int(nowMs()),
    };
    try {
      const resp = await fetchJson("/api/score/submit", { method: "POST", body });
      return resp || null;
    } catch {
      return null;
    }
  }

  async function loadLeaderboard({ gameId, mode, days }) {
    const gid = encodeURIComponent(String(gameId || ""));
    const m = encodeURIComponent(String(mode || "standard"));
    const d = encodeURIComponent(String(int(days || 7) || 7));
    const url = `/api/leaderboard?gameId=${gid}&mode=${m}&days=${d}`;
    try {
      return await fetchJson(url);
    } catch {
      return null;
    }
  }

  /* ---------------- SFX ---------------- */

  let sfxCtx = null;

  function ensureSfxCtx() {
    if (sfxCtx) return sfxCtx;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    try {
      sfxCtx = new AC();
    } catch {
      sfxCtx = null;
    }
    return sfxCtx;
  }

  function audioEnabled() {
    return String(state.settings.audio || "gentle") !== "off";
  }

  function audioGain() {
    const a = String(state.settings.audio || "gentle");
    if (a === "full") return 0.08;
    if (a === "gentle") return 0.05;
    return 0.0;
  }

  function audioUnlock() {
    if (!audioEnabled()) return;
    const ctx = ensureSfxCtx();
    if (!ctx) return;
    if (ctx.state !== "suspended") return;
    ctx.resume().catch(() => {});
  }

  function playTone(freq, durMs, gain, type, delayMs) {
    const ctx = ensureSfxCtx();
    if (!ctx) return;
    const baseGain = audioGain();
    if (baseGain <= 0) return;

    const t0 = ctx.currentTime + (delayMs || 0) / 1000;
    const t1 = t0 + durMs / 1000;

    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = type || "sine";
    osc.frequency.setValueAtTime(freq, t0);

    const gg = Math.max(0.0001, Math.min(0.12, (gain || baseGain) * (baseGain / 0.05)));
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(gg, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t1);

    osc.connect(g);
    g.connect(ctx.destination);

    osc.start(t0);
    osc.stop(t1 + 0.02);
    osc.onended = () => {
      try {
        osc.disconnect();
        g.disconnect();
      } catch {
        // ignore
      }
    };
  }

  function sfx(name) {
    if (!audioEnabled()) return;
    audioUnlock();
    if (name === "ok") {
      playTone(740, 70, 0.06, "triangle", 0);
      playTone(1040, 45, 0.045, "sine", 18);
      return;
    }
    if (name === "bad") {
      playTone(190, 120, 0.06, "square", 0);
      playTone(120, 110, 0.04, "triangle", 25);
      return;
    }
    if (name === "win") {
      playTone(660, 70, 0.05, "triangle", 0);
      playTone(880, 70, 0.05, "triangle", 85);
      playTone(990, 90, 0.055, "triangle", 180);
      return;
    }
    if (name === "tap") {
      playTone(520, 30, 0.02, "sine", 0);
    }
  }

  function tgHaptic(kind) {
    const t = state.tg;
    if (!t) return;
    try {
      if (!t.HapticFeedback) return;
      if (kind === "ok") t.HapticFeedback.impactOccurred("light");
      if (kind === "bad") t.HapticFeedback.notificationOccurred("error");
      if (kind === "win") t.HapticFeedback.notificationOccurred("success");
    } catch {
      // ignore
    }
  }

  /* ---------------- Rendering ---------------- */

  const appEl = $("app");
  const screens = Array.from(document.querySelectorAll(".screen"));

  function syncAppDatasets() {
    appEl.dataset.screen = String(state.screen || "");
    appEl.dataset.kidMode = state.settings && state.settings.kidMode ? "1" : "0";
    appEl.dataset.age = String((state.settings && state.settings.age) || "");
  }

  function screenEl(name) {
    const raw = String(name || "");
    const esc = typeof CSS !== "undefined" && CSS && typeof CSS.escape === "function" ? CSS.escape(raw) : raw;
    return document.querySelector(`.screen[data-screen="${esc}"]`);
  }

  function setScreen(screen) {
    state.screen = String(screen || "welcome");
    syncAppDatasets();
    for (const el of screens) {
      const s = el.getAttribute("data-screen");
      el.classList.toggle("is-active", s === state.screen);
    }
    renderChrome();
    renderFootHint();
  }

  function renderChrome() {
    const s = strFor(state.settings.lang);
    $("subtitle").textContent = s.subtitle;
    $("parentBtnText").textContent = s.parent;
    $("soundBtnText").textContent = audioEnabled() ? s.soundOn : s.soundOff;

    const hideBtnText = ["toybox", "intro", "reward", "play"].includes(state.screen);
    $("parentBtnText").style.display = hideBtnText ? "none" : "inline";
    $("soundBtnText").style.display = hideBtnText ? "none" : "inline";

    const soundBtn = $("soundBtn");
    soundBtn.classList.toggle("is-off", !audioEnabled());
    const wave = $("soundWave");
    if (wave) wave.style.opacity = audioEnabled() ? "0.92" : "0.0";
  }

  function renderFootHint() {
    const el = $("footHint");
    if (!el) return;
    if (state.inTelegram) {
      el.textContent = "";
      return;
    }
    el.textContent = "Tip: open inside Telegram for the full Mini App experience.";
  }

  function setSegActive(container, attr, value) {
    const el = container;
    const v = String(value || "");
    const btns = Array.from(el.querySelectorAll("button"));
    for (const b of btns) {
      const matches = String(b.getAttribute(attr) || "") === v;
      b.classList.toggle("is-active", matches);
      b.setAttribute("aria-checked", matches ? "true" : "false");
    }
  }

  function renderWelcome() {
    const s = strFor(state.settings.lang);
    $("welcomeKicker").textContent = s.welcomeKicker;
    $("welcomeTitle").textContent = s.welcomeTitle;
    $("welcomeLead").textContent = s.welcomeLead;
    $("pillNoAds").textContent = s.pillNoAds;
    $("pillKidMode").textContent = s.pillKidMode;
    $("pillShort").textContent = s.pillShort;
    $("welcomeStartBtn").textContent = s.start;
    $("welcomeSkipBtn").textContent = s.skip;
  }

  function renderSetup() {
    const s = strFor(state.settings.lang);
    $("setupKicker").textContent = s.setupKicker;
    $("setupTitle").textContent = s.setupTitle;
    $("ageLabel").textContent = s.ageLabel;
    $("langLabel").textContent = s.langLabel;
    $("audioLabel").textContent = s.audioLabel;
    $("audioOff").textContent = s.audioOff;
    $("audioGentle").textContent = s.audioGentle;
    $("audioFull").textContent = s.audioFull;
    $("audioHint").textContent = s.audioHint;
    $("setupBackBtn").textContent = s.back;
    $("setupContinueBtn").textContent = s.continue;

    const setupScreen = screenEl("setup");
    setSegActive(setupScreen.querySelector('[aria-label="Age band"]'), "data-age", state.settings.age);
    setSegActive(setupScreen.querySelector('[aria-label="Language"]'), "data-lang", state.settings.lang);
    setSegActive(setupScreen.querySelector('[aria-label="Audio"]'), "data-audio", state.settings.audio);
  }

  function renderPrivacy() {
    const s = strFor(state.settings.lang);
    $("privacyKicker").textContent = s.privacyKicker;
    $("privacyTitle").textContent = s.privacyTitle;
    $("privacyBackBtn").textContent = s.back;
    $("privacyContinueBtn").textContent = s.continue;

    const noAds = $("privacyNoAds");
    const data = $("privacyData");
    const tgRow = $("privacyTelegram");
    if (noAds) {
      noAds.querySelector(".list__k").textContent = s.privacyNoAdsK;
      noAds.querySelector(".list__v").textContent = s.privacyNoAdsV;
    }
    if (data) {
      data.querySelector(".list__k").textContent = s.privacyDataK;
      data.querySelector(".list__v").textContent = s.privacyDataV;
    }
    if (tgRow) {
      tgRow.querySelector(".list__k").textContent = s.privacyTelegramK;
      tgRow.querySelector(".list__v").textContent = s.privacyTelegramV;
    }
  }

  function renderToybox() {
    const s = strFor(state.settings.lang);
    $("toyboxTitle").textContent = s.toyboxTitle;
    $("tileColors").textContent = s.tileColors;
    $("tileShapes").textContent = s.tileShapes;
    $("tileSounds").textContent = s.tileSounds;
    $("tileBuild").textContent = s.tileBuild;
    $("tileStories").textContent = s.tileStories;
    $("stickerBookBtn").textContent = s.stickerBook;
    $("toyboxMetaK").textContent = s.today;
    $("todayScore").textContent = String(state.stats.daily.best || 0);
  }

  function setTargetUi({ activity, token }) {
    const s = strFor(state.settings.lang);
    const actKey = activity && activity.id ? activity.id : "colors";
    const meta = s.activity[actKey] || s.activity.colors;

    $("targetK").textContent = s.playTap;

    const sw = $("targetSwatch");
    const txt = $("targetText");
    if (!sw || !txt) return;

    if (activity && activity.kind === "free") {
      sw.style.background = "linear-gradient(180deg,#ffe06b,#ff7a00)";
      txt.textContent = meta.targetWord();
      return;
    }

    const t = token || null;
    const fill = t && t.fill ? String(t.fill) : "#ffb200";
    sw.style.background = fill;
    txt.textContent = meta.targetWord(tokenName(t, state.settings.lang));
  }

  function renderIntro() {
    const s = strFor(state.settings.lang);
    const act = ACTIVITIES[state.activityId] || ACTIVITIES.colors;
    const meta = s.activity[state.activityId] || s.activity.colors;
    $("introKicker").textContent = s.introKicker;
    $("introTitle").textContent = meta.title;
    $("introDesc").textContent = meta.desc;
    $("introBackBtn").textContent = s.back;
    $("introStartBtn").textContent = s.introTapToBegin;

    $("targetK").textContent = s.playTap;
    $("meterK").textContent = s.playCollected;
    $("timeK").textContent = s.playTime;
    $("playHomeBtn").setAttribute("aria-label", s.playToybox);
    $("playDoneBtn").setAttribute("aria-label", s.playDone);
    setTargetUi({ activity: act, token: null });
  }

  function renderReward({ newStickerId, viewOnly }) {
    const s = strFor(state.settings.lang);
    $("rewardKicker").textContent = s.rewardKicker;
    $("rewardTitle").textContent = s.rewardTitle;
    $("rewardToyboxBtn").textContent = s.rewardToybox;
    $("rewardReplayBtn").textContent = s.rewardReplay;
    $("rewardDesc").textContent = viewOnly ? s.rewardDescView : s.rewardDescNew;
    renderStickerGrid({ newStickerId: newStickerId || "" });
  }

  function renderGate() {
    const s = strFor(state.settings.lang);
    $("gateKicker").textContent = s.gateKicker;
    $("gateTitle").textContent = s.gateTitle;
    $("gateDesc").textContent = s.gateDesc;
    $("gateBackBtn").textContent = s.gateBack;
    $("gateQuestion").textContent = `${state.gate.a} + ${state.gate.b} = ?`;
  }

  function renderParent() {
    const s = strFor(state.settings.lang);
    $("parentKicker").textContent = s.parentKicker;
    $("parentTitle").textContent = s.parentTitle;
    $("parentSettingsH").textContent = s.parentSettingsH;
    $("parentProgressH").textContent = s.parentProgressH;
    $("parentBoardH").textContent = s.parentBoardH;
    $("parentAgeK").textContent = s.parentAgeK;
    $("parentLangK").textContent = s.parentLangK;
    $("parentSessionK").textContent = s.parentSessionK;
    $("parentKidModeK").textContent = s.parentKidModeK;
    $("parentCloseBtn").textContent = s.parentClose;
    $("progressHint").textContent = s.progressHint;
    $("boardTitle").textContent = s.boardTitle;
    $("boardRange").textContent = s.boardRange;
    $("boardHint").textContent = s.boardHint;

    const parentScreen = screenEl("parent");
    setSegActive(parentScreen.querySelector('[aria-label="Age band (parent)"]'), "data-age", state.settings.age);
    setSegActive(parentScreen.querySelector('[aria-label="Language (parent)"]'), "data-lang", state.settings.lang);
    setSegActive(parentScreen.querySelector('[aria-label="Session length (parent)"]'), "data-session", String(state.settings.sessionSec));

    $("kidModeToggle").textContent = state.settings.kidMode ? s.kidModeOn : s.kidModeOff;

    $("bestLabel").textContent = s.best;
    $("dailyLabel").textContent = s.today;
    $("stickerLabel").textContent = s.stickers;
    $("bestScore").textContent = String(state.stats.best || 0);
    $("dailyBest").textContent = String(state.stats.daily.best || 0);
    $("stickerCount").textContent = String(Object.keys(state.settings.stickers || {}).length);

    const showWebLogin = !state.inTelegram && state.webLogin.enabled && state.webLogin.botUsername;
    $("webLoginCard").hidden = !showWebLogin;
    if (showWebLogin) renderWebLoginWidget();
  }

  function renderStickerGrid({ newStickerId }) {
    const grid = $("stickerGrid");
    const unlocked = state.settings.stickers || {};
    grid.innerHTML = "";
    for (const st of STICKERS) {
      const wrap = document.createElement("div");
      const isUnlocked = !!unlocked[st.id];
      wrap.className =
        "sticker" +
        (isUnlocked ? "" : " is-locked") +
        (st.id === newStickerId ? " is-new" : "");

      const img = document.createElement("img");
      img.alt = st.id;
      img.loading = "lazy";
      img.decoding = "async";
      img.src = stickerSrc(st.id);
      wrap.appendChild(img);
      grid.appendChild(wrap);
    }
  }

  /* ---------------- Gate ---------------- */

  function newGateQuestion() {
    const a = 2 + Math.floor(Math.random() * 8);
    const b = 2 + Math.floor(Math.random() * 8);
    const correct = a + b;
    const wrong1 = clamp(correct + (Math.random() < 0.5 ? -1 : 1) * (1 + Math.floor(Math.random() * 2)), 2, 18);
    const wrong2 = clamp(correct + (Math.random() < 0.5 ? -1 : 1) * (2 + Math.floor(Math.random() * 3)), 2, 18);
    const answers = [correct, wrong1, wrong2];
    for (let i = answers.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = answers[i];
      answers[i] = answers[j];
      answers[j] = tmp;
    }
    const keys = ["a", "b", "c"];
    const correctKey = keys[answers.indexOf(correct)] || "a";
    state.gate = { a, b, correctKey };

    const btns = Array.from(document.querySelectorAll(".gateAns__btn"));
    for (let i = 0; i < btns.length; i++) {
      btns[i].textContent = String(answers[i] != null ? answers[i] : "");
      btns[i].setAttribute("data-gate-answer", keys[i]);
    }
  }

  function isParentUnlocked() {
    return nowMs() < (state.parentUnlockedUntil || 0);
  }

  function unlockParentFor(ms) {
    state.parentUnlockedUntil = nowMs() + clamp(int(ms), 5_000, 15 * 60_000);
  }

  /* ---------------- Web login widget ---------------- */

  function webNextPath() {
    try {
      const u = new URL(window.location.href);
      u.searchParams.set("after", "login");
      u.hash = "";
      return u.pathname + u.search;
    } catch {
      return "/";
    }
  }

  function injectTelegramLoginWidget(botUsername) {
    const host = $("webLoginWidget");
    if (!host) return;
    host.innerHTML = "";

    const script = document.createElement("script");
    script.src = "https://telegram.org/js/telegram-widget.js?22";
    script.async = true;
    script.setAttribute("data-telegram-login", String(botUsername || "").replace(/^@/, ""));
    script.setAttribute("data-size", "large");
    script.setAttribute("data-radius", "14");
    script.setAttribute("data-request-access", "write");
    script.setAttribute("data-userpic", "false");
    script.setAttribute(
      "data-auth-url",
      `${window.location.origin}/auth/telegram?next=${encodeURIComponent(webNextPath())}`
    );
    host.appendChild(script);
  }

  function renderWebLoginWidget() {
    const card = $("webLoginCard");
    if (!card || card.hidden) return;
    const bot = String(state.webLogin.botUsername || "").replace(/^@/, "");
    if (!bot) return;

    const logoutBtn = $("webLogoutBtn");
    const me = state.webLogin.me && state.webLogin.me.user ? state.webLogin.me.user : null;
    if (me && typeof me === "object" && me.first_name) {
      logoutBtn.hidden = false;
      logoutBtn.textContent = "Logout";
      $("webLoginDesc").textContent = `Logged in as ${String(me.first_name || "User")}`;
      $("webLoginWidget").innerHTML = "";
    } else {
      logoutBtn.hidden = true;
      $("webLoginDesc").textContent = "Log in to save scores in web mode.";
      injectTelegramLoginWidget(bot);
    }
  }

  /* ---------------- Sticker unlocking ---------------- */

  function unlockNextSticker() {
    const unlocked = state.settings.stickers || {};
    for (const st of STICKERS) {
      if (!unlocked[st.id]) {
        unlocked[st.id] = 1;
        state.settings.stickers = unlocked;
        saveSettings(state.settings);
        return st.id;
      }
    }
    return "";
  }

  /* ---------------- Game ---------------- */

  let game = null;
  let activeRun = null;

  function stopGame() {
    if (game && typeof game.stop === "function") game.stop();
    game = null;
  }

  function abortRun() {
    const run = activeRun;
    activeRun = null;
    if (run && run.timeTimer) {
      try {
        clearInterval(run.timeTimer);
      } catch {
        // ignore
      }
    }
    stopGame();
  }

  function finishRun({ score }) {
    const run = activeRun;
    if (!run || run.ended) return;
    run.ended = true;
    activeRun = null;
    if (run.timeTimer) {
      try {
        clearInterval(run.timeTimer);
      } catch {
        // ignore
      }
    }
    stopGame();

    const durationMs = clamp(nowMs() - run.startTs, 0, 600_000);
    const scoreInt = clamp(int(score), 0, 9999);

    state.stats.best = Math.max(int(state.stats.best), scoreInt);
    state.stats.daily.best = Math.max(int(state.stats.daily.best), scoreInt);
    saveStats(state.stats);

    const newStickerId = unlockNextSticker();

    submitScore({
      gameId: run.activity.gameId,
      mode: run.activity.mode,
      score: scoreInt,
      durationMs,
    }).then((resp) => {
      if (resp && typeof resp.best === "number") {
        state.stats.best = Math.max(int(state.stats.best), int(resp.best));
        saveStats(state.stats);
      }
    });

    sfx("win");
    tgHaptic("win");
    renderToybox();
    renderParent();
    renderReward({ newStickerId, viewOnly: false });
    setScreen("reward");
  }

  function startGame() {
    abortRun();
    const activity = ACTIVITIES[state.activityId] || ACTIVITIES.colors;
    const canvas = $("canvas");
    const hud = { scoreEl: $("score"), timeEl: $("timeLeft") };

    const startTs = nowMs();
    const endTs = startTs + int(state.settings.sessionSec) * 1000;
    const run = { startTs, endTs, activity, ended: false, timeTimer: null };
    activeRun = run;

    function timeLeftSec() {
      return Math.max(0, Math.ceil((endTs - nowMs()) / 1000));
    }

    function onHudUpdate({ score, targetToken }) {
      if (hud.scoreEl) hud.scoreEl.textContent = String(int(score));
      if (hud.timeEl) hud.timeEl.textContent = String(timeLeftSec());
      setTargetUi({ activity, token: targetToken || null });
    }

    game = createTapGardenGame({
      canvas,
      activity,
      age: state.settings.age,
      onHudUpdate,
    });

    onHudUpdate({ score: 0, targetToken: null });

    run.timeTimer = setInterval(() => {
      if (activeRun !== run || run.ended || state.screen !== "play") {
        try {
          clearInterval(run.timeTimer);
        } catch {
          // ignore
        }
        return;
      }
      if (hud.timeEl) hud.timeEl.textContent = String(timeLeftSec());
      if (nowMs() >= endTs) finishRun({ score: game && game.getScore ? game.getScore() : 0 });
    }, 250);

    game.start();
  }

  function createTapGardenGame({ canvas, activity, age, onHudUpdate }) {
    const ctx = canvas.getContext("2d", { alpha: true });
    const tokens = tokensForSet(activity.tokenSet);

    let w = 0;
    let h = 0;
    let dpr = 1;
    let rafId = 0;
    let running = false;
    let score = 0;
    let targetToken = null;
    let lastTs = 0;
    const items = [];
    const particles = [];

    const ageBand = String(age || "2-3");
    const maxTokens = activity.kind === "free" ? 1 : ageBand === "1-2" ? 2 : ageBand === "2-3" ? 3 : 4;

    function palette() {
      if (!tokens.length) return [];
      return tokens.slice(0, maxTokens);
    }

    function resize() {
      const rect = canvas.getBoundingClientRect();
      dpr = window.devicePixelRatio || 1;
      w = Math.max(1, Math.floor(rect.width * dpr));
      h = Math.max(1, Math.floor(rect.height * dpr));
      canvas.width = w;
      canvas.height = h;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
    }

    function rand(a, b) {
      return a + Math.random() * (b - a);
    }

    function pickTarget() {
      if (activity.kind === "free") return null;
      const p = palette();
      if (!p.length) return null;
      return p[Math.floor(Math.random() * p.length)];
    }

    function spawnItem() {
      const p = palette();
      const token = activity.kind === "free" ? null : p[Math.floor(Math.random() * p.length)];
      const fills = ["#ffe06b", "#6ecbff", "#7ee8a6", "#ffb4c6"];
      const fill =
        (token && token.fill ? String(token.fill) : "") ||
        (activity.kind === "free" ? fills[Math.floor(Math.random() * fills.length)] : "#ffb200");

      const r = clamp(Math.min(w, h) * 0.06, 36 * dpr, 64 * dpr);
      const x = rand(r + 10, w - r - 10);
      const y = rand(r + 10, h - r - 10);
      const v = clamp(Math.min(w, h) * 0.00012, 0.08, 0.16) * dpr;
      items.push({ x, y, r, vx: rand(-v, v), vy: rand(-v, v), token, fill });
    }

    function refillItems() {
      const desired = ageBand === "1-2" ? 5 : ageBand === "2-3" ? 7 : 9;
      while (items.length < desired) spawnItem();
    }

    function clear() {
      ctx.clearRect(0, 0, w, h);
    }

    function drawDrop(x, y, r, fill) {
      ctx.save();
      ctx.translate(x, y);
      ctx.fillStyle = fill;
      ctx.strokeStyle = "rgba(30,26,20,0.18)";
      ctx.lineWidth = Math.max(2, 3 * dpr);
      ctx.beginPath();
      ctx.moveTo(0, -r * 0.92);
      ctx.bezierCurveTo(r * 0.88, -r * 0.15, r * 0.55, r * 0.9, 0, r * 0.98);
      ctx.bezierCurveTo(-r * 0.55, r * 0.9, -r * 0.88, -r * 0.15, 0, -r * 0.92);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.globalAlpha = 0.22;
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.ellipse(-r * 0.22, -r * 0.10, r * 0.18, r * 0.28, -0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    function roundRect(ctx2, x, y, w2, h2, r) {
      const rr = Math.max(0, Math.min(r, Math.min(w2, h2) / 2));
      ctx2.moveTo(x + rr, y);
      ctx2.arcTo(x + w2, y, x + w2, y + h2, rr);
      ctx2.arcTo(x + w2, y + h2, x, y + h2, rr);
      ctx2.arcTo(x, y + h2, x, y, rr);
      ctx2.arcTo(x, y, x + w2, y, rr);
    }

    function starPath(ctx2, cx, cy, outerR, innerR, points) {
      const n = Math.max(3, int(points || 5));
      ctx2.moveTo(cx, cy - outerR);
      for (let i = 0; i < n; i++) {
        const a = ((i + 0.5) / n) * Math.PI * 2;
        ctx2.lineTo(cx + Math.cos(a) * innerR, cy + Math.sin(a) * innerR);
        const b = ((i + 1) / n) * Math.PI * 2;
        ctx2.lineTo(cx + Math.cos(b) * outerR, cy + Math.sin(b) * outerR);
      }
      ctx2.closePath();
    }

    function drawShape(token, x, y, r) {
      const fill = token && token.fill ? String(token.fill) : "#6ecbff";
      ctx.save();
      ctx.translate(x, y);
      ctx.fillStyle = fill;
      ctx.strokeStyle = "rgba(30,26,20,0.18)";
      ctx.lineWidth = Math.max(2, 3 * dpr);
      ctx.beginPath();
      if (!token || token.id === "circle") {
        ctx.arc(0, 0, r * 0.78, 0, Math.PI * 2);
      } else if (token.id === "square") {
        const rr = r * 0.62;
        const rad = r * 0.18;
        roundRect(ctx, -rr, -rr, rr * 2, rr * 2, rad);
      } else if (token.id === "triangle") {
        ctx.moveTo(0, -r * 0.84);
        ctx.lineTo(r * 0.8, r * 0.66);
        ctx.lineTo(-r * 0.8, r * 0.66);
        ctx.closePath();
      } else if (token.id === "star") {
        starPath(ctx, 0, 0, r * 0.86, r * 0.36, 5);
      } else {
        ctx.arc(0, 0, r * 0.78, 0, Math.PI * 2);
      }
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    function drawBlock(token, x, y, r) {
      const fill = token && token.fill ? String(token.fill) : "#ffd06a";
      const rr = r * 0.8;
      ctx.save();
      ctx.translate(x, y);
      ctx.fillStyle = fill;
      ctx.strokeStyle = "rgba(30,26,20,0.18)";
      ctx.lineWidth = Math.max(2, 3 * dpr);
      ctx.beginPath();
      roundRect(ctx, -rr * 0.7, -rr * 0.35, rr * 1.4, rr * 1.1, rr * 0.22);
      ctx.fill();
      ctx.stroke();
      ctx.globalAlpha = 0.22;
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      roundRect(ctx, -rr * 0.62, -rr * 0.30, rr * 1.24, rr * 0.28, rr * 0.18);
      ctx.fill();
      ctx.restore();
    }

    function drawPetal(x, y, r, fill) {
      ctx.save();
      ctx.translate(x, y);
      ctx.strokeStyle = "rgba(30,26,20,0.16)";
      ctx.lineWidth = Math.max(2, 3 * dpr);
      ctx.fillStyle = fill;
      ctx.beginPath();
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        ctx.ellipse(Math.cos(a) * r * 0.28, Math.sin(a) * r * 0.28, r * 0.36, r * 0.52, a, 0, Math.PI * 2);
      }
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "rgba(255,255,255,0.55)";
      ctx.beginPath();
      ctx.arc(-r * 0.18, -r * 0.18, r * 0.18, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    function drawStory(token, x, y, r) {
      const id = token && token.id ? token.id : "star";
      ctx.save();
      ctx.translate(x, y);
      ctx.strokeStyle = "rgba(30,26,20,0.18)";
      ctx.lineWidth = Math.max(2, 3 * dpr);
      if (id === "sun") {
        ctx.fillStyle = "#ffd06a";
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.62, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.strokeStyle = "rgba(255,122,0,0.38)";
        for (let i = 0; i < 10; i++) {
          const a = (i / 10) * Math.PI * 2;
          ctx.beginPath();
          ctx.moveTo(Math.cos(a) * r * 0.76, Math.sin(a) * r * 0.76);
          ctx.lineTo(Math.cos(a) * r * 0.98, Math.sin(a) * r * 0.98);
          ctx.stroke();
        }
      } else if (id === "moon") {
        ctx.fillStyle = "#6ecbff";
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.62, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalCompositeOperation = "destination-out";
        ctx.beginPath();
        ctx.arc(r * 0.24, -r * 0.08, r * 0.62, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalCompositeOperation = "source-over";
        ctx.strokeStyle = "rgba(30,26,20,0.18)";
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.62, 0, Math.PI * 2);
        ctx.stroke();
      } else {
        ctx.fillStyle = token && token.fill ? String(token.fill) : "#ffb4c6";
        ctx.beginPath();
        starPath(ctx, 0, 0, r * 0.86, r * 0.36, 5);
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    function drawItem(it) {
      if (activity.style === "honey") return drawDrop(it.x, it.y, it.r, it.fill || "#ffb200");
      if (activity.style === "shapes") return drawShape(it.token, it.x, it.y, it.r);
      if (activity.style === "blocks") return drawBlock(it.token, it.x, it.y, it.r);
      if (activity.style === "stars") return drawStory(it.token, it.x, it.y, it.r);
      return drawPetal(it.x, it.y, it.r, it.fill || "#ffe06b");
    }

    function spawnParticles(x, y, fill) {
      const n = 10;
      for (let i = 0; i < n; i++) {
        particles.push({
          x,
          y,
          vx: rand(-0.28, 0.28) * dpr,
          vy: rand(-0.34, 0.18) * dpr,
          r: rand(2.0, 4.2) * dpr,
          life: rand(360, 620),
          fill: fill || "rgba(255,178,0,0.95)",
        });
      }
    }

    function updateParticles(dt) {
      for (const p of particles) {
        p.life -= dt;
        p.vy += 0.0008 * dt * dpr;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
      }
      for (let i = particles.length - 1; i >= 0; i--) if (particles[i].life <= 0) particles.splice(i, 1);
    }

    function drawParticles() {
      for (const p of particles) {
        const a = clamp(p.life / 620, 0, 1);
        ctx.globalAlpha = a;
        ctx.fillStyle = p.fill;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }

    function tick(ts) {
      if (!running) return;
      if (!lastTs) lastTs = ts;
      const dt = clamp(ts - lastTs, 0, 34);
      lastTs = ts;

      refillItems();
      for (const it of items) {
        it.x += it.vx * dt;
        it.y += it.vy * dt;
        if (it.x < it.r) {
          it.x = it.r;
          it.vx = Math.abs(it.vx);
        }
        if (it.x > w - it.r) {
          it.x = w - it.r;
          it.vx = -Math.abs(it.vx);
        }
        if (it.y < it.r) {
          it.y = it.r;
          it.vy = Math.abs(it.vy);
        }
        if (it.y > h - it.r) {
          it.y = h - it.r;
          it.vy = -Math.abs(it.vy);
        }
        it.vx *= 0.999;
        it.vy *= 0.999;
      }
      updateParticles(dt);

      clear();
      for (const it of items) drawItem(it);
      drawParticles();

      rafId = requestAnimationFrame(tick);
    }

    function onPointer(evt) {
      if (!running) return;
      const rect = canvas.getBoundingClientRect();
      const cx = (evt.clientX - rect.left) * (w / rect.width);
      const cy = (evt.clientY - rect.top) * (h / rect.height);

      let hit = null;
      for (let i = items.length - 1; i >= 0; i--) {
        const it = items[i];
        const dx = cx - it.x;
        const dy = cy - it.y;
        if (dx * dx + dy * dy <= it.r * it.r) {
          hit = it;
          items.splice(i, 1);
          break;
        }
      }
      if (!hit) return;

      let ok = true;
      if (activity.kind === "target") ok = !!(targetToken && hit.token && hit.token.id === targetToken.id);
      if (ok) {
        score += 1;
        spawnParticles(hit.x, hit.y, hit.fill || "rgba(255,178,0,0.95)");
        sfx("ok");
        tgHaptic("ok");
        if (activity.kind === "target") targetToken = pickTarget();
      } else {
        spawnParticles(hit.x, hit.y, "rgba(30,26,20,0.30)");
        sfx("bad");
        tgHaptic("bad");
      }
      onHudUpdate({ score, targetToken });
    }

    function start() {
      running = true;
      score = 0;
      items.length = 0;
      particles.length = 0;
      resize();
      targetToken = pickTarget();
      onHudUpdate({ score, targetToken });
      refillItems();
      lastTs = 0;
      window.addEventListener("resize", resize, { passive: true });
      canvas.addEventListener("pointerdown", onPointer, { passive: true });
      rafId = requestAnimationFrame(tick);
    }

    function stop() {
      running = false;
      try {
        cancelAnimationFrame(rafId);
      } catch {
        // ignore
      }
      window.removeEventListener("resize", resize);
      canvas.removeEventListener("pointerdown", onPointer);
    }

    function getScore() {
      return score;
    }

    return { start, stop, getScore };
  }

  /* ---------------- Events ---------------- */

  function applySetting(partial) {
    state.settings = { ...state.settings, ...partial };
    saveSettings(state.settings);
    syncAppDatasets();
    renderChrome();
  }

  function gotoOnboardingOrToybox() {
    if (!state.settings.onboardingDone) {
      renderWelcome();
      setScreen("welcome");
      return;
    }
    renderToybox();
    setScreen("toybox");
  }

  // Chrome buttons
  $("soundBtn").addEventListener("click", () => {
    const a = String(state.settings.audio || "gentle");
    applySetting({ audio: a === "off" ? "gentle" : "off" });
    sfx("tap");
    renderChrome();
  });

  $("parentBtn").addEventListener("click", () => {
    if (state.screen === "parent") return;
    if (isParentUnlocked()) {
      renderParent();
      setScreen("parent");
      refreshLeaderboard();
      return;
    }
    newGateQuestion();
    renderGate();
    setScreen("gate");
  });

  // Welcome
  $("welcomeStartBtn").addEventListener("click", () => {
    sfx("tap");
    setScreen("setup");
    renderSetup();
  });

  $("welcomeSkipBtn").addEventListener("click", () => {
    sfx("tap");
    applySetting({ onboardingDone: true });
    gotoOnboardingOrToybox();
  });

  // Setup segments
  screenEl("setup").addEventListener("click", (evt) => {
    const t = evt.target && evt.target.closest ? evt.target.closest("button") : null;
    if (!t) return;
    const age = t.getAttribute("data-age");
    const lang = t.getAttribute("data-lang");
    const audio = t.getAttribute("data-audio");
    if (age) {
      applySetting({ age: String(age) });
      renderSetup();
      sfx("tap");
      return;
    }
    if (lang) {
      applySetting({ lang: String(lang) });
      renderWelcome();
      renderSetup();
      renderPrivacy();
      renderToybox();
      renderIntro();
      renderParent();
      sfx("tap");
      return;
    }
    if (audio) {
      applySetting({ audio: String(audio) });
      renderSetup();
      sfx("tap");
    }
  });

  $("setupBackBtn").addEventListener("click", () => {
    sfx("tap");
    setScreen("welcome");
    renderWelcome();
  });

  $("setupContinueBtn").addEventListener("click", () => {
    sfx("tap");
    setScreen("privacy");
    renderPrivacy();
  });

  // Privacy
  $("privacyBackBtn").addEventListener("click", () => {
    sfx("tap");
    setScreen("setup");
    renderSetup();
  });

  $("privacyContinueBtn").addEventListener("click", () => {
    sfx("tap");
    applySetting({ onboardingDone: true });
    renderToybox();
    setScreen("toybox");
  });

  // Toybox tiles
  screenEl("toybox").addEventListener("click", (evt) => {
    const btn = evt.target && evt.target.closest ? evt.target.closest("[data-activity]") : null;
    if (!btn) return;
    const activityId = String(btn.getAttribute("data-activity") || "");
    if (!ACTIVITIES[activityId]) return;
    state.activityId = activityId;
    sfx("tap");
    renderIntro();
    setScreen("intro");
  });

  $("stickerBookBtn").addEventListener("click", () => {
    sfx("tap");
    renderReward({ newStickerId: "", viewOnly: true });
    setScreen("reward");
  });

  // Intro
  $("introBackBtn").addEventListener("click", () => {
    sfx("tap");
    renderToybox();
    setScreen("toybox");
  });

  $("introStartBtn").addEventListener("click", () => {
    sfx("tap");
    setScreen("play");
    startGame();
  });

  // Play HUD
  $("playHomeBtn").addEventListener("click", () => {
    sfx("tap");
    abortRun();
    renderToybox();
    setScreen("toybox");
  });

  $("playDoneBtn").addEventListener("click", () => {
    sfx("tap");
    if (game && typeof game.getScore === "function") finishRun({ score: game.getScore() });
  });

  // Reward
  $("rewardToyboxBtn").addEventListener("click", () => {
    sfx("tap");
    renderToybox();
    setScreen("toybox");
  });

  $("rewardReplayBtn").addEventListener("click", () => {
    sfx("tap");
    setScreen("play");
    startGame();
  });

  // Gate
  $("gateBackBtn").addEventListener("click", () => {
    sfx("tap");
    gotoOnboardingOrToybox();
  });

  screenEl("gate").addEventListener("click", (evt) => {
    const btn = evt.target && evt.target.closest ? evt.target.closest("[data-gate-answer]") : null;
    if (!btn) return;
    const key = String(btn.getAttribute("data-gate-answer") || "");
    if (!key) return;
    if (key === state.gate.correctKey) {
      sfx("ok");
      tgHaptic("ok");
      unlockParentFor(2 * 60_000);
      renderParent();
      setScreen("parent");
      refreshLeaderboard();
    } else {
      sfx("bad");
      tgHaptic("bad");
      newGateQuestion();
      renderGate();
    }
  });

  // Parent
  screenEl("parent").addEventListener("click", (evt) => {
    const t = evt.target && evt.target.closest ? evt.target.closest("button") : null;
    if (!t) return;

    const age = t.getAttribute("data-age");
    const lang = t.getAttribute("data-lang");
    const sess = t.getAttribute("data-session");
    if (age) {
      applySetting({ age: String(age) });
      renderSetup();
      renderIntro();
      renderParent();
      sfx("tap");
      return;
    }
    if (lang) {
      applySetting({ lang: String(lang) });
      renderWelcome();
      renderSetup();
      renderPrivacy();
      renderToybox();
      renderIntro();
      renderParent();
      sfx("tap");
      return;
    }
    if (sess) {
      applySetting({ sessionSec: clamp(int(sess), 60, 600) });
      renderParent();
      sfx("tap");
      return;
    }
    if (t.id === "kidModeToggle") {
      applySetting({ kidMode: !state.settings.kidMode });
      renderParent();
      sfx("tap");
    }
  });

  $("parentCloseBtn").addEventListener("click", () => {
    sfx("tap");
    renderToybox();
    setScreen("toybox");
  });

  $("webLogoutBtn").addEventListener("click", () => {
    const next = webNextPath();
    window.location.href = `/auth/logout?next=${encodeURIComponent(next)}`;
  });

  async function refreshLeaderboard() {
    const lb = $("leaderboardList");
    if (!lb) return;
    lb.innerHTML = "";
    const data = await loadLeaderboard({ gameId: "honey_pop", mode: "standard", days: 7 });
    const rows = data && data.rows ? data.rows : [];
    if (!Array.isArray(rows) || !rows.length) return;
    for (const row of rows.slice(0, 20)) {
      const li = document.createElement("li");
      const name = String(row.name || "Toy");
      const score = int(row.score || 0);
      li.innerHTML = `<span>${escapeHtml(name)}</span><strong>${score}</strong>`;
      lb.appendChild(li);
    }
  }

  /* ---------------- Boot ---------------- */

  (async function boot() {
    syncAppDatasets();

    await loadWebLoginConfig();
    if (!state.inTelegram && state.webLogin.enabled) await loadWebMe();

    renderChrome();
    renderWelcome();
    renderSetup();
    renderPrivacy();
    renderToybox();
    renderIntro();
    newGateQuestion();
    renderGate();
    renderParent();

    const after = String(getQueryParam("after") || "");
    if (after === "login") {
      newGateQuestion();
      renderGate();
      setScreen("gate");
      return;
    }

    gotoOnboardingOrToybox();
  })();
})();
