document.addEventListener('DOMContentLoaded', () => {
    // Tangani animasi loading saat form disubmit
    const form = document.getElementById('recommendation-form');
    if (form) {
        form.addEventListener('submit', function() {
            const btn = document.getElementById('submit-btn');
            const span = btn.querySelector('span');
            const loader = document.getElementById('btn-loader');
            
            span.textContent = 'Menganalisis...';
            loader.style.display = 'inline-block';
            btn.style.opacity = '0.8';
            btn.style.pointerEvents = 'none';
        });
    }

    // Animasi progress bar skor similarity
    const progressBars = document.querySelectorAll('.progress');
    progressBars.forEach(bar => {
        const targetWidth = bar.style.width;
        bar.style.width = '0%';
        
        setTimeout(() => {
            bar.style.width = targetWidth;
        }, 300);
    });
});
