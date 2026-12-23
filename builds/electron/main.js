const { app, BrowserWindow, protocol, net, shell, session } = require('electron');
const path = require('path');
const url = require('url');
const fs = require('fs');

// A privileged, secure custom scheme gives the bundled app a normal web origin
// (instead of file://), so localStorage, IndexedDB, fetch, clipboard and the
// app's own service worker all behave exactly like they do online.
protocol.registerSchemesAsPrivileged([
    {
        scheme: 'app',
        privileges: {
            standard: true,
            secure: true,
            supportFetchAPI: true,
            corsEnabled: true,
            stream: true
        }
    }
]);

const APP_ORIGIN = 'app://localhost';

function isInternal(target) {
    try {
        return new URL(target).protocol === 'app:';
    } catch (err) {
        return false;
    }
}

function openExternal(target) {
    try {
        if (/^https?:/i.test(target) || /^mailto:/i.test(target)) {
            shell.openExternal(target);
        }
    } catch (err) {
        // ignore
    }
}

function createWindow() {
    const win = new BrowserWindow({
        show: false,
        fullscreen: true,
        autoHideMenuBar: true,
        backgroundColor: '#0B2E28',
        icon: path.join(__dirname, 'icon.png'),
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            sandbox: true,
            webSecurity: true,
            spellcheck: true,
            backgroundThrottling: false
        }
    });

    win.removeMenu();
    win.setMenuBarVisibility(false);

    win.once('ready-to-show', () => {
        win.show();
        win.focus();
    });

    win.loadURL(`${APP_ORIGIN}/index.html`);

    // Links that point outside the app open in the user's real browser instead
    // of creating an empty Electron window.
    win.webContents.setWindowOpenHandler(({ url: target }) => {
        openExternal(target);
        return { action: 'deny' };
    });

    win.webContents.on('will-navigate', (event, target) => {
        if (!isInternal(target)) {
            event.preventDefault();
            openExternal(target);
        }
    });

    win.webContents.on('before-input-event', (event, input) => {
        if (input.type !== 'keyDown') return;
        if (input.key === 'F11') {
            win.setFullScreen(!win.isFullScreen());
            event.preventDefault();
        } else if (input.key === 'Escape' && win.isFullScreen()) {
            win.setFullScreen(false);
            event.preventDefault();
        }
    });
}

// Keep downloads tidy: default every file into the user's Downloads folder.
app.whenReady().then(() => {
    protocol.handle('app', (request) => {
        const parsed = new URL(request.url);
        const decodedPath = decodeURIComponent(parsed.pathname);
        let relativePath = decodedPath.startsWith('/') ? decodedPath.slice(1) : decodedPath;
        // Never let a request escape the bundled app folder.
        relativePath = path.normalize(relativePath).replace(/^(\.\.[\\/])+/, '');
        const filePath = path.join(__dirname, 'app', relativePath);
        if (!filePath.startsWith(path.join(__dirname, 'app'))) {
            return new Response('Not found', { status: 404 });
        }
        return net.fetch(url.pathToFileURL(filePath).toString());
    });

    session.defaultSession.on('will-download', (event, item) => {
        try {
            const folder = path.join(app.getPath('downloads'), 'Nur Al-Quran Studio');
            fs.mkdirSync(folder, { recursive: true });
            item.setSavePath(path.join(folder, item.getFilename()));
        } catch (err) {
            // fall back to Electron's default save behaviour
        }
    });

    createWindow();

    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            createWindow();
        }
    });
});

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});
