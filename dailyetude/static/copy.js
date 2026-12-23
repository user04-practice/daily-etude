const copyButton = document.getElementById("copy-url");
const copyStatus = document.getElementById("copy-status");
copyButton.addEventListener("click", async () => {
    try {
        await navigator.clipboard.writeText(document.getElementById("share-url").value);
        copyStatus.textContent = "コピーしました";
    } catch {
        copyStatus.textContent = "コピーできませんでした。欄を選んでコピーしてください";
    }
});