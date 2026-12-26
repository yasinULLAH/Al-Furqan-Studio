if ('serviceWorker' in navigator) {
    const hadController = !!navigator.serviceWorker.controller;
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('./sw.js?v47').then(reg => {
            if (reg && typeof reg.update === 'function') {
                reg.update().catch(() => {});
            }
        }).catch(() => {});
    });
    if (hadController) {
        let reloading = false;
        navigator.serviceWorker.addEventListener('controllerchange', () => {
            if (reloading) return;
            reloading = true;
            window.location.reload();
        });
    }
}
