// ============================================================
// SISTEMA URE - Apps Script (Code.gs) - versao com 4 telas
//   ?tela=painel       -> painel da TV (senha atual, ultimas chamadas, noticias)
//   ?tela=emissao      -> celular/tablet do publico: so os botoes de emitir senha (tela cheia)
//   ?tela=atendimento  -> atendente (chamar proximo e acompanhar a fila)
//   ?tela=avisos       -> publica avisos (boas-vindas, sala, recado, imagem) sobre o painel
// A fila fica guardada AQUI no servidor, compartilhada entre as telas.
// Substitua TODO o conteudo do Code.gs por este arquivo.
// ============================================================

var FUSO = 'America/Sao_Paulo';
var CHAVE_ESTADO = 'URE_ESTADO_V1';

// ---------- abertura das telas ----------
function doGet(e) {
  if (e && e.parameter && e.parameter.acao === 'noticias') {
    return ContentService.createTextOutput(JSON.stringify(noticiasComCache_()))
      .setMimeType(ContentService.MimeType.JSON);
  }
  var tela = (e && e.parameter && e.parameter.tela) || 'menu';
  if (tela !== 'painel' && tela !== 'atendimento' && tela !== 'emissao' && tela !== 'avisos') tela = 'menu';
  var t = HtmlService.createTemplateFromFile('index');
  t.tela = tela;
  t.baseUrl = ScriptApp.getService().getUrl();
  return t.evaluate()
    .setTitle('SISTEMA URE - GESTAO DE FLUXO')
    .addMetaTag('viewport', tela === 'emissao'
      ? 'width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover'
      : 'width=device-width, initial-scale=1');
}

// ---------- estado compartilhado ----------
function hoje_() { return Utilities.formatDate(new Date(), FUSO, 'dd/MM/yyyy'); }
function mesAtual_() { return Utilities.formatDate(new Date(), FUSO, 'yyyy-MM'); }

function estadoPadrao_() {
  return {
    fila: [], contM: 1, contD: 1,
    emitidas: {},   // senha -> hora da emissao (segundos desde a meia-noite), para o tempo de espera
    uS: '---', uM: 'AGUARDANDO', uMesa: '', chamadaId: '0', ultId: 0,
    ultimas: [],
    dia: hoje_(), atendidosHoje: 0,
    mes: mesAtual_(), mesM: 0, mesD: 0
  };
}

// O estado fica em DUAS propriedades do script (cada uma tem limite de 9 KB):
//   URE_ESTADO_V1 = fila, contadores, ultimas chamadas
//   URE_AVISOS_V1 = avisos do painel e alternancia
// e uma copia completa fica no cache do script. As telas consultam a cada poucos
// segundos e leem SO do cache, que nao tem cota diaria; as propriedades (cota de
// ~50 mil leituras/gravacoes por dia em conta gmail.com) so sao usadas quando algo muda.
var CHAVE_AVISOS = 'URE_AVISOS_V1';
var CHAVE_CACHE = 'URE_ESTADO_CACHE_V1';
var CACHE_SEG = 21600;        // 6 h (maximo do CacheService)
var LIMITE_PROP = 8500;       // margem abaixo dos 9 KB de cada propriedade

function lerPropriedades_() {
  var props = PropertiesService.getScriptProperties();
  var r = {};
  var txt = props.getProperty(CHAVE_ESTADO);
  if (txt) { try { r = JSON.parse(txt) || {}; } catch (e) { r = {}; } }
  var ta = props.getProperty(CHAVE_AVISOS);
  if (ta) {
    try {
      var av = JSON.parse(ta) || {};
      if (av.avisos) r.avisos = av.avisos;
      if (av.alt) r.alt = av.alt;
    } catch (e) {}
  }
  return r;
}

// doCache = true: leitura das telas (usa o cache; se ele estiver vazio, le as propriedades
// e preenche o cache, mas so se conseguir a trava na hora, para nunca gravar no cache
// um estado mais velho do que o que outra execucao acabou de salvar)
function lerBruto_(doCache) {
  if (!doCache) return lerPropriedades_();
  var cache = CacheService.getScriptCache();
  try {
    var c = cache.get(CHAVE_CACHE);
    if (c) return JSON.parse(c);
  } catch (e) {}
  var lock = LockService.getScriptLock();
  if (lock.tryLock(0)) {
    try {
      var r = lerPropriedades_();
      try { cache.put(CHAVE_CACHE, JSON.stringify(r), CACHE_SEG); } catch (e) {}
      return r;
    } finally {
      lock.releaseLock();
    }
  }
  return lerPropriedades_();
}

function carregar_(doCache) {
  var s = estadoPadrao_();
  var salvo = lerBruto_(!!doCache);
  for (var k in salvo) s[k] = salvo[k];
  // virada do dia: zera fila e numeracao; virada do mes: zera os totais mensais
  var h = hoje_();
  if (s.dia !== h) {
    s.dia = h; s.fila = []; s.contM = 1; s.contD = 1; s.emitidas = {};
    s.uS = '---'; s.uM = 'AGUARDANDO'; s.uMesa = ''; s.ultimas = [];
    s.atendidosHoje = 0;
  }
  var m = mesAtual_();
  if (s.mes !== m) { s.mes = m; s.mesM = 0; s.mesD = 0; }
  // avisos do painel (lista) e alternancia; migra o formato antigo de 1 aviso so
  if (!s.avisos) {
    s.avisos = [];
    if (s.aviso) {
      var v = s.aviso;
      try { for (var q = 0; q < (v.imgN || 0); q++) PropertiesService.getScriptProperties().deleteProperty('URE_IMG_' + q); } catch (e) {}
      s.avisos.push({ id: v.id, tipo: v.tipo, titulo: v.titulo, texto: v.texto, layout: 'texto', imgN: 0,
        modo: v.cada ? 'rep' : 'cont', cada: (v.cada || 0) * 60, dura: (v.dura || 0) * 60,
        inicio: v.inicio || 0, ate: v.ate || 0 });
    }
  }
  delete s.aviso;
  if (!s.alt) s.alt = { painel: 60, aviso: 20 };
  if (!s.emitidas) s.emitidas = {};
  return s;
}

