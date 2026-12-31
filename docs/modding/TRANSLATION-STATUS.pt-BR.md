# Tradução PT-BR (CyberLifePlus): estado e checklist

*In English: [`TRANSLATION-STATUS.md`](TRANSLATION-STATUS.md).*

**Versão atual: 1.36.** Todo o diálogo do jogo está em português: história, NPCs, telefonemas, falas das partidas e
perfis. O levantamento dá **99,4 %** do texto traduzido. O trabalho que resta é de três tipos:

1. **Imagens em inglês:** botões, faixas e telas que são desenho, e não texto, e que o CyberLife deixou em inglês.
2. **Conferir no jogo** o que até agora só passou no `check` (a conferência automática de espaço e largura).
3. **Pontas soltas:** nomes que talvez nem apareçam, a fonte HD e os créditos.

| Se você quer… | Vá para |
|---|---|
| saber o que fazer agora | [O que falta](#o-que-falta) |
| saber se algo já foi traduzido | [O que já foi feito](#o-que-já-foi-feito) |
| ver as porcentagens | [Números](#números) |
| saber como se escreve um nome ou um botão | [Padrão da tradução](#padrão-da-tradução) |
| rodar as ferramentas | [Como continuar a tradução](#como-continuar-a-tradução) |
| entender limites de espaço, acentos e formatos | [Regras técnicas do texto](#regras-técnicas-do-texto) |

**Como manter esta página.** Cada item aberto tem um código fixo (T1, J3…), para citar em conversas e commits. Ao
terminar um, tire-o de "O que falta" e ponha uma linha em "O que já foi feito", com a versão. O que se descobre no
caminho vira item novo, com o próximo número livre. Os detalhes vão para o [diário](../development/DIARY.pt-BR.md),
que tem uma entrada por etapa. As entradas antigas falam em "fases", a divisão que esta lista tinha: 1 história, 2
interface, 3 fonte, 4 conteúdo opcional, 5 volume e 6 conferir no jogo.

## O que falta

### Traduzir (T): imagens

No levantamento de 2026-12-30, 469 imagens mudadas pelo CyberLife não tinham edição nossa (289 depois da v1.34). Parte
delas já está em português ou é só ícone; as que ainda têm inglês estão abaixo, por tela. O número é o de
imagens do grupo, contando alguns ícones sem texto.

- [ ] **T2. Treinos** (32): os cursos de Naniwa e Inabikari ("Attack Course", "Speed course cleared!") e o treino
  especial com o resultado e os status. `pic3d/inabikari*`, `pic3d/tokkun_*`, `pic2d/menu/SVInabikari*`, `MMTk`,
  `_mbdn_bg00`
- [ ] **T3. Técnicas** (41): a tela de técnicas ("Learn special move", "Partner 1", "Not in your team!"), os selos de
  tipo (Drib., Block, Shot, Save, Skill), o fichário e o ensino de técnicas. `pic3d/menu_special_comand`, `waza_*`,
  `pic2d/menu/SMSpCmd`, `SMWd`, `SMWazaBinder`
- [ ] **T7. Scout, trocas e mapa de contatos** (60): "Transfer", "Do you want to recruit?", "Friendship", "New
  player", "Please insert a coin", as mensagens de salvar da troca. `pic3d/trade`, `scout`, `replaceunit.pkb`, `ps_*`,
  `jinmyaku`, `capsule`, `pic2d/menu/SMJinmyaku`, `jmup_bg00`
- [ ] **T9. Partida por conexão** (30): regras ("Game Time", "Extra Time", "15 Min/half"), membros, uniforme,
  resultado e perfil. `pic3d/wc_*`, `pic2d/menu/MMProfd`, `MMProfu`
- [ ] **T12. Sobras com dificuldade própria:**
  - os selos "MAX Ability" e "Ability+Boost" (`SMStat:MSUP_F13`);
  - "(A) Continue" no fim da partida (`MPSPrd:RST_DN_B01`), em pedaços de sprite que a largura fixa do `image.py`
    não monta;
  - os logotipos do Superlink e do Premium Link (`SLDN_T00`/`T01`, em `MTSWiM` e `wc_dl`). O T00 tem um "From C3 Corp"
    no lugar da leitura ツー・スリー; falta ao `image.py` apagar sobre fundo transparente e sobre o círculo;
  - "Oooh!" (`script/mln_i00`)
- [ ] **T14. Imagens que o CyberLife deixou em japonês:** nunca foram olhadas uma a uma, em `pic2d`, `pic3d` e `obj2d`
- [ ] **T15. Nomes de lugares nos scripts** (~85 nomes, ~190 lugares do `eve`): o CyberLife os deixou em inglês ("Sea
  Snake Harbor", "Hill Behind", "Raimon Station") e aparecem na placa da tela de cima. Usar os nomes do mapa (v1.34)
- [ ] **T16. Botão da disputa de pênaltis em japonês:** パワーON! e あと (`MPSActPk`)

### Investigar ou decidir (I)

- [ ] **I1. Nomes compridos nas listas:** os cartões da tela de cima e o lado esquerdo da disputa cortam o nome depois
  de 10 letras, e o lado direito em 40 px. 64 nomes passam de 40 px ("Fujibayashi", "Hashiratani"). Encurtar ou deixar?
- [ ] **I2. Leituras em kana dos nomes** (~2.240, em `unitbase*.dat`): onde aparecem? Só então decidir se traduzir
- [ ] **I3. Nomes de locais do `fieldinf.dat`** (149): aparecem para o jogador? Parecem rótulos internos: há nomes
  cortados no meio, e nem o patch em inglês os traduziu
- [ ] **I4. Nomes do mapa dos jogos-treino e das condições premium:** o jogo mostra esses, ou os das tabelas
  principais, pelo id que vem ao lado? O `ov089` escolhe entre `premiumcondition.dat` e `_hurri.dat` pelo byte
  0x020A0640+0x89
- [ ] **I5. Descrições das técnicas em outras telas:** `ov045`, `ov063` e `ov080` também leem o `command.STR`. Mostram
  o texto como o `ov109`?
- [ ] **I6. Textos do ARM9** (15): um mod não pode mudá-lo hoje (`from-dump`/`check` exigem o ARM9 original). Precisa de
  mudança no port

### Conferir no jogo (J)

Tudo aqui já está traduzido e passa no `check`. Falta ver na tela, e os itens estão agrupados pelo que é preciso para
chegar lá.

**Jogando uma batalha ou partida**

- [ ] **J1. Disputa e batalha de campo até o fim:** os botões das técnicas e táticas (com marca, e os nomes longos
  sobre as listras), os nomes nas animações, os avisos ("Falhou!!", "Em cadeia!!"), as faixas de instrução, os balões,
  "Garra", "Rever" e os letreiros de resultado (v1.25, v1.27–v1.29)
- [ ] **J2. Partida completa:** nomes dos times (placar, escalação, "Formação") e dos campos, 1T/2T/1P/2P, as faixas
  de fim de tempo, "Impedimento"/"Falta", as falas dos jogadores, os rótulos de quem fala nas partidas 34010007 e
  34010022, os menus da partida e os avisos da formação (v1.4, v1.10, v1.14, v1.20, v1.23, v1.25, v1.28, v1.31). Se os
  tempos do `ov001` não aparecerem, o desenho é o leitor de furigana e eles vão em pares
- [ ] **J3. Torneio:** textos, copas, botões, tabelas, chaves e as imagens das telas (v1.13, v1.26, v1.31, v1.34)

**Andando pelo jogo**

- [ ] **J4. Loja:** o título "Comprar: G-Mart Inazuma" (o verbo aparece pelo leitor de furigana?), comprar, vender e
  equipar (v1.13, v1.23); os botões, "Não vende" e o "un" ao lado da quantidade (v1.34)
- [ ] **J5. Treinos e ensino de técnicas:** o resultado (`ov096`), as mensagens (`ov064`) e as descrições (`ov045`)
  (v1.13, v1.14, v1.23)
- [ ] **J6. Mochila com itens:** nomes e descrições de itens e táticas (a do save de teste está vazia), aprender
  técnica (v1.5, v1.10)
- [ ] **J7. Fichário e lista de técnicas:** `ov112`, título da lista (`ov070`), status do `ov109`/`ov110`, "Equipar" do
  `ov053`, `WAZA_B01` (v1.5, v1.23, v1.26)
- [ ] **J8. Menus do time:** Equipamento, telas da Formação, Copiar/Abrir, "Número da camisa" e "Mestre" no cartão
  (v1.9, v1.23); a confirmação do uniforme e Você/Rival, que precisam de um uniforme na lista (v1.21)
- [ ] **J9. Baús e portas** (v1.12): falta achar um baú perto do save de teste. O texto deve sair inteiro, sem as
  leituras que sobraram
- [ ] **J10. Objetivos:** 217 dos 225 só foram simulados
- [ ] **J11. Telas do tutorial** (86, v1.32), os botões da ajuda (`SYDN_B00`) e "Pegue a caneta!" (v1.31)
- [ ] **J12. História:** títulos dos capítulos, "A seguir...", os botões de `jsd_w01`/`hmd_w02`/`mln_w04` (v1.31), as
  9 legendas de vídeo (v1.18), os eventos do Fideo e do Rococó (v1.18), os telefonemas de recrutamento (v1.20), o
  scout, as rotas e os NPCs (v1.18)

**Com um save mais avançado** (bloqueado no de teste)

- [ ] **J13. Extras:** os outros 57 títulos da galeria, a Coleção, a ligação com o filme e a com celular
  (v1.4–v1.7), com as telas de senha e de explicação (v1.34)
- [ ] **J14. Scout e contatos:** busca, resultado, mapa de contatos e os outros métodos e lugares da ficha (v1.11), as
  outras linhas do fichário (v1.21) e os posts automáticos do blog, depois de recrutar alguém (v1.24)
- [ ] **J15. Rotas de batalha e jogos-treino:** condições (`ov104`) e janelas `PRRD_W00`/`W03` (v1.5, v1.26); os
  botões, os objetivos B/A/S e os avisos das telas (v1.34)
- [ ] **J16. Superlink 2→3 e Link Premium Ogre:** o tutorial e os botões premium (v1.7, v1.8)

**Com outro console, ou forçando um erro**

- [ ] **J17. Comunicação:** janelas e avisos, Nível do time, Time A/B, painéis depois de um download, Registros e
  Torneio do Passing, botões da troca (v1.7, v1.8, v1.26); nome e emblema do time, "Partida com a CPU",
  "Campo da partida" e pênaltis (v1.34)
- [ ] **J18. Títulos do jogador:** vistos no cartão do Passing ("Onze rival"). Aparecem em outra tela, e lá o texto
  comum funciona? (v1.8)
- [ ] **J19. Mensagens de falha ao carregar e salvar** (v1.7): estragar as duas cópias de um slot (bytes 0x200 e 0x8200)
  só o faz aparecer vazio. Falta saber o que o jogo confere, ou forçar o erro no HLE do save
- [ ] **J20. Mapas de viagem** (v1.34): vistos Tóquio Norte, Tóquio Sul e Japão, com os lugares já abertos no save de
  teste. Faltam os outros 22, sobretudo o de Liocott (nomes curtos em letra fina)

### Fonte HD (F)

A fonte HD já funciona (ver [abaixo](#fonte-e-texto-em-hd)). O que ainda dá para melhorar:

- [ ] **F1. Ver os outros caminhos em HD:** legendas dos vídeos, descrições em pares, fichário, telas de comunicação, a
  `FONT12T` e o `NNS_G2dCharCanvasDrawChar` (o gancho existe, mas nenhuma tela vista o usou)
- [ ] **F2. Texto em HD com o 3D em 1×:** hoje a imagem grande só existe com o 3D acima de 1×. Uma escala própria do 2D
  (`[video] text_scale`?) resolveria sem o custo do 3D em alta
- [ ] **F3. Bordas suaves:** misturar as cores na borda pela cobertura da TrueType, onde o efeito da camada deixar
- [ ] **F4. Savestate:** depois de carregar, o texto que já estava na tela fica pixelado até o jogo desenhar de novo
- [ ] **F5. Idiomas novos** (`translate.py new`): sugerir a mesma `hd_fonts` do PT-BR
- [ ] **F6. Opcional:** redesenhar a `FONT12` na mesma grade, em 1 bpp, para quem joga em 1×

### Créditos e release (R)

- [ ] **R1. Permissão do CyberLife** para o texto e as fontes deles irem em texto puro e PNG no repositório (até a
  v1.15, só em patches)
- [ ] **R2. Créditos do CyberLife** com os nomes dos membros, links e a versão da tradução
- [ ] **R3. Conferir na release** que o `languages/pt-BR` é o resultado do `translate.py build pt-BR` (hoje um teste só
  compara o `mod.ini` com o `language.json`)

### Deixado como está, de propósito

Não são pendências:

- **Senhas** que o jogador digita ou que o código compara (`ScoutSpCode.dat` e overlays, ver as regras técnicas).
- **Textos que nunca aparecem:** prints de depuração dos scripts, "ファイター" (`ov082`), "Error", "Passing", "Download de
  time" e "Cancel" (`ov131`), o `games.STR`, 2 descrições sem item e 50 leituras de furigana sem uso.
- **3 nomes que não dá para encurtar,** só na base: Matsubayashi, Onigawara e Satanathos.
- **Imagens do CyberLife:** os ícones no lugar dos kanji (elementos, técnica, voltar), os logotipos dos jogos, os
  selos de nível das técnicas (改, 真, V2, G2…), "Menu", "NEW", "Ranking", "LEVEL UP!!", "技LvUP!" e "TTP", o que ele já
  fez em português (carregar e salvar, título, `tn00`–`08`, `mbvr*`…) e as sem nome na lista (`mbd_c` 228 e 349, `tcd_c020`).

## O que já foi feito

Uma linha por assunto, com a versão da tradução em que ficou pronto. Como foi feito, os textos escolhidos e o que foi
visto no jogo estão no [diário](../development/DIARY.pt-BR.md) (procure pela versão).

### Diálogo

- [x] **História:** capítulos 1–11, capítulo 12 (Tenma), aberturas de capítulo (v1.1)
- [x] **Mensagens de campo,** lojas, máquina de busca, recrutar e convidar (v1.1); **baús e portas** (v1.12)
- [x] **Quem fala:** rótulos dos eventos (v1.1) e das partidas (v1.4)
- [x] **Objetivos** da tela de cima: 225, sem letras sobrepostas (v1.3 e v1.18)
- [x] **NPCs das cidades,** scout e rotas de batalha, eventos extras do Fideo e do Rococó (v1.18)
- [x] **Telefonemas e recrutamento:** 7.631 lugares, 422 eventos (v1.20)
- [x] **Falas dos jogadores nas partidas:** 19.797 lugares, 826 eventos, cada time com o seu jeito de falar (v1.20)
- [x] **Falas que só existiam na base do CyberLife,** com linhas a mais na caixa ou lixo no fim: 130 (v1.18)
- [x] **Legendas dos vídeos:** a música da abertura (v1.15) e 9 legendas de cenas (v1.18)
- [x] **Aviso de ficção** de um jogo novo: já era do CyberLife

### Itens, técnicas e jogadores

- [x] **Itens:** 434 nomes e 820 descrições; **táticas:** 43 nomes e descrições (v1.2)
- [x] **Técnicas:** nomes em romaji, iguais na lista e nos cadernos (v1.2), nos botões (v1.28) e nas animações (v1.27)
- [x] **Descrições em pares,** para aparecerem no jogo, e as de técnicas (383) e do fichário de técnicas (378) (v1.5)
- [x] **Tabelas:** jogos-treino, fichário, condições premium e das rotas, objetivos das minipartidas (v1.5), copas
  (v1.13), lojas (v1.23)
- [x] **Títulos do jogador:** 40 (v1.8)
- [x] **Perfis dos jogadores:** 2.374 (v1.20)
- [x] **Nomes das listas** que só existiam na base (v1.30)
- [x] **Blog:** posts e comentários (v1.18), posts automáticos (v1.24) e imagens (v1.21)

### Menus em texto (overlays)

- [x] **Comunicação,** avisos da formação, quiz, scout e itens premium: 312 textos (v1.4)
- [x] **Menu de campo,** amigos, mochila, comandos da partida, aprender técnicas (v1.10)
- [x] **Scout, fichário e mapa de contatos** (v1.11)
- [x] **Torneios, recordes, loja de equipamento,** ensino de técnicas e fim da partida (v1.13)
- [x] **Status dos treinos** e tempos da partida, com siglas: CHU, FIS, CON, DEF, VEL, RES, COR (v1.14)
- [x] **O que restava em inglês:** descrições dos treinos, título da lista de técnicas, status, "Mestre", "Equipar",
  "Comprar"/"Vender" (v1.23)

### Imagens

- [x] **Extras:** galeria, gerar senha, ligação com o filme e aviso de saves alterados (v1.6), Coleção (v1.7)
- [x] **Menu de slots:** falhas ao carregar e salvar (v1.7)
- [x] **Conectar:** menu (v1.7), telas de comunicação, Passing, painéis de download e tutorial das ligações (v1.8)
- [x] **Time:** Amigos, Equipamento e Formação (v1.9); status dos Amigos (v1.18)
- [x] **Recordes e ranking** (v1.18)
- [x] **Uniformes e fichário de jogadores** (v1.21); letras da busca por nome (v1.22)
- [x] **Partida:** telas do `pic2d`, 59 (v1.23); `common.pkb` (v1.25); botões dos comandos e táticas, relógio, faixas,
  "Impedimento"/"Falta" e resultado (v1.28); "Dupla"/"Tripla", a faixa do bloqueio e o botão やめる (v1.35)
- [x] **Painel da disputa pela bola** (`pic3d/mbd_s.pkb`): "Técnica" e o nome do time, 226 imagens (v1.36)
- [x] **Balões dos jogadores na partida** (`livetalk.dat`): 24 gritos, "Passe!", "Aqui!" (v1.35)
- [x] **Animações:** nomes de 354 técnicas e 22 táticas (v1.27); avisos da jogada e 39 nomes de lugares (v1.29)
- [x] **Botões que se repetem nos menus:** 88 imagens (v1.23) e mais 9 (v1.26)
- [x] **Times, campos e história:** nomes nas partidas, títulos dos capítulos, tabelas e chaves do torneio, "A
  seguir...", "Pegue a caneta!" (v1.31)
- [x] **Formação, loja, mochila e torneio:** títulos, botões, avisos e tabelas, 47 imagens (v1.34)
- [x] **Jogos-treino, batalhas, opções, lista da ajuda, nome, emblema, senhas e sair:** 54 imagens (v1.34)
- [x] **Nomes nos mapas de viagem** (`gmap01`–`gmap25`): 79 imagens (v1.34); as outras já serviam ("Nara", "Hospital")
- [x] **Tutorial:** 86 telas (v1.32). Sobram sombras leves em algumas caixas e um "Confirm/Back" pequeno no `tt38`

### Fonte e texto em HD

- [x] **Métricas congeladas** (2026-11-04): a largura das letras não muda, e assim nenhuma fala precisa ser refeita
- [x] **Fonte HD** (2026-11-04, `runtime/src/text_hd.cpp`): com o 3D acima de 1×, as letras são desenhadas em alta
  resolução com a Atkinson Hyperlegible, no mesmo lugar. Formato em [`MODS.pt-BR.md`](MODS.pt-BR.md), "Texto em HD"
- [x] **Opção do jogador** (2026-11-05): fonte pixelada (padrão) ou Atkinson

### Ajustes no port

- [x] **Letras soltas no leitor de furigana** (v1.23, `ruby_parse`): nomes em meia largura ("Kanon") não somem mais
- [x] **Posição do texto sem furigana** (v1.20, `ruby_window`): perfis e descrições 5 linhas mais acima
- [x] **Busca por nome do fichário** (v1.22, `name_initial`, `name_list`): não trava mais e fica em ordem alfabética
- [x] **Lugar e objetivo gravados no save** em outro idioma: trocados pelos do idioma em uso. O card da tela de carregar
  só muda depois de salvar de novo

- [x] **Letras coladas no menu do campo e nos balões** (v1.35, `font_draw_text`): 1 px entre as letras estreitas. O jogo
  em japonês não muda

### Ferramentas

- [x] **Formato de idioma** (2026-10-31, [`TRANSLATING.pt-BR.md`](TRANSLATING.pt-BR.md)): só `.json` e `.png`, com o mod
  gerado pelo `translate.py`; serve para qualquer idioma, sobre o jogo original

## Números

Medidos em 2026-12-30, na v1.33, com `python3 tools/text.py survey build/boej.pak languages/pt-BR`.

| | Japonês no original | Ainda em japonês | Traduzido |
|---|---:|---:|---:|
| Tudo, com repetições (o que o jogador lê) | 784.517 | 4.421 | **99,4 %** |
| Textos únicos | 430.427 | 2.340 | **99,5 %** |

Os 4.421 caracteres que sobram:

| Área | Onde | Restante | O que são |
|---|---|---:|---|
| Nomes de jogadores | `logic/unitbase*.dat` | 1.947 | quase todos "未定" (a definir) |
| NPCs | `evet` 36xx | 996 | não são falas que o `text.py` leia |
| Nomes de locais | `logic/fieldinf.dat` | 984 | talvez só internos (I3) |
| Menus no código | overlays | 449 | senhas, nomes internos e sobras |
| Descrições de itens | `logic/item.STR` | 22 | 2 textos que nenhum item usa |
| Strings dos scripts | `eve.pkb` | 19 | furigana sem uso |
| Outras tabelas | `logic/*` | 4 | uma senha |

Todas as outras áreas estão em 0. A evolução do total, com repetições:

| v1.0 | v1.1 | v1.2 | v1.4 | v1.5 | v1.19 | v1.20 | v1.33 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 29 % | 32 % | 34 % | 35,2 % | 35,4 % | 46,0 % | 99,4 % | 99,4 % |

A forma de contar mudou um pouco na v1.2, v1.4, v1.5 e v1.19 (ver o diário). Entre a v1.6 e a v1.10 e depois da v1.20 o
trabalho foi quase todo em imagens e em textos que estavam em inglês, que esta conta não mostra.

### O que a conta deixa de fora

- **Imagens e inglês:** só o japonês é contado. Um texto em inglês conta como traduzido.
- **Legendas dos vídeos e o ARM9.**
- **Furigana:** as leituras `[漢字/かんじ]` das tabelas, os registros de leitura depois de cada fala (`%1F`, `%2F`…) e as
  leituras em kana dos nomes.
- **O que não aparece:** strings de debug (`■`, `%d`, `=`…), sobras de japonês depois do NUL de uma tradução mais
  curta e código ou gráfico que parece Shift-JIS por acaso.

É uma estimativa: o diálogo e as strings dos scripts são lidos pelo formato, mas as tabelas, os overlays e os
outros pacotes são lidos procurando strings Shift-JIS terminadas em NUL, e textos com só kanji (nomes) podem
ficar de fora quando estão no meio de código. Uma string do mod que começa no meio de uma string original (depois
do NUL de uma tradução mais curta) é sobra e não conta; no `command.STR` só contam as strings que o
`command.dat` aponta.

## Padrão da tradução

O diálogo usa os nomes da dublagem brasileira, e não os das tabelas (que vieram de um patch em inglês). Antes de
traduzir um nome, veja como ele aparece nas falas já traduzidas (`text.py lookup`).

### Personagens, times e lugares no diálogo

| Japonês | Diálogo | Observação |
|---|---|---|
| イナズマジャパン | Super Onze | as tabelas dizem "Inazuma Japan" |
| イナズマイレブン (os de 40 anos atrás) | Lendários Super Onze | |
| 円堂 守 / マモルくん | Endo / Satoru | o nome dado do Endo é Satoru nesta tradução |
| 鬼道, 不動, 久遠, 響木, 飛鷹 | Kido, Fudou, Kudou, Hibiki, Tobitaka | |
| 音無 / 木野 / 冬花 (フユッペ) | Haruna / Aki / Fuyuka | pelo nome dado |
| 目金 / メガネ | Quatro Olhos | |
| ミスターＫ | Senhor K | |
| 監督 X | treinador X | |
| 必殺技 / 秘伝書 | técnica / caderno de técnicas | |
| ゴッドハンド | Mão Fantasma | nomes de técnica do diálogo seguem a dublagem |
| オルフェウス, ナイツオブクィーン, ザ・キングダム, ジ・エンパイア, リトルギガント | Orfeu, Cavaleiros da Rainha, O Reino, Império, Pequenos Gigantes | |
| ビッグウェイブス / ネオジャパン / チームＫ | Grandes Ondas / Novo Japão / Time K | |
| ライオコット島 / コトアール | Liocott / Cotarl | |
| 河川敷 / 商店街 / 合宿所 / 宿舎 | rio / bairro de lojas / alojamento / albergue | |
| 稲妻町 / 裏山 | cidade de Inazuma / Colina Oculta | |
| イナズマキャラバン / イナズマジェット | Caravana Relâmpago / Avião Relâmpago | |
| 松風 天馬 / 空野 葵 / 如月 まこ | Tenma Matsukaze / Aoi Sorano / Mako Kisaragi | |
| 天空の使徒 / 魔界 / オーガ | Mensageiros do Céu / inferno / Ogro | nas tabelas, オーガ = Ogre |

### Termos do jogo

| Japonês | Português |
|---|---|
| ねっけつポイント / ねっけつ特訓 / ゆうじょうポイント | pontos de garra / treino de garra / pontos de amizade |
| 人脈システム / ひきぬき / ガチャ | mapa de contatos ("Contatos" nos menus) / Contratar / Máquina |
| 超次元トーナメント / 対戦トーナメント | Torneio Especial / modo torneio |
| エクストラ / プレミアム / エキシビション対戦ルート | rota extra de jogos / rota premium / rota de exibição |
| イナズマシンボル / いやしのハーブ / ピンバッチ | Símbolo Inazuma / Erva Curativa / broche |
| ペンギーゴ / 稲妻ＫＦＣ | Penguigo / Inazuma KFC |
| ウェア, ユニフォーム / スパイク, シューズ / グローブ | uniforme / chuteira / luvas |
| ミサンガ / ペンダント | pulseira / pingente |
| 秘伝書 (item) | caderno de técnica (de chute, defesa, goleiro, ataque) |
| キック / ガード / ボディ / コントロール | Chute / Defesa / Físico / Controle |
| ガッツ / スピード / スタミナ | Coragem / Velocidade / Resistência |
| 火 / 風 / 林 / 山 | Fogo / Vento / Floresta / Montanha |
| イレブン (títulos do jogador) | Onze |

### Botões

| Japonês | Português | Japonês | Português |
|---|---|---|---|
| はい / いいえ | Sim / Não | えらぶ | Escolher |
| けってい | OK | つかう | Usar |
| もどる | Sair ("Voltar" não cabe) | へんこう | Mudar |
| おわる | Fim | そうび | Equipar |
| やめる | Parar | チェック, みる | Ver |
| コマンド | Menu | せってい | Opções |
| かんりょう | Concluir | おぼえる | Treinar |
| いれかえ | Trocar | つかえるひと | Quem usa |
| きりかえ | Alternar | つぎへ / まえへ | Próx. / Ant. |
| もらう | Pegar | とじる | Sair |

### Nomes de técnicas e táticas

**Não se traduzem, mas ficam em romaji legível**, como "Majin the Hand":

- palavra em japonês vira romaji: "Sabaki no Tettsui", "Tsuchidaruma", "Ushiro no Shoumen";
- katakana que vem do inglês fica em inglês: "God Hand", "Pegasus Shot", "Phantom Shoot";
- ごう vira "gou", sem hífen: "Koutei Penguin 2gou", "Inazuma 1gou".

O nome é o mesmo na lista (`command.STR`), no caderno (`item.dat`), nos botões e nas animações, inclusive nas
maiúsculas e na ordem. As falas do diálogo seguem a dublagem ("Mão Fantasma") e ficam como estão.

### Nomes de times nas tabelas

- Katakana que vem do inglês fica em inglês: "Gemini Storm", "The Woods", "Dark Emperors", "Unicorn".
- Nome próprio japonês fica em romaji: "Senbayama", "Manyuuji", "Zetsu Yoroshiku".
- O que a dublagem traduziu segue o diálogo: Novo Japão, Grandes Ondas, O Reino, Império, Orfeu, Time K, Time
  Garshield, Anjos Caídos, Leões do Deserto, Dragões de Fogo, Mensageiros do Céu, Exército Infernal Z, Alien A/B.
- Escolas: 帝国 = Imperial, 真・帝国学園 = Novo Imperial, 尾刈斗 = Sobrenatural, 野生 = Selvagem, ネオ雷門 = Nova Raimon,
  オーガ = Ogre.
- Descrições viram português: 代表 = Seleção (da Ásia, da Europa, Mundial…), 選抜 = Combinado (Comb.), 女子選抜 = Seleção
  Feminina, ベンチーズ = Reservas, キャッピキャピ = Patricinhas, ○メガネ○ = Quatro Olhos, 雷門ＯＢ = Ex-alunos Raimon,
  システム予約 = Reservado.
- O que não couber no mapa (93 px) e no fichário (90 px) é abreviado: "Cav. da Rainha", "Peq. Gigantes", "Mensag. do
  Céu".

### Nomes de lugares

- A escola como lugar ganha "Instituto": 帝国学園 = Instituto Imperial, 真・帝国学園 = Novo Instituto Imperial,
  星の使徒グラウンド = Campo do Instituto Alien. As outras, pelo nome do time.
- ～スタジアム = Estádio ～, com o bicho em português como a ilha (Hidra, Lince, Pavão, Condor, Tartaruga). Ｆ = Fronteira;
  Titanic e Ogre ficam.
- Nos mapas: ～港 = Porto ～, スタジアムへの道 = Caminho do estádio, 市街地 = Cidade, 埠頭 = Cais, 大雪原 = Planície nevada,
  宿舎前 = Albergue, 店舗通り = Rua das lojas, 噴水通り = Rua da fonte, 空き地前 = Terreno baldio, メインストリート = Rua
  principal, Ｙ字路前 = Bifurcação em Y, 銅像広場 = Praça da estátua, 駅前広場 = Praça da estação, スクラップ広場 =
  Ferro-velho, 路地裏 = Becos, 下道 = Rua de baixo, 虎ノ屋 = Restaurante Tora, 星の使徒研究所 = Instituto Alien.
- ～エリア = Área ～ (italiana, do Brasil…).
- 河川敷 = Beira do rio, 商店街の空き地 = Terreno do bairro de lojas, シカ公園 = Parque dos Cervos, 樹海 = Floresta do Fuji,
  裏山 = Colina Oculta, ナニワランド = Naniwaland, ナニワ地下修練場 = Subterrâneo de Naniwa, ガルシルド邸 = Mansão Garshield,
  ヘブンズガーデン = Jardim Celestial, デモンズゲート = Portão Demoníaco, 伝説の地 = Terra lendária.

## Como continuar a tradução

A tradução PT-BR é feita como a de qualquer outro idioma ([`TRANSLATING.pt-BR.md`](TRANSLATING.pt-BR.md)): tudo fica em
`translations/pt-BR/` e o `languages/pt-BR/` é **gerado** dela pelo `tools/translate.py`, sobre a base do
CyberLife (`translations/bases/CyberLife/`, o v1.0 deles). Não edite o `languages/pt-BR/` à mão: o que não
estiver em `translations/pt-BR/` some no próximo `build`. Lá ficam:

- `language.json`: o idioma, nome, versão, autores e descrição do mod (vão para o `mod.ini`), as letras
  acentuadas e os bytes delas;
- `texts/<grupo>.json`: as falas, um arquivo por grupo (`3300.json`, `mcht.json`…), como
  `{"evet:33000301:4": "Alô?\\nÉ do Super Onze?"}`: o lugar da fala (arquivo, entrada, deslocamento do texto) e o
  português. Nas tabelas o lugar é `item.STR:deslocamento`, `item.dat:registro`, `tacticscmd.STR:deslocamento`,
  `rpgtitle.STR:deslocamento`, `command.dat:registro` (nome da técnica), `command.STR:deslocamento` (descrição),
  `sp_binder.dat:registro`, `movie_view_f.dat:registro`, nas legendas `op00f.dat:registro` ou, nas tabelas de
  registros, `gamerule.dat:deslocamento`; nos overlays, `ov057:0xa4dc` (`overlays.json`). Desde 2026-10-31 os
  arquivos têm também o texto do CyberLife (exportado com `text.py export`: 10.078 falas), e não só o que foi
  traduzido aqui;
- `font/`: as fontes do CyberLife (`FONT12`, `FONT12T`, `FONT8`) em PNG + JSON;
- `images.json` (texto escrito sobre imagens) e, se houver, `images/` (imagens redesenhadas inteiras).

**Nada do texto japonês vai para o repositório**: o `text.py` recusa traduções com japonês, só escreve listas com
o texto do jogo dentro de `build/` (ignorada pelo git), e um teste (`tools/tests/test_text.py`) confere a pasta
`translations/`. `""` marca uma linha pulada de propósito.

```sh
# 1. o que falta num grupo, com o espaço de cada fala e as falas traduzidas em volta (em build/text/)
python3 tools/text.py extract build/boej.pak languages/pt-BR build/text --only 3300 \
    --translations translations/pt-BR
#    (ou: translate.py todo pt-BR --japanese --only 3300, que também lista os 3 nomes que só a base tem)

# 2. como um nome ou termo já aparece nas falas prontas (nomes e técnicas: siga o diálogo, não as tabelas)
python3 tools/text.py lookup build/text 綱海 ゴッドハンド

# 3. escreva o português em translations/pt-BR/texts/3300.json e confira (fontes, falas e imagens)
python3 tools/translate.py check pt-BR

# 4. suba o "version" do translations/pt-BR/language.json, gere-a em languages/pt-BR e meça de novo
python3 tools/translate.py build pt-BR --install
python3 tools/text.py survey build/boej.pak languages/pt-BR
```

O `check` recusa a fala que não cabe no espaço, que passa de 3 linhas na caixa (com a quebra automática do jogo),
que perde um `%s` ou que usa um caractere fora da fonte. O `build` parte da base, grava as fontes, as falas e as
imagens como patches, gera o `mod.ini` do `language.json` e confere o mod (`mod.py check`); o `--install` troca
`files/`, `overlays/` e `mod.ini` do `languages/pt-BR/` e deixa os READMEs. O `text.py` cobre o diálogo (`evet`,
`mcht`) e as strings dos scripts (`eve`, `mch`), os itens (`item.dat`, `item.STR`), as táticas (`tacticscmd.STR`),
os títulos do jogador (`rpgtitle.STR`), as técnicas (`command.dat`) e a galeria de vídeos (`movie_view_f.dat`), as
legendas dos vídeos (`movie/txt`), as tabelas de registros (`RECORDS`) e as strings dos overlays, os jogadores
(`unitbase*`) e os nomes das lojas (`ShopName.dat`). Uma tabela que ele não cobre (`BattleRouteTitle.dat`…) precisa
de um conversor novo no `text.py` antes de ser traduzida: uma edição à mão no mod se perde no próximo `build`.

O texto das imagens fica em `translations/pt-BR/images.json` (formato no começo do `tools/image.py`); para achar o
texto e as coordenadas:

```sh
# as imagens em PNG (índices de cor do jogo); só em build/
python3 tools/image.py export build/boej.pak languages/pt-BR build/images/retail --retail --only 'pic3d/option'
# depois de escrever as edições: o que não cabe, e uma prévia das imagens editadas
python3 tools/image.py check build/boej.pak languages/pt-BR translations/pt-BR --png build/images/check
```

## Regras técnicas do texto

Para quem mexe nas ferramentas ou esbarra num limite do `check`. As regras básicas de quem só traduz estão em
[`TRANSLATING.pt-BR.md`](TRANSLATING.pt-BR.md), "Textos".

**Duas palavras que se repetem aqui.** O **leitor de furigana** é a rotina do jogo que desenha texto com leituras em
cima; no original ela descarta as letras de 1 byte. Por isso certos textos são gravados **em pares**: cada letra com
um espaçador invisível (0xDF), o que dobra o espaço que ocupam. O resto vai em **texto comum**.

### Diálogo e scripts

- **Onde a fala fica:** o script de evento (`eve.pkb`) aponta cada fala com uma string `"@deslocamento,tamanho"`.
  O tamanho é o da fala mais os registros de furigana que vêm depois dela. Uma fala traduzida pode ocupar esse
  espaço todo (o cabeçalho do registro fica intacto e o texto vai até o NUL), mas não pode passar dele. Em 41
  entradas a tradução original mudou as falas de lugar e atualizou essas referências (às vezes sem mudar o
  tamanho da entrada): vale sempre o que o script do mod aponta, e não a posição no original japonês.
- **Caixa de diálogo:** `\n` quebra a linha e `\f` começa outra caixa. O jogo também quebra sozinho as linhas que
  passam de ~226 px (a fonte de 12 px avança a largura do glifo + 1), mas só mostra **3 linhas por caixa**: a
  quarta some.
- `%s` (nome) precisa continuar na fala. Os marcadores de furigana (`%1F`…) saem na tradução.
- **Objetivos** (a faixa "Objetivo" da tela de cima e o card do save): são o registro 3 dos comandos 0x2019, 0x201A,
  0x201C, 0x201D e 0x2024 dos scripts (`eve.pkb`). O jogo desenha o texto em 4 sprites de 64 px colocados a cada 60
  px, pensados para 5 letras japonesas de 12 px cada. Uma letra só passa para o sprite seguinte quando não cabe nos
  64, então com letras estreitas os últimos 4 px de um sprite caem em cima do começo do próximo (era o "t" sobre o "e"
  em "aconteceu"). O espaço de 1 px entre letras vem antes de cada letra, menos da primeira de um sprite. O `text.py`
  reconhece esses objetivos, simula o desenho (`objective_layout`) e, ao gravar, põe espaçadores de 1 px junto dos
  espaços para que nenhuma letra fique por cima de outra e o vão entre palavras continue com pelo menos 4 px
  (`objective_fit`). O espaçador é o código 0xDF da `FONT12` (nenhum texto o usa), que o `apply` deixa sem largura. O
  0xCF é o espaço do CyberLife (4 px), usado nas legendas, scripts e tabelas dele como "letra, 0xCF, letra": não
  mexer. Escreva o objetivo normalmente no `.json`; se o `check` recusar, troque palavras (os espaçadores também
  ocupam bytes). No jogo original cada sprite mostra o texto 1 px abaixo do anterior; o port corrige isso (hook do
  `Font_DrawString`, ver o diário de 2026-10-24).
- **Strings dos scripts (`eve.pkb`, `mch.pkb`):** cada uma pertence a uma instrução, e o comando diz o que ela é.
  0x3019 mostra quem fala ("Senhor K", "Hibiki"); 0x2019, 0x201A, 0x201C, 0x201D e 0x2024 dão o objetivo; 0x3070 só
  escreve no log de depuração ("■試合終了", "PK GK左ボール左×") e o `text.py` deixa essas de fora, também no levantamento.
- **Strings que crescem nos scripts:** o `apply` reescreve o script (`ssd_rewrite`): o registro aumenta (alinhado em
  4, até 252 bytes), os seguintes andam e o cabeçalho ganha os tamanhos novos (palavra 2 = arquivo, palavra 5 =
  dados); o código não muda, porque a instrução acha as strings pelo id do registro. O limite de uma string é a maior
  japonesa da mesma instrução (`script_rooms`): lugar (0x4037) 23 bytes, objetivo (0x2019–0x201D, 0x2024) 38 a 43.
  Como o CyberLife fez nos 393 scripts que aumentou.
- `evet.pkb` e `mcht.pkb` não são comprimidos; o `eve.pkb` e o `mch.pkb` são LZ10 por entrada, e ao mudar uma
  entrada é preciso recomprimir e refazer os deslocamentos do `.pkh` (alinhados em 16; o campo 0x1C do `.pkh` é
  o maior tamanho guardado).

### Fontes

- **Acentos:** um byte cada, no lugar do kana de meia largura: à B1, á B2, â B3, ã B4, ç B8, é BA, ê BB, í BE,
  ó C4, ô C5, õ C6, ú CA; À D0, Á D1, Â D2, Ã D3, Ç D7, É D9, Ê DA, Ó AB, Ô AC, Õ AD, Ú A2. `º` e `ª` não existem
  na fonte.
- **Métricas congeladas:** quebra de linha, espaçadores e abreviações dependem da largura de cada letra. O `font.py
  freeze translations/pt-BR` grava as métricas em `font/metrics.lock` (`cell`, `baseline`, altura da linha e
  `left`/`width`/`advance` dos 1.605 códigos), e o `check`, o `build` e um teste recusam uma fonte diferente. Só o
  desenho pode mudar; depois de acrescentar uma letra, congele de novo.
- **Só 1 bit por pixel:** a `FONT12`, a `FONT8` e a `RUBI8` são lidas em 1 bpp e pintadas de uma cor só; uma fonte de
  2 bpp sairia embaralhada. Na `FONT12T` os valores 2 e 3 são contorno e sombra, e não tons de cinza. Suavizar as
  letras só com a fonte HD do port.

### Itens, técnicas e jogadores

- **Tabelas (`logic`):** um `.STR` guarda os textos em passos de 32 bytes; o `.dat` aponta cada um pelo índice
  (× 32), e o jogo lê no máximo 128 bytes. A tradução fica no lugar do original e cabe até o texto seguinte.
  **As descrições de itens, técnicas e táticas vão em pares** (a janela usa o leitor de furigana; visto no jogo):
  o lugar é o deslocamento no original, e a que não cabe vai para o fim do `.STR` (`put_description`), com
  limite de 127 bytes. Os nomes ficam em texto comum. Ainda
  não se sabe se o jogo quebra essas linhas sozinho; o `check` supõe que não: cada linha (o `\n` da tradução
  vira a quebra de verdade) tem de caber na largura da linha mais larga da própria tabela, e no máximo o
  número de linhas dela (`item.STR`: 2 de 200 px;
  nomes do `item.dat`: 1 de 133 px). `[` não pode (é o furigana das tabelas).
- **`item.dat`:** 1024 registros de 0x2C bytes embaralhados (XOR 0xAD, rotação de 2 bits e trocas de bytes;
  `unscramble` em `tools/ntr/text.py`, tirado de `func_020748c8`). O nome fica em 0x00–0x1F e o índice da
  descrição no `item.STR` em 0x2A.
- **`command.dat`:** 512 registros de 0x24 bytes sem embaralhar; o índice do nome no `command.STR` fica em 0x18
  (o da descrição em 0x1A). O CyberLife reorganizou o `command.STR` (o arquivo cresceu) e escreveu os nomes em
  largura cheia; o `text.py` faz o mesmo (escreva ASCII comum: ele converte) e, se o nome não cabe no lugar,
  grava no fim do arquivo e muda o índice. Largura máxima: 124 px, a do nome mais largo do CyberLife.
- **Descrições das técnicas (`command.STR:deslocamento` no original):** o índice fica em 0x1A do registro do
  `command.dat`. O `ov109` lê item (`item.dat` +0x2A), técnica e tática (`tacticscmd.dat`, registros de 0x14,
  +0x0E) no mesmo buffer: em pares, 2 linhas na largura das descrições de itens e técnicas (200 px).
- **Fichário de técnicas (`sp_binder.dat:registro`):** o `sp_binder.dat` tem 2 bytes de contagem e 378 registros
  de 12 bytes, com o id do item em +2 e o deslocamento em bytes da descrição no `sp_binder.STR` em +10 (as
  strings ficam coladas, sem passos de 32). O `ov112` copia a descrição para 0x100 bytes e a desenha com o leitor
  de furigana: em pares, até 255 bytes, 2 linhas de 189 px. O `apply` refaz o `sp_binder.STR` inteiro, uma string
  depois da outra, e grava os deslocamentos novos (`put_binder`).
- **Jogadores:** `unitbase.dat` tem 2.582 registros de 0x68 bytes: nome completo em +0x00 (28 bytes), o nome das
  listas em +0x1C (16; no jogo, o apelido em kana: "えんどう", "マックス"), a leitura em +0x2C (32) e, em +0x66, o
  índice (× 32) do perfil no `unitbase.STR`. O CyberLife pôs o sobrenome em +0x1C e o apelido em kana em +0x2C.
  `unitbase_npc.dat`: 512 registros de 0x50, nome em +0x00, nome curto em +0x10 (16 cada) e leitura em +0x20
  (32). Cada campo é medido contra os originais dele (`FIELD_RULES`). O perfil é desenhado pelo leitor de furigana
  (visto no jogo: em pares aparece inteiro) e vai como as descrições: o que não cabe vai para o fim do `.STR` e o
  `unitbase.dat` passa a apontar para lá. Os japoneses têm até 110 bytes com o furigana.
- **Busca por nome do fichário (`logic/usearch.dat`):** a ordem do arquivo não pode mudar, porque o jogo conta os
  jogadores obtidos pela posição de cada registro (`func_0207371c`). A ordem alfabética é feita pelo port.
- **Tabelas de registros fixos** (`RECORDS` no `text.py`; lugar `arquivo:deslocamento do campo`): a string fica no
  campo dela. `PracticeGame0F`–`9F.dat`: 34 registros de 0x4A bytes, com dois nomes (22 bytes) em +0x0C e +0x26, cada
  um depois do id (+0x0A, +0x24); a largura é a dos dois campos nas dez tabelas. `premiumcondition.dat`: 200 registros
  de 0x3C bytes, time em +0x04 (24); `premiumcondition_hurri.dat`: 0x40 bytes, time em +0x04 (24). `BinderData_O.dat`:
  0x1C bytes, nome em +0x04 (18). `BinderData_AREA.dat`: 36 registros de 0x20 bytes, lugar em +0x04 (20).
  `gamerule.dat`: 64 registros de 0x120 bytes, objetivo em +0x20 (64 bytes, em pares; é o "Objective" das batalhas de
  rua). `ClearCondition.dat`/`OpenCondition.dat`: 256 registros de 0x51 bytes, texto em +0x01 (80 bytes, em pares:
  cerca de 39 letras). `TournamentName01`–`16.dat`: 3 registros de 0x14 bytes, nome em +0x00 (19 bytes); o `ov022` e o
  `ov072` desenham o nome e depois "カップ", e a largura soma os 36 px desse sufixo (`RECORD_AFTER`). A tradução põe
  "Copa" no começo do nome, e o sufixo virou um espaço.
- **Nomes das lojas (`logic/ShopName.dat:linha`):** uma linha por loja, separadas por CR LF (`LINE_FILES` no
  `text.py`); o jogo lê o arquivo inteiro, e o `apply` o refaz. O `ov062` desenha "Comprar"/"Vender" (`ov062:0x7120`,
  `0x7128`, texto comum) e a linha, pelo leitor de furigana, numa tela de 128 px sem pixel entre as letras: a linha
  vai em pares, com até 94 px (o que sobra depois de "Comprar"), e começa com ": ".

### Vídeos e blog

- **Galeria de vídeos (`movie_view_f.dat`):** 58 registros de 0x74 bytes; o título fica em +0x1B (88 bytes
  úteis) e o número ("ＮＯ．１") em +0x0C. O jogo lê o furigana do título com um `char` com sinal
  (`func_ov016_020f24e8`): todo byte de 0x80 para cima é tratado como o primeiro de dois e copiado com o seguinte,
  e o resto do ASCII é jogado fora. Por isso o `text.py` grava cada caractere de 1 byte (letra, espaço, acento)
  em par com o espaçador 0xDF, que não desenha nada: o título ocupa o dobro de bytes (cerca de 44 letras). A
  caixa não põe o pixel entre as letras, e o título vai de x = 16 até 229 px de largura.
- **Legendas dos vídeos (`movie/txt/*.dat`, lugar `op00f.dat:registro`):** registros `[u32 quadro inicial][u32
  final][u32 tamanho][texto, NUL, zeros até múltiplo de 4]`, até um quadro inicial 0xFFFFFFFF. O jogo lê o arquivo
  inteiro (`func_ov016_020f2868`), então a legenda pode crescer: o `apply` refaz o arquivo (`subtitle_file`). Uma
  linha só, centrada embaixo do vídeo, pelo mesmo leitor de furigana da galeria, mas com 1 px depois de cada
  letra, também depois do espaçador 0xDF; a centralização não conta esse pixel, e com o espaçador as linhas saíam
  deslocadas para a direita e cortadas (visto no jogo). Por isso as legendas são gravadas como o CyberLife fez
  (`subtitled`): letras em largura cheia (na `FONT12` do mod elas são proporcionais), o espaço como o 0xCF em
  par com a letra seguinte em meia largura, e o acento em par com a letra seguinte (um espaço depois do acento
  fica o espaço comum, `B2 20`, como o CyberLife fez; visto na abertura em "dá certo", v1.18). Até 248 px; aspas
  (`"`) não têm forma de largura cheia na fonte.
- **Blog (`script/blogpost.dat`, `blogres.dat`):** registros de tamanho fixo com 8 bytes de cabeçalho. O
  `blogpost.dat` tem 45 posts de 0x24E bytes: título em +0x08 (66 bytes) e texto em +0x4A (516 bytes); o
  `blogres.dat`, 64 comentários de 0x10A bytes, com o texto em +0x08 (258 bytes; os vazios ficam de fora). O jogo
  passa pelo leitor de furigana, e o CyberLife escreveu como nas legendas; o `text.py` grava assim (`BLOG`), com `\n`
  como a quebra de linha de verdade. O espaço depois de um acento fica um espaço comum (`B2 20`, como o CyberLife):
  com o 0xCF ali, o post aparecia, mas o comentário embaixo dele sumia (visto no jogo). Tamanho medido na tela (Dados
  → Blog → tocar no post): título em uma linha de 200 px (a lista de posts), texto em 5 linhas de 186 px (de x = 63 a
  251), comentário em 2 linhas de 190 px (de x = 2 a 193). Nos posts automáticos o `func_ov018_0211b288` copia o texto
  para outro buffer: um byte de 0x80 para cima vai com o seguinte, e só um `%` sozinho seguido de `s` vira o nome. O
  `BLOG` grava o `%s` em ASCII e, antes dele, o espaço ou o acento vai com o 0xDF como par (senão levaria o `%`).

### Menus no código (overlays)

O lugar de cada texto é `ovNNN:0xdeslocamento` (`overlays.json`).

- **Espaço:** o código recompilado guarda o endereço de cada string, então a tradução fica no mesmo lugar e cabe até o
  NUL e o alinhamento de 4 bytes da original (as palavras zeradas seguintes podem ser dados). O `text.py` só pega as
  strings para as quais a overlay tem um ponteiro e que estão fora do código (`tools/mod.py code_ranges`).
- **Mensagens** (`PAIRED`): vão para as janelas do `ov016`, pelo leitor de furigana, em pares. Um acento carrega a letra
  seguinte no par, e `%s` fica inteiro para o `sprintf`. Valem as linhas e a largura (com 1 px entre letras) das
  mensagens originais do mesmo overlay. Nem toda mensagem passa pelo leitor: a do `ov044` ("Precisamos de Endo!") não.
- **Rótulos de botão** (`PLAIN_LABELS`): texto comum, com 12 px por letra do original. Os de um mesmo menu ou coluna
  (`MENUS`) cabem na largura do rótulo original mais largo dele. Uma linha só: o desenho para no `\n`.
- **Telas de rótulos** (`LABEL_OVERLAYS`: scout e fichário): tudo em texto comum, menos o que está em `LABEL_MESSAGES`.
- **Mensagens do `ov131`** (`DIALOG_OVERLAYS`): regras da caixa de diálogo, com a quebra gravada como o byte 0x0A (nos
  scripts ela é o `\n` de 2 bytes).
- **Menus do `ov000`** (`MENU_OVERLAYS`): texto comum. Um ponteiro pode dar uma lista inteira: o código passa a primeira
  string e a quantidade, e o jogo acha as outras depois de cada NUL. Cada string tem o seu lugar (o deslocamento no
  original), e o `apply` reescreve a lista em sequência, sem NUL a mais, no espaço dela toda (até o próximo ponteiro);
  a que não tem tradução vai como o mod a tem.
- **Senhas** comparadas com o que o jogador digita ficam em japonês (`""`): "ゆうきがあれば" (`ov055`),
  "なつみぶか"/"ぜうすくろ" (`ov016`), "てんま" (`ov028`), "トンコツ" (`ov131`).
- **No port,** o leitor de furigana mostra também as letras soltas de 1 byte (gancho `ruby_parse`), então um texto comum
  passa por ele (os verbos da loja, `LABEL_RULES`). Fora do port ele sumiria.

### Imagens (`images.json`, `tools/image.py`)

Os menus desenhados (botões, faixas, avisos) são imagens. O formato das edições está no começo do `tools/image.py`.

**Onde ficam:**

- **`pic3d`:** as texturas ficam num par `.SPL` (índice) + `.SPD` (dados), ou num `.pac_` sozinho. Cada uma é um PAC
  comprimido (LZ10) com a textura (2, 4 ou 8 bpp, formato gravado no fim do PAC), a paleta e os quadros: um botão
  normal, selecionado, apagado…
- **`pic2d`:** um `.SPF_` (índice e dados juntos, LZ10) ou um `.pac_`, com paleta, mapa de tiles 8×8 e tiles. O mapa
  não diz a largura, que o `export` adivinha pelas emendas (`"width"` fixa).
- **Pacotes com índice em hash** (`.pkh`/`.pkb`, como `common.pkb`, `mbv_c.pkb` e `mbd_s.pkb`): registros de 16 bytes (CRC32 do
  nome em minúsculas, offset, tamanho e a primeira palavra da entrada), em ordem de hash, com entradas LZ10 alinhadas
  em 16. Os nomes conhecidos ficam em `HASHED_NAMES` (`tools/ntr/image.py`).
- **Pacotes PackNum de imagens 2D** (`pic2d/cmd`, `team`, `field`): a chave é o nº da técnica, da tática, do time ou do
  campo, e a largura de cada pacote fica em `PACK_CELLS`.

**Como são editadas:** as edições partem da imagem japonesa original e trocam só as entradas editadas no mod.

| Edição | O que faz |
|---|---|
| `erase` | apaga o texto: cada pixel de tinta recebe o não-tinta mais perto na linha, ou a cor de uma coluna limpa (`from`), ou o pixel de outra imagem de mesmo fundo (`under`), ou uma cor só (`fill`) |
| `text` | escreve com a `FONT12` do mod, centralizado, com sombra (direita e abaixo) ou contorno |
| `draw` | põe por cima um PNG pequeno da tradução; o transparente mantém a imagem, e a arte do jogo não vai para o repositório |
| `keep` | devolve um retângulo como o CyberLife o deixou |
| `frames` | repete a edição nos quadros de uma textura |

**Quantos tiles cabem** (v1.35): na partida, o jogo põe as imagens de uma tela uma depois da outra na memória de vídeo
e troca outras no mesmo lugar. Tiles a mais apagam o que vem depois: o custo da tática, a faixa "BLOQUEIO!!".

- Nos pacotes de `PACK_CELLS` e nos `.pac_` sozinhos, cada imagem fica com o nº de tiles do original: o `apply` completa
  com tiles vazios, **antes do último**, porque o jogo acha o próximo lugar livre pelo maior número do mapa.
- Num `.SPF_`, a soma dos tiles não pode passar da do original (ou da do CyberLife, se for maior). O `check` e o `build`
  recusam. Letras retas e fundo repetido gastam menos tiles.

Botões B pequenos (48 px) usam "Sair": "Voltar" não cabe com a sombra. Os letreiros e os nomes nas animações são imagens
inteiras (`translations/pt-BR/images/`), desenhadas com a Adwaita Sans Black.
