const formulario = document.querySelector('#formulario');
const botaoClassificar = document.querySelector('#classificar');
const saida = document.querySelector('#saida');
const estado = document.querySelector('#estado');
const mensagem = document.querySelector('#mensagem');

const exemplo = {
    Area: 52000,
    MajorAxisLength: 317.4,
    MinorAxisLength: 210.8,
    Eccentricity: 0.747,
    ConvexArea: 54250,
    Extent: 0.731,
    Perimeter: 875.6,
};

function apresentar(tipo, titulo, detalhe) {
    saida.dataset.tipo = tipo;
    estado.textContent = titulo;
    mensagem.textContent = detalhe;
}

function limparResultado() {
    apresentar('inicial', 'Aguardando medições', 'A variedade estimada aparecerá após a classificação.');
}

document.querySelector('#exemplo').addEventListener('click', () => {
    for (const [nome, valor] of Object.entries(exemplo)) {
        formulario.elements.namedItem(nome).value = valor;
    }
    limparResultado();
});

formulario.addEventListener('input', limparResultado);
formulario.addEventListener('reset', limparResultado);

formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    const campos = [...formulario.querySelectorAll('input')];
    const medicoes = Object.fromEntries(campos.map((campo) => [campo.name, campo.valueAsNumber]));
    const botoes = [...formulario.querySelectorAll('button')];
    for (const controle of [...campos, ...botoes]) {
        controle.disabled = true;
    }
    apresentar('inicial', 'Classificando…', 'O modelo está analisando as medidas.');

    try {
        const resposta = await fetch(formulario.action, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(medicoes),
        });
        const dados = await resposta.json();
        if (resposta.ok) {
            apresentar('sucesso', dados.classe, 'Variedade estimada pelo modelo');
        } else {
            apresentar('erro', 'Revise as medidas', dados.erro);
        }
    } catch {
        apresentar('erro', 'Classificação indisponível', 'Verifique se o servidor está em execução e tente novamente.');
    } finally {
        for (const controle of [...campos, ...botoes]) {
            controle.disabled = false;
        }
        botaoClassificar.focus();
    }
});
