const URL_API = "http://127.0.0.1:5000";

/* ==================================================================
   Navegação entre páginas (#inicio, #conceitos, #objetos, #sdss, #modelo)
   ================================================================== */
const PAGINAS = [...document.querySelectorAll("[data-pagina]")].map((p) => p.id);
const TITULOS = {
  inicio: "Estrela, galáxia ou quasar?",
  conceitos: "Redshift, SED e magnitude",
  objetos: "Estrela, galáxia e quasar",
  sdss: "O SDSS e os dados",
  modelo: "O modelo",
};

function mostrarPagina() {
  const id = location.hash.slice(1);
  const atual = PAGINAS.includes(id) ? id : "inicio";

  document.querySelectorAll("[data-pagina]").forEach((pagina) => {
    pagina.hidden = pagina.id !== atual;
  });
  document.querySelectorAll("[data-link]").forEach((link) => {
    if (link.dataset.link === atual) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  document.title = TITULOS[atual];
  window.scrollTo(0, 0);
  fecharMenu();
}

/* ==================================================================
   Menu lateral
   No computador, abre ao passar o mouse (CSS). Em telas de toque,
   abre e fecha ao tocar no ícone da galáxia.
   ================================================================== */
const menu = document.getElementById("menu");
const iconeMenu = document.getElementById("menu-icone");
const temMouse = window.matchMedia("(hover: hover)");

iconeMenu.addEventListener("click", () => {
  if (temMouse.matches) return; // com mouse, o hover já cuida da abertura
  const aberto = menu.classList.toggle("aberto");
  iconeMenu.setAttribute("aria-expanded", String(aberto));
});

menu.addEventListener("mouseenter", () => iconeMenu.setAttribute("aria-expanded", "true"));
menu.addEventListener("mouseleave", () => iconeMenu.setAttribute("aria-expanded", "false"));

document.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") fecharMenu();
});

document.addEventListener("click", (evento) => {
  if (!menu.contains(evento.target)) fecharMenu();
});

function fecharMenu() {
  menu.classList.remove("aberto");
  iconeMenu.setAttribute("aria-expanded", "false");
  if (menu.contains(document.activeElement)) document.activeElement.blur();
}

window.addEventListener("hashchange", mostrarPagina);
mostrarPagina();

/* ==================================================================
   Home: formulário de classificação
   ================================================================== */
const CAMPOS = ["u", "g", "r", "i", "z", "redshift"];

// Objetos reais do conjunto de teste, classificados corretamente pelo modelo
const EXEMPLOS = {
  STAR:   { u: 20.68837, g: 19.34113, r: 18.72776, i: 18.46589, z: 18.34082, redshift: -0.00011 },
  GALAXY: { u: 22.6958,  g: 21.54521, r: 19.91038, i: 19.06612, z: 18.62538, redshift: 0.45964 },
  QSO:    { u: 21.29851, g: 21.04818, r: 20.68341, i: 20.54244, z: 20.42633, redshift: 1.91942 },
};

const NOMES = { STAR: "Estrela", GALAXY: "Galáxia", QSO: "Quasar" };

const formulario = document.getElementById("formulario");
const botaoClassificar = document.getElementById("botao-classificar");
const caixaErro = document.getElementById("erro");
const resultadoVazio = document.getElementById("resultado-vazio");
const resultado = document.getElementById("resultado");

document.querySelectorAll(".botao-exemplo").forEach((botao) => {
  botao.addEventListener("click", () => {
    const exemplo = EXEMPLOS[botao.dataset.exemplo];
    CAMPOS.forEach((campo) => {
      formulario.elements[campo].value = exemplo[campo];
    });
    esconderErro();
  });
});

formulario.addEventListener("reset", () => {
  esconderErro();
  mostrarVazio();
});

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  esconderErro();

  const medidas = lerMedidas();
  if (!medidas) return;

  botaoClassificar.disabled = true;
  botaoClassificar.textContent = "Classificando…";
  try {
    const resposta = await fetch(`${URL_API}/predicao`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(medidas),
    });
    const corpo = await resposta.json();
    if (!resposta.ok) {
      mostrarErro(mensagemDeErro(resposta.status, corpo));
      return;
    }
    mostrarResultado(corpo);
  } catch (erro) {
    mostrarErro("Não foi possível falar com a API. Verifique se o back-end está rodando em " + URL_API + ".");
  } finally {
    botaoClassificar.disabled = false;
    botaoClassificar.textContent = "Classificar objeto";
  }
});

