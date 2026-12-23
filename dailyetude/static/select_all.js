const selectAll = document.getElementById("select-all");
const boxes = document.querySelectorAll('input[name="work_id"]');
selectAll.addEventListener("change", () => {
    boxes.forEach((box) => { box.checked = selectAll.checked; });
});
boxes.forEach((box) => {
    box.addEventListener("change", () => {
        selectAll.checked = [...boxes].every((item) => item.checked);
    });
});