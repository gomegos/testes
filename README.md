# Sistema URE – Gestão de Fluxo

Sistema de senhas e painel de chamada para o atendimento ao público da URE Araçatuba.
Funciona inteiramente no **Google Apps Script**, ligado a uma **Planilha Google**: não precisa de servidor, banco de dados nem instalação nos computadores. Basta abrir um link no navegador.

## O que o sistema faz

- **Emite senhas** de dois tipos: `M-001` (Matrícula) e `D-001` (Documentos).
- **Chama a próxima senha** da fila e mostra no painel da TV, com aviso sonoro e voz.
- **Registra cada atendimento** na planilha (Data | Hora | Senha | Atendente | Tipo | Emissão | Espera em minutos).
- **Mostra as notícias** do site da URE Araçatuba no painel, em rodízio.
- **Publica avisos** sobre o painel (boas-vindas, sala de evento, recado ou cartaz com imagem).
- **Conta os atendimentos** do dia e do mês (Matrícula e Documentos separados).

A fila fica guardada no servidor (Apps Script), então todas as telas veem a mesma fila ao mesmo tempo.

## As telas

Cada tela é o mesmo link do app da Web com um parâmetro no final:

| Endereço | Onde usar | Para quê |
|---|---|---|
| `…/exec` | Qualquer lugar | Menu com links para as quatro telas |
| `…/exec?tela=painel` | TV da recepção | Senha atual, últimas chamadas, fila e notícias. Clique em **Ativar painel** ao abrir, para liberar o som. |
| `…/exec?tela=emissao` | Celular/tablet do público | Só os botões **Matrícula** e **Documentos**, em tela cheia |
| `…/exec?tela=atendimento` | Computador do atendente | Chamar o próximo, repetir a chamada, ver a fila e os totais |
| `…/exec?tela=avisos` | Computador da equipe | Criar e remover avisos do painel |

## Instalação

1. Crie (ou abra) a Planilha Google onde os atendimentos serão registrados.
2. Vá em **Extensões > Apps Script**. O script precisa estar *dentro* da planilha.
3. Substitua todo o conteúdo de `Code.gs` pelo arquivo [Code.gs](Code.gs).
4. Crie um arquivo HTML chamado exatamente **`index`** e cole o conteúdo de [index.html](index.html).
5. Clique em **Implantar > Nova implantação**, tipo **App da Web**:
   - *Executar como:* **Eu**
   - *Quem pode acessar:* conforme a necessidade (por exemplo, "Qualquer pessoa")
6. Autorize as permissões pedidas (planilha e acesso externo para as notícias).
7. Copie o link que termina em `/exec` e abra as telas com os parâmetros da tabela acima.

### PINs de acesso

As telas de **atendimento** e de **avisos** pedem PIN. O painel da TV e a tela de emissão continuam abertos.

- **Atendentes:** cada um tem o seu PIN, na **coluna B** da aba **ATENDENTES** (a coluna A é o nome). Atendente sem PIN não consegue entrar. A coluna B é formatada como texto, então PINs como `0123` mantêm o zero.
- **Avisos:** um PIN único. No editor do Apps Script, vá em **Configurações do projeto > Propriedades do script** e crie a propriedade `URE_PIN_AVISOS` com o PIN desejado.
- O PIN **não fica guardado** no navegador. Depois do PIN certo, o servidor entrega uma *sessão* assinada, que é o que fica guardado. A sessão vale **até o fim do dia** (23:59, horário de São Paulo); no dia seguinte o PIN é pedido de novo. Ele também é pedido ao clicar em **Trocar atendente** ou **Sair**, ou quando for alterado na planilha ou nas propriedades.
- As sessões são assinadas com um segredo guardado na propriedade do script `URE_SEGREDO`, criada sozinha. Apagar essa propriedade encerra todas as sessões abertas.
- **Computador cadastrado:** depois que um atendente entra com o PIN certo num computador, esse computador fica cadastrado para ele (por 180 dias, renovados a cada entrada). Cada computador cadastrado tem a sua própria contagem de PINs errados, então quem tentar adivinhar o PIN de outro lugar **não bloqueia** o atendente no computador dele.
- **Bloqueios por PIN errado:**
  - No computador cadastrado: 5 erros bloqueiam só aquele computador por 5 minutos.
  - Em computadores não cadastrados (contagem conjunta, por atendente): 5 erros bloqueiam por 5 minutos; 15 erros em até 6 horas bloqueiam por 6 horas. Isso deixa quem tenta adivinhar um PIN de 4 dígitos com poucas dezenas de tentativas por dia.
  - Para liberar todos os bloqueios na hora, rode a função `desbloquearPins` no editor do Apps Script. Os computadores continuam cadastrados.
- A sessão é conferida no servidor a cada ação (chamar, repetir, reiniciar, publicar, remover e salvar alternância).

### Atualizar depois de mudar o código

Em **Implantar > Gerenciar implantações**, edite a implantação existente e escolha **Nova versão**. Assim o link `/exec` continua o mesmo e as telas já abertas não precisam ser reconfiguradas.

### Opcional: notícias sempre prontas

Em **Acionadores > Adicionar acionador**, configure a função `atualizarNoticias` para rodar a cada 10 minutos. Assim as notícias já estão no cache quando o painel abrir.

## Uso no dia a dia

