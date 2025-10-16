document.addEventListener("DOMContentLoaded", function () {
  const methodBtns = document.querySelectorAll(".co-method");
  const pixPanel   = document.getElementById("pixPanel");
  const cardPanel  = document.getElementById("cardPanel");
  const statusEl   = document.getElementById("coStatus");
  const successEl  = document.getElementById("coSuccess");
  const downloadBtn= document.getElementById("downloadBtn");

  // Botão confirmar (só cartão)
  const payForm    = document.getElementById("payForm");
  const paySubmit  = document.getElementById("paySubmit");
  const payMethodInput = document.getElementById("payMethod");

  // Pix copiar código
  const copyBtn    = document.getElementById("copyPix");
  const pixCode    = document.getElementById("pixCode");
  const pixImg     = document.querySelector(".co-qr");

  let currentOrderId = null;
  let pollTimer = null;

  // Helper CSRF (Django)
  function getCookie(name){
    const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
    return v ? v.pop() : '';
  }
  const csrftoken = getCookie('csrftoken');

  // Seleção de método (cria pedido e liga polling)
  methodBtns.forEach(btn => {
    btn.addEventListener("click", async () => {
      const method = btn.dataset.method; // "pix" | "card"

      // Estado visual dos botões
      methodBtns.forEach(b => {
        b.classList.remove("is-selected");
        b.setAttribute("aria-pressed", "false");
      });
      btn.classList.add("is-selected");
      btn.setAttribute("aria-pressed", "true");

      // Cria pedido no backend
      let resp, data;
      try {
        resp = await fetch("/checkout/create/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrftoken
          },
          body: JSON.stringify({ amount_cents: 1990, method })
        });
        data = await resp.json();
      } catch (e) {
        statusEl.textContent = "Erro de rede ao criar pedido.";
        return;
      }

      if (!resp.ok) {
        statusEl.textContent = data?.error || "Erro ao criar pedido.";
        return;
      }

      currentOrderId = data.order_id;
      statusEl.textContent = "Pedido criado. Aguardando pagamento…";

      // Mostra painel
      const isPix  = (method === "pix");
      const isCard = (method === "card");
      pixPanel.hidden  = !isPix;
      cardPanel.hidden = !isCard;

      // Cartão: habilita confirmar
      if (isCard) {
        payMethodInput.value = "card";
        paySubmit.disabled = false;
      } else {
        payMethodInput.value = "";
        paySubmit.disabled = true;
      }

      // PIX: preenche payload/QR reais
      if (isPix) {
        if (data.pix_payload && pixCode) pixCode.value = data.pix_payload;
        if (data.pix_qr_dataurl && pixImg) pixImg.src = data.pix_qr_dataurl;
      }

      // Inicia polling do status
      startPolling(currentOrderId);
    });
  });

  function startPolling(orderId) {
    if (pollTimer) clearInterval(pollTimer);
    pollTimer = setInterval(async () => {
      try {
        const r = await fetch(`/orders/${orderId}/status/`, {
          headers: {"X-CSRFToken": csrftoken}
        });
        const j = await r.json();

        if (j.status === "PAID") {
          clearInterval(pollTimer);
          statusEl.textContent = "Pagamento confirmado!";
          successEl.hidden = false;

          // simula “Gerando PDF…” por 1s e então libera o botão
          const genMsg = document.getElementById("genMsg");
          if (genMsg) genMsg.textContent = "Gerando PDF…";
          setTimeout(() => {
            if (genMsg) genMsg.textContent = "Pronto! Faça o download abaixo.";
            downloadBtn.hidden = false;
            downloadBtn.href = `/orders/${orderId}/download/`; // protegido por status
          }, 1000);
        } else {
          statusEl.textContent = "Aguardando pagamento…";
        }
      } catch (e) {
        // mantém silêncio, tenta novamente no próximo tick
      }
    }, 2500);
  }

  // Confirmar (somente cartão neste fluxo demo)
  if (payForm) {
    payForm.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      if (!currentOrderId) return;
      statusEl.textContent = "Processando pagamento do cartão…";

      // DEV: endpoint de simulação local 
      try {
        await fetch("/checkout/simulate_card_success/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrftoken
          },
          body: JSON.stringify({ order_id: currentOrderId })
        });
      } catch (e) {
        statusEl.textContent = "Falha na simulação do cartão.";
      }
      // O polling vai detectar PAID e liberar o PDF
    });
  }

  // Copiar código Pix
  if (copyBtn && pixCode) {
    copyBtn.addEventListener("click", () => {
      pixCode.select();
      document.execCommand("copy");
      statusEl.textContent = "Código Pix copiado!";
    });
  }
});