function bytes_(t) { return Utilities.newBlob(t).getBytes().length; }

// Sempre chamado dentro da trava (comTrava_)
function salvar_(s) {
  var core = {};
  for (var k in s) if (k !== 'avisos' && k !== 'alt') core[k] = s[k];
  var tCore = JSON.stringify(core);
  var tAv = JSON.stringify({ avisos: s.avisos || [], alt: s.alt });
  if (bytes_(tCore) > LIMITE_PROP) throw new Error('FILA: a fila ficou grande demais para ser guardada. Atenda algumas senhas antes de emitir novas.');
  if (bytes_(tAv) > LIMITE_PROP) throw new Error('os avisos ficaram grandes demais: remova um aviso ou encurte os textos');
  var novo = {};
  novo[CHAVE_ESTADO] = tCore;
  novo[CHAVE_AVISOS] = tAv;
  PropertiesService.getScriptProperties().setProperties(novo);
  var cache = CacheService.getScriptCache();
  try {
    cache.put(CHAVE_CACHE, JSON.stringify(s), CACHE_SEG);
  } catch (e) {
    // se nao der para atualizar o cache, apaga: a proxima leitura busca nas propriedades
    try { cache.remove(CHAVE_CACHE); } catch (e2) {}
  }
}

function publico_(s) {
  return {
    fila: s.fila, uS: s.uS, uM: s.uM, uMesa: s.uMesa, chamadaId: s.chamadaId,
    ultimas: s.ultimas, atendidosHoje: s.atendidosHoje, mesM: s.mesM, mesD: s.mesD,
    avisos: avisosPublicos_(s), alt: s.alt, agora: new Date().getTime()
  };
}

// ---------- avisos sobre o painel (boas-vindas, sala de evento, recado, cartaz) ----------
// Ate 4 avisos guardados no estado. Nao sao zerados pelo "Reiniciar banco".
// Cada aviso tem um modo:
//   cont = fica no ar o tempo todo
//   rep  = repete: aparece por "dura" segundos a cada "cada" segundos
//   alt  = alterna com o painel: painel por alt.painel s, depois cada aviso 'alt' por alt.aviso s
// Se mais de um aviso estiver visivel ao mesmo tempo, a tela alterna entre eles.
// A imagem (opcional) fica em pedacos numa aba oculta da planilha (AVISOS_IMG) e so e enviada
// para a tela quando ela pede (getImagemAviso), nunca junto do estado.
var CHAVE_IMG = 'URE_IMG_';
var MAX_AVISOS = 4;
var IMG_MAX = 2200000;    // tamanho maximo de UMA imagem (texto base64, ~1,6 MB); a tela reduz a foto sozinha
var ABA_IMG = 'AVISOS_IMG';   // aba (oculta) da planilha onde as imagens ficam guardadas
var IMG_CELULA = 40000;       // cada celula guarda ate 40 mil caracteres (limite do Sheets: 50 mil)

function avisosPublicos_(s) {
  var agora = new Date().getTime();
  var lista = [], altLista = [];
  var alt = s.alt || { painel: 60, aviso: 20 };
  (s.avisos || []).forEach(function (a) {
    if (a.ate && a.ate <= agora) return;
    var o = {
      id: a.id, tipo: a.tipo, titulo: a.titulo, texto: a.texto,
      layout: a.layout || 'texto', temImg: !!a.imgN, modo: a.modo || 'cont',
      cada: a.cada || 0, dura: a.dura || 0, inicio: a.inicio || 0, ate: a.ate || 0,
      visivel: false, prox: 0
    };
    lista.push(o);
    if (a.inicio && agora < a.inicio) { o.prox = a.inicio; return; }        // ainda nao comecou
    if (o.modo === 'alt') { o.dura = alt.aviso; altLista.push(o); return; }
    if (o.modo === 'rep' && o.cada > 0) {
      var ciclo = o.cada * 1000;
      var fase = (agora - (a.inicio || 0)) % ciclo;
      if (fase < o.dura * 1000) { o.visivel = true; o.prox = agora - fase + o.dura * 1000; }
      else { o.prox = agora - fase + ciclo; if (o.ate && o.prox >= o.ate) o.prox = 0; }
      return;
    }
    o.visivel = true;                                                       // o tempo todo
  });
  if (altLista.length) {
    var P = alt.painel * 1000, A = alt.aviso * 1000, k = altLista.length;
    var cic = P + k * A, fa = agora % cic;
    altLista.forEach(function (o, i) {
      var ini = P + i * A;
      if (fa >= ini && fa < ini + A) { o.visivel = true; o.prox = agora - fa + ini + A; }
      else { o.prox = agora - fa + (fa < ini ? ini : cic + ini); if (o.ate && o.prox >= o.ate) o.prox = 0; }
    });
  }
  return lista;
}

function limparTexto_(t, max, quebras) {
  var x = String(t || '').replace(/\r\n?/g, '\n');
  x = quebras ? x.replace(/[^\S\n]+/g, ' ').replace(/ ?\n ?/g, '\n').replace(/\n{3,}/g, '\n\n')
              : x.replace(/\s+/g, ' ');
  return x.trim().slice(0, max).trim();
}

function abaImagens_(criar) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) throw new Error('planilha nao encontrada (o script precisa estar dentro da planilha)');
  var sh = ss.getSheetByName(ABA_IMG);
  if (!sh && criar) {
    sh = ss.insertSheet(ABA_IMG, ss.getNumSheets());   // no fim, para nao mexer na 1a aba (log)
    try { sh.hideSheet(); } catch (e) {}
  }
  return sh;
}

// Guarda a imagem em celulas da coluna A (cada uma comeca com 'z' para o Sheets nao tratar como formula)
function gravarImagem_(img) {
  var sh = abaImagens_(true);
  var n = Math.ceil(img.length / IMG_CELULA);
  var ini = sh.getLastRow() + 1;
  var fim = ini + n - 1;
  if (sh.getMaxRows() < fim) sh.insertRowsAfter(sh.getMaxRows(), fim - sh.getMaxRows());
  var vals = [];
  for (var i = 0; i < n; i++) vals.push(['z' + img.substr(i * IMG_CELULA, IMG_CELULA)]);
  sh.getRange(ini, 1, n, 1).setValues(vals);
  return { linha: ini, n: n };
}

function lerImagem_(a) {
  if (!a || !a.imgN) return null;
  if (!a.imgLinha) {   // formato antigo (v21): pedacos nas propriedades do script
    var todas = PropertiesService.getScriptProperties().getProperties();
    var t = '';
    for (var i = 0; i < a.imgN; i++) {
      var p = todas[CHAVE_IMG + a.id + '_' + i];
      if (p === undefined || p === null) return null;
      t += p;
    }
    return t;
  }
  var sh = abaImagens_(false);
  if (!sh) return null;
  var vals = sh.getRange(a.imgLinha, 1, a.imgN, 1).getValues();
  var txt = '';
  for (var j = 0; j < vals.length; j++) {
    var c = String(vals[j][0]);
    if (c.charAt(0) !== 'z') return null;
    txt += c.substring(1);
  }
  return txt;
}

function apagarImagem_(a) {
  if (!a || !a.imgN) return;
  if (!a.imgLinha) {
    var props = PropertiesService.getScriptProperties();
    for (var i = 0; i < a.imgN; i++) props.deleteProperty(CHAVE_IMG + a.id + '_' + i);
    return;
  }
  try {
    var sh = abaImagens_(false);
    if (sh) sh.getRange(a.imgLinha, 1, a.imgN, 1).clearContent();
  } catch (e) {}
}

// Se nenhum aviso usa mais imagem, esvazia a aba (as linhas voltam a ser reaproveitadas)
function limparAbaSeVazia_(s) {
  var usa = (s.avisos || []).some(function (a) { return a.imgLinha; });
  if (usa) return;
  try { var sh = abaImagens_(false); if (sh) sh.clear(); } catch (e) {}
}

// d = { tipo: 'boasvindas'|'sala'|'aviso', titulo, texto,
//       layout: 'lado'|'cartaz' (so com imagem), imagem: 'data:image/jpeg;base64,...' (opcional),
//       modo: 'cont'|'rep'|'alt', cada / dura: segundos (so no modo rep),
//       minutos: tempo total (0 = ate remover), inicioHora: 'HH:mm' (opcional, hoje) }
function publicarAviso(d, token) {
  validarSessao_(token, 'av');
  d = d || {};
  var tipo = (d.tipo === 'boasvindas' || d.tipo === 'sala') ? d.tipo : 'aviso';
  var titulo = limparTexto_(d.titulo, 80, false);
  var texto = limparTexto_(d.texto, 300, true);
  var img = String(d.imagem || '');
  if (img) {
    if (img.length > IMG_MAX || !/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+\/=]+$/.test(img)) {
      throw new Error('imagem invalida ou grande demais');
    }
  }
  if (!titulo && !texto && !img) throw new Error('aviso vazio');
  var layout = img ? (d.layout === 'cartaz' ? 'cartaz' : 'lado') : 'texto';
  var modo = (d.modo === 'rep' || d.modo === 'alt') ? d.modo : 'cont';
  var ateFimDoDia = d.minutos === 'dia';
  var min = parseInt(d.minutos, 10);
  if (!(min > 0)) min = 0;
  if (min > 1440) min = 1440;
  var cada = 0, dura = 0;
  if (modo === 'rep') {
    cada = parseInt(d.cada, 10); dura = parseInt(d.dura, 10);
    if (!(cada >= 20)) throw new Error('intervalo da repeticao muito curto');
    if (cada > 86400) cada = 86400;
    if (!(dura >= 5)) dura = 5;
    if (dura > cada) dura = cada;
  }
  var agora = new Date().getTime();
  var inicio = agora;
  var hh = String(d.inicioHora || '');
  if (/^\d{1,2}:\d{2}$/.test(hh)) {
    try {
      var t = Utilities.parseDate(hoje_() + ' ' + hh, FUSO, 'dd/MM/yyyy HH:mm').getTime();
      if (t > agora) inicio = t;
    } catch (e) {}
  }
  // "ate o fim do dia": ate as 23:59 de hoje no horario de Sao Paulo (nao no relogio do computador)
  if (ateFimDoDia) min = Math.max(1, Math.floor((fimDoDia_() - inicio) / 60000));
  return comTrava_(function (s) {
    var vivos = (s.avisos || []).filter(function (a) { return !(a.ate && a.ate <= agora); });
    if (vivos.length >= MAX_AVISOS) throw new Error('limite de ' + MAX_AVISOS + ' avisos: remova um antes');
    // descarta avisos vencidos (e suas imagens)
    (s.avisos || []).forEach(function (a) { if (a.ate && a.ate <= agora) apagarImagem_(a); });
    s.avisos = vivos;
    var id = String(agora);
    var g = { linha: 0, n: 0 };
    if (img) g = gravarImagem_(img);
    else limparAbaSeVazia_(s);
    s.avisos.push({
      id: id, tipo: tipo, titulo: titulo, texto: texto, layout: layout, imgN: g.n, imgLinha: g.linha,
      modo: modo, cada: cada, dura: dura, inicio: inicio, ate: min ? inicio + min * 60000 : 0
    });
    return { ok: true, id: id, estado: publico_(s) };
  });
}

