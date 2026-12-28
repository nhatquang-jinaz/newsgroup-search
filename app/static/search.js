// Gọi API và hiển thị kết quả. Chỉ dùng textContent để nội dung bài viết không chạy được mã HTML.
const form = document.getElementById("search-form");
const queryBox = document.getElementById("q");
const kBox = document.getElementById("k");
const categoryBox = document.getElementById("category");
const statusBox = document.getElementById("status");
const legend = document.getElementById("legend");
const resultBox = document.getElementById("results");
let latestRequest = 0; // bỏ qua phản hồi cũ nếu người dùng bấm tìm liên tiếp

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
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
  const bar = element("div", undefined, "bar");
  bar.setAttribute("aria-hidden", "true");
  const keys = element("ul", undefined, "keys");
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
    key.append(swatch, `${term} ${value.toFixed(3)}`);
    keys.append(key);
  }
  return [bar, keys];
}

function showResult(item) {
  const card = element("article", undefined, "result");
  const head = element("div", undefined, "result-head");
  const title = element("h2", `${item.rank}. `);
  title.append(element("span", item.category, "group"), ` · bài ${item.doc_id}`);
  head.append(title, element("span", `cosine ${item.score.toFixed(4)}`, "score"));
  card.append(head, ...scoreBar(item), highlight(item.snippet, item.keywords));
  return card;
}

async function search() {
  const requestId = ++latestRequest;
  const params = new URLSearchParams({ q: queryBox.value, k: kBox.value, category: categoryBox.value });
  resultBox.replaceChildren();
  legend.hidden = true;
  statusBox.textContent = "Đang tìm…";
  try {
    const response = await fetch(`/api/search?${params}`);
    const data = await response.json();
    if (requestId !== latestRequest) return;
    if (!response.ok) {
      statusBox.textContent = data.error;
      return;
    }
    history.replaceState(null, "", `/search?${params}`);
    const found = data.count ? `${data.count} kết quả trong ${data.took_ms} ms.` : "";
    statusBox.textContent = [found, data.message].filter(Boolean).join(" ");
    legend.hidden = data.count === 0;
    resultBox.append(...data.results.map(showResult));
  } catch (error) {
    if (requestId === latestRequest) statusBox.textContent = "Không kết nối được máy chủ. Kiểm tra server rồi thử lại.";
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  search();
});
queryBox.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    search();
  }
});
for (const button of document.querySelectorAll(".example")) {
  button.addEventListener("click", () => {
    queryBox.value = button.textContent;
    search();
  });
}

// Mở /search?q=... (từ trang giới thiệu hoặc liên kết đã lưu) thì tìm ngay
const initial = new URLSearchParams(location.search);
if (initial.has("q")) {
  queryBox.value = initial.get("q");
  if (initial.has("k")) kBox.value = initial.get("k");
  if (initial.has("category")) categoryBox.value = initial.get("category");
  search();
}