/** Valida os campos no navegador (a API valida de novo) e devolve as medidas. */
function lerMedidas() {
  const medidas = {};
  for (const campo of CAMPOS) {
    const entrada = formulario.elements[campo];
    if (entrada.value.trim() === "") {
      mostrarErro(`Preencha o campo "${campo}".`);
      entrada.focus();
      return null;
    }
    const valor = Number(entrada.value);
    if (!Number.isFinite(valor) || valor < Number(entrada.min) || valor > Number(entrada.max)) {
      const formatar = (v) => Number(v).toLocaleString("pt-BR");
      mostrarErro(`O valor de "${campo}" deve estar entre ${formatar(entrada.min)} e ${formatar(entrada.max)}.`);
      entrada.focus();
      return null;
    }
    medidas[campo] = valor;
  }
  return medidas;
}

function mensagemDeErro(status, corpo) {
  if (status === 422 && Array.isArray(corpo)) {
    const campos = corpo.map((e) => (e.loc || []).slice(-1)[0]).filter(Boolean);
    return `Valores inválidos em: ${campos.join(", ")}. Confira as faixas permitidas.`;
  }
  return corpo.mensagem || "Erro ao classificar o objeto.";
}

function mostrarResultado(dados) {
  document.getElementById("classe-nome").textContent = dados.nome;
  document.getElementById("classe-nome").dataset.classe = dados.classe;
  document.getElementById("classe-descricao").textContent = dados.descricao;

  const lista = document.getElementById("probabilidades");
  lista.innerHTML = "";
  Object.entries(dados.probabilidades)
    .sort((a, b) => b[1] - a[1])
    .forEach(([classe, prob]) => {
      const item = document.createElement("li");
      item.dataset.classe = classe;

      const nome = document.createElement("span");
      nome.className = "prob-nome";
      nome.textContent = NOMES[classe] || classe;

      const barra = document.createElement("span");
      barra.className = "prob-barra";
      const preenchimento = document.createElement("span");
      preenchimento.style.width = `${(prob * 100).toFixed(1)}%`;
      barra.appendChild(preenchimento);

      const valor = document.createElement("span");
      valor.className = "prob-valor";
      valor.textContent = `${(prob * 100).toFixed(1)}%`;

      item.append(nome, barra, valor);
      lista.appendChild(item);
    });

  resultadoVazio.hidden = true;
  resultado.hidden = false;
}

function mostrarVazio() {
  resultado.hidden = true;
  resultadoVazio.hidden = false;
}

function mostrarErro(mensagem) {
  caixaErro.textContent = mensagem;
  caixaErro.hidden = false;
  mostrarVazio(); // não deixa na tela o resultado de uma classificação anterior
}

function esconderErro() {
  caixaErro.hidden = true;
}

/* ==================================================================
   Página de conceitos: SED interativa (ilustração esquemática)
   ================================================================== */
