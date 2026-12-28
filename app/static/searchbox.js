// Hành vi của ô tìm kiếm: tự giãn chiều cao, đếm ký tự, nút xóa, Enter để tìm.
for (const box of document.querySelectorAll(".searchbox")) {
  const field = box.querySelector("textarea");
  const clear = box.querySelector(".clear");
  const counter = box.parentElement.querySelector(".counter");
  const max = Number(field.dataset.max);

  const refresh = () => {
    field.style.height = "auto";
    field.style.height = `${Math.min(field.scrollHeight, 180)}px`;
    clear.hidden = !field.value;
    counter.textContent = field.value ? `${field.value.length}/${max} ký tự` : "";
    counter.classList.toggle("over", field.value.length > max);
  };
  field.addEventListener("input", refresh);
  field.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      field.form.requestSubmit();
    }
  });
  clear.addEventListener("click", () => {
    field.value = "";
    refresh();
    field.focus();
    field.dispatchEvent(new CustomEvent("cleared"));
  });
  field.refresh = refresh; // search.js gọi lại sau khi tự điền truy vấn
  refresh();
}
