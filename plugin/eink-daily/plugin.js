// Eink Daily 設定頁：改寫外掛資料夾裡的 config.json，device.json 以 {cfg.KEY} 組出下載網址與存放位置。
// 外掛附有預設 config.json，不設定也能用；檔案不見時用預設值重建。
CrossPoint.registerPlugin(async (container, api) => {
  const SITE = 'https://notoriouslab.github.io/eink-daily';
  const CONFIG_PATH = String(api.dir).replace(/\/+$/, '') + '/config.json';
  const DEST_ONLY = '/sleep.bmp';
  const DEST_ROTATE = '/sleep/eink-daily.bmp';
  const DEFAULTS = { series: 'daily-strength', lang: 'zh', size: '480x800', dest: DEST_ONLY };
  // 抓不到 series.json（例如手機連的是閱讀器熱點、沒有網路）時用這份
  const BUILTIN = {
    sizes: ['480x800', '528x792', '540x960', '552x768'],
    series: [{ id: 'daily-strength', title: '每日得力一分鐘', langs: [{ id: 'zh', title: '中文' }] }],
  };
  // 介面語言跟著瀏覽器：中文顯示中文，其他一律英文（plugin API 沒有提供閱讀器的介面語言）
  const ZH = /^zh\b/i.test(navigator.language || '');
  const T = ZH ? {
    loading: '讀取設定中…', series: '系列', lang: '語言', size: '螢幕尺寸', dest: '存放位置',
    destOnly: '只顯示每日圖（/sleep.bmp）', destRotate: '加入輪播（/sleep/eink-daily.bmp）',
    save: '儲存', reset: '恢復預設', preview: '今天的睡眠畫面',
    help: '每次闔上閱讀器時下載當天的圖。請把睡眠畫面設成 Custom（或 Cover + Custom）：Settings &gt; Display &gt; Sleep Screen。',
    confirmDelete: 'SD 卡根目錄的 sleep.bmp 會蓋過輪播。要刪除它嗎？',
    saved: '已儲存。下次闔上閱讀器時生效。', resetDone: '已恢復預設。', error: '錯誤：',
    detected: (s) => '偵測到螢幕是 ' + s + '，與目前設定不同，已幫你選好，按「儲存」套用。',
    configured: '已設定。可在下方修改後按「儲存」。',
    created: (s) => '已建立預設設定（螢幕 ' + s + '）。', notConfigured: '尚未設定：',
  } : {
    loading: 'Loading settings…', series: 'Series', lang: 'Language', size: 'Screen size', dest: 'Save to',
    destOnly: 'Daily picture only (/sleep.bmp)', destRotate: 'Add to rotation (/sleep/eink-daily.bmp)',
    save: 'Save', reset: 'Reset to defaults', preview: "Today's sleep screen",
    help: "Downloads today's picture each time the reader goes to sleep. Set the sleep screen to Custom (or Cover + Custom): Settings &gt; Display &gt; Sleep Screen.",
    confirmDelete: 'sleep.bmp in the root of the SD card overrides the rotation. Delete it?',
    saved: 'Saved. Takes effect the next time the reader sleeps.', resetDone: 'Reset to defaults.', error: 'Error: ',
    detected: (s) => 'Detected a ' + s + ' screen, different from the saved setting. It is selected below; press Save to apply.',
    configured: 'Configured. Change below and press Save.',
    created: (s) => 'Created the default settings (screen ' + s + ').', notConfigured: 'Not configured yet: ',
  };
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  container.innerHTML =
    '<h2>' + esc(api.title) + '</h2>' +
    '<p id="ed-status">' + T.loading + '</p>' +
    '<div class="setting-row"><span class="setting-name">' + T.series + '</span>' +
    '<span class="setting-control"><select id="ed-series"></select></span></div>' +
    '<div class="setting-row"><span class="setting-name">' + T.lang + '</span>' +
    '<span class="setting-control"><select id="ed-lang"></select></span></div>' +
    '<div class="setting-row"><span class="setting-name">' + T.size + '</span>' +
    '<span class="setting-control"><select id="ed-size"></select></span></div>' +
    '<div class="setting-row"><span class="setting-name">' + T.dest + '</span>' +
    '<span class="setting-control"><select id="ed-dest">' +
    '<option value="' + DEST_ONLY + '">' + T.destOnly + '</option>' +
    '<option value="' + DEST_ROTATE + '">' + T.destRotate + '</option>' +
    '</select></span></div>' +
    '<div class="setting-row">' +
    '<button type="button" class="btn-small btn-add" id="ed-save">' + T.save + '</button> ' +
    '<button type="button" class="btn-small" id="ed-reset">' + T.reset + '</button>' +
    '</div>' +
    '<p><img id="ed-preview" alt="' + T.preview + '" width="160" style="border:1px solid #ccc;display:none"></p>' +
    '<p style="color:#666">' + T.help + '</p>';

  const $ = (id) => document.getElementById(id);
  const status = (t) => { $('ed-status').textContent = t; };

  async function getJson(url) {
    try {
      const r = await fetch(url, { cache: 'no-store' });
      return r.ok ? await r.json() : null;
    } catch (e) {
      return null;
    }
  }

  // 閱讀器回報的面板尺寸（X4 為 800×480 橫向）換成直拿的「寬x高」，找最接近的一組
  async function detectSize(sizes) {
    const st = await getJson('/api/status/fast');
    if (!st || !(st.displayWidth > 0) || !(st.displayHeight > 0)) return null;
    const w = Math.min(st.displayWidth, st.displayHeight);
    const h = Math.max(st.displayWidth, st.displayHeight);
    const exact = w + 'x' + h;
    if (sizes.includes(exact)) return exact;
    let best = null;
    let bestScore = Infinity;
    for (const s of sizes) {
      const [sw, sh] = s.split('x').map(Number);
      const score = Math.abs(sw - w) + Math.abs(sh - h);
      if (score < bestScore) { best = s; bestScore = score; }
    }
    return best;
  }

  // 不存在的資料夾也回 200 與空陣列，所以一律到上一層的清單裡找
  async function exists(dir, name, isDirectory = false) {
    const list = await getJson('/api/files?path=' + encodeURIComponent(dir));
    return Array.isArray(list) && list.some((f) => f.name === name && !!f.isDirectory === isDirectory);
  }

  async function post(url, form) {
    const r = await fetch(url, { method: 'POST', body: new URLSearchParams(form) });
    if (!r.ok) throw new Error(url + ' ' + r.status);
  }

  // 網路上的系列清單要先驗過：值會組進下載網址，只收小寫英數與連字號、尺寸只收「寬x高」
  const ID = /^[a-z0-9-]+$/;
  function valid(c) {
    return !!c && Array.isArray(c.sizes) && c.sizes.length > 0 && c.sizes.every((s) => /^\d+x\d+$/.test(s)) &&
      Array.isArray(c.series) && c.series.length > 0 && c.series.every((s) => ID.test(s.id) &&
        Array.isArray(s.langs) && s.langs.length > 0 && s.langs.every((l) => ID.test(l.id)));
  }
  const remote = await getJson(SITE + '/series.json');
  const catalog = valid(remote) ? remote : BUILTIN;
  let detected = null; // 偵測到的螢幕尺寸，恢復預設時保留

  function fillLangs(seriesId, lang) {
    const s = catalog.series.find((x) => x.id === seriesId) || catalog.series[0];
    $('ed-lang').innerHTML = s.langs.map((l) => '<option value="' + esc(l.id) + '">' + esc(l.title) + '</option>').join('');
    if (lang) $('ed-lang').value = lang;
  }

  $('ed-series').innerHTML = catalog.series.map((s) => '<option value="' + esc(s.id) + '">' + esc(s.title) + '</option>').join('');
  $('ed-size').innerHTML = catalog.sizes.map((s) => '<option value="' + esc(s) + '">' + esc(s.replace('x', '×')) + '</option>').join('');
  $('ed-series').onchange = () => fillLangs($('ed-series').value);

  function fill(cfg) {
    $('ed-series').value = cfg.series;
    fillLangs(cfg.series, cfg.lang);
    $('ed-size').value = cfg.size;
    $('ed-dest').value = cfg.dest === DEST_ROTATE ? DEST_ROTATE : DEST_ONLY;
    const img = $('ed-preview');
    img.onerror = () => { img.style.display = 'none'; };
    img.onload = () => { img.style.display = ''; };
    img.src = SITE + '/' + cfg.series + '/' + cfg.lang + '/today-preview.png';
  }

  function current() {
    return { series: $('ed-series').value, lang: $('ed-lang').value, size: $('ed-size').value, dest: $('ed-dest').value };
  }

  function writeConfig(cfg) {
    return api.writeFile(CONFIG_PATH, btoa(JSON.stringify(cfg))); // 字串會被當成 base64
  }

  async function save(cfg) {
    if (cfg.dest === DEST_ROTATE) {
      if (!(await exists('/', 'sleep', true))) await post('/mkdir', { name: 'sleep', path: '/' });
      // 根目錄的 sleep.bmp 存在時會蓋過輪播
      if (await exists('/', 'sleep.bmp')) {
        if (confirm(T.confirmDelete)) await post('/delete', { path: '/sleep.bmp' });
      }
    } else if (await exists('/sleep', 'eink-daily.bmp')) {
      await post('/delete', { path: DEST_ROTATE }); // 改回只顯示每日圖時，輪播裡的舊圖一併移除
    }
    await writeConfig(cfg);
    fill(cfg);
  }

  $('ed-save').onclick = async () => {
    try { await save(current()); status(T.saved); } catch (e) { status(T.error + e.message); }
  };
  $('ed-reset').onclick = async () => {
    try { await save({ ...DEFAULTS, size: detected || DEFAULTS.size }); status(T.resetDone); } catch (e) { status(T.error + e.message); }
  };

  let cfg = null;
  try {
    const r = await fetch('/download?path=' + encodeURIComponent(CONFIG_PATH));
    if (r.ok) cfg = JSON.parse(await r.text());
  } catch (e) {
    cfg = null;
  }
  detected = await detectSize(catalog.sizes);
  if (cfg) {
    cfg = { ...DEFAULTS, ...cfg };
    fill(cfg);
    status(detected && detected !== cfg.size
      ? T.detected(detected.replace('x', '×'))
      : T.configured);
    if (detected && detected !== cfg.size) $('ed-size').value = detected;
  } else {
    cfg = { ...DEFAULTS, size: detected || DEFAULTS.size };
    fill(cfg);
    try { await writeConfig(cfg); status(T.created(cfg.size.replace('x', '×'))); } catch (e) { status(T.notConfigured + e.message); }
  }
});
