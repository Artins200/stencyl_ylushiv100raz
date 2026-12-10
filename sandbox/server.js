/**
 * Песочница для файлов — локальный файл-хаб.
 *
 * Принимает файлы любого размера через браузер (drag&drop, выбор, Ctrl+V)
 * и сохраняет их в папку uploads/ прямо в рабочей копии репозитория,
 * откуда агент может их прочитать. Без загрузки на GitHub и без
 * ограничений вложений чата.
 *
 * Запуск: node sandbox/server.js   (порт 8080, слушает 0.0.0.0)
 */

'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = Number(process.env.PORT) || 8080;
const HOST = '0.0.0.0';
const UPLOADS = path.resolve(__dirname, '..', 'uploads');
const INDEX = path.join(__dirname, 'public', 'index.html');

fs.mkdirSync(UPLOADS, { recursive: true });

const MIME_BY_EXT = {
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.bmp': 'image/bmp',
  '.ico': 'image/x-icon',
  '.mp3': 'audio/mpeg',
  '.wav': 'audio/wav',
  '.ogg': 'audio/ogg',
  '.mp4': 'video/mp4',
  '.webm': 'video/webm',
  '.mov': 'video/quicktime',
  '.pdf': 'application/pdf',
  '.txt': 'text/plain; charset=utf-8',
  '.md': 'text/plain; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.csv': 'text/plain; charset=utf-8',
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.zip': 'application/zip',
  '.stencyl': 'application/zip',
};

const EXT_BY_TYPE = {
  'image/png': '.png',
  'image/jpeg': '.jpg',
  'image/gif': '.gif',
  'image/webp': '.webp',
  'image/svg+xml': '.svg',
  'text/plain': '.txt',
  'application/pdf': '.pdf',
  'application/json': '.json',
  'audio/mpeg': '.mp3',
  'audio/wav': '.wav',
  'video/mp4': '.mp4',
  'video/webm': '.webm',
};

function guessMime(name) {
  return MIME_BY_EXT[path.extname(name).toLowerCase()] || 'application/octet-stream';
}

function sanitizeName(raw) {
  let name = '';
  try {
    name = decodeURIComponent(String(raw || ''));
  } catch {
    name = String(raw || '');
  }
  name = name
    .replace(/[\x00-\x1f\x7f]/g, '')
    .replace(/[/\\]/g, '_')
    .replace(/\.{2,}/g, '.')
    .trim();
  if (!name || name === '.' || name === '..') {
    name = `file-${Date.now()}`;
  }
  // Слишком длинные имена укорачиваем, сохраняя расширение.
  if (name.length > 160) {
    const ext = path.extname(name).slice(0, 16);
    name = name.slice(0, 160 - ext.length) + ext;
  }
  return name;
}

function uniqueName(name) {
  const ext = path.extname(name);
  const base = path.basename(name, ext);
  let candidate = name;
  let i = 1;
  while (fs.existsSync(path.join(UPLOADS, candidate))) {
    candidate = `${base} (${i})${ext}`;
    i += 1;
  }
  return candidate;
}

function sendJson(res, code, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(code, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
  });
  res.end(body);
}