// id = um aviso; sem id (ou 'todos') remove todos
function removerAviso(id, token) {
  validarSessao_(token, 'av');
  return comTrava_(function (s) {
    var resto = [];
    (s.avisos || []).forEach(function (a) {
      if (!id || id === 'todos' || String(a.id) === String(id)) apagarImagem_(a);
      else resto.push(a);
    });
    s.avisos = resto;
    limparAbaSeVazia_(s);
    return { ok: true, estado: publico_(s) };
  });
}

// Alternancia com o painel: segundos com o painel e segundos de cada aviso do modo 'alt'
function salvarAlternancia(d, token) {
  validarSessao_(token, 'av');
  d = d || {};
  var p = parseInt(d.painel, 10), a = parseInt(d.aviso, 10);
  if (!(p >= 8)) p = 8;
  if (p > 3600) p = 3600;
  if (!(a >= 8)) a = 8;
  if (a > 300) a = 300;
  return comTrava_(function (s) {
    s.alt = { painel: p, aviso: a };
    return { ok: true, estado: publico_(s) };
  });
}

// Chamada pela tela: devolve a imagem do aviso (texto 'data:image/...') ou null
function getImagemAviso(id) {
  var s = carregar_(true);
  var a = null;
  (s.avisos || []).forEach(function (x) { if (String(x.id) === String(id)) a = x; });
  return lerImagem_(a);
}

// Executa uma alteracao do estado com trava (evita duas pessoas mexerem ao mesmo tempo)
function comTrava_(fn) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var s = carregar_(false);   // dentro da trava: le direto das propriedades
    var r = fn(s);
    salvar_(s);
    return r;
  } finally {
    lock.releaseLock();
  }
}

// ---------- chamadas da tela (google.script.run) ----------
function getEstado() {
  return publico_(carregar_(true));   // so le o cache (sem cota diaria)
}

// Limites da emissao (a tela de emissao e publica: isso impede que alguem encha a fila)
var MAX_FILA = 250;            // senhas aguardando ao mesmo tempo
var MAX_EMISSOES_MIN = 40;     // senhas emitidas por minuto (somando os dois tipos)

// Erros que comecam com "FILA:" sao mostrados como estao na tela de emissao
function erroFila_(msg) { return new Error('FILA: ' + msg); }

// M-001 ... M-999, depois M-1000, M-1001 ... (nunca volta para M-000)
function numeroSenha_(tipo, n) {
  return tipo + '-' + (n < 1000 ? ('00' + n).slice(-3) : String(n));
}

// Segundos desde a meia-noite (fuso de Sao Paulo): guarda a hora da emissao em poucos bytes
function segDoDia_(d) {
  var p = Utilities.formatDate(d, FUSO, 'HH:mm:ss').split(':');
  return parseInt(p[0], 10) * 3600 + parseInt(p[1], 10) * 60 + parseInt(p[2], 10);
}

function hhmmss_(seg) {
  function d2(x) { return ('0' + x).slice(-2); }
  return d2(Math.floor(seg / 3600)) + ':' + d2(Math.floor(seg % 3600 / 60)) + ':' + d2(seg % 60);
}

function emitirSenha(tipo) {
  if (tipo !== 'M' && tipo !== 'D') throw new Error('tipo invalido');
  return comTrava_(function (s) {
    if (s.fila.length >= MAX_FILA) {
      throw erroFila_('a fila está cheia (' + MAX_FILA + ' senhas aguardando). Aguarde alguns atendimentos.');
    }
    var cache = CacheService.getScriptCache();
    var chave = 'URE_EMI_' + Math.floor(new Date().getTime() / 60000);
    var q = parseInt(cache.get(chave) || '0', 10);
    if (q >= MAX_EMISSOES_MIN) throw erroFila_('muitas senhas emitidas agora. Aguarde um minuto e tente de novo.');
    cache.put(chave, String(q + 1), 120);
    var n = (tipo === 'M') ? s.contM++ : s.contD++;
    var senha = numeroSenha_(tipo, n);
    var aFrente = s.fila.length;
    s.fila.push(senha);
    s.emitidas[senha] = segDoDia_(new Date());
    return { senha: senha, aFrente: aFrente, estado: publico_(s) };
  });
}

// Limpa o nome do atendente: sem quebras de linha, ate 30 letras, sem comecar com = + - @
// (isso evita que a planilha interprete o texto como formula)
function limparNome_(nome) {
  return String(nome || '').replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim()
    .replace(/^[=+\-@]+/, '').slice(0, 30).trim();
}

// Id crescente de cada chamada: o painel anuncia, em ordem, toda chamada com id maior
// que o ultimo que ele ja anunciou (assim duas chamadas seguidas nao se perdem)
function novoId_(s) {
  var id = Math.max(new Date().getTime(), (Number(s.ultId) || 0) + 1);
  s.ultId = id;
  return String(id);
}

