if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('./sw.js?v25').then(reg => {
            if (reg && typeof reg.update === 'function') {
                reg.update().catch(() => {});
            }
        }).catch(() => {});
    });
}
