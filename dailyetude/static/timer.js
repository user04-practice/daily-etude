(() => {
    const KEY = "dailyetude-timer-" + document.currentScript.dataset.key;
    const select = document.getElementById("timer-minutes");
    const restText = document.getElementById("timer-rest");
    const startButton = document.getElementById("timer-start");
    const resetButton = document.getElementById("timer-reset");
    const message = document.getElementById("timer-message");
    let state = load();
    let audio = null;

    function load() {
        try {
            const saved = JSON.parse(localStorage.getItem(KEY));
            if (saved) {
                return saved;
            }
        } catch (e) {
            // 読めないときは、使わない状態から始める
        }
        return { minutes: 0, rest: 0, end: null };
    }

    function save() {
        try {
            localStorage.setItem(KEY, JSON.stringify(state));
        } catch (e) {
            // 保存できなくても、今の画面では動かす
        }
    }

    function secondsLeft() {
        if (state.end === null) {
            return state.rest;
        }
        return Math.max(0, Math.ceil((state.end - Date.now()) / 1000));
    }

    function unlockSound() {
        if (audio === null) {
            audio = new AudioContext();
        }
        audio.resume();
    }

    function beep() {
        if (audio === null) {
            return;
        }
        [0, 0.4, 0.8].forEach((delay) => {
            const oscillator = audio.createOscillator();
            const gain = audio.createGain();
            oscillator.frequency.value = 880;
            gain.gain.value = 0.2;
            oscillator.connect(gain).connect(audio.destination);
            oscillator.start(audio.currentTime + delay);
            oscillator.stop(audio.currentTime + delay + 0.25);
        });
    }

    function show() {
        const seconds = secondsLeft();
        const used = state.minutes > 0;
        const finished = used && seconds === 0;
        const text = finished ? "時間になりました。このまま書き続けられます" : "";
        restText.textContent = used ? `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}` : "";
        startButton.hidden = !used;
        resetButton.hidden = !used;
        startButton.disabled = finished;
        startButton.textContent = state.end === null ? "開始" : "一時停止";
        if (message.textContent !== text) {
            message.textContent = text;
        }
    }

    function update() {
        if (state.end !== null && secondsLeft() === 0) {
            state.end = null;
            state.rest = 0;
            save();
            beep();
        }
        show();
    }

    function setMinutes(minutes) {
        state = { minutes: minutes, rest: minutes * 60, end: null };
        save();
        show();
    }

    select.addEventListener("change", () => setMinutes(Number(select.value)));
    resetButton.addEventListener("click", () => setMinutes(state.minutes));
    startButton.addEventListener("click", () => {
        if (state.end === null) {
            state.end = Date.now() + state.rest * 1000;
        } else {
            state.rest = secondsLeft();
            state.end = null;
        }
        save();
        show();
    });
    // 音は、画面を操作したあとでないと鳴らせない
    document.addEventListener("pointerdown", unlockSound);
    document.addEventListener("keydown", unlockSound);

    select.value = String(state.minutes);
    update();
    setInterval(update, 500);
})();