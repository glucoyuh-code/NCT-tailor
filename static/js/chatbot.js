/*
  Trợ lý tự động NCT Tailor. Gửi tin nhắn tới /api/chat/ (máy chủ trả lời
  theo luật, câu khác nhờ Gemini), hiện liên kết và gợi ý; "Gặp nhân viên"
  mở form ngắn để tạo yêu cầu hỗ trợ kèm đoạn chat.
  Trên trang chi tiết sản phẩm: gửi kèm slug sản phẩm đang xem.
*/
(function () {
  "use strict";
  var root = document.querySelector("[data-chatbot]");
  if (!root) return;
  var panel = root.querySelector("#chatbot-panel");
  var toggle = root.querySelector("[data-chat-toggle]");
  var log = root.querySelector("[data-chat-log]");
  var chips = root.querySelector("[data-chat-chips]");
  var form = root.querySelector("[data-chat-form]");
  var input = form.querySelector("input");
  var handoff = root.querySelector("[data-chat-handoff-form]");
  var errorBox = root.querySelector("[data-chat-error]");
  var token = root.querySelector("input[name=csrfmiddlewaretoken]").value;
  var busy = false;

  // Mở từ trang chi tiết sản phẩm → gửi kèm sản phẩm đang xem để trợ lý (và nhân viên) biết khách hỏi món nào.
  var pdp = document.querySelector("[data-pdp][data-product-slug]");
  var viewing = pdp ? {
    slug: pdp.getAttribute("data-product-slug"),
    name: pdp.getAttribute("data-product-name"),
    url: pdp.getAttribute("data-product-url")
  } : null;
  // Mở từ trang tra cứu / chi tiết đơn → gửi kèm mã đơn để nhân viên biết khách hỏi đơn nào.
  var orderEl = viewing ? null : document.querySelector("[data-order-code]");
  var orderCode = orderEl ? orderEl.getAttribute("data-order-code") : "";
  var startChips = viewing
    ? ["Giá sản phẩm này?", "Còn size nào?", "Phối đồ thế nào?", "Gặp nhân viên"]
    : orderCode
      ? ["Gặp nhân viên", "Đặt lịch hẹn", "Dịch vụ của NCT"]
      : ["Dịch vụ của NCT", "Đặt lịch hẹn", "Tra cứu đơn hàng", "Gặp nhân viên"];
  if (viewing) {
    var card = document.createElement("div");
    card.className = "chatbot__viewing";
    var label = document.createElement("span");
    label.textContent = "Bạn đang xem";
    var a = document.createElement("a");
    a.href = viewing.url; a.textContent = viewing.name;
    var hint = document.createElement("small");
    hint.textContent = "Trợ lý sẽ trả lời về sản phẩm này; nếu cần nhân viên, link sản phẩm được gửi kèm.";
    card.appendChild(label); card.appendChild(a); card.appendChild(hint);
    log.parentNode.insertBefore(card, log);  // cố định dưới tiêu đề, không trôi theo tin nhắn
  } else if (orderCode) {
    var oc = document.createElement("div");
    oc.className = "chatbot__viewing";
    var ol = document.createElement("span");
    ol.textContent = "Bạn đang hỏi về đơn";
    var ob = document.createElement("strong");
    ob.textContent = orderCode;
    var oh = document.createElement("small");
    oh.textContent = "Mã đơn được gửi kèm khi bạn cần nhân viên hỗ trợ.";
    oc.appendChild(ol); oc.appendChild(ob); oc.appendChild(oh);
    log.parentNode.insertBefore(oc, log);
  }

  function open(show) {
    panel.hidden = !show;
    toggle.setAttribute("aria-expanded", show ? "true" : "false");
    if (show) { input.focus(); if (!chips.children.length) setChips(startChips); }
    else toggle.focus();
  }

  function addMessage(text, who, links) {
    var p = document.createElement("div");
    p.className = "chatbot__msg chatbot__msg--" + who;
    text.split("\n").forEach(function (line, i) {
      if (i) p.appendChild(document.createElement("br"));
      p.appendChild(document.createTextNode(line));
    });
    (links || []).forEach(function (l) {
      var a = document.createElement("a");
      a.href = l.url; a.textContent = l.label + " →"; a.className = "chatbot__link";
      p.appendChild(a);
    });
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }

  function setChips(list) {
    chips.innerHTML = "";
    list.forEach(function (label) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "chatbot__chip"; b.textContent = label;
      b.addEventListener("click", function () { send(label); });
      chips.appendChild(b);
    });
  }

  // Khi mở form gặp nhân viên thì ẩn ô chat để khung không bị tràn.
  function showHandoff(show) {
    handoff.hidden = !show;
    form.hidden = show;
    if (show) handoff.querySelector("input[name=full_name]").focus();
    else input.focus();
  }

  function send(text) {
    text = (text || "").trim();
    if (!text || busy) return;
    busy = true;
    addMessage(text, "user");
    input.value = "";
    fetch(root.getAttribute("data-api"), {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": token },
      body: JSON.stringify({ message: text, product: viewing ? viewing.slug : "", order: orderCode })
    }).then(function (r) { return r.json(); }).then(function (data) {
      addMessage(data.reply || data.error || "Xin lỗi, có lỗi xảy ra.", "bot", data.links);
      setChips(data.suggestions || []);
      showHandoff(!!data.handoff);
    }).catch(function () {
      addMessage("Không kết nối được. Bạn thử lại hoặc dùng trang Hỗ trợ khách hàng nhé.", "bot", [{ label: "Hỗ trợ khách hàng", url: "/support/" }]);
    }).finally(function () { busy = false; });
  }

  toggle.addEventListener("click", function () { open(panel.hidden); });
  root.querySelector("[data-chat-close]").addEventListener("click", function () { open(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) open(false); });
  form.addEventListener("submit", function (e) { e.preventDefault(); send(input.value); });

  handoff.addEventListener("submit", function (e) {
    e.preventDefault();
    errorBox.textContent = "";
    fetch(root.getAttribute("data-handoff"), { method: "POST", credentials: "same-origin", body: new FormData(handoff) })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (data.ok) {
          handoff.reset(); showHandoff(false);
          addMessage(data.reply, "bot"); setChips([]);
        } else {
          errorBox.textContent = Object.keys(data.errors || {}).map(function (k) { return data.errors[k]; }).join(" ");
        }
      }).catch(function () { errorBox.textContent = "Không gửi được, vui lòng thử lại."; });
  });
})();
