// Gọi API và hiển thị kết quả. Chỉ dùng textContent để nội dung bài viết không chạy được mã HTML.
const form = document.getElementById("search-form");
const queryBox = document.getElementById("q");
const kBox = document.getElementById("k");
const statusBox = document.getElementById("status");
const notice = document.getElementById("notice");
const legend = document.getElementById("legend");
const resultBox = document.getElementById("results");
const submitButton = form.querySelector(".submit");
let latestRequest = 0; // bỏ qua phản hồi cũ nếu người dùng bấm tìm liên tiếp
let searched = false;

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

const fromTemplate = (id) => document.getElementById(id).content.cloneNode(true);
const selectedCategory = () => form.querySelector('input[name="category"]:checked')?.value ?? "";

function selectCategory(value) {
  const radios = [...form.querySelectorAll('input[name="category"]')];
  (radios.find((r) => r.value === value) ?? radios[0]).checked = true;
}

function setLoading(on) {
  submitButton.disabled = on;
  submitButton.classList.toggle("loading", on);
  resultBox.setAttribute("aria-busy", String(on));
}

// Tô đậm các từ khóa trong đoạn trích (từ khóa chỉ gồm chữ a-z nên ghép thẳng vào regex được)
function highlight(text, keywords) {
  const paragraph = element("p", undefined, "snippet");
  const words = [...new Set(keywords.flatMap((k) => k.term.split(" ")))];
  if (!words.length) {
    paragraph.textContent = text;
    return paragraph;
  }
  const parts = text.split(new RegExp(`\\b(${words.join("|")})\\b`, "ig"));
  parts.forEach((part, i) => paragraph.append(i % 2 ? element("mark", part) : part));
  return paragraph;
}

// Thanh phân rã điểm: tổng đóng góp của mọi từ đúng bằng cosine
function scoreBar(item) {
  const block = element("div", undefined, "score-block");
  const bar = element("div", undefined, "bar");
  bar.setAttribute("aria-hidden", "true");
  const keys = element("ul", undefined, "keys");
  keys.setAttribute("aria-label", "Từ khóa đóng góp vào điểm");
  const shown = item.keywords.reduce((sum, k) => sum + k.contribution, 0);
  const parts = item.keywords.map((k, i) => [k.term, k.contribution, `var(--k${i})`]);
  if (item.score - shown > 0.0005) parts.push(["từ khác", item.score - shown, "var(--rest)"]);
  for (const [term, value, color] of parts) {
    const segment = element("span");
    segment.style.width = `${value * 100}%`;
    segment.style.background = color;
    segment.title = `${term}: ${value.toFixed(4)}`;
    bar.append(segment);
    const key = element("li");
    const swatch = element("i");
    swatch.style.background = color;
    key.append(swatch, element("span", term), element("b", value.toFixed(3)));
    keys.append(key);
  }
  const scale = element("div", undefined, "scale");
  scale.setAttribute("aria-hidden", "true");
  scale.append(element("span", "0"), element("span", "0.5"), element("span", "1"));
  block.append(bar, scale, keys);
  return block;
}