function chamarProximo(token) {
  var m = validarSessao_(token, 'at');
  var item = null;
  var r = comTrava_(function (s) {
    if (s.fila.length === 0) return { vazio: true, estado: publico_(s) };
    var senha = s.fila.shift();
    var agora = new Date();
    var emitida = s.emitidas[senha];
    delete s.emitidas[senha];
    s.uS = senha;
    s.uM = m;
    s.uMesa = m;
    s.chamadaId = novoId_(s);
    s.ultimas.unshift({ s: senha, m: m, id: s.chamadaId });
    s.ultimas = s.ultimas.slice(0, 6);
    s.atendidosHoje++;
    if (senha.charAt(0) === 'M') s.mesM++; else s.mesD++;
    item = {
      data: Utilities.formatDate(agora, FUSO, 'dd/MM/yyyy'),
      hora: Utilities.formatDate(agora, FUSO, 'HH:mm:ss'),
      senha: senha,
      mesa: m,
      tipo: senha.charAt(0) === 'M' ? 'Matricula' : 'Documentos',
      emissao: '', espera: ''
    };
    if (emitida !== undefined && emitida !== null) {
      if (emitida > 86400) {   // formato antigo: hora em milissegundos
        item.emissao = Utilities.formatDate(new Date(emitida), FUSO, 'HH:mm:ss');
        item.espera = Math.round((agora.getTime() - emitida) / 6000) / 10;
      } else {                 // formato novo: segundos desde a meia-noite (mesmo dia, a fila zera na virada)
        item.emissao = hhmmss_(emitida);
        item.espera = Math.round(Math.max(0, segDoDia_(agora) - emitida) / 6) / 10;
      }
    }
    return { vazio: false, senha: senha, estado: publico_(s) };
  });
  // grava na planilha fora da trava; se falhar, a chamada continua valendo
  if (item) {
    try { gravarAtendimento_(item); } catch (err) { r.planilha = false; }
  }
  return r;
}

function repetirChamada(token) {
  validarSessao_(token, 'at');
  return comTrava_(function (s) {
    if (s.uS === '---') return { ok: false };
    s.chamadaId = novoId_(s);
    // a repeticao entra no topo das ultimas com um id novo, para o painel anunciar de novo
    if (s.ultimas.length && s.ultimas[0].s === s.uS) s.ultimas[0].id = s.chamadaId;
    else s.ultimas.unshift({ s: s.uS, m: s.uMesa || s.uM, id: s.chamadaId });
    s.ultimas = s.ultimas.slice(0, 6);
    return { ok: true, estado: publico_(s) };
  });
}

// Zera a fila, a numeracao e os totais do dia. Os totais do mes e os avisos sao mantidos.
function reiniciarSistema(token) {
  validarSessao_(token, 'at');
  return comTrava_(function (s) {
    var guarda = { mes: s.mes, mesM: s.mesM, mesD: s.mesD, ultId: s.ultId };
    var novo = estadoPadrao_();
    for (var k in novo) s[k] = novo[k];
    for (var g in guarda) s[g] = guarda[g];
    s.chamadaId = novoId_(s);
    return { ok: true, estado: publico_(s) };
  });
}

// ---------- atendentes ----------
// Os atendentes ficam na aba ATENDENTES da planilha, a partir da linha 2:
//   coluna A = nome, coluna B = PIN do atendente (texto).
// Se a aba nao existir, ela e criada com a lista inicial abaixo (sem PINs).
var ABA_ATENDENTES = 'ATENDENTES';
var ATENDENTES_INICIAIS = ['Aline Dias', 'Andréa Zapte', 'Fernanda Herrera', 'Rosane Sanvidor', 'Tiago Souza'];

function abaAtendentes_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(ABA_ATENDENTES);
  if (!sh) {
    sh = ss.insertSheet(ABA_ATENDENTES, ss.getNumSheets());   // no fim, para nao mexer na 1a aba (log)
    sh.getRange('B:B').setNumberFormat('@');                   // PIN como texto (mantem zeros a esquerda)
    var linhas = [['Atendente', 'PIN']].concat(ATENDENTES_INICIAIS.map(function (n) { return [n, '']; }));
    sh.getRange(1, 1, linhas.length, 2).setValues(linhas);
    sh.getRange(1, 1, 1, 2).setFontWeight('bold');
  } else if (!String(sh.getRange(1, 2).getValue())) {
    // aba criada pela versao anterior (so com nomes): acrescenta a coluna do PIN
    sh.getRange('B:B').setNumberFormat('@');
    sh.getRange(1, 2).setValue('PIN').setFontWeight('bold');
  }
  return sh;
}

function lerAtendentes_() {
  var sh = abaAtendentes_();
  var n = sh.getLastRow() - 1;
  if (n < 1) return [];
  var vistos = {}, lista = [];
  sh.getRange(2, 1, n, 2).getValues().forEach(function (l) {
    var nome = limparNome_(l[0]);
    if (nome && !vistos[nome]) {
      vistos[nome] = true;
      lista.push({ nome: nome, pin: String(l[1] === null || l[1] === undefined ? '' : l[1]).trim() });
    }
  });
  return lista;
}

// Chamada pela tela: so os nomes (o PIN nunca sai do servidor)
function getAtendentes() {
  return lerAtendentes_().map(function (a) { return a.nome; });
}