function sendText(res, code, text) {
  res.writeHead(code, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end(text);
}

function listFiles() {
  const entries = fs.readdirSync(UPLOADS, { withFileTypes: true });
  const files = [];
  for (const e of entries) {
    if (!e.isFile()) continue;
    const full = path.join(UPLOADS, e.name);
    try {
      const st = fs.statSync(full);
      files.push({
        name: e.name,
        size: st.size,
        mtime: st.mtimeMs,
        type: guessMime(e.name),
      });
    } catch {
      /* файл мог исчезнуть между readdir и stat */
    }
  }
  files.sort((a, b) => b.mtime - a.mtime);
  return files;
}

function readBodyToFile(req, destPath) {
  return new Promise((resolve, reject) => {
    const out = fs.createWriteStream(destPath);
    let size = 0;
    req.on('data', (chunk) => {
      size += chunk.length;
    });
    req.on('error', (err) => {
      out.destroy();
      fs.promises.unlink(destPath).catch(() => {});
      reject(err);
    });
    req.on('end', () => {
      out.end(() => resolve(size));
    });
    req.pipe(out);
  });
}

function readBodyText(req, limit = 20 * 1024 * 1024) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on('data', (chunk) => {
      size += chunk.length;
      if (size > limit) {
        reject(new Error('слишком большой текст'));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on('error', reject);
    req.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')));
  });
}

function safeFilePath(name) {
  const clean = sanitizeName(name);
  const full = path.resolve(UPLOADS, clean);
  if (!full.startsWith(UPLOADS + path.sep)) return null;
  return full;
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
  const p = decodeURIComponent(url.pathname);

  try {
    // --- Страница ---
    if (req.method === 'GET' && (p === '/' || p === '/index.html')) {
      const html = await fs.promises.readFile(INDEX);
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end(html);
      return;
    }

    // --- Список файлов ---
    if (req.method === 'GET' && p === '/api/files') {
      const files = listFiles();
      sendJson(res, 200, {
        files,
        totalSize: files.reduce((s, f) => s + f.size, 0),
        uploadsDir: UPLOADS,
      });
      return;
    }

    // --- Загрузка файла (raw body) ---
    if (req.method === 'POST' && p === '/upload') {
      const rawName = req.headers['x-file-name'] || `file-${Date.now()}`;
      let name = sanitizeName(rawName);
      const type = String(req.headers['content-type'] || '').split(';')[0].trim().toLowerCase();
      if (!path.extname(name) && EXT_BY_TYPE[type]) name += EXT_BY_TYPE[type];
      name = uniqueName(name);
      const dest = path.join(UPLOADS, name);
      const size = await readBodyToFile(req, dest);
      const st = await fs.promises.stat(dest);
      sendJson(res, 201, {
        ok: true,
        file: { name, size: st.size, mtime: st.mtimeMs, type: guessMime(name) },
        received: size,
      });
      console.log(`[upload] ${name} (${size} байт)`);
      return;
    }

    // --- Заметка (текст) ---
    if (req.method === 'POST' && p === '/note') {
      const text = await readBodyText(req);
      const ts = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
      const name = uniqueName(`заметка-${ts}.txt`);
      await fs.promises.writeFile(path.join(UPLOADS, name), text, 'utf8');
      const st = await fs.promises.stat(path.join(UPLOADS, name));
      sendJson(res, 201, {
        ok: true,
        file: { name, size: st.size, mtime: st.mtimeMs, type: 'text/plain; charset=utf-8' },
      });
      console.log(`[note] ${name}`);
      return;
    }

    // --- Скачивание / просмотр ---
    if (req.method === 'GET' && p.startsWith('/files/')) {
      const full = safeFilePath(p.slice('/files/'.length));
      if (!full || !fs.existsSync(full) || !fs.statSync(full).isFile()) {
        sendText(res, 404, 'Файл не найден');
        return;
      }
      const name = path.basename(full);
      const mime = guessMime(name);
      const inline = /^(image|video|audio|text|application\/json|application\/pdf)/.test(mime);
      res.writeHead(200, {
        'Content-Type': mime,
        'Content-Length': fs.statSync(full).size,
        'Content-Disposition': `${inline ? 'inline' : 'attachment'}; filename*=UTF-8''${encodeURIComponent(name)}`,
        'Cache-Control': 'no-store',
      });
      fs.createReadStream(full).pipe(res);
      return;
    }

    // --- Удаление одного файла ---
    if (req.method === 'DELETE' && p.startsWith('/api/files/')) {
      const full = safeFilePath(p.slice('/api/files/'.length));
      if (!full || !fs.existsSync(full)) {
        sendJson(res, 404, { ok: false, error: 'файл не найден' });
        return;
      }
      await fs.promises.unlink(full);
      sendJson(res, 200, { ok: true, deleted: path.basename(full) });
      console.log(`[delete] ${path.basename(full)}`);
      return;
    }

    // --- Очистка всего ---
    if (req.method === 'POST' && p === '/api/clear') {
      const files = listFiles();
      for (const f of files) {
        await fs.promises.unlink(path.join(UPLOADS, f.name)).catch(() => {});
      }
      sendJson(res, 200, { ok: true, deleted: files.length });
      console.log(`[clear] удалено ${files.length}`);
      return;
    }

    sendText(res, 404, 'Не найдено');
  } catch (err) {
    console.error('[error]', err);
    if (!res.headersSent) sendJson(res, 500, { ok: false, error: String(err && err.message || err) });
    else res.end();
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Песочница запущена: http://${HOST}:${PORT}/`);
  console.log(`Файлы сохраняются в: ${UPLOADS}`);
});
