const inputArquivo   = document.getElementById('input-arquivo');
const botaoReset     = document.getElementById('botao-reset');

const estadoInicial   = document.getElementById('estado-inicial');
const estadoLoading   = document.getElementById('estado-loading');
const estadoResultado = document.getElementById('estado-resultado');
const estadoErro      = document.getElementById('estado-erro');
const msgErro         = document.getElementById('msg-erro');
const imgResultado    = document.getElementById('img-resultado');

const tituloPokemon = document.getElementById('titulo-pokemon');
const infoVazia     = document.getElementById('info-vazia');
const infoCheia     = document.getElementById('info-cheia');

const infoNumero    = document.getElementById('info-numero');
const infoCategoria = document.getElementById('info-categoria');
const infoTipo      = document.getElementById('info-tipo');
const infoAltura    = document.getElementById('info-altura');
const infoPeso      = document.getElementById('info-peso');
const infoConfianca = document.getElementById('info-confianca');
const infoDescricao = document.getElementById('info-descricao');
const barraPreench  = document.getElementById('barra-preenchimento');
const top3Lista     = document.getElementById('top3-lista');


function mostrarEstado(estado) {
  [estadoInicial, estadoLoading, estadoResultado, estadoErro].forEach(el => el.classList.add('oculto'));
  estado.classList.remove('oculto');
}

function resetarUI() {
  mostrarEstado(estadoInicial);
  tituloPokemon.textContent = 'DESCONHECIDO';
  infoVazia.classList.remove('oculto');
  infoCheia.classList.add('oculto');
  inputArquivo.value = '';
  barraPreench.style.width = '0%';
}


inputArquivo.addEventListener('change', async (evento) => {
  const arquivo = evento.target.files[0];
  if (!arquivo) return;

  if (!arquivo.type.startsWith('image/')) {
    mostrarErro('FORMATO INVÁLIDO');
    return;
  }

  mostrarEstado(estadoLoading);
  tituloPokemon.textContent = 'ANALISANDO...';
  infoVazia.classList.remove('oculto');
  infoCheia.classList.add('oculto');

  const formData = new FormData();
  formData.append('imagem', arquivo);

  try {
    const resposta = await fetch('/predict', {
      method: 'POST',
      body: formData,
    });

    const dados = await resposta.json();

    if (!resposta.ok || dados.erro) {
      mostrarErro(dados.erro || 'ERRO NA PREDIÇÃO');
      return;
    }

    setTimeout(() => preencherResultado(dados), 600);

  } catch (e) {
    console.error(e);
    mostrarErro('FALHA DE CONEXÃO');
  }
});


function preencherResultado(dados) {
  imgResultado.src = dados.imagem_url;
  imgResultado.onload = () => mostrarEstado(estadoResultado);

  tituloPokemon.textContent = dados.nome.toUpperCase();

  infoNumero.textContent    = dados.numero;
  infoCategoria.textContent = dados.categoria;
  infoAltura.textContent    = dados.altura;
  infoPeso.textContent      = dados.peso;
  infoDescricao.textContent = dados.descricao;
  infoConfianca.textContent = dados.confianca + '%';

  infoTipo.innerHTML = '';
  (dados.tipo || []).forEach(t => {
    const span = document.createElement('span');
    span.className = `tipo-tag tipo-${t}`;
    span.textContent = t.toUpperCase();
    infoTipo.appendChild(span);
  });

  top3Lista.innerHTML = '';
  (dados.top_3 || []).forEach(p => {
    const li = document.createElement('li');
    li.innerHTML = `<span>${p.nome}</span><span>${p.confianca}%</span>`;
    top3Lista.appendChild(li);
  });

  infoVazia.classList.add('oculto');
  infoCheia.classList.remove('oculto');

  setTimeout(() => {
    barraPreench.style.width = dados.confianca + '%';
  }, 100);

}


function mostrarErro(mensagem) {
  msgErro.textContent = mensagem;
  mostrarEstado(estadoErro);
  tituloPokemon.textContent = 'ERRO';
}


function bipe() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'square';
    osc.frequency.value = 880;
    gain.gain.value = 0.05;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.frequency.exponentialRampToValueAtTime(440, ctx.currentTime + 0.15);
    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.2);
    osc.stop(ctx.currentTime + 0.2);
  } catch(e) {  }
}


botaoReset.addEventListener('click', resetarUI);


const tela = document.getElementById('tela');

['dragenter', 'dragover'].forEach(evt => {
  tela.addEventListener(evt, (e) => {
    e.preventDefault();
    tela.style.boxShadow = 'inset 0 0 0 4px #f5c518';
  });
});

['dragleave', 'drop'].forEach(evt => {
  tela.addEventListener(evt, (e) => {
    e.preventDefault();
    tela.style.boxShadow = '';
  });
});

tela.addEventListener('drop', (e) => {
  const arquivo = e.dataTransfer.files[0];
  if (arquivo && arquivo.type.startsWith('image/')) {
    // Cria um DataTransfer falso pra acionar o input
    const dt = new DataTransfer();
    dt.items.add(arquivo);
    inputArquivo.files = dt.files;
    inputArquivo.dispatchEvent(new Event('change'));
  }
});