// ---------- acesso (PIN) ----------
// Atendimento: PIN de cada atendente (coluna B da aba ATENDENTES).
// Avisos: um PIN unico, na propriedade do script URE_PIN_AVISOS
//   (Configuracoes do projeto > Propriedades do script).
//
// Protecao contra quem tenta adivinhar o PIN (o PIN tem so 4 digitos):
//   - "Computador cadastrado": depois do PIN certo, o navegador recebe uma marca assinada pelo
//     servidor (vale 180 dias, renovada a cada entrada). Cada computador cadastrado tem a sua
//     PROPRIA contagem de erros: quem tenta adivinhar de outro lugar NAO bloqueia o atendente
//     no computador dele.
//   - Computadores nao cadastrados dividem uma contagem por atendente:
//       5 erros  -> bloqueio de 5 minutos
//       15 erros (em ate 6 h) -> bloqueio de 6 horas (so para computadores nao cadastrados)
//     Isso limita quem tenta adivinhar a poucas dezenas de tentativas por dia.
//   - Para liberar tudo na hora, rode desbloquearPins() no editor.
var PROP_PIN_AVISOS = 'URE_PIN_AVISOS';
var PROP_DESBLOQ = 'URE_DESBLOQ';     // muda a cada desbloquearPins(): zera todas as contagens
var MAX_TENTATIVAS = 5;
var BLOQUEIO_SEG = 300;
var MAX_TENT_LONGO = 15;
var BLOQUEIO_LONGO_SEG = 21600;       // 6 h (maximo do CacheService)
var APARELHO_DIAS = 180;

// erros de acesso comecam com "ACESSO:" para a tela pedir o PIN de novo
function erroAcesso_(msg) { return new Error('ACESSO: ' + msg); }

function pinIgual_(digitado, certo) {
  return String(digitado === null || digitado === undefined ? '' : digitado).trim() === String(certo).trim();
}

// Marca do computador cadastrado: ap|conta|id|expira|assinatura (conta = 'at:Nome' ou 'av')
function aparelhoValido_(ap, conta) {
  var p = String(ap || '').split('|');
  if (p.length !== 5 || p[0] !== 'ap') return '';
  var c;
  try { c = decodeURIComponent(p[1]); } catch (e) { return ''; }
  if (c !== conta || !(parseInt(p[3], 10) > new Date().getTime())) return '';
  if (assinar_(p.slice(0, 4).join('|')) !== p[4]) return '';
  return p[2];
}

function novoAparelho_(conta, id) {
  var base = 'ap|' + encodeURIComponent(conta) + '|' + (id || Utilities.getUuid()) + '|' +
    (new Date().getTime() + APARELHO_DIAS * 86400000);
  return base + '|' + assinar_(base);
}

// Confere o PIN com a contagem de erros certa e devolve a marca (nova ou renovada) do computador
function conferirPin_(conta, digitado, certo, ap) {
  var id = aparelhoValido_(ap, conta);
  var ger = PropertiesService.getScriptProperties().getProperty(PROP_DESBLOQ) || '0';
  var chave = 'URE_TENT_' + ger + '_' + (id ? 'D_' + id + '_' : '') + conta;
  var c = CacheService.getScriptCache();
  var curto = parseInt(c.get(chave) || '0', 10);
  var longo = parseInt(c.get(chave + '_L') || '0', 10);
  if (longo >= MAX_TENT_LONGO) {
    throw erroAcesso_(id
      ? 'muitas tentativas com PIN errado neste computador. Peça ao responsável para desbloquear.'
      : 'muitas tentativas com PIN errado. Entre por um computador onde você já usou o PIN antes, ou peça ao responsável para desbloquear.');
  }
  if (curto >= MAX_TENTATIVAS) throw erroAcesso_('muitas tentativas com PIN errado. Aguarde 5 minutos e tente de novo.');
  if (!pinIgual_(digitado, certo)) {
    c.put(chave, String(curto + 1), BLOQUEIO_SEG);
    c.put(chave + '_L', String(longo + 1), BLOQUEIO_LONGO_SEG);
    throw erroAcesso_('PIN incorreto.');
  }
  c.removeAll([chave, chave + '_L']);
  return novoAparelho_(conta, id);
}

// Confere nome + PIN do atendente; devolve o nome como esta na planilha e a marca do computador
function validarAtendente_(nome, pin, ap) {
  var n = limparNome_(nome);
  var a = null;
  lerAtendentes_().forEach(function (x) { if (x.nome === n) a = x; });
  if (!a) throw erroAcesso_('atendente não encontrado na aba ATENDENTES.');
  if (!a.pin) throw erroAcesso_('o PIN de ' + a.nome + ' ainda não foi cadastrado (coluna B da aba ATENDENTES).');
  return { nome: a.nome, aparelho: conferirPin_('at:' + a.nome, pin, a.pin, ap) };
}

function validarAvisos_(pin, ap) {
  var certo = PropertiesService.getScriptProperties().getProperty(PROP_PIN_AVISOS);
  if (!certo) throw erroAcesso_('o PIN dos avisos ainda não foi configurado (propriedade URE_PIN_AVISOS do script).');
  return conferirPin_('av', pin, certo, ap);
}

// Execute no editor para liberar na hora todos os bloqueios por PIN errado
// (os computadores cadastrados continuam cadastrados)
function desbloquearPins() {
  PropertiesService.getScriptProperties().setProperty(PROP_DESBLOQ, Utilities.getUuid().slice(0, 8));
  Logger.log('Bloqueios de PIN liberados.');
}

// ---------- sessao ----------
// Depois do PIN certo, a tela recebe uma "sessao" e guarda SO ela no navegador (nunca o PIN).
// A sessao e assinada com um segredo do servidor (propriedade URE_SEGREDO, criada sozinha),
// vale ate o fim do dia (23:59, horario de Sao Paulo) e deixa de valer se o PIN for alterado.
// Formato: tipo|nome|expira|assinatura
var PROP_SEGREDO = 'URE_SEGREDO';

function segredo_() {
  var cache = CacheService.getScriptCache();
  var c = cache.get('URE_SEGREDO_C');
  if (c) return c;
  var props = PropertiesService.getScriptProperties();
  var sg = props.getProperty(PROP_SEGREDO);
  if (!sg) {
    var lock = LockService.getScriptLock();
    lock.waitLock(20000);
    try {
      sg = props.getProperty(PROP_SEGREDO);
      if (!sg) { sg = Utilities.getUuid() + Utilities.getUuid(); props.setProperty(PROP_SEGREDO, sg); }
    } finally {
      lock.releaseLock();
    }
  }
  try { cache.put('URE_SEGREDO_C', sg, CACHE_SEG); } catch (e) {}
  return sg;
}

