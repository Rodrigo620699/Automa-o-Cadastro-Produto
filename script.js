document
  .getElementById("productForm")
  .addEventListener("submit", function (event) {
    event.preventDefault();

    const produto = document.getElementById("produto").value;
    const fornecedor = document.getElementById("fornecedor").value;
    const categoria = document.getElementById("categoria").value;
    const valorUnitario = parseFloat(
      document.getElementById("valorUnitario").value,
    );
    const observacao = document.getElementById("observacao").value;
    const notificar = document.querySelector(
      'input[name="notificar"]:checked',
    ).value;

    const produtoData = {
      produto,
      fornecedor,
      categoria,
      valorUnitario,
      observacao,
      notificar,
    };

    // Salvar em localStorage (simulando banco de dados)
    let produtos = JSON.parse(localStorage.getItem("produtos")) || [];
    produtos.push(produtoData);
    localStorage.setItem("produtos", JSON.stringify(produtos));

    // Mostrar mensagem de sucesso
    document.getElementById("message").textContent =
      "Produto registrado com sucesso!";

    // Limpar formulário
    document.getElementById("productForm").reset();
  });