- **Virada do dia:** a fila e a numeração das senhas voltam a `001` automaticamente no primeiro acesso do dia. Os totais mensais zeram na virada do mês.
- **Atendentes:** a lista do seletor vem da aba **ATENDENTES** da planilha (coluna A = nome, coluna B = PIN, a partir da linha 2). A aba é criada sozinha na primeira vez que a tela de atendimento é aberta. Para incluir ou tirar alguém, edite a aba e recarregue a tela de atendimento.
- **Chamar próximo:** o atendente informa o nome (aparece no painel e na planilha) e clica para chamar. Se dois atendentes chamarem quase ao mesmo tempo, o painel anuncia as duas senhas, uma depois da outra.
- **Repetir chamada:** toca de novo o som/voz da senha atual no painel.
- **Reiniciar banco:** zera a fila, a numeração e os totais do dia. Pede confirmação (clicar duas vezes em até 5 s). Não apaga os totais do mês, os avisos nem a planilha.
- **Limites da emissão:** no máximo **250 senhas aguardando** e **40 senhas por minuto**. Acima disso a tela de emissão mostra o aviso e não gera a senha. Os valores ficam em `MAX_FILA` e `MAX_EMISSOES_MIN` no `Code.gs`.
- **Numeração:** depois de `M-999` vem `M-1000`.
- **Abas minimizadas:** as telas de atendimento, emissão e avisos param de consultar o servidor enquanto estão ocultas e se atualizam ao voltar. O painel da TV consulta sempre.

### Avisos no painel

- Até **4 avisos** ao mesmo tempo. Cada um pode ter título, texto e uma imagem opcional (JPEG, PNG ou WebP; a tela reduz a foto automaticamente).
- Layout com imagem: **lado** (imagem ao lado do texto) ou **cartaz** (imagem em destaque).
- Modos de exibição:
  - **Contínuo:** fica no ar o tempo todo.
  - **Repetir:** aparece por *X* segundos a cada *Y* segundos (intervalo mínimo de 20 s).
  - **Alternar com o painel:** o painel fica *N* segundos, depois cada aviso aparece por *M* segundos.
- É possível definir um horário de início (hoje) e uma duração total em minutos (0 = até ser removido). Horários são sempre no horário de São Paulo, qualquer que seja o fuso do computador.
- As imagens ficam guardadas numa aba oculta da planilha chamada `AVISOS_IMG`. **Não apague essa aba** enquanto houver avisos com imagem.

## Onde ficam os dados

| Dado | Local |
|---|---|
| Fila, contadores, últimas chamadas | Propriedades do script (`URE_ESTADO_V1`) |
| Avisos e alternância | Propriedades do script (`URE_AVISOS_V1`) |
| Cópia do estado para as telas | Cache do script (as telas leem só daqui, sem gastar a cota diária das propriedades) |
| Histórico de atendimentos | **Primeira aba** da planilha (mantenha-a como a primeira). Colunas: Data, Hora, Senha, Atendente, Tipo, Emissão, Espera (min). Data, Hora e Emissão são gravadas como data/hora de verdade (não texto), então dá para filtrar e ordenar. |
| Imagens dos avisos | Aba oculta `AVISOS_IMG` |
| Lista de atendentes e PINs | Aba `ATENDENTES` (A = nome, B = PIN) |
| PIN dos avisos | Propriedade do script `URE_PIN_AVISOS` |
| Segredo das sessões | Propriedade do script `URE_SEGREDO` (criada sozinha) |
| Contagem de PINs errados | Cache do script (a propriedade `URE_DESBLOQ` muda quando se roda `desbloquearPins`) |
| Notícias | Cache do script (15–20 min) |

## Funções de teste (rodar no editor do Apps Script)

| Função | O que faz |
|---|---|
| `testeManual` | Grava uma linha de exemplo na planilha |
| `testeNoticias` | Lê as notícias e mostra o resultado em **Execuções/Registros** |
| `testeEstado` | Mostra o estado atual da fila guardado no servidor |
| `desbloquearPins` | Libera na hora todos os bloqueios por PIN errado |

## Problemas comuns

- **Painel sem som:** o navegador só libera áudio depois de um clique. Clique em **Ativar painel** ao abrir a tela.
- **Notícias não aparecem:** rode `testeNoticias`. Se o site da Secretaria mudou de layout ou o link da página 2 mudou, atualize `URL_NOTICIAS_P1` / `URL_NOTICIAS_P2` em `Code.gs` (copie o endereço da página no navegador).
- **Atendimentos não vão para a planilha:** confira se o script foi criado *dentro* da planilha e se a aba de registro é a primeira. A chamada no painel continua valendo mesmo se a gravação falhar.
- **Mudanças no código não aparecem:** publique uma **nova versão** da implantação (veja acima).
- **"Service invoked too many times":** a cota diária do Google foi atingida. As telas leem do cache, então isso não deve mais acontecer só por deixá-las abertas; se acontecer, o sistema volta a funcionar no dia seguinte.
- **"limite de 4 avisos":** remova um aviso antes de publicar outro.

## Arquivos

- [Code.gs](Code.gs): servidor (Apps Script): fila, senhas, planilha, avisos e notícias.
- [index.html](index.html): interface de todas as telas (HTML, CSS e JavaScript em um só arquivo).
