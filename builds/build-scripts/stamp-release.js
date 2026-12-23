#!/usr/bin/env node
/**
 * Stamps the PWA service worker with the current build number and records a
 * hash of the Android "shell" (native code, manifest, theme, icon, URL).
 *
 * - Bumping sw.js is what makes installed PWAs / the live APK pick up a new
 *   release; without a content change browsers keep the old worker forever.
 * - The shell hash lets CI reuse the previously published live APK instead of
 *   rebuilding it on every content-only commit.
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = path.resolve(__dirname, '..', '..');
const SHELL_HASH_FILE = path.join(ROOT, 'builds', 'android-shell.sha256');

function writeOutputs(values) {
    const lines = Object.entries(values).map(([key, value]) => `${key}=${value}`);
    const target = process.env.GITHUB_OUTPUT;
    if (target) {
        fs.appendFileSync(target, lines.join('\n') + '\n', 'utf8');
    }
    lines.forEach((line) => console.log(line));
}

function stampServiceWorker() {
    const buildNumber = (process.env.APP_BUILD_NUMBER || '').trim();
    if (!buildNumber) {
        console.log('APP_BUILD_NUMBER not set - service worker left untouched.');
        return;
    }

    const swPath = path.join(ROOT, 'sw.js');
    let sw = fs.readFileSync(swPath, 'utf8');
    const before = sw;
    sw = sw.replace(/const CACHE_NAME = 'nur-ul-quran-cache-v[^']*';/,
        `const CACHE_NAME = 'nur-ul-quran-cache-v${buildNumber}';`);
    if (sw === before) {
        console.warn('CACHE_NAME pattern not found in sw.js');
    } else {
        fs.writeFileSync(swPath, sw, 'utf8');
        console.log(`sw.js cache name -> nur-ul-quran-cache-v${buildNumber}`);
    }

    const registerPath = path.join(ROOT, 'pwa-register.js');
    try {
        let register = fs.readFileSync(registerPath, 'utf8');
        register = register.replace(/sw\.js\?v[0-9A-Za-z._-]+/g, `sw.js?v${buildNumber}`);
        fs.writeFileSync(registerPath, register, 'utf8');
        console.log(`pwa-register.js -> sw.js?v${buildNumber}`);
    } catch (err) {
        console.warn(`Could not stamp pwa-register.js: ${err.message}`);
    }
}

function walk(dir, files, skip) {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        const relative = path.relative(ROOT, full).split(path.sep).join('/');
        if (skip.some((needle) => relative.startsWith(needle))) continue;
        if (entry.isDirectory()) {
            walk(full, files, skip);
        } else if (entry.isFile()) {
            files.push(relative);
        }
    }
}

function shellDigest() {
    const files = [];
    const skip = [
        'builds/android/build/',
        'builds/android/.gradle/',
        'builds/android/app/build/',
        'builds/android/app/src/bundled/assets/',
        'builds/android/release/',
        'builds/android/local.properties'
    ];
    walk(path.join(ROOT, 'builds', 'android'), files, skip);
    ['icon-192.png', 'icon-512.png', 'favicon.png'].forEach((icon) => files.push(icon));
    files.sort();

    const hash = crypto.createHash('sha256');
    for (const relative of files) {
        const full = path.join(ROOT, relative);
        if (!fs.existsSync(full)) continue;
        hash.update(relative.replace(/\\/g, '/'));
        hash.update('\0');
        hash.update(fs.readFileSync(full));
        hash.update('\0');
    }
    return hash.digest('hex');
}

function checkShellHash() {
    const digest = shellDigest();
    let previous = '';
    try {
        previous = fs.readFileSync(SHELL_HASH_FILE, 'utf8').trim();
    } catch (err) {
        previous = '';
    }
    const changed = previous !== digest;
    console.log(`Android shell digest: ${digest} (changed=${changed})`);
    writeOutputs({ shell_hash: digest, shell_changed: changed ? 'true' : 'false' });
    return digest;
}

function writeShellHash() {
    const digest = shellDigest();
    fs.writeFileSync(SHELL_HASH_FILE, digest + '\n', 'utf8');
    console.log(`Stored android shell digest: ${digest}`);
}

const mode = process.argv[2] || 'stamp';
if (mode === 'stamp') {
    stampServiceWorker();
    checkShellHash();
} else if (mode === 'hash') {
    checkShellHash();
} else if (mode === 'write-hash') {
    writeShellHash();
} else {
    console.error(`Unknown mode "${mode}". Use stamp | hash | write-hash.`);
    process.exit(1);
}
