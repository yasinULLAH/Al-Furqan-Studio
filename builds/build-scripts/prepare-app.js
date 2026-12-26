const fs = require('fs');
const path = require('path');
const https = require('https');
const http = require('http');

const ROOT_DIR = path.resolve(__dirname, '..', '..');
const CACHE_DIR = path.join(ROOT_DIR, '.cache_libs');
const GFONTS_DIR = path.join(CACHE_DIR, 'gfonts');
const CHROME_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36';

const LIBS = [
    { url: 'https://cdn.jsdelivr.net/npm/vis-network@latest/dist/vis-network.min.js', file: 'vis-network.min.js' },
    { url: 'https://cdnjs.cloudflare.com/ajax/libs/diff_match_patch/20121119/diff_match_patch.js', file: 'diff_match_patch.js' },
    { url: 'https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js', file: 'html2pdf.bundle.min.js' },
    { url: 'https://cdn.jsdelivr.net/npm/gun@0.2020.1240/gun.js', file: 'gun.js' },
    { url: 'https://unpkg.com/mqtt@5.3.5/dist/mqtt.min.js', file: 'mqtt.min.js' },
    { url: 'https://unpkg.com/peerjs@1.5.2/dist/peerjs.min.js', file: 'peerjs.min.js' },
    { url: 'https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js', file: 'qrcode.min.js' },
    { url: 'https://unpkg.com/html5-qrcode@2.3.8/html5-qrcode.min.js', file: 'html5-qrcode.min.js' },
    { url: 'https://cdn.jsdelivr.net/npm/docx@9.5.0/dist/index.iife.min.js', file: 'docx.iife.min.js' },
    { url: 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js', file: 'html2canvas.min.js' },
    { url: 'https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js', file: 'jszip.min.js' }
];

const DATA_FILES = [
    { src: path.join(ROOT_DIR, 'data new.AM'), name: 'data new.AM' },
    { src: path.join(ROOT_DIR, 'dataENG.AM'), name: 'dataENG.AM' },
    { src: path.join(ROOT_DIR, 'dataBNG.AM'), name: 'dataBNG.AM' },
    { src: path.join(ROOT_DIR, 'dataPS.AM'), name: 'dataPS.AM' },
    { src: path.join(ROOT_DIR, 'data5 new.AM'), name: 'data5 new.AM' },
    { src: path.join(ROOT_DIR, 'word2.AM'), name: 'word2.AM' },
    { src: path.join(ROOT_DIR, 'info.csv'), name: 'info.csv' },
    { src: path.join(ROOT_DIR, 'manifest.json'), name: 'manifest.json' },
    { src: path.join(ROOT_DIR, 'sw.js'), name: 'sw.js' },
    { src: path.join(ROOT_DIR, 'pwa-register.js'), name: 'pwa-register.js' },
    { src: path.join(ROOT_DIR, 'favicon.png'), name: 'favicon.png' },
    { src: path.join(ROOT_DIR, 'icon-192.png'), name: 'icon-192.png' },
    { src: path.join(ROOT_DIR, 'icon-512.png'), name: 'icon-512.png' }
];

// Full Maktaba Jibreel pack (Tafsir Hub + Duas) must be bundled for offline native builds.
const MAKTABA_SRC = path.join(ROOT_DIR, 'data', 'maktaba');
const WBW_SRC = path.join(ROOT_DIR, 'data', 'wbw');

const FONTS = [
    { src: path.join(ROOT_DIR, 'archive', 'html-versions', 'app_backup', 'db.onlinewebfonts.com', 't', 'f0034555c887b9dbfb67c6fd228d8f33.woff2'), name: 'f0034555c887b9dbfb67c6fd228d8f33.woff2' },
    { src: path.join(ROOT_DIR, 'archive', 'html-versions', 'app_backup', 'db.onlinewebfonts.com', 't', 'f0034555c887b9dbfb67c6fd228d8f33.woff'), name: 'f0034555c887b9dbfb67c6fd228d8f33.woff' },
    { src: path.join(ROOT_DIR, 'archive', 'html-versions', 'app_backup', 'db.onlinewebfonts.com', 't', 'f0034555c887b9dbfb67c6fd228d8f33.ttf'), name: 'f0034555c887b9dbfb67c6fd228d8f33.ttf' }
];

function fetchBuffer(url, headers = {}, redirects = 0) {
    return new Promise((resolve, reject) => {
        const client = url.startsWith('https') ? https : http;
        const req = client.get(url, { headers }, (res) => {
            if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
                res.resume();
                if (redirects >= 5) {
                    return reject(new Error(`Too many redirects for ${url}`));
                }
                let redirectUrl = res.headers.location;
                if (!redirectUrl.startsWith('http')) {
                    redirectUrl = new URL(redirectUrl, new URL(url)).toString();
                }
                return fetchBuffer(redirectUrl, headers, redirects + 1).then(resolve, reject);
            }
            if (res.statusCode !== 200) {
                res.resume();
                return reject(new Error(`Failed to download ${url}: HTTP ${res.statusCode}`));
            }
            const chunks = [];
            res.on('data', (chunk) => chunks.push(chunk));
            res.on('end', () => resolve(Buffer.concat(chunks)));
            res.on('error', reject);
        });
        req.on('error', reject);
    });
}