const SED = (() => {
  const svg = document.getElementById("sed-grafico");
  const controleZ = document.getElementById("sed-z");
  const saidaZ = document.getElementById("sed-z-valor");
  const NS = "http://www.w3.org/2000/svg";

  const LAMBDA_MIN = 300;   // nm, eixo do comprimento de onda observado
  const LAMBDA_MAX = 1000;
  const X0 = 40, X1 = 705, Y0 = 250, Y1 = 40;

  const FILTROS = [
    { nome: "u", de: 320, ate: 390, cor: "#a77bff" },
    { nome: "g", de: 400, ate: 550, cor: "#59c48b" },
    { nome: "r", de: 555, ate: 690, cor: "#ff7a6b" },
    { nome: "i", de: 695, ate: 830, cor: "#d6645a" },
    { nome: "z", de: 835, ate: 1000, cor: "#9e4b4b" },
  ];
  const CORES_CURVA = { estrela: "#f2c46d", galaxia: "#8fb2ff", quasar: "#ef7c9a" };

  let tipo = "galaxia";

  const planck = (lambda, temperatura) =>
    1 / (lambda ** 5 * (Math.exp(1.4388e7 / (lambda * temperatura)) - 1));
  const gauss = (x, centro, largura) => Math.exp(-0.5 * ((x - centro) / largura) ** 2);
  const sigmoide = (x, centro, largura) => 1 / (1 + Math.exp(-(x - centro) / largura));

  // Formas esquemáticas das SEDs no referencial do objeto (comprimento de onda emitido, em nm)
  const FORMAS = {
    estrela: (l) => planck(l, 6500),
    galaxia: (l) => planck(l, 4800) * (0.4 + 0.6 * sigmoide(l, 400, 6)),
    quasar: (l) => {
      const continuo = l ** -1.3;
      const linhas =
        3.0 * gauss(l, 121.6, 3) + 0.9 * gauss(l, 154.9, 4) + 0.5 * gauss(l, 190.9, 4) +
        0.8 * gauss(l, 279.8, 5) + 0.5 * gauss(l, 486.1, 6) + 1.3 * gauss(l, 656.3, 8);
      const florestaLyman = l < 121.6 ? 0.35 : 1;
      return continuo * (1 + linhas) * florestaLyman;
    },
  };

  const xDe = (lambda) => X0 + ((lambda - LAMBDA_MIN) / (LAMBDA_MAX - LAMBDA_MIN)) * (X1 - X0);

  function criar(tag, atributos, texto) {
    const el = document.createElementNS(NS, tag);
    Object.entries(atributos).forEach(([k, v]) => el.setAttribute(k, v));
    if (texto !== undefined) el.textContent = texto;
    svg.appendChild(el);
    return el;
  }

  function desenhar() {
    const z = Number(controleZ.value);
    saidaZ.textContent = z.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    svg.innerHTML = "";

    // Faixas dos filtros
    FILTROS.forEach((f) => {
      criar("rect", { x: xDe(f.de), y: Y1 - 18, width: xDe(f.ate) - xDe(f.de), height: Y0 - Y1 + 18,
                      fill: f.cor, opacity: 0.16, rx: 4 });
      criar("text", { x: (xDe(f.de) + xDe(f.ate)) / 2, y: Y1 - 4, fill: f.cor, "text-anchor": "middle",
                      "font-size": 15, "font-weight": 700 }, f.nome);
    });

    // Eixo x
    criar("line", { x1: X0, y1: Y0, x2: X1, y2: Y0, stroke: "#b4bdd8", "stroke-opacity": 0.5 });
    for (let l = LAMBDA_MIN; l <= LAMBDA_MAX; l += 100) {
      criar("line", { x1: xDe(l), y1: Y0, x2: xDe(l), y2: Y0 + 5, stroke: "#b4bdd8", "stroke-opacity": 0.5 });
      criar("text", { x: xDe(l), y: Y0 + 19, fill: "#b4bdd8", "text-anchor": "middle", "font-size": 11 }, l);
    }
    criar("text", { x: (X0 + X1) / 2, y: Y0 + 40, fill: "#b4bdd8", "text-anchor": "middle", "font-size": 12 },
          "comprimento de onda observado (nm)");
    criar("text", { x: 14, y: (Y0 + Y1) / 2, fill: "#b4bdd8", "text-anchor": "middle", "font-size": 12,
                    transform: `rotate(-90 14 ${(Y0 + Y1) / 2})` }, "energia");

    // Curva: a luz emitida em λ chega em λ·(1 + z)
    const pontos = [];
    for (let lObs = LAMBDA_MIN; lObs <= LAMBDA_MAX; lObs += 2) {
      pontos.push([lObs, FORMAS[tipo](lObs / (1 + z))]);
    }
    const maximo = Math.max(...pontos.map((p) => p[1]));
    const d = pontos
      .map(([l, v], i) => `${i ? "L" : "M"}${xDe(l).toFixed(1)},${(Y0 - (v / maximo) * (Y0 - Y1) * 0.92).toFixed(1)}`)
      .join(" ");
    criar("path", { d: `${d} L${X1},${Y0} L${X0},${Y0} Z`, fill: CORES_CURVA[tipo], opacity: 0.12 });
    criar("path", { d, fill: "none", stroke: CORES_CURVA[tipo], "stroke-width": 2.5, "stroke-linejoin": "round" });
  }

  document.querySelectorAll(".sed-tipo").forEach((botao) => {
    botao.addEventListener("click", () => {
      tipo = botao.dataset.sed;
      document.querySelectorAll(".sed-tipo").forEach((b) => b.setAttribute("aria-pressed", String(b === botao)));
      desenhar();
    });
  });
  controleZ.addEventListener("input", desenhar);
  desenhar();
})();
