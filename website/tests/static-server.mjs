import http from 'node:http';
import { createReadStream } from 'node:fs';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const publicDir = path.resolve(__dirname, '../out');  // npm run build first
const mountPrefix = '/averforge';
const port = Number(process.env.PORT || 4173);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon',
  '.woff2': 'font/woff2',
  '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.mp4': 'video/mp4',
  '.webm': 'video/webm',
  '.vtt': 'text/vtt; charset=utf-8',
  '.webmanifest': 'application/manifest+json; charset=utf-8',
};

function parseByteRange(rangeHeader, total) {
  if (!rangeHeader || !rangeHeader.startsWith('bytes=')) {
    return null;
  }
  const match = /^bytes=(\d*)-(\d*)$/.exec(rangeHeader.trim());
  if (!match || (match[1] === '' && match[2] === '')) {
    return { invalid: true };
  }
  if (match[1] === '') {
    const suffix = Number(match[2]);
    if (!Number.isFinite(suffix) || suffix <= 0 || total === 0) {
      return { invalid: true };
    }
    return { invalid: false, start: Math.max(0, total - suffix), end: total - 1 };
  }
  const start = Number(match[1]);
  const end = match[2] === '' ? total - 1 : Math.min(Number(match[2]), total - 1);
  if (!Number.isFinite(start) || !Number.isFinite(end) || total === 0 || start < 0 || start >= total || start > end) {
    return { invalid: true };
  }
  return { invalid: false, start, end };
}

function streamFile(req, res, filePath, statusCode, headers, range) {
  res.writeHead(statusCode, headers);
  if (req.method === 'HEAD') {
    res.end();
    return;
  }
  const stream = range
    ? createReadStream(filePath, { start: range.start, end: range.end })
    : createReadStream(filePath);
  stream.on('error', () => {
    if (!res.headersSent) {
      res.writeHead(500);
    }
    res.end();
  });
  res.on('close', () => {
    stream.destroy();
  });
  stream.pipe(res);
}

const server = http.createServer(async (req, res) => {
  const urlPath = (req.url || '/').split('?')[0];
  if (!urlPath.startsWith(mountPrefix)) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Not mounted outside /averforge/');
    return;
  }

  let rel = urlPath.slice(mountPrefix.length) || '/';
  if (rel === '/') {
    rel = '/index.html';
  }

  const candidate = path.resolve(publicDir, '.' + rel);
  if (!candidate.startsWith(publicDir + path.sep) && candidate !== publicDir) {
    res.writeHead(403);
    res.end('Forbidden');
    return;
  }

  try {
    const info = await stat(candidate);
    if (!info.isFile()) {
      throw new Error('Not a file');
    }
    const ext = path.extname(candidate).toLowerCase();
    const contentType = MIME[ext] || 'application/octet-stream';
    const range = parseByteRange(req.headers.range, info.size);
    if (range?.invalid) {
      res.writeHead(416, {
        'Content-Range': `bytes */${info.size}`,
        'Accept-Ranges': 'bytes',
      });
      res.end();
      return;
    }
    if (range) {
      const chunkSize = range.end - range.start + 1;
      streamFile(
        req,
        res,
        candidate,
        206,
        {
          'Content-Type': contentType,
          'Content-Length': chunkSize,
          'Content-Range': `bytes ${range.start}-${range.end}/${info.size}`,
          'Accept-Ranges': 'bytes',
        },
        range
      );
      return;
    }
    streamFile(
      req,
      res,
      candidate,
      200,
      {
        'Content-Type': contentType,
        'Content-Length': info.size,
        'Accept-Ranges': 'bytes',
      },
      null
    );
  } catch {
    try {
      const notFound = await readFile(path.join(publicDir, '404.html'));
      res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(notFound);
    } catch {
      res.writeHead(404);
      res.end('Not found');
    }
  }
});

server.listen(port, '127.0.0.1', () => {
  console.log(`Static server listening at http://127.0.0.1:${port}${mountPrefix}/`);
});
