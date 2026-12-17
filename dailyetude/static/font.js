(() => {
    const KEY = "dailyetude-font";
    const targets = document.querySelectorAll(".body-text");
    const buttons = document.querySelectorAll("[data-font]");

    function load() {
        try {
            return localStorage.getItem(KEY) || "mincho";
        } catch (e) {
            return "mincho";
        }
    }

    function apply(font) {
        targets.forEach((target) => target.classList.toggle("gothic", font === "gothic"));
        buttons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.font === font)));
    }

    buttons.forEach((button) => {
        button.addEventListener("click", () => {
            try {
                localStorage.setItem(KEY, button.dataset.font);
            } catch (e) {
                // 保存できなくても、今の画面では切り替える
            }
            apply(button.dataset.font);
        });
    });

    apply(load());
})();