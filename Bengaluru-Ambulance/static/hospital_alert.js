// Check for new bookings without refreshing the hospital's assignment forms.
const alertPanel = document.getElementById('request-alert');
const soundButton = document.getElementById('enable-alert');
const soundStatus = document.getElementById('sound-status');
const message = document.getElementById('new-request-message');
const refreshButton = document.getElementById('refresh-requests');
let lastId = Number(alertPanel.dataset.lastId);
let newCount = 0;
let audio;
let busy = false;

function ring() {
    if (!audio || audio.state !== 'running') return;
    // Two short beeps generated in the browser; no audio file needed.
    [0, 0.35].forEach(delay => {
        const tone = audio.createOscillator();
        const volume = audio.createGain();
        const start = audio.currentTime + delay;
        tone.frequency.value = 880;
        volume.gain.setValueAtTime(0.15, start);
        volume.gain.exponentialRampToValueAtTime(0.001, start + 0.25);
        tone.connect(volume);
        volume.connect(audio.destination);
        tone.start(start);
        tone.stop(start + 0.25);
    });
}

soundButton.onclick = async () => {
    try {
        const Audio = window.AudioContext || window.webkitAudioContext;
        if (!audio) audio = new Audio();
        await audio.resume();
        if (audio.state !== 'running') throw new Error('Audio unavailable');
        ring();
        soundStatus.textContent = 'Sound enabled.';
        soundButton.textContent = 'Test alert sound';
    } catch (error) {
        soundStatus.textContent = 'Sound unavailable.';
    }
};

async function checkRequests() {
    if (busy) return;
    busy = true;
    try {
        const response = await fetch('/new_requests?after=' + lastId, {cache: 'no-store'});
        if (!response.ok) throw new Error('Request check failed');
        const rows = await response.json();
        if (rows.length) {
            lastId = rows[rows.length - 1].id;
            newCount += rows.length;
            message.textContent = newCount + ' new ambulance request(s). Latest: #' +
                lastId + ' (' + rows[rows.length - 1].ambulance_type + '). Refresh to view.';
            alertPanel.classList.add('incoming-alert');
            refreshButton.hidden = false;
            ring();
        }
    } catch (error) {
        console.warn('Could not check new requests:', error);
    } finally {
        busy = false;
    }
}
refreshButton.onclick = () => {
    // Avoid losing an unfinished driver or vehicle assignment accidentally.
    if (document.querySelectorAll('input[name="driver"], input[name="vehicle"]') &&
        Array.from(document.querySelectorAll('input[name="driver"], input[name="vehicle"]')).some(input => input.value.trim()) &&
        !window.confirm('Refreshing will clear unfinished driver assignments. Continue?')) return;
    window.location.reload();
};
checkRequests();
setInterval(checkRequests, 3000);
