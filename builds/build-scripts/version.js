#!/usr/bin/env node
/**
 * Single source of truth for the app version.
 *
 * The version is persisted in /version.json so it keeps growing even if the
 * GitHub Actions run number is ever reset (renamed workflow, deleted runs).
 *
 *   buildNumber -> friendly patch number  (1.0.<buildNumber>)
 *   versionCode -> Play-Store style integer, always increasing
 *
 * Usage:
 *   node builds/build-scripts/version.js            # bump and write
 *   APP_VERSION_FORCE_NAME=1.0.42 APP_VERSION_FORCE_CODE=1042 \
 *     APP_VERSION_FORCE_BUILD=42 node builds/build-scripts/version.js   # set exactly
 */

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const VERSION_FILE = path.join(ROOT, 'version.json');
const ELECTRON_PACKAGE = path.join(ROOT, 'builds', 'electron', 'package.json');

function readState() {
    try {
        const raw = JSON.parse(fs.readFileSync(VERSION_FILE, 'utf8'));
        return {
            versionName: String(raw.versionName || '1.0.0'),
            versionCode: Number(raw.versionCode || 1),
            buildNumber: Number(raw.buildNumber || 0)
        };
    } catch (err) {
        return { versionName: '1.0.0', versionCode: 1, buildNumber: 0 };
    }
}

function writeOutputs(values) {
    const lines = Object.entries(values).map(([key, value]) => `${key}=${value}`);
    const target = process.env.GITHUB_OUTPUT;
    if (target) {
        fs.appendFileSync(target, lines.join('\n') + '\n', 'utf8');
    }
    lines.forEach((line) => console.log(line));
}

const state = readState();
const forcedName = (process.env.APP_VERSION_FORCE_NAME || '').trim();
const forcedCode = (process.env.APP_VERSION_FORCE_CODE || '').trim();
const forcedBuild = (process.env.APP_VERSION_FORCE_BUILD || '').trim();

let versionName;
let versionCode;
let buildNumber;

if (forcedName && forcedCode) {
    versionName = forcedName;
    versionCode = parseInt(forcedCode, 10);
    buildNumber = parseInt(forcedBuild || String(state.buildNumber), 10) || state.buildNumber;
} else {
    const runNumber = parseInt(process.env.GITHUB_RUN_NUMBER || '0', 10) || 0;
    buildNumber = Math.max(state.buildNumber + 1, runNumber);
    versionCode = Math.max(state.versionCode + 1, 1000 + buildNumber);
    versionName = `1.0.${buildNumber}`;
}

const nextState = {
    versionName,
    versionCode,
    buildNumber,
    updatedAt: new Date().toISOString(),
    repository: process.env.GITHUB_REPOSITORY || 'yasinULLAH/Al-Furqan-Studio'
};

fs.writeFileSync(VERSION_FILE, JSON.stringify(nextState, null, 2) + '\n', 'utf8');

// electron-builder reads the version from package.json.
try {
    const pkg = JSON.parse(fs.readFileSync(ELECTRON_PACKAGE, 'utf8'));
    pkg.version = versionName;
    fs.writeFileSync(ELECTRON_PACKAGE, JSON.stringify(pkg, null, 2) + '\n', 'utf8');
} catch (err) {
    console.warn(`Could not update ${ELECTRON_PACKAGE}: ${err.message}`);
}

writeOutputs({
    version_name: versionName,
    version_code: versionCode,
    build_number: buildNumber,
    tag: `v${versionName}`
});

console.log(`Version ${versionName} (versionCode ${versionCode}, build ${buildNumber})`);