function assinar_(txt) {
  return Utilities.base64EncodeWebSafe(Utilities.computeHmacSha256Signature(txt, segredo_()));
}

function fimDoDia_() {
  return Utilities.parseDate(hoje_() + ' 23:59:59', FUSO, 'dd/MM/yyyy HH:mm:ss').getTime();
}

function criarSessao_(tipo, nome, pin) {
  var base = tipo + '|' + encodeURIComponent(nome) + '|' + fimDoDia_();
  return base + '|' + assinar_(base + '|' + String(pin).trim());
}

// tipo 'at' (atendente: devolve o nome) ou 'av' (avisos)
function validarSessao_(token, tipo) {
  var expirou = erroAcesso_('sua sessão terminou (novo dia ou PIN alterado). Digite o PIN de novo.');
  var p = String(token || '').split('|');
  if (p.length !== 4 || p[0] !== tipo) throw expirou;
  var exp = parseInt(p[2], 10);
  if (!(exp > new Date().getTime())) throw expirou;
  var base = p[0] + '|' + p[1] + '|' + p[2];
  var pin, nome = '';
  if (tipo === 'at') {
    try { nome = decodeURIComponent(p[1]); } catch (e) { throw expirou; }
    var a = null;
    lerAtendentes_().forEach(function (x) { if (x.nome === nome) a = x; });
    if (!a || !a.pin) throw expirou;
    pin = a.pin;
  } else {
    pin = PropertiesService.getScriptProperties().getProperty(PROP_PIN_AVISOS);
    if (!pin) throw expirou;
  }
  if (assinar_(base + '|' + String(pin).trim()) !== p[3]) throw expirou;
  return nome;
}

// Chamadas pela tela de login
// ap = marca do computador cadastrado (pode vir vazia); a resposta traz a marca nova/renovada
function entrarAtendente(nome, pin, ap) {
  var v = validarAtendente_(nome, pin, ap);
  return { ok: true, nome: v.nome, sessao: criarSessao_('at', v.nome, pin), aparelho: v.aparelho };
}

function entrarAvisos(pin, ap) {
  var aparelho = validarAvisos_(pin, ap);
  return { ok: true, sessao: criarSessao_('av', '', pin), aparelho: aparelho };
}

// Chamada ao abrir a tela: a sessao guardada ainda vale?
function conferirSessao(token, tipo) {
  return { ok: true, nome: validarSessao_(token, tipo === 'av' ? 'av' : 'at') };
}

// ---------- planilha ----------
// Grava uma linha na primeira aba da planilha:
// Data | Hora | Senha | Atendente | Tipo | Emissao | Espera (min)
// Data, Hora e Emissao vao como data/hora de verdade (nao como texto), montadas no fuso
// da planilha: assim a data nao muda conforme a localidade da planilha (07/12 nunca vira 12 de julho)
// e as colunas podem ser filtradas e ordenadas.
function gravarAtendimento_(data) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheets()[0]; // Pega a primeira aba
  var tz = ss.getSpreadsheetTimeZone() || FUSO;
  function quando(hora) {   // 'dd/MM/yyyy' + 'HH:mm:ss' -> Date (ou o texto, se nao reconhecer)
    try {
      return hora ? Utilities.parseDate(data.data + ' ' + hora, tz, 'dd/MM/yyyy HH:mm:ss')
                  : Utilities.parseDate(data.data, tz, 'dd/MM/yyyy');
    } catch (e) { return hora || data.data; }
  }
  formatarColunas_(sheet);
  sheet.appendRow([quando(''), quando(data.hora), data.senha, data.mesa,
    data.tipo || '', data.emissao ? quando(data.emissao) : '', data.espera === undefined ? '' : data.espera]);
}

// Formato das colunas A (data), B e F (hora). Aplicado no maximo 1 vez a cada 6 h.
function formatarColunas_(sheet) {
  var cache = CacheService.getScriptCache();
  if (cache.get('URE_FMT_OK')) return;
  try {
    var max = sheet.getMaxRows();
    if (max >= 2) {
      sheet.getRange(2, 1, max - 1, 1).setNumberFormat('dd/MM/yyyy');
      sheet.getRange(2, 2, max - 1, 1).setNumberFormat('HH:mm:ss');
      sheet.getRange(2, 6, max - 1, 1).setNumberFormat('HH:mm:ss');
    }
    cache.put('URE_FMT_OK', '1', CACHE_SEG);
  } catch (e) {}
}

// Execute no editor para testar a gravacao na planilha
function testeManual() {   // data e horas no formato dd/MM/yyyy e HH:mm:ss (viram data/hora na planilha)
  gravarAtendimento_({ data: "11/05/2026", hora: "14:49:02", senha: "M-001", mesa: "Maria",
    tipo: "Matricula", emissao: "14:31:40", espera: 17.4 });
}

// Execute no editor para testar a leitura das noticias (veja em Execucoes/Registros)
function testeNoticias() {
  var r = lerNoticias_();
  Logger.log(JSON.stringify(r).substring(0, 1500));
}

// Execute no editor para ver o estado da fila guardado no servidor
function testeEstado() {
  Logger.log(JSON.stringify(getEstado()));
}

// ---------- noticias ----------
// Chamada pela tela (google.script.run)
function getNoticias() {
  return noticiasComCache_();
}