// Mở hoặc thu gọn toàn văn ngay trong card, để không mất danh sách kết quả
async function toggleFullText(item, card, button) {
  const current = card.querySelector(".snippet");
  if (button.getAttribute("aria-expanded") === "true") {
    current.replaceWith(highlight(item.snippet, item.keywords));
    button.setAttribute("aria-expanded", "false");
    button.textContent = "Xem toàn bài";
    card.scrollIntoView({ block: "nearest" });
    return;
  }
  button.disabled = true;
  button.textContent = "Đang tải…";
  card.querySelector(".doc-error")?.remove();
  try {
    const response = await fetch(`/api/doc/${item.doc_id}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    const full = highlight(data.text, item.keywords);
    full.classList.add("full");
    current.replaceWith(full);
    button.setAttribute("aria-expanded", "true");
    button.textContent = "Thu gọn";
  } catch (error) {
    button.textContent = "Xem toàn bài";
    button.after(element("span", "Không tải được bài viết. Bấm để thử lại.", "doc-error"));
  } finally {
    button.disabled = false;
  }
}

function showResult(item) {
  const card = element("article", undefined, "result");
  card.style.animationDelay = `${Math.min(item.rank - 1, 6) * 30}ms`;

  const head = element("div", undefined, "result-head");
  const rank = element("span", String(item.rank), "rank");
  rank.setAttribute("aria-label", `Hạng ${item.rank}`);
  const title = element("div", undefined, "result-title");
  const heading = element("h2");
  const open = element("button", `Bài viết #${item.doc_id}`, "title-button");
  open.type = "button";
  heading.append(open);
  title.append(heading, element("span", item.category, "badge"));
  const score = element("div", undefined, "score");
  score.append(element("strong", item.score.toFixed(4)), element("span", "cosine"));
  head.append(rank, title, score);

  const more = element("button", "Xem toàn bài", "more");
  more.type = "button";
  more.setAttribute("aria-expanded", "false");
  more.addEventListener("click", () => toggleFullText(item, card, more));
  open.addEventListener("click", () => more.click());

  card.append(head, highlight(item.snippet, item.keywords), more, scoreBar(item));
  return card;
}

function showState(templateId, message) {
  const state = fromTemplate(templateId);
  const target = state.querySelector(".state-message");
  if (target) target.textContent = message ?? "";
  state.querySelector(".retry")?.addEventListener("click", search);
  const allTopics = state.querySelector(".all-topics");
  if (allTopics && selectedCategory()) {
    allTopics.hidden = false;
    allTopics.addEventListener("click", () => {
      selectCategory("");
      search();
    });
  }
  for (const button of state.querySelectorAll(".example")) {
    button.addEventListener("click", () => {
      queryBox.value = button.textContent;
      queryBox.refresh();
      search();
    });
  }
  resultBox.replaceChildren(state);
}

function reset() {
  latestRequest++;
  searched = false;
  setLoading(false);
  statusBox.textContent = "";
  notice.replaceChildren();
  legend.hidden = true;
  history.replaceState(null, "", "/search");
  showState("state-start");
}

function warn(message) {
  const banner = element("p", undefined, "banner warning");
  banner.append(fromTemplate("icon-alert"), element("span", message));
  notice.replaceChildren(banner);
}

async function search() {
  const requestId = ++latestRequest;
  notice.replaceChildren();
  if (!queryBox.value.trim()) {
    setLoading(false);
    statusBox.textContent = "";
    legend.hidden = true;
    showState("state-start");
    warn("Bạn chưa nhập nội dung cần tìm.");
    queryBox.focus();
    return;
  }
  searched = true;
  const category = selectedCategory();
  const params = new URLSearchParams({ q: queryBox.value, k: kBox.value, category });
  setLoading(true);
  statusBox.textContent = "Đang tìm…";
  // Chỉ hiện khung chờ khi máy chủ phản hồi chậm, tránh nhấp nháy
  const skeleton = setTimeout(() => {
    if (requestId !== latestRequest) return;
    legend.hidden = true;
    resultBox.replaceChildren(fromTemplate("state-loading"));
  }, 150);
  try {
    const response = await fetch(`/api/search?${params}`);
    const data = await response.json();
    if (requestId !== latestRequest) return;
    if (!response.ok) {
      statusBox.textContent = "";
      legend.hidden = true;
      showState("state-error", data.error);
      return;
    }
    history.replaceState(null, "", `/search?${params}`);
    legend.hidden = data.count === 0;
    if (!data.count) {
      statusBox.textContent = "0 kết quả";
      showState("state-empty", data.message);
      return;
    }
    statusBox.textContent = `${data.count} kết quả trong ${data.took_ms} ms`
      + (category ? `, chủ đề ${category}` : "");
    if (data.message) warn(data.message);
    resultBox.replaceChildren(...data.results.map(showResult));
  } catch (error) {
    if (requestId !== latestRequest) return;
    statusBox.textContent = "";
    legend.hidden = true;
    showState("state-error", "Không kết nối được máy chủ. Kiểm tra server rồi thử lại.");
  } finally {
    clearTimeout(skeleton);
    if (requestId === latestRequest) setLoading(false);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  search();
});
queryBox.addEventListener("cleared", reset);
for (const radio of form.querySelectorAll('input[name="category"]')) {
  radio.addEventListener("change", () => {
    if (searched) search();
  });
}
for (const button of form.querySelectorAll("[data-step]")) {
  button.addEventListener("click", () => {
    const next = (Number(kBox.value) || 0) + Number(button.dataset.step);
    kBox.value = Math.min(Math.max(next, Number(kBox.min)), Number(kBox.max));
  });
}

// Mở /search?q=... (từ trang giới thiệu hoặc liên kết đã lưu) thì tìm ngay
const initial = new URLSearchParams(location.search);
if (initial.has("category")) selectCategory(initial.get("category"));
if (initial.has("k")) kBox.value = initial.get("k");
if (initial.has("q")) {
  queryBox.value = initial.get("q");
  queryBox.refresh();
  search();
} else {
  showState("state-start");
}