async function download(url, dest) {
    let lastError = null;
    for (let attempt = 1; attempt <= 3; attempt++) {
        try {
            const buffer = await fetchBuffer(url);
            if (!buffer || buffer.length === 0) {
                throw new Error(`Empty response for ${url}`);
            }
            fs.writeFileSync(dest, buffer);
            return;
        } catch (err) {
            lastError = err;
            console.warn(`Download attempt ${attempt} failed for ${url}: ${err.message}`);
            await new Promise((resolve) => setTimeout(resolve, attempt * 1500));
        }
    }
    throw lastError || new Error(`Failed to download ${url}`);
}

async function bundleGoogleFonts(htmlContent) {
    const linkPattern = /<link[^>]*href="(https:\/\/fonts\.googleapis\.com\/css2\?[^"]*)"[^>]*>/i;
    const match = htmlContent.match(linkPattern);
    if (!match) {
        return { html: htmlContent, fonts: null };
    }

    try {
        const cssUrl = match[1].replace(/&amp;/g, '&');
        const cssBuffer = await fetchBuffer(cssUrl, { 'User-Agent': CHROME_UA });
        let cssText = cssBuffer.toString('utf8');
        if (!/fonts\.gstatic\.com/.test(cssText)) {
            throw new Error('Unexpected Google Fonts stylesheet response');
        }

        fs.mkdirSync(GFONTS_DIR, { recursive: true });
        fs.writeFileSync(path.join(GFONTS_DIR, 'google-fonts.css'), cssText, 'utf8');

        const urlRegex = /url\((['"]?)(https:\/\/fonts\.gstatic\.com\/[^)'"]+)\1\)/g;
        const uniqueUrls = [...new Set([...cssText.matchAll(urlRegex)].map((m) => m[2]))];
        const files = [];
        let index = 0;

        for (const fontUrl of uniqueUrls) {
            index += 1;
            const baseName = path.basename(new URL(fontUrl).pathname) || 'font.woff2';
            const localName = `${String(index).padStart(3, '0')}_${baseName}`;
            const cachedFile = path.join(GFONTS_DIR, localName);
            if (!fs.existsSync(cachedFile) || fs.statSync(cachedFile).size === 0) {
                console.log(`Downloading Google font ${localName}...`);
                await download(fontUrl, cachedFile);
            }
            files.push({ cacheFile: cachedFile, name: localName });
            cssText = cssText.split(fontUrl).join(`gfonts/${localName}`);
        }

        fs.writeFileSync(path.join(GFONTS_DIR, 'google-fonts.css'), cssText, 'utf8');
        const localLink = '<link rel="stylesheet" href="fonts/google-fonts.css">';
        let bundledHtml = htmlContent.replace(match[0], localLink);
        bundledHtml = bundledHtml
            .replace(/\s*<link[^>]*rel="preconnect"[^>]*href="https:\/\/fonts\.googleapis\.com"[^>]*>/gi, '')
            .replace(/\s*<link[^>]*rel="preconnect"[^>]*href="https:\/\/fonts\.gstatic\.com"[^>]*>/gi, '');
        console.log(`Bundled Google Fonts locally (${files.length} font files).`);
        return { html: bundledHtml, fonts: { files } };
    } catch (err) {
        console.warn(`Google Fonts could not be bundled locally (${err.message}); keeping remote link.`);
        return { html: htmlContent, fonts: null };
    }
}

function copyMaktaba(destDir) {
    if (!fs.existsSync(MAKTABA_SRC)) {
        throw new Error(`Missing Maktaba data directory: ${MAKTABA_SRC}`);
    }
    const destMaktaba = path.join(destDir, 'data', 'maktaba');
    fs.mkdirSync(path.dirname(destMaktaba), { recursive: true });
    fs.cpSync(MAKTABA_SRC, destMaktaba, { recursive: true, force: true });
    return destMaktaba;
}

function copyWbw(destDir) {
    if (!fs.existsSync(WBW_SRC)) {
        throw new Error(`Missing WBW data directory: ${WBW_SRC}`);
    }
    const destWbw = path.join(destDir, 'data', 'wbw');
    fs.mkdirSync(path.dirname(destWbw), { recursive: true });
    fs.cpSync(WBW_SRC, destWbw, { recursive: true, force: true });
    return destWbw;
}

function getDirectoryStats(dir) {
    let files = 0;
    let bytes = 0;
    const stack = [dir];
    while (stack.length) {
        const current = stack.pop();
        for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
            const full = path.join(current, entry.name);
            if (entry.isDirectory()) {
                stack.push(full);
            } else if (entry.isFile()) {
                files += 1;
                bytes += fs.statSync(full).size;
            }
        }
    }
    return { files, bytes };
}

function verifyDestination(destDir, bundledFonts) {
    const requiredFiles = [
        'index.html',
        ...DATA_FILES.map((item) => item.name),
        ...LIBS.map((item) => path.join('libs', item.file)),
        ...FONTS.map((item) => path.join('fonts', item.name)),
        path.join('data', 'maktaba', 'quran', 'manifest.json'),
        path.join('data', 'maktaba', 'duas', 'duas.json'),
        path.join('data', 'wbw', 'manifest.json')
    ];

    const missing = requiredFiles.filter((rel) => !fs.existsSync(path.join(destDir, rel)));
    if (missing.length) {
        throw new Error(`Prepared build is missing required files:\n - ${missing.join('\n - ')}`);
    }

    if (bundledFonts) {
        const fontCss = path.join(destDir, 'fonts', 'google-fonts.css');
        if (!fs.existsSync(fontCss)) {
            throw new Error('Missing bundled Google Fonts stylesheet in prepared build.');
        }
        for (const font of bundledFonts.files) {
            if (!fs.existsSync(path.join(destDir, 'fonts', 'gfonts', font.name))) {
                throw new Error(`Missing bundled Google font file: ${font.name}`);
            }
        }
    }

    const quranManifestPath = path.join(destDir, 'data', 'maktaba', 'quran', 'manifest.json');
    const quranManifest = JSON.parse(fs.readFileSync(quranManifestPath, 'utf8'));
    const chunkIds = new Set();
    for (const ranges of Object.values(quranManifest.surahs || {})) {
        if (!Array.isArray(ranges)) continue;
        for (const row of ranges) {
            if (Array.isArray(row) && row[2]) chunkIds.add(String(row[2]));
        }
    }
    if (chunkIds.size === 0) {
        throw new Error('Maktaba quran manifest contains no chunk references.');
    }
    const missingChunks = [...chunkIds].filter((id) => !fs.existsSync(path.join(destDir, 'data', 'maktaba', 'quran', 'chunks', `${id}.json`)));
    if (missingChunks.length) {
        throw new Error(`Prepared build is missing ${missingChunks.length} Maktaba chunk(s): ${missingChunks.slice(0, 10).join(', ')}`);
    }

    const extManifestPath = path.join(destDir, 'data', 'maktaba', 'quran_ext', 'manifest.json');
    if (fs.existsSync(extManifestPath)) {
        const missingExtChunks = [...chunkIds].filter((id) => !fs.existsSync(path.join(destDir, 'data', 'maktaba', 'quran_ext', 'chunks', `${id}.json`)));
        if (missingExtChunks.length) {
            throw new Error(`Prepared build is missing ${missingExtChunks.length} Maktaba extension chunk(s): ${missingExtChunks.slice(0, 10).join(', ')}`);
        }
    }

    const wbwManifestPath = path.join(destDir, 'data', 'wbw', 'manifest.json');
    const wbwManifest = JSON.parse(fs.readFileSync(wbwManifestPath, 'utf8'));
    const wbwFiles = (wbwManifest.languages || []).map((l) => l.file).filter(Boolean);
    if (wbwManifest.translit && wbwManifest.translit.file) {
        wbwFiles.push(wbwManifest.translit.file);
    }
    const missingWbw = wbwFiles.filter((file) => !fs.existsSync(path.join(destDir, 'data', 'wbw', file)));
    if (missingWbw.length) {
        throw new Error(`Prepared build is missing ${missingWbw.length} WBW file(s): ${missingWbw.slice(0, 10).join(', ')}`);
    }

    const stats = getDirectoryStats(destDir);
    console.log(`Verified ${destDir}: ${stats.files} files, ${(stats.bytes / (1024 * 1024)).toFixed(1)} MB, ${chunkIds.size} Maktaba chunks, ${wbwFiles.length} WBW packs.`);
}

async function prepare() {
    const targetArg = process.argv[2] || 'all';
    const validTargets = ['all', 'android', 'electron'];
    if (!validTargets.includes(targetArg)) {
        throw new Error(`Unknown target "${targetArg}". Use one of: ${validTargets.join(', ')}`);
    }

    fs.mkdirSync(CACHE_DIR, { recursive: true });

    for (const item of LIBS) {
        const cachedFile = path.join(CACHE_DIR, item.file);
        if (!fs.existsSync(cachedFile) || fs.statSync(cachedFile).size === 0) {
            console.log(`Downloading ${item.file}...`);
            await download(item.url, cachedFile);
        }
    }

    let htmlContent = fs.readFileSync(path.join(ROOT_DIR, 'index.html'), 'utf8');

    for (const item of LIBS) {
        htmlContent = htmlContent.split(item.url).join(`libs/${item.file}`);
    }

    htmlContent = htmlContent.split('https://db.onlinewebfonts.com/t/f0034555c887b9dbfb67c6fd228d8f33.woff2').join('fonts/f0034555c887b9dbfb67c6fd228d8f33.woff2');
    htmlContent = htmlContent.split('https://db.onlinewebfonts.com/t/f0034555c887b9dbfb67c6fd228d8f33.woff').join('fonts/f0034555c887b9dbfb67c6fd228d8f33.woff');
    htmlContent = htmlContent.split('https://db.onlinewebfonts.com/t/f0034555c887b9dbfb67c6fd228d8f33.ttf').join('fonts/f0034555c887b9dbfb67c6fd228d8f33.ttf');

    const fontResult = await bundleGoogleFonts(htmlContent);
    htmlContent = fontResult.html;
    const bundledFonts = fontResult.fonts;

    for (const font of FONTS) {
        if (!fs.existsSync(font.src)) {
            throw new Error(`Missing local font source: ${font.src}`);
        }
    }

    const destinations = [];
    if (targetArg === 'all' || targetArg === 'android') {
        // Flavor source set: only the "bundled" APK carries these assets, so the
        // "live" shell stays tiny even after a bundled prepare run.
        destinations.push(path.join(ROOT_DIR, 'builds', 'android', 'app', 'src', 'bundled', 'assets'));
    }
    if (targetArg === 'all' || targetArg === 'electron') {
        destinations.push(path.join(ROOT_DIR, 'builds', 'electron', 'app'));
    }

    for (const destDir of destinations) {
        fs.mkdirSync(destDir, { recursive: true });
        const libsDir = path.join(destDir, 'libs');
        const fontsDir = path.join(destDir, 'fonts');
        fs.mkdirSync(libsDir, { recursive: true });
        fs.mkdirSync(fontsDir, { recursive: true });

        fs.writeFileSync(path.join(destDir, 'index.html'), htmlContent, 'utf8');

        for (const item of LIBS) {
            fs.copyFileSync(path.join(CACHE_DIR, item.file), path.join(libsDir, item.file));
        }

        for (const f of FONTS) {
            fs.copyFileSync(f.src, path.join(fontsDir, f.name));
        }

        if (bundledFonts) {
            fs.copyFileSync(path.join(GFONTS_DIR, 'google-fonts.css'), path.join(fontsDir, 'google-fonts.css'));
            const gfontsDest = path.join(fontsDir, 'gfonts');
            fs.mkdirSync(gfontsDest, { recursive: true });
            for (const font of bundledFonts.files) {
                fs.copyFileSync(font.cacheFile, path.join(gfontsDest, font.name));
            }
        }

        for (const item of DATA_FILES) {
            if (!fs.existsSync(item.src)) {
                throw new Error(`Missing bundled data file: ${item.src}`);
            }
            fs.copyFileSync(item.src, path.join(destDir, item.name));
        }

        copyMaktaba(destDir);
        copyWbw(destDir);
        verifyDestination(destDir, bundledFonts);
    }

    if (targetArg === 'all' || targetArg === 'android') {
        const androidDrawableDir = path.join(ROOT_DIR, 'builds', 'android', 'app', 'src', 'main', 'res', 'drawable');
        fs.mkdirSync(androidDrawableDir, { recursive: true });
        fs.copyFileSync(path.join(ROOT_DIR, 'icon-192.png'), path.join(androidDrawableDir, 'ic_launcher.png'));
    }

    if (targetArg === 'all' || targetArg === 'electron') {
        const electronDir = path.join(ROOT_DIR, 'builds', 'electron');
        fs.mkdirSync(electronDir, { recursive: true });
        fs.copyFileSync(path.join(ROOT_DIR, 'icon-512.png'), path.join(electronDir, 'icon.png'));
    }

    console.log('Preparation completed successfully.');
}

prepare().catch((err) => {
    console.error(err);
    process.exit(1);
});