// Guarda as notícias por alguns minutos para a tela abrir rápido
function noticiasComCache_() {
  var cache = CacheService.getScriptCache();
  var guardado = cache.get('noticias_v2');
  if (guardado) {
    try { return JSON.parse(guardado); } catch (e) {}
  }
  var r = lerNoticias_();
  if (r.ok) {
    try { cache.put('noticias_v2', JSON.stringify(r), 900); } catch (e) {}
  }
  return r;
}

// OPCIONAL: crie um acionador (Acionadores > Adicionar) para rodar esta função
// a cada 10 minutos. Assim as notícias já estão prontas quando a tela abrir.
function atualizarNoticias() {
  var r = lerNoticias_();
  if (r.ok) CacheService.getScriptCache().put('noticias_v2', JSON.stringify(r), 1200);
}

// Endereco da pagina 2 da lista de noticias (copiado do navegador).
// Se o site mudar e a pagina 2 parar de aparecer, copie de novo o endereco da pagina 2 aqui.
var URL_NOTICIAS_P1 = 'https://www.educacao.sp.gov.br/urearacatuba/noticias';
var URL_NOTICIAS_P2 = 'https://www.educacao.sp.gov.br/urearacatuba/noticias/!ut/p/z1/04_Sj9CPykssy0xPLMnMz0vMAfIjo8zifT0MHQ2dTQxMAkLcXQzMnCyDffxdzH29PMz0w8EKDHAARwP9KGL041EQhd_4cP0ofFYYexlCFeAxoyA3NMIg01ERAIi7n0Y!/p0/IZ7_MH1A1C404PTGD06B9SLOD7MJ94=CZ6_MH1A1C404PTGD06B9SLOD7MJH6=MEns_Z7_MH1A1C404PTGD06B9SLOD7MJ94_WCM_Page.9da363e0-a354-4c0d-9bd6-dc8ec612c6ab!2=search_query!BoletimQCA=CTX!QCPurearacatuba_contentQCPurearacatubaQCPnoticiasQCPPageQCAComponentsQCPnoticias-em-lista=WCM_PI!1==/';

function baixarPagina_(url) {
  var r = UrlFetchApp.fetch(url, {
    muteHttpExceptions: true,
    followRedirects: true,
    headers: {
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
      'Accept-Language': 'pt-BR,pt;q=0.9'
    }
  });
  return { codigo: r.getResponseCode(), html: r.getContentText() };
}

// Extrai as noticias de uma pagina de lista
function extrairNoticias_(html) {
  var base = 'https://www.educacao.sp.gov.br';
  var itens = [], m;
  function juntar(href, img, titulo, data) {
    img = limpar_(img);
    if (img && img.indexOf('http') !== 0) img = base + img;
    href = limpar_(href);
    if (href && href.indexOf('http') !== 0) href = base + href;
    itens.push({ titulo: limpar_(titulo), data: limpar_(data), link: href, imagem: img });
  }
  var reBloco = /<div class="noticia noticias-secundarias[^"]*">([\s\S]*?<p class="news-time">[\s\S]*?<\/p>)/g;
  while ((m = reBloco.exec(html)) !== null) {
    var bloco = m[1];
    juntar((bloco.match(/<a href='([^']*)'/) || [])[1] || '',
           (bloco.match(/<img src='([^']*)'/) || [])[1] || '',
           (bloco.match(/<p class="news-title">([\s\S]*?)<\/p>/) || [])[1] || '',
           (bloco.match(/<p class="news-time">([\s\S]*?)<\/p>/) || [])[1] || '');
  }
  if (itens.length) return itens;
  // Plano B (layout diferente): cada titulo com o link e a imagem mais proximos antes dele
  var reTit = /<p class="news-title">([\s\S]*?)<\/p>[\s\S]{0,400}?<p class="news-time">([\s\S]*?)<\/p>/g;
  var ini = 0;
  while ((m = reTit.exec(html)) !== null) {
    var antes = html.substring(ini, m.index);
    var hs = antes.match(/<a [^>]*href=['"]([^'"]*)['"]/g) || [];
    var is = antes.match(/<img [^>]*src=['"]([^'"]*)['"]/g) || [];
    var h = hs.length ? hs[hs.length - 1].replace(/^[\s\S]*href=['"]/, '').replace(/['"]$/, '') : '';
    var i = is.length ? is[is.length - 1].replace(/^[\s\S]*src=['"]/, '').replace(/['"]$/, '') : '';
    juntar(h, i, m[1], m[2]);
    ini = m.index + m[0].length;
  }
  return itens;
}

function lerNoticias_() {
  try {
    var p1 = baixarPagina_(URL_NOTICIAS_P1);
    var itens = extrairNoticias_(p1.html);
    if (itens.length === 0) {
      return { ok: false, status: p1.codigo, tamanho: p1.html.length, inicio: p1.html.substring(0, 300) };
    }
    var pag2 = 0;
    try {
      var p2 = baixarPagina_(URL_NOTICIAS_P2);
      var it2 = extrairNoticias_(p2.html);
      var vistos = {};
      itens.forEach(function (n) { vistos[n.link || n.titulo] = true; });
      it2.forEach(function (n) {
        if (!vistos[n.link || n.titulo]) { itens.push(n); vistos[n.link || n.titulo] = true; pag2++; }
      });
    } catch (e2) {}
    return { ok: true, itens: itens, pagina2: pag2 };
  } catch (err) {
    return { ok: false, erro: String(err) };
  }
}

function limpar_(t) {
  return String(t || '').replace(/<[^>]*>/g, '')
    .replace(/&#(\d+);/g, function (_, n) { return String.fromCharCode(n); })
    .replace(/&amp;/g, '&').replace(/&quot;/g, '"')
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/\s+/g, ' ').trim();
}
