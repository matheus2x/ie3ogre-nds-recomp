# Tradução PT-BR (CyberLifePlus): o que falta

*In English: [`TRANSLATION-STATUS.md`](TRANSLATION-STATUS.md).*

Quanto do texto que o jogador vê o mod CyberLifePlus ainda deixa em japonês, medido com
`python3 tools/text.py survey boej.pak mods/CyberLifePlus` (como continuar a tradução: no fim). A conta é em
caracteres japoneses (kana + kanji) e deixa de fora:

- furigana: as leituras `[漢字/かんじ]` das tabelas e os registros de leitura que vêm depois de cada fala
  (`%1F`, `%2F`…);
- strings de debug (`■`, `%d`, `=`…), sobras de japonês depois do NUL de uma tradução mais curta, espaço que
  nenhum script mostra e "texto" que é só código ou gráfico lido como Shift-JIS por acaso;
- imagens (a partir da v1.6 o texto delas fica no `images.json`), legendas dos vídeos e o ARM9 (ver o fim).

## Números

| | v1.0 | v1.1 | v1.2 | v1.4 | v1.5–v1.10 | v1.19 | v1.20 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tudo, com repetições (o que o jogador lê; 782 mil caracteres no original) | 29 % | 32 % | 34 % | 35,2 % | 35,4 % | 46,0 % | **99,4 %** |
| Textos únicos (o trabalho que falta; 429 mil) | 39 % | 44 % | 47 % | 48,3 % | 48,4 % | 59,5 % | **99,4 %** |
| História, capítulos 1–11, aberturas e capítulo 12 | 91 % | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| Mensagens de campo/lojas/máquina de busca (35xx) e `mcht.pkb` | 41 % | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| Descrições dos itens e táticas | 0 % | 0 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| Títulos da galeria de vídeos | 0 % | 0 % | 0 % | 100 % | 100 % | 100 % | 100 % |
| Menus no código (overlays) | 28 % | 28 % | 28 % | 95 % | 95 % | 95 % | 95 % |
| Outras tabelas (objetivos das minipartidas, prêmios, condições…) | 96 % | 96 % | 96 % | 96 % | 100 % | 100 % | 100 % |

Desde a v1.2 a conta inclui os nomes dos itens (o `item.dat` é embaralhado e o levantamento antigo não o lia), o
que subiu o total de 776 para 783 mil caracteres; as colunas v1.0 e v1.1 são da conta antiga. Na v1.4 os prints
de depuração dos scripts saíram da conta (782 mil). Na v1.5 saíram as sobras de japonês depois do NUL de uma
tradução mais curta nas tabelas (o fim da string original, que o jogo nunca mostra) e os nomes de técnica que o
CyberLife tirou do lugar no `command.STR`: só isso tira ~1.200 caracteres, e a v1.4 medida assim dá 35,4 % e
48,4 %. Quase tudo o que o levantamento contava em "outras tabelas" era sobra. Da v1.6 à v1.9 o trabalho foi
no texto das imagens, que fica fora da conta: o `survey` da v1.9 dá os mesmos números da v1.5. A v1.10 passou
para o português menus que o CyberLife deixou em inglês, que a conta já tratava como traduzidos. Até a v1.19 vieram
os NPCs, o scout e as rotas de batalha, os eventos extras e o blog; a coluna v1.20 é a v1.19 com os
subeventos 3300, os perfis e as falas das partidas (3700) inteiros. Essas duas colunas são do `survey` corrigido
(2026-11-11): antes ele contava o japonês que fica sem uso no `.STR` quando uma descrição ou perfil vai para o
fim do arquivo, e dava a v1.19 como 45,1 % e 57,9 % (as descrições de itens em 46,5 %, as táticas em 51,6 %).

A história está toda em português desde a v1.1, os NPCs desde a v1.18, e na v1.20 vieram os
subeventos 3300, os perfis e as falas dos jogadores nas partidas (3700): **o levantamento dá 99,4 % do texto**. O
que sobra é quase todo de nomes (as leituras em kana e os "未定" do `unitbase*.dat`, os nomes de locais do
`fieldinf.dat`, que talvez nem apareçam), senhas e nomes internos nos overlays e as sobras listadas abaixo.

O primeiro levantamento (v1.0: 33 % e 41 %) achava as falas andando pelos registros do `evet`. O `text.py` usa
as referências do script, que é o que o jogo lê; os números acima são todos do método novo.

Além do japonês, ficaram **falas em inglês** (a base da tradução parece ter sido um patch em inglês): umas 1.200
no diálogo (quase todas nos subeventos 3300, como "%s is somewhere in the mall. I say!") e umas 250 nas tabelas
(`sp_binder.STR` 207 de 376, `command.STR`, `ClearCondition.dat`, `OpenCondition.dat`, `games.STR`). A
porcentagem acima conta essas falas como traduzidas. As dos subeventos 3300 (1.685 lugares, 108 textos: as dicas
de onde o jogador está e o fim dos telefonemas) foram traduzidas do japonês junto com o resto do grupo.

## Por área

O diálogo fica em `script/evet.pkb`. A chave de cada entrada é o número do evento (`eve31010000.ssd` é a entrada
31010000), e o prefixo diz o tipo.

| Área | Onde | Japonês restante (caracteres) | Traduzido (v1.0 → v1.1) |
|---|---|---:|---:|
| História, cap. 1–11 | `evet` 3201–3211 | 0 | 90 % → 100 % |
| Aberturas de capítulo | `evet` 31xx | 0 | 91 % → 100 % |
| Capítulo 12 / epílogo (Tenma) | `evet` 3212 | 0 | 0 % → 100 % |
| Mensagens de campo, lojas, máquina de busca | `evet` 35xx | 0 | 22 % → 100 % |
| Recrutar/convidar e eventos das partidas | `mcht.pkb` | 0 | 84 % → 100 % |
| Strings dos scripts de evento | `eve.pkb` | 19 (furigana sem uso) | 96 % → 100 % |
| Eventos extras | `evet` 3250/3251 | 0 | 36 % → 100 % (v1.18) |
| Subeventos (telefonemas, recrutamento) | `evet` 3300 | 0 | 26 % → 100 % (v1.20) |
| Scout e rotas de batalha | `evet` 3611/3613/3618 | 22.291 | 16 % → 100 % (v1.18) |
| NPCs das cidades | `evet` 36xx (resto) | 54.072 | 2 % → 98 % (v1.18) |
| Falas dos jogadores nas partidas | `evet` 3700 | 0 | 0 % → 100 % (v1.20) |
| Perfis dos jogadores | `logic/unitbase.STR` | 0 | 0 % → 100 % (v1.20) |
| Descrições de itens | `logic/item.STR` | 22 (2 textos que nenhum item usa) | 0 % → 100 % (v1.2) |
| Nomes de jogadores (sem as leituras em kana) | `logic/unitbase*.dat` | 1.947 (quase tudo "未定") | 84 % |
| Táticas | `logic/tacticscmd.STR` | 0 | 0 % → 100 % (v1.2) |
| Títulos da galeria de vídeos | `logic/movie_view_f.dat` | 0 | 0 % → 100 % (v1.4) |
| Nomes de locais (talvez só internos, ver a fase 6) | `logic/fieldinf.dat` | 984 | 0 % |
| Blog | `script/blogpost.dat`, `blogres.dat` | 3.010 | 13 % → 88 % (v1.18) → 100 % (v1.24) |
| Outras tabelas (golpes, torneios, condições…) | `logic/*` | 4 (uma senha) | 96 % → 100 % (v1.5) |
| Menus no código | overlays | 456 (senhas, nomes internos e sobras) | 28 % → 95 % (v1.4) |
| Rótulos de quem fala nas partidas | `mch.pkb` | 0 | 0 % → 100 % (v1.4) |

Fora da conta do `survey`: as leituras em kana dos nomes (`unitbase*.dat`, ~2.240 nomes ainda em kana; falta
ver onde aparecem) e o ARM9 (15 textos).

Nos overlays ficaram de propósito as senhas e nomes internos (ver o checklist) e três rótulos curtos que não
cabem na forma em pares. O ARM9 não pode ser mudado por um mod hoje (`from-dump`/`check` exigem o ARM9 igual ao
retail).

Fora da conta: as legendas dos vídeos (`movie/txt`), que o levantamento não lê. A letra da música da abertura está
traduzida desde a v1.15, e as 9 legendas de outras cenas que o CyberLife deixou em japonês, desde a v1.18. O aviso
de ficção de um jogo novo é imagem (`pic3d/script/atdn_02.pac_` e `mpd_m00.pac_`) e o CyberLife já o traduziu.

## Checklist

O que já foi feito e o que está previsto, por fase. Cada etapa da tradução atualiza esta lista: marca o que
terminou (com a versão do mod) e acrescenta, na fase certa, o que descobriu no caminho. Os detalhes de cada
etapa ficam no `docs/development/DIARY.pt-BR.md`.

### Fase 1: fechar a história

- [x] Capítulos 1–11: o que faltava (v1.1)
- [x] Capítulo 12 / epílogo com o Tenma (v1.1)
- [x] Aberturas de capítulo, 31xx (v1.1)
- [x] Mensagens de campo, lojas e máquina de busca, 35xx (v1.1)
- [x] Recrutar/convidar e eventos das partidas, `mcht.pkb` (v1.1)
- [x] Strings dos scripts, `eve.pkb`: rótulos de quem fala e a máquina de recuperação (v1.1). De fora, de
  propósito: strings de debug e 50 leituras de furigana sem uso.

### Fase 2: interface e dados que aparecem o tempo todo (cerca de 1.600 únicos)

- [x] Itens: 820 descrições e 434 nomes, que estavam em inglês (v1.2)
- [x] Táticas: 43 nomes e descrições (v1.2)
- [x] Técnicas em romaji, iguais na lista (`command.STR`, 360) e nos cadernos dos itens (v1.2). Não se
  traduzem (regra abaixo); as habilidades (`Keeper Plus`…) ficaram como estavam.
- [x] Objetivos da tela de cima: 102 textos, uns 80 em inglês, e as letras sobrepostas (v1.3)
- [x] Títulos da galeria de vídeos, `movie_view_f.dat`: 58 (v1.4)
- [x] Rótulos de quem fala nos scripts das partidas, `mch.pkb`: 19 (Hibiki, Tae, Ichinose) (v1.4). O resto
  do que o levantamento contava em `act/mch.pkb` (24 textos do `act.pkb`, "PK GK左ボール左×", "ブロック 成功")
  são prints de depuração e ficam como estão.
- [x] Menus e mensagens nos overlays: 312 de 321 strings, em 34 overlays (v1.4). Quase todos de comunicação
  (DS sem fio, Wi-Fi Connection, troca, Passing, ligação com o Inazuma Eleven 2 e o Spark/Bomber), além dos
  avisos da formação (`ov057`), do quiz do `ov023` e das janelas de scout e itens premium.
- [x] Rótulos curtos dos overlays (v1.23), vistos no código. "そうび" (`ov053`, o menu de um jogador: sair do time,
  equipar, técnicas, itens) vai direto para o desenho comum (`func_ov053_0211b61c` → `func_020425fc`): entrou em
  `PLAIN_LABELS` como "Equipar". "かう"/"うる" (`ov062`) começam o título da loja (`func_ov062_0211a520`: o verbo
  mais uma linha do `logic/ShopName.dat`, pela janela com o leitor de furigana, numa tela de 128 px sem pixel entre
  as letras): "Comprar"/"Vender" em texto comum (o port mostra o ASCII solto nesse leitor, item abaixo), e os
  nomes das lojas entraram na tradução (`texts/ShopName.json`: ": G-Mart Inazuma", ": Técnicas JP", ": Penguigo
  Hokkaido"…; 秘宝堂 = Técnicas, como "loja de técnicas" no diálogo). O `ShopName.dat` do CyberLife ("Inazuma
  Store", "Japan Hissatsu"…) tinha duas linhas juntadas por um `\n` sozinho, e as últimas lojas apareciam uma
  linha abaixo ("Strongest Store 2" no G-Mart Itinerante, "0" na Loja Suprema Real). "ファイター" (`ov082`) fica em
  japonês: o código não o desenha, compara (`strcmp`) com o que o ARM9 grava nos jogadores 0x10–0x1F
  (`func_02070530` → `func_0204ee18`), e o ARM9 o mod não muda. O "カップ" do `ov072` saiu da lista na v1.13: é o
  "Copa" que vem depois do nome do torneio (ver os torneios abaixo).
- [x] Nomes de jogador em meia largura ("Kanon") nas mensagens com `%s` que passam pelo leitor de furigana (v1.23,
  port): o gancho `ruby_parse` (`hle.cpp`) faz o mesmo que o `func_ov016_020f24e8`, mas um byte ASCII solto fora
  de uma leitura sai como letra, onde o original o descartava. O japonês não tem esse byte e sai igual (o perfil
  da tela dos Amigos visto no jogo, com e sem o gancho). Não visto no jogo: um nome entrando por `%s` nesse
  leitor. A "Precisamos de Endo!" do `ov044` nem passa por ele (por isso o "Endo" sempre apareceu), e no save de
  teste não achei mensagem com nome que passe.
- [x] O que sobrou nas outras tabelas (v1.5). Quase tudo o que o levantamento contava eram sobras depois do NUL
  (agora fora da conta). O resto: os 10 objetivos das minipartidas (`gamerule.dat`, metade estava em inglês),
  as descrições das 4 técnicas de mudar de elemento (Kaze/Hayashi/Hi/Yama no Gotoshi, `command.STR`), 60
  prêmios do mapa dos jogos-treino (`PracticeGame0F`–`9F.dat`, com os nomes que o mod já tem no `item.dat` e no
  `unitbase.dat`), 76 times das condições premium (`premiumcondition_hurri.dat`: Raimon, Imperial, Ogre,
  Berryz) e Kasamino no `BinderData_O.dat`. Ficam em japonês as senhas do `ScoutSpCode.dat` (o jogador as
  digita, como as dos overlays).
- [x] Do inglês para o português nas tabelas de registros (v1.5): os times e prêmios do mapa dos jogos-treino
  (`PracticeGame*F.dat`, 162), o fichário (`BinderData_O.dat`, 71) e as condições premium
  (`premiumcondition.dat`, 200), pela regra dos nomes de time (abaixo). Os prêmios vêm do nome do item pelo id;
  três foram abreviados para caber ("Perfect Zone P.", "Amazon River W.", "Chave do laborat.").
- [x] "ＬＥＶＥＬ－ＧＯ" no mapa dos jogos-treino, que estava "Level 5" (v1.5): as tabelas de registros pegam também
  os nomes só com letras de largura cheia.
- [x] **Descrições de itens, técnicas e táticas em pares** (v1.5). Visto no jogo: a janela de descrição passa
  pelo leitor de furigana, que descarta o ASCII, e a descrição em texto comum aparecia só como "éc" (o acento e
  a letra colada nele). As descrições da v1.2 (itens e táticas) nunca apareceram no jogo. Em pares, uma
  descrição ocupa o dobro de bytes: a que não cabe no lugar vai para o fim do `.STR` e o `.dat` passa a
  apontar para lá (o jogo lê 128 bytes do arquivo). Sete descrições de itens foram encurtadas.
- [x] Do inglês para o português (v1.5): as 383 descrições das técnicas (`command.STR`; 343 iguais à primeira
  linha do caderno, as habilidades com a frase do item), as 378 descrições do fichário de técnicas
  (`sp_binder.STR`, todas escritas à mão a partir do japonês), as condições de vitória e de abertura das rotas
  (`ClearCondition.dat`, `OpenCondition.dat`). O `games.STR` não é lido pelo jogo (nenhum código tem o caminho
  dele; o objetivo da batalha vem do `gamerule.dat`) e ficou como estava.
- [x] Menu da galeria (v1.6). Era imagem, não texto: o botão "Gallery" do menu de continuar (`MMSlot.SPF_`, no
  original "オプション", agora "Extras"), a lista (`pic3d/option`: Vídeos, Ligação com celular, Gerar senha,
  Ligação com o filme, Coleção, Surpresa), a tela dos vídeos (`menu_MovieView`: Ver, Sair, "Escolha o vídeo
  que quer ver."), a de gerar senha (`password`, `pwup_bg00.pac_`) e a da ligação com o filme (`movielink`).
  Traduzidas do japonês (o CyberLife tinha trocado sentidos: "Web Identifiant" era "Gerar senha").
- [x] Aviso sobre saves alterados ao carregar (v1.6): imagens `pic2d/title/atdn_03.pac_` e `atdn_04.pac_`.
- [x] Mensagens do menu de slots (v1.7), imagens do `MMSlot.SPF_`: falha ao carregar (`SFDN_W02`), falha ao
  salvar (`W08`), "Tentando salvar de novo" (`W09`, onde o CyberLife tinha posto um aviso sobre partidas por DS
  sem fio que não é o do original) e os dois avisos de save corrompido (`ATDN_BG00`/`01`). O "Sair" já estava
  em português. As outras janelas desse arquivo (carregando, salvando, perguntas, Sim/Não) já estavam.
- [x] Coleção (v1.7), imagens do `pic3d/collection`, traduzidas do japonês: a lista (Vídeo promocional,
  Ilustrações, Músicas, Versão 1/2, Personagens, Mapas, Técnicas, Ilustração secreta), as abas das músicas
  (Mapas, Partidas, Eventos; o CyberLife tinha posto "places/action/story") e os botões Tocar/Parar/Sair.
  Ficam de fora as texturas de 2 bpp (`BGMDN_I01`–`I03`), que o mod não mudou e o `image.py` não lê, e as
  telas de dentro da coleção (`cl_bonus`, `cldnfNNN`, de 1 e 6 bpp).
- [x] Menu "Conectar" (v1.7), `pic2d/MTSWiM.SPF_`: Partida, Desafio Passing, Troca, Download, Configurar
  Wi-Fi, Segredo, Sair; o submenu Download (Baixar via Wi-Fi, Baixar via DS sem fio, Baixar dados de time,
  Superlink 2→3, Link Premium Ogre), os botões premium (Scout/Item Premium 2→3 e Ogre) e as quatro janelas de
  aviso (11 jogadores, 12 para trocar, função não liberada). O "Sair" igual do `MTSSrd` também.
- [x] Telas de comunicação (v1.8), traduzidas do japonês: a tela de partida (`MTSWic`: Procurar rival,
  Entrar, Montar time, Nome e emblema, Trocar uniforme — o CyberLife tinha posto "Pitch & computer" —, CPU e
  campo, Configurar, Jogar agora, Time de rede 1–3, Jogar com o time de rede 1–3, Nível do time, Time A/B,
  os selos "Joga", Você/Rival, Mestre e os botões Sair, Parar, OK, Ver, Cancelar, Menu, Sim, Não), a de
  download (`MTSWfDL`: os botões cinza, Sim/Não, Cancelar) e as 16 faixas de título da tela de cima
  (`STSWic:WMU_T00`, que o levantamento não tinha achado: Partida, Desafio Passing, Troca, Download, Baixar
  via Wi-Fi, Erro de conexão, Superlink 2→3, Scout/Item Premium...). As imagens iguais no retail em
  `MTSWip`, `MPSWip`, `MMSWic`, `MPSWic`, `MTSWis`, `MTSSrd`, `MPSPrd` e `MMProfd` receberam as mesmas edições.
- [x] Painéis de download (v1.8, `MTSWfDL:WMDN_BG01`/`BG02`, de 8 bpp): Download / Novos jogadores, "Recrute
  os baixados pelo mapa de contatos!", "Quem vem pela Wi-Fi fica do lado de fora!", "Quem vem pelo DS sem fio
  fica aqui!", Download / Itens e "Os itens de download chegaram à loja de esportes no fim do bairro de
  lojas!" (termos do diálogo: 人脈システム → mapa de contatos, 商店街 → bairro de lojas). O título grande fica
  na fonte de 12 px: não há fonte maior no mod.
- [x] Aviso do Passing na tela de cima (v1.8, `STSWic:SRU_W01`).
- [x] Tela de cima do Passing (v1.8, `SRSSru`): o cartão de perfil (`SRU_W30`/`W40`: Nível do time, Tempo de
  jogo h/min, Time, V de vitórias, Desafios recebidos, Recrutados; as unidades 通/人 tiradas), Novo time, a
  barra do nível (`SRU_B20`), as cinco faixas (`SRU_T00`) e Mestre. O `SRU_I01` ("Ogre" por オーガ) ficou como o
  CyberLife deixou.
- [x] Janelas de comunicação (v1.8): `MTSWis` (Parabéns por zerar o jogo, com Bomber e com Spark; Aguarde um
  pouco; "O time mais forte está esperando! Vá até o Monte Magnitude!"; Sim/Não; Parar), `MTSWip`/`MPSWip`
  (Cancelar, Avançar) e o `WC_MSG` nos 8 arquivos onde se repete (Erro de conexão / A conexão caiu, Aguardando o
  rival, "O rival está traçando jogadas" por 通信相手からのドロータイム).
- [x] Desafio Passing (v1.8, `MTSSrd`, 21 imagens), do japonês: Desafio Passing, Partida, Configurar, Desafio
  com os dados de rede 1–3, Desafio com dados recebidos (o CyberLife tinha "Teamshare Mode", "Connect Team",
  "Cooperative Team"), Criar perfil, Montar time, Nome e emblema, Trocar uniforme, Jogar com o time da
  história/de rede 1–3, Nível do time, Mestre, Registros (プレイのきろく), Torneio, Jogar, Sair, Fim (おわる),
  OK, Salvar, Parar, Sim, Não, as três linhas de instrução (Digite o seu nome...), a faixa "Baixar dados de
  time" e as janelas (Iniciar o Passing?, Jogar com este time?, os avisos de 11 jogadores, de nome e emblema
  e de dados de time que não podem ser usados).
- [ ] **Imagens em inglês** (levantamento nas imagens que o CyberLife mudou; `tools/image.py export` e os
  textos vistos):
  - logotipos do Superlink e do Premium Link (`MTSWiM:SLDN_T00`/`T01`): ficaram como o CyberLife deixou
    ("Superlink", "Premium link"), mas o T00 tem um "From C3 Corp" no lugar da leitura ツー・スリー. Redesenhar
    exige apagar sobre fundo transparente e o círculo, o que o `image.py` ainda não faz;
  - partida (`pic3d/common.pkb`, que é um pacote com nomes em hash, ainda fora do `image.py`): Half Time, End
    of Normal Time, Extra Time, Full Time, Penalty Shootout, Technic, Prestige, News/Member/Examine/Task,
    Miss!/Direct/Chain/Block, Replay;
  - e as outras imagens mudadas pelo CyberLife: comparando o `export` do mod com o `--retail`, 597 diferiam
    sem edição nossa antes da v1.9 e 567 depois (quase todas em `pic3d`: loja, troca, torneio, técnicas,
    treino, scout, uniforme, fichário, Inabikari, mapa de contatos; em `pic2d`: telas da partida `MPS*`/`SPS*`,
    menus `menu/*` e o título `MTSIni`), além das que ele deixou em japonês;
  - levantamento de novo na v1.23: 760 imagens diferem do original, 521 sem edição nossa, em ~130 arquivos
    (folhas de contato de todas). Quase todas têm inglês: a partida (`MPSAct`: Half Time, Fired up!, Chain shot!!,
    as instruções "Choose your shot!", "Not enough TP!"…; `MPSPk`, `MPSFrm`, `MPSDrw`, `MPSPIn`, `MPSPrd`, `SPS*`,
    `pic2d/mbd_c*`, `pic3d/script/gmdn_*` "Offside"/"Foul"), os botões que se repetem em muitos menus (Yes/No,
    Confirm, Back, Quit, OK, Menu, Select, Finish, Cancel, See more), treinos (`SVInabikari*`, `inabikari*`,
    `practice*`, `tokkun_*`), torneio (`SMTournament`, `menu_tournament`), scout, troca e Passing (`ps_*`, `wc_*`,
    `trade`), formação (`formation2`), técnicas (`menu_special_comand`, `waza_*`, `SMSpCmd`), itens, cápsulas,
    mapa de contatos (`jinmyaku`, `SMJinmyaku`), loja, configurações e tutorial (`MASConfig`, `MASTutorial`),
    nome (`MMName`, `nedn_bg*`), sair (`MMQuit`), Inazuma Mobile (`explain`) e o título (`MTSIni` em parte).
    Logotipos com degradê ("Fired up!", "Replacement!!", "Champion!!") precisam de letras desenhadas (`draw`).
  - [x] telas da partida em `pic2d` (v1.23, 59 imagens em `MPSAct`, `MPSActSPow`, `MPSPk`, `MPSClrM`, `MPSDrw`,
    `MPSFld`, `MPSFrm`, `MPSPIn`, `MPSPrd`, `SPSAct`, `SPSActM`, `SPSClrM`, `SPSEnc`, `SPSPrd`), com as letras da
    `FONT12`/`FONT8` ampliadas, em degradê, negrito, itálico e contorno duplo (opções novas do `image.py`, então
    sem letras desenhadas à mão): faixas de fim de tempo (Intervalo, Fim do tempo normal, Prorrogação: intervalo,
    Fim da prorrogação, Fim de jogo, Pênaltis), as 15 instruções ("Escolha onde chutar!", "TP insuficiente"…),
    EM CHAMAS!/FOGO APAGADO!!/TÁTICA ESPECIAL!/CHUTE EM CADEIA!!/BLOQUEIO!!/SUBSTITUIÇÃO!!/Batalha!/Vitória!,
    botões (Iniciar, Continuar, Menu, Fugir, Ficha, Próximo, Sim/Não, Ver de novo, Voltar ao jogo, Encerrar),
    painéis do traçado (PAUSA TÁTICA) e dos pontos (Experiência, Garra, Amizade, Itens obtidos, Pontos de vitória,
    Bônus de destaque), Objetivo, Tempo limite, Resultado (Chutes, Técnicas, Posse, Gols), 1T/2T/Pr. 1T/Pr. 2T,
    Dupla/Tripla, Você/Rival, "Escolha um campo.". Visto no jogo (batalha no campo): Batalha!, Objetivo, Tempo
    limite, o painel das posições, Fugir/Iniciar/Menu, "Toque onde chutar a bola!" e "Desvie do rival!"; o resto
    só no `check`. Ficaram como o CyberLife: os ícones que ele pôs no lugar dos kanji (elementos, técnica, voltar),
    os logotipos dos jogos (`SPSPi`/`SPSPu`), "Menu", "NEW", "LEVEL UP!!", os rótulos de tempo `SPSEnc:MBU_N05` (feitos na v1.28:
    o tamanho não tinha mudado, o `export` errava a largura) e o botão "(A) Continue" (`MPSPrd:RST_DN_B01`, em pedaços de sprite que a
    largura fixa do `image.py` não monta);
  - [x] botões que se repetem nos menus (v1.23, 88 imagens, quase todas em `pic3d`): achados pelo desenho do
    rótulo (19 modelos tirados de botões do original, comparados pixel a pixel em todas as imagens), com a
    convenção que já valia: はい/いいえ = Sim/Não, けってい = OK, もどる = Sair, おわる = Fim, やめる = Parar,
    コマンド = Menu, かんりょう = Concluir, いれかえ = Trocar, きりかえ = Alternar, えらぶ = Escolher, つかう = Usar,
    へんこう = Mudar, そうび = Equipar, チェック = Ver, せってい = Opções, おぼえる = Treinar, つかえるひと = Quem usa.
    Só entraram as imagens em que o CyberLife não mudou mais nada além dos botões (senão o resto voltaria ao
    japonês). Visto no jogo: Amigos (OK, Menu, Sair; Trocar, Menu, Fim) e mochila (Usar, Menu, Fim);
  - [x] botões que ficaram de fora dos modelos (v1.26): nas 9 imagens o CyberLife só tinha mudado os botões (rótulos
    fora dos 19 modelos, como つぎへ, もらう, みる, ou centrados), então as edições partem do original sem `keep`.
    `menu_tournament:TMD_B08` (つぎへ = "Próx.", como no blog; "Avançar" só cabia em `FONT8` sem espaço; Fim),
    `ps_item:PIDN_B00` (もらう = "Pegar", normal, apertado e apagado; Fim), `trade:WTDN_B00` (OK),
    `ps_replace_unit:PSDN_B00` (OK, Trocar, Sair), `ps_list:PSDN_B05` (Escolher), `waza_binder:WAZA_B01`
    (Alternar, Quem usa, OK, Sair) e `MASTutorial:SYDN_B00` (みる = Ver, Fim, OK, Sair); as janelas do jogo-treino
    `practice_rule:PRRD_W00` ("Começar a partida?") e `PRRD_W03` ("Os dados serão salvos. / Continuar?"), com
    Sim/Não. Os quatro do `MMSlot` que a lista antiga contava já estão em português do CyberLife (Sim/Não/Aceitar
    e as frases): ficaram como estão. Só no `check`;
  - [x] `pic3d/common.pkb` (v1.25): um pacote com índice em hash (CRC32 do nome do arquivo), que o `image.py`
    agora lê, como os outros cinco do mesmo tipo (`mbd_s`, `mf`, `replaceunit`, `script/mbv_c`, `script/tcv_c`).
    O CyberLife mudou 9 das 37 imagens; feitas 7: "Técnica" sob os números de técnica da disputa (`mbd_w00`/`w01`,
    com os ícones de elemento do CyberLife mantidos por `keep`), as faixas de fim de tempo (`gmdn_u00`, iguais às
    do `MPSAct`), Rever (`gmdn_r00`, リプレイ), Garra (`yddn_w00`, ねっけつ), as abas Notícias/Membros/Busca/
    Objetivo (`mln_p02`) e os balões dos jogadores (`ply_bkr01`): Errou!, Direto!, Passou! (とっぱ), Boa!, Cadeia,
    Defesa! (ブロック; "Bloqueio" não cabe). Ficaram como o CyberLife: Sim/Não (`mln_w01`, já em português), os
    ícones de elemento (`ply_num`) e "技LvUP!". Visto no jogo: "Técnica" na disputa; o resto só no `check`;
  - [x] o resto da partida (v1.28). Os botões dos comandos são o `pic2d/cmd/mbd_c.pkb` (um rótulo de 112×16 por
    técnica, a chave é o nº do `command.dat`) e os das táticas, o `tcd_c.pkb` (136×16, na ordem da lista): pacotes
    PackNum de imagens 2D, que o `image.py` agora lê (entradas `mbd_c<chave>.pac`, largura fixa no `PACK_CELLS`).
    Os 399 rótulos com nome e os 21 de táticas foram refeitos **iguais à lista**, como as animações: `FONT12` em
    negrito, sombra cinza e contorno branco de 2 px, na cor da letra do original (vermelho ou azul), e as marcas
    B/C/L do canto em `FONT8`. Os nomes longos ficam em negrito sem espaço entre as letras e podem passar dos 85 px
    do original, sobre as listras do botão, até 104 px (visto no jogo: a imagem inteira aparece); 11 só cabem sem
    negrito. Ficaram como o CyberLife o 228 e o 349 (sem nome) e o `tcd_c020` ("Eternal Blizzard Zone 2", fora da
    lista). O relógio da tela de cima (`SPSEnc:MBU_N05`, cinco rótulos de 48×8 um embaixo do outro; o `export`
    errava a largura): 1T, 2T, Pr. 1T, Pr. 2T e "Tempo limite". As faixas de instrução `pic2d/mbd_c04/10/19/21/23`:
    "Escolha o comando", "Botão B: cancelar passe", "Mova os jogadores!", "Escolha a tática especial!" e "Lá vem a
    tática especial!" (必殺タクティクスが くるぞ！; o CyberLife tinha "Play your hissatsu tactic"). Os letreiros
    `pic3d/script/gmdn_f00`/`f01` ("Impedimento", "Falta") e os de resultado `gmdn_v00`–`v02` ("Vitória!",
    "Derrota!", "Empate!", desenhados em Adwaita Sans Black como as animações, com o degradê e os contornos do
    original). Vistos no jogo: os botões "Dodge"/"Charge" e "Tempo limite" na disputa; o resto só no `check`;
  - [ ] o balão "To me!" dos jogadores: não está em nenhuma imagem que o `image.py` lê (nem no `common.pkb`). Na
    v1.31 o `image.py` passou a ler as texturas de 8 bpp do `pic3d` (eram as de "6/8 bpp" daqui): o `go_01` e o
    `c3t0203` já estão em português (CyberLife) e os `tt*` são as telas do tutorial (item abaixo); o balão não está
    em nenhum dos 2360 quadros do `pic3d`. Também não são figuras os `model/pac/*.pkb` (dados de animação, 6
    seções). Sobram as texturas dos modelos (`BTX0`/`BMD0` em `model/obj/mr_nsbtx`, `mv_nsbtx`, `model/char/*`,
    `effect3d/eff.pkb`: 16.914 texturas com nome, que o `image.py` não lê) e os sprites `spr/char/*`. Próximo passo:
    no jogo rodando, ver qual textura está carregada quando o balão aparece, em vez de procurar uma por uma;
  - [ ] os rótulos da animação da disputa, vistos no jogo na v1.29 e ainda em japonês (nem o CyberLife mudou):
    トータル テクニック sobre os números dos dois lados e o nome do time embaixo à esquerda (日本代表候補A =
    "Convocados A" na v1.31). Não estão no `pic3d` nem nos pacotes `pic2d/team`; mesma busca do balão (deve ser uma
    textura `BTX0` do 3D da disputa);
  - [x] nomes dos times e dos campos nas partidas (v1.31): `pic2d/team/po_n` (o nome sobre o placar), `po_s` (a
    faixa da escalação), `po_t` ("Formação" e o nome), `gmdn_s`, `mgu_td` e `pic2d/field/wgd_s` ("Campo da X",
    "Estádio X"), pacotes PackNum de imagens 2D (largura de cada um no `PACK_CELLS`; a chave é o nº do time, como
    no `BinderData_O` e no `PracticeGame`, e no `wgd_s` o nº do campo). Os nomes seguem a regra dos nomes de time
    (abaixo): o nome inteiro quando cabe, senão a abreviação ("Cav. da Rainha", "Peq. Gigantes"). Os times que não
    aparecem em nenhuma tabela ganharam nome aqui: os de link e de bônus em inglês ou romaji como no original
    (Little Team, The Card, Piston Berries, Ogre…), os que têm palavra em japonês traduzida (Convocados A/B, Centro
    Subterrâneo, Japão Juvenil A/B, Time Japão Oeste/Leste, Combinado Mundial, 12 Reis Celestiais) e os "New X"
    (550–565) como o original. Desenhados em `FONT12` negrito (alto, 1×2, onde a faixa é alta), na cor e com o
    contorno do original. Novo no `image.py`: o `erase` com `"fill"` (pinta tudo de uma cor, 0 = transparente,
    para nomes que vão de uma borda à outra). Ficaram como estavam os `po_s` 101–124 (só emblema) e os `mgu_td`
    201–204 (barras). Só no `check`;
  - [x] os letreiros e os botões dos outros `pic3d/script/*.pac_` (v1.31). O `image.py` agora lê as texturas pelo
    formato gravado no fim do PAC (2, 4 e 8 bpp; as telas de 256×192 dizem 256 de altura mas têm 192 linhas) e
    mantém os dados que sobram depois das linhas. Feitos: os botões de `jsd_w01` (Partida, Resultados, Voltar),
    `hmd_w02` (História, Conectar 1–3, Sair) e `mln_w04` (Scout, Contratar, Sair); os títulos dos capítulos
    `pdn_t01`–`t10` ("Capítulo N" e as duas linhas do título, com o degradê do original); os painéis `syup_bg00`–`02`
    (tutoriais e configurações) e `emdn_bg02`/`03` (nome e emblema do time); as tabelas do torneio `tn20`–`34`
    (Grupo A/B, sigla do país em `FONT8` e o time à direita, Pts/V/D/E) e as chaves `tn50`/`52`/`54` (país e time
    na cor do original: amarelo o Japão, verde quem avançou, cinza quem caiu); "A seguir..." (`y00a`, carimbo em
    Adwaita Sans Bold, `stamps/y00a-next.png`); "Pegue a caneta!" (`mpd_m01`/`02`, redesenhado como imagem
    inteira, em Adwaita Sans Black Italic com o degradê e o contorno do original e o fundo refeito com o japonês e
    o inglês). Já estavam em português (CyberLife): `atdn_02`, `c3t0203`, `tn00`–`08`, `go_01`, `goalImg`,
    `mbdn_u02`, `mpd_m00`, `pdn_w21`–`24`, `gmapdn_w01`, `shdn_w06`, `mln_w05` e os `mbvr*` (nomes de técnica,
    iguais à lista). Ficou "Oooh!" (`mln_i00`). Só no `check`;
  - [x] as telas do tutorial `pic3d/script/tt*` (v1.32): são 86, não 120 (`tt00`, `tt01`, `tt10`–`71`, `74`,
    `75`, `77`, `78`, `80`–`82`, `84`–`98`), 256×192 em 8 bpp, cada uma com a sua paleta. O CyberLife as tinha em
    inglês (`tt66`/`67`, do Caderno Definitivo, ainda em japonês). Cada uma são edições do `images.json`: o
    cabeçalho (seção e título, o título no degradê dos outros títulos), as caixas e os rótulos (nomes de botão,
    de menu e de técnica, iguais aos da lista). Onde o CyberLife redesenhou a caixa (opaca, maior, outras cores),
    fica a caixa da base e só o texto dela é apagado; faixas e barras são refeitas copiando uma coluna sem letras.
    O erase com `"under": "base"` melhorou para isso: a inundação a partir das letras para a dois passos, o pixel
    recebe a cor da base convertida para a da imagem japonesa (o CyberLife requantizou algumas cores) e, onde a
    base também tem tinta, o pixel limpo mais perto na linha. O `check` agora acusa um `text` sem cor (antes
    parava ali sem aviso). Conferidas uma a uma em PNG ao lado da base; sobram sombras leves em algumas caixas
    translúcidas. Não visto no jogo;
  - [x] nomes das técnicas e táticas nas imagens das animações (v1.27): decidido que ficam **iguais aos da lista**
    (`command.dat`/`tacticscmd.STR`), inclusive maiúsculas e ordem. O CyberLife tinha nomes em inglês
    ("Invincible Lance", "Full Moon Formation", "Big Explosive Slap", "Koutei Penguin No. 2"), trocados ("Tenma
    Shot" em ペガサスショット, "Pegasus Shot" em トライペガサス), com erro ("Dobugiri", "Super Scan OF") e
    abreviados ("Bunshin D. Zone"). As entradas se chamam `mbv_c<nº da técnica>` (409 de 411) e `tcv_c001`–`022`,
    agora no `HASHED_NAMES`. Todas as 354 técnicas com nome e as 22 táticas redesenhadas como imagem inteira
    (`translations/pt-BR/images/pic3d/script/`), sobre o original (quadro e paleta do japonês): a fonte Adwaita
    Sans Black (SIL OFL), branco com cinza na borda e contorno preto de 2 px nas técnicas; nas táticas, o degradê
    de 6 faixas do original e contorno branco. O nome que não cabe no quadro é estreitado (o mais apertado, 66 %).
    228 e 349 não têm nome (nem no original). Só no `check`;
  - [x] as outras imagens do `mbv_c` (v1.29): os avisos da jogada しっぱい!!/パワーダウン!/チェイン!!/ブロック!! = "Falhou!!",
    "Perdeu força!", "Em cadeia!!" (como "chute em cadeia"), "Bloqueio!!" (1–4 e 10), e os 39 nomes de escolas e
    lugares 901–939, que o CyberLife tinha em inglês e às vezes errado ("Wild", "Brainwashing" em 御影専農中, "Otaku",
    "Farm", "Fauxshore"; 秘密の倉庫 nem tinha mudado). Os nomes seguem o texto: os times pela regra dos nomes de time
    (Selvagem, Mikage Sennou, Shuuyou Meito, Kidokawa Seishuu, Zeus…), e os lugares como no `ClearCondition`, no
    `BinderData_AREA` e no diálogo (帝国学園 = Instituto Imperial, 真・帝国学園 = Novo Instituto Imperial, 河川敷 =
    Beira do rio, 商店街空き地 = Terreno do bairro de lojas, シカ公園 = Parque dos Cervos, 星の使徒グラウンド = Campo do
    Instituto Alien, 樹海 = Floresta do Fuji, 裏山 = Colina Oculta, ナニワ地下修練場 = Subterrâneo de Naniwa, ヤマネコ =
    Estádio Lince como a Ilha Lince, ガルシルド邸 = Mansão Garshield, 伝説の地 = Terra lendária…). Redesenhados como
    imagem inteira em Adwaita Sans Black, com o degradê da paleta de cada um (de cima para baixo) e contorno preto de
    2 px, no quadro de 160×32; o mais estreitado, "Campo do Instituto Alien", a 66 %. Ficaram como estão o × (0), os
    selos 改/真/V2/V3/G1–G5 (50–58, que são os níveis das técnicas) e o `28c062b9` (a tática "Ghost Lock", já igual à
    lista). Só no `check`;
- [x] Tutorial das ligações (v1.8, `MTSPi`, 8 páginas de 8 bpp e 3 botões): as páginas do Superlink 2→3
  (`WPD_W00`–`W03`) e do Link Premium Ogre (`W04`–`W07`), em que o CyberLife só tinha trocado o botão. Os
  rótulos "Outro/Este console DS", as caixas de explicação, a tela de título do outro jogo (Conectar, Partida,
  Procurar, Entrar, Montar time, Nome/emblema), "Time de rede (16)" e a lista do que se recebe, e os botões
  Avançar, Iniciar, Sair e Parar. Ficaram de fora o selo もどる minúsculo da tela de título falsa (2 px de letra)
  e os logotipos dos jogos.
- [x] Títulos do jogador (v1.8, `logic/rpgtitle.STR`, 40), do japonês: o CyberLife tinha posto um inglês com
  erros ("Penguin Process" por 皇帝ペンギン, "Body Continues" por ガチムチボディ). イレブン → "Onze", como em "Super
  Onze". Texto comum (o cartão do Passing o mostra assim), até a largura do título original mais largo.
- [x] Menus do time (v1.9), do japonês: Amigos (`pic3d/menu_minna`: faixas Amigos/Ordem, X Dados, a lista de
  ordenação com os status do glossário — Nome, Apelido, Nível, Chute, Físico, Controle, Defesa, Velocidade,
  Resistência, Coragem —, Trocar, OK, Menu, Fim/Sair/Parar, Sim/Não, B Amigos e a janela "Número da camisa"),
  Equipamento (`menu_equip`: Equipamento, Mudar, OK, Fim, Sair, X Trocar, X Dados, Chuteira/Acessório/Luvas
  nas janelas e nas abas, de `FONT8`, e "pág") e Formação (`menu_hensei`: Time, Amigos, "pág", Montar time -
  História / Rede 1–3 -, Trocar, OK, Copiar, Abrir, Sim/Não). 30 imagens. As edições saem de um gerador que
  acha as cores do texto original (corpo e contorno) e, nos quadros escuros com a bola desenhada atrás,
  apaga por tinta em vez de por coluna.
- [x] Menus em texto do time e do campo (v1.10, overlays), do japonês: o menu de campo do `ov000` (Menu,
  Amigos, Mochila, Formação, Dados, Sistema, Salvar e os submenus: Ordenar/Todos/Equipar/Técnicas,
  Itens/Equipar/Técnicas, História/Batalha/Rede 1–3, Blog/Escalação/Fichário/Fichário técn./Celular/
  Uniformes/Resultados, Recordes/Ajuda/Opções, Time, Membros/Grupo/Time/Reserva), o cartão da tela de cima
  (Nível do time, Amigos, "Tít.", Garra, Amizade); o menu Y dos Amigos (`ov044`: Ordenar, Camisa, Dispensar,
  Equipar, Técnicas, Itens), a ordenação (Nome, Apelido, Nível, Atributos e os sete status) e as janelas
  ("Dispensar %s?", "Precisamos de %s!", que era "power ofEndo is ok.", "Não dá para dispensar mais."); os
  comandos da partida (`ov057`: Defesa, Vamos!, Craque, Equipar, Itens, Técnicas, Táticas, Formação); a
  mochila (`ov059`: Largar, Descartar?, as mensagens de GP/TP), o aprender técnicas (`ov063`: Aprender, Auto,
  Nova técnica e as mensagens) e o "Tirar equip." do `ov056`. 110 strings. O `text.py` passou a tratar as
  listas do `ov000` (um ponteiro, várias strings; ver as regras técnicas).
- [x] Scout, fichário e mapa de contatos em texto (v1.11, overlays), do japonês: a ficha do jogador no fichário
  (`ov108`: como se recruta — Contatos, Contratar, Especial, Bloqueado, História, Máquina, Celular, Wi-Fi, DS
  sem fio, Scout Premium, Após minibatalha, Spark/Bomber —, onde — Tóq. N/S, Hocaido, Kyoto, Fuji, B. de lojas,
  Aeroporto, as áreas de Liocott, Centro de Liocott, as ilhas, Mt. Magnitude — e a cor da moeda da máquina:
  Verm., Azul, Amarela; "Recrute para ver os dados!"), a busca do scout (`ov051`: Por condição, Por nome, Local,
  Posição, Atrib., Elem., Esperto, Rápido, Resistente, Habilidoso, as posições, Nenhum), o resultado (`ov020`,
  `ov021`, `ov050`: Contratar, Buscar outro, Mesma/Mudar condição, Amizade) e as mensagens do mapa de contatos
  (`ov046`: Recrutável, Já está no time, Baixado por Wi-Fi, Ponto inicial, Liberado!, Bloq. história/scout).
  97 strings. ひきぬき → Contratar, ガチャ → Máquina, 人脈 → Contatos (o diálogo diz "mapa de contatos").
- [x] Mensagens dos baús e das portas (v1.12, `ov131`), do japonês: "Você não tem a chave desta porta.", "O
  baú estava vazio.", "Parece que uma porta se abriu.", o que o baú dá (item, " (caderno)" depois do nome da
  técnica, Carta de formação, Carta batalha, Garra +N, Amizade +N, e "Você ganhou!"), a perda de pontos
  ("Garra: N pontos", "Amizade: N pontos", "Você perdeu!"), "<nome> vai sair do time." e "Fichário de
  jogadores completo!". O `ov131` monta essas mensagens em pedaços num script de evento e as mostra na caixa
  de diálogo: texto comum, com quebra automática, e as leituras do furigana em strings à parte (marcadas com
  `""`; sem os `%1F` no texto ninguém as usa). Ficaram como estão "Error", "Passing", "Downloaded Team" e
  "Cancel" (はいし), de contexto desconhecido.
- [x] Torneios, recordes e mensagens em pares (v1.13), do japonês: o torneio (`ov022`: Rodada 1/2!, Rodada 1/2
  OK!, Rumo à final!, as janelas de sair, salvar e desistir, "Que pena! Eliminado!", os prêmios Exp./Garra/
  Amizade/Nada; `ov098`: a chave atual ou nova), os nomes das copas (`TournamentName01`–`16.dat`, 48: "Copa
  Raimon Town", "Copa Fire Tornado"... O jogo escreve o nome e depois "カップ"; o "Copa" foi para o começo do
  nome e o "カップ" do `ov022`/`ov072` virou um espaço. Os nomes seguem a regra das técnicas: o CyberLife tinha
  "Tornado Fire", "Splash Rose", "Mahou", "Soul" e "Epsilon" para オメガ), os recordes (`ov031`: Tempo, Artilh.,
  Mais jogos, Minibatalhas, Jogos nas rotas, Batalhas ganhas, Recrutados, Amigos agora, Fichário, Uniformes,
  etc.), o "Usar o time do modo história?" do `ov042`, a loja de equipamento (`ov062`: Equipar já?, Equipar
  outro?, Faltam pontos, "%s equipou %s", "Não dá para levar mais."), a garra que falta (`ov065`), o ensino de
  técnicas (`ov068`) e o fim da partida (`ov083`: Salvar e sair?, Sair sem salvar?). 60 strings e 48 nomes.
- [x] Imagens dos recordes (v1.18, `pic3d/menu_ranking`), que o CyberLife deixou em inglês: a faixa "Registros de
  jogo" (プレイのきろく, "Records of play"), os rankings "Artilheiros" e "Mais jogos" (得点/出場回数ランキング, "Best
  Kickers", "Most Participation", como no `ov031`) e os botões B "Fim" (おわる) e "Sair" (もどる; "Voltar" não
  cabe nos 26 px). "Ranking" ficou. Vistos no jogo (menu → Sistema → Recordes → A).
- [x] O quadro da tela de cima do ranking (v1.18, `pic2d/menu/SMStat.SPF_:MSUP_W01`), em inglês do CyberLife
  ("Ranking / From football battles and matches"): "Ranking" e "Das minibatalhas e dos jogos" (※ミニバトル・しあい
  から集計). Visto no jogo. No mesmo arquivo ficam em inglês os selos "MAX Ability", "Ability+Boost" e
  "Ability+Boost MAX" (`MSUP_F13`, のうりょくMAX/＋α).
- [x] Status nas mensagens dos treinos e os tempos da partida (v1.14). As mensagens com nome de status vão pelo
  leitor de furigana (em pares), e os nomes entram por `%s` (ou colados) vindos de vagas de 7 bytes num literal
  pool, que não podem mudar de lugar: em pares cabem 3 letras. Ficaram siglas: CHU, FIS (sem o "Í" maiúsculo,
  que a fonte não tem), CON, DEF, VEL, RES, COR. O `ov064` ("%s: %s +%s!" e "%s: %s no máximo!"), o resultado
  do treino do `ov096` (o nome e " subiu!", ou "Exp. subiu" e "!"/" muito!", na ordem que o código cola) e a
  tabela do "Time: %s +" do `ov109`. Os tempos (`ov001`, rótulos comuns de 24 px): 1T, 2T, 1P, 2P (º não
  existe na fonte). 30 strings.
- [x] Os outros textos que o CyberLife deixou em inglês nos overlays (v1.23), pelo código de cada um: as
  descrições dos treinos (`ov045`, `func_ov045_0211b2b0`: duas linhas por treino, texto comum em `FONT8` numa tela
  de 128 px; o `check` mede com a `FONT8`, `FONT8_LABELS`); o título da lista de técnicas (`ov070`,
  `func_ov070_0211c228`: `sprintf("%s%s")` do tipo e da ordem, texto comum numa tela de 128 px: Chute, Ataque,
  Defesa, Goleiro, Habil. + " (TP)", " (nome)", " (elemento)"; o "（ＴＰ順）" tem um kanji só e entrou por
  `SHORT_STRINGS`); os rótulos de status do `ov109` e do `ov110` (`FONT12`, texto comum, `MENUS`); "Mestre" no
  cartão (`ov000:0x19374`, que troca "Nível do time NN" a partir do nível 60). No `ov131`, "Passing" e "Download de
  time" são o nome da sessão sem fio (`func_02046508` copia 16 bytes, nada os desenha), e "Error" (o valor
  comparado quando não há senha, como o "トンコツ") e "Cancel" (はいし, um campo de comando de script que o `ov000`
  compara) ficam como o CyberLife os deixou: não aparecem.
- [x] Status dos Amigos na tela de cima (v1.18, `pic2d/menu/msup_bg02.pac_`): o CyberLife tinha "Corpo" no lugar de
  "Físico" (ボディ). Os oito rótulos refeitos sobre o original: Chute, Físico, Controle, Defesa, Veloc., Resist.,
  Coragem, Experiência ("Velocidade" e "Resistência" inteiras encostavam nos valores, que podem ter três
  algarismos). Visto no jogo (menu → Amigos).
- [x] A frase da tela de uniformes, em inglês do CyberLife: "Choose a strip." (`pic2d/menu/msup_bg05.pac_`).
  Refeita sobre o original (ユニフォームせんたく): "Escolha o uniforme", na cor 6, sem sombra, centrada na faixa
  (v1.21). Vista no jogo (menu → Dados → Uniformes).
- [x] O resto da tela de uniformes (`pic3d/uniform`, dez imagens que o CyberLife pôs em inglês), refeito sobre os
  originais: "O uniforme vale na conexão e nas rotas de partida." (`FONT8`), "Este uniforme está bom?", o
  "Uniformes" da lista, os botões "Escolher" (けってい; "Confirmar" não cabe) e "Sair" (もどる; "Voltar" só cabe
  espremido), "Exibir" (ひょうじ), "Você"/"Rival" (自分/相手) e "Sim"/"Não" (v1.21). Visto no jogo: a
  frase, a lista, os botões e o "Exibir". O save do teste não tem uniforme na lista, então a confirmação, o
  Sim/Não e o Você/Rival ficam só na prévia.
- [x] Fichário, tela de cima (`pic2d/menu/SMBinder1`/`2`, 12 imagens; v1.21): "Fichário de jogadores"
  (選手バインダー, nas duas faixas), os grupos nos botões e nas linhas da contagem (Rivais, Times do FF, Times do
  Japão, Academia Alius, Times diversos, Times do FFI 1/2; sem o 人, como o CyberLife) e os rótulos do painel em
  `FONT8` (Como recrutar, Onde achar, Máquina, Moeda, Tipo). O logo e o M/F do CyberLife ficaram. Visto no jogo:
  o título, o botão e a linha "Rivais" e o painel; os outros grupos só na prévia.
- [x] Fichário, tela de baixo (`pic3d/binder`, 16 imagens; v1.21): os grupos (normais e apagados), os
  lugares (Tóquio Norte… Fuji; Área de entrada, Área do Japão…; Ilha Hidra… Monte Magnitude, Outros: os nomes dos
  textos e do `ov108`), os times com os nomes da `BinderData_O` (Sobrenatural, Robôs de Guarda, Cav. da Rainha…),
  "Por nome"/"Por área" e os botões OK/Sair, Sair/Câm. e Y Mudar (きりかえ; o CyberLife tinha posto "OK").
  O "ページ" do CyberLife ("P") ficou. Visto no jogo: os grupos, a busca, "Tóquio Norte" e Sair/Câm.; os outros
  lugares, os times e o "Mudar" só na prévia.
- [x] A busca por nome do fichário travava com o mod (CyberLife: "ROM HANG !", também no console). A causa é o
  `logic/usearch.dat`, a tabela da busca, onde o CyberLife pôs os nomes em romaji: o `ov131` arquiva cada nome no
  kana com que ele começa (`func_ov131_0213c994`) e, para encher a lista, tenta um kana depois do outro até achar um
  com nome (`func_ov131_0213d864`), sem fim. O port (`hle.cpp`, `name_initial`) dá a um nome que começa com letra
  latina o kana da letra: as 26 letras em ordem pelas dez linhas, A–B, C–E, F–G, H–I, J–K, L–M, N–O, P–R, S–X e
  Y–Z. As imagens da busca seguem isso (v1.22): os botões das linhas, a barra de abas (A C F H J L N P S Y), a
  faixa de letras de cada linha e as letras destacadas (`CHDN_B01`, `W01`, `W02`, `W04`–`W07`). Visto no jogo: os
  botões, a lista (1/173 páginas, "Heiki" em H–I), a barra e a faixa S T U V W do "Mudar".
- [x] Dentro de cada letra a lista da busca por nome seguia a ordem do `usearch.dat`, a dos kana originais. O
  arquivo não pode mudar de ordem: `func_0207371c` (estatísticas 0x19/0x1a do `func_0204f888`) conta as flags de
  jogador obtido pela posição de cada registro. O port (`hle.cpp`, `name_list`) põe a lista em ordem alfabética
  depois que o jogo a enche (`func_ov131_0213d864`), só quando todos os nomes dela começam com letra latina. Visto
  no jogo: os 144 nomes do H em ordem (Hachisuga, Hada, Haduki…) e o "Heiki" na página 36; sem mod a busca segue
  igual (1/180 páginas).
- [x] Os nomes das áreas na barra da lista do fichário ("North Tokyo"): `logic/BinderData_AREA.dat` entrou nas
  tabelas do `text.py` (36 lugares; v1.22), com os nomes dos botões (Tóquio Norte, Área de entrada, Ilha Hidra,
  Monte Magnitude…; 対象外, sem uso, "Nenhuma"). Visto no jogo: "Tóquio Norte".
- [x] Abertura (`movie/txt/op00f.dat`): a letra da música, 22 legendas (v1.15). Antes ela aparecia em japonês, com
  os kanji como "?" (a fonte do CyberLife não os tem).
- [x] As outras legendas dos vídeos (`movie/txt`) em japonês (v1.18): 9, em 8 cenas (`a3m02a`, `a3m03a`, `a3m09a`,
  `a3m24a`, `a3m35a`, `a3m38a`, `a3m84a`, `a3m85a`). O CyberLife juntou e reescreveu frases nessas cenas, então
  cada uma foi traduzida para fechar com as vizinhas dele ("Vai começar a" / "cerimônia de abertura" / "do Futebol
  Fronteira Internacional!"). O "Equipe Ogro!" do `a3m84a` virou "Time Ogre!", como no glossário. Não vistas no
  jogo (as cenas são da história; a galeria do save do teste não as libera)
- [x] Aviso de ficção de um jogo novo ("この作品はフィクションです…"): são as imagens `pic3d/script/atdn_02.pac_` ("Este
  jogo é uma obra fictícia…") e `mpd_m00.pac_` ("Os treinamentos e as técnicas especiais…"), que o CyberLife já
  tinha traduzido. Visto no jogo (2026-11-04, sessão sem janela com um save novo); o item estava errado

### Fase 3: fonte mais legível

Trocar o desenho das letras por um mais limpo e menos pixelado. Vem antes das fases de volume porque todo o
encaixe do texto (quebra das linhas em ~226 px, espaçadores dos objetivos, larguras em px das tabelas e dos
overlays, abreviações) depende da largura de cada letra. **Regra da fase: as métricas não mudam** (no JSON das
fontes, `cell`, `baseline` e, em cada glifo, `left`, `width` e `advance`); muda só o desenho. Assim nenhuma fala já
traduzida precisa ser refeita.

- [x] Congelar as métricas (2026-11-04): `font.py freeze translations/pt-BR` grava o
  `font/metrics.lock` (célula, baseline, altura da linha e `left`/`width`/`advance` de cada um dos 1.605 códigos
  das três fontes), e o `font.py check`, o `translate.py check`/`build` (passo "fonts") e um teste
  (`tools/tests/test_font.py`, sem ROM) recusam uma fonte com métrica diferente. Letra nova passa (é só congelar
  de novo). Testado: avançar o "A" da `FONT12` 2 px já faz falas da história passarem de 3 linhas na caixa
- [x] O jogo aceita 2 bpp? (2026-11-04) **Não na `FONT12`, `FONT8` e `RUBI8`.** A fábrica `func_02029a24` cria as
  quatro fontes: as três primeiras com a classe base (vtable 0x0208FFEC) e a `FONT12T` com a subclasse
  (0x02091290). Toda letra passa pela vtable +0x10/+0x14/+0x18/+0x1C da fonte (4 bpp em tiles, 4 bpp linear,
  8 bpp em tiles, 8 bpp linear). Na classe base as quatro leem **1 bit por pixel** e pintam uma cor só
  (`func_02042b4c` etc.): uma fonte de 2 bpp ali sairia embaralhada. Na subclasse (`func_0206ba24` etc.) o valor
  1 é a cor do texto e o 2 e o 3 são as cores dos bytes +0x1C/+0x1D do objeto (contorno e sombra que quem chama
  escolhe), não tons de cinza. Então, no 1×, cinzas para suavizar só com mudança no port, e mesmo assim cada tela
  precisaria de cores intermediárias livres na paleta de 16: o ganho de verdade fica com a fonte HD (abaixo)
- [x] **Fonte HD pelo port** (2026-11-04, `runtime/src/text_hd.cpp`; formato em [`MODS.pt-BR.md`](MODS.pt-BR.md),
  "Texto em HD"). Com o 3D acima de 1× e a Atkinson escolhida em Configurações → Mods → CyberLifePlus → Fonte do texto
  (padrão: a fonte pixelada do jogo), as letras são desenhadas de novo na resolução alta com a **Atkinson Hyperlegible** (OFL, em `translations/pt-BR/hd/`, escolhida comparando
  com Rubik, Fira Sans, Noto Sans e Nunito). Como funciona: hooks nas oito funções de desenho das fontes (as duas
  classes) e no `NNS_G2dCharCanvasDrawChar` marcam cada pixel da caixa da letra (qual letra, qual pixel dela); as
  marcas seguem as cópias (DMA, `MIi_CpuCopy*`, `memcpy`) até a VRAM e somem nas limpezas; a composição 2D (BG e
  sprites, na imagem grande) e a leitura de texturas do 3D (os menus do campo são texturas de 4 bpp) trocam cada
  pixel marcado pela letra vetorial, encaixada na altura e no centro da tinta original. Métricas intocadas: o texto
  fica no mesmo lugar. Visto no jogo, em 3×, 4× e 8×: diálogo, objetivo, cartão da tela de cima, card do save,
  menu de campo (3D), tela de nome, "Garra/Amizade". Custo medido em 4×: 6,44 → 6,61 ms por quadro
- [x] A fonte como opção do mod (2026-11-05): Configurações → **Mods** (launcher e menu de pausa) lista os mods com
  opções (`settings.json`) e abre o submenu de cada um. Na aba Mods do launcher, "Configurar" na linha do mod leva ao
  submenu (os dois só com o mod ligado). O CyberLifePlus tem "Fonte do texto (HD)": Padrão (a fonte pixelada do jogo)
  ou Atkinson Hyperlegible; no menu de pausa a troca vale na hora. A escolha fica no
  `[mod_settings]` do `boej.ini`, pelo nome do mod. Saiu a caixa "Texto em HD" do Vídeo
- [ ] Ver em HD os outros caminhos: o `NNS_G2dCharCanvasDrawChar` (o hook existe, mas nenhuma tela vista o usou), a
  subclasse da `FONT12T` (idem; o contorno HD é a letra crescida 1 px), as legendas dos vídeos, as descrições em
  pares, o fichário e as telas de comunicação
- [ ] Texto em HD com o 3D em 1×: hoje a imagem grande só existe com o 3D acima de 1×. Uma escala própria do 2D
  (`[video] text_scale`?) deixaria o texto nítido sem pagar o 3D em alta
- [ ] Bordas suaves: cada amostra da letra HD é tinta ou não (em 3× já fica liso); misturar as cores na borda
  pela cobertura da TrueType, onde o efeito da camada deixar
- [ ] Savestate: as marcas não vão no estado; depois de carregar, o texto que já estava na tela fica nativo até o
  jogo desenhar de novo (uma caixa nova, outro menu)
- [ ] Opcional (o HD cobre o caso que importa): redesenhar a `FONT12` na mesma grade em 1 bpp, para quem joga em 1×
- [ ] Idiomas novos (`translate.py new`): sugerir a mesma `hd_fonts` do PT-BR

### Fase 4: conteúdo opcional (cerca de 4.200 únicos, 101 mil caracteres)

- [x] Subeventos 3300 (v1.20): os 7.631 lugares, 2.462 textos únicos (422 eventos de recrutamento). A
  estrutura comum dos telefonemas ("Alô, alô! Ah, é o Super Onze!", "%s se uniu à equipe!", as dicas de lugar,
  que o CyberLife tinha deixado em inglês: "%s disse que está\nem algum lugar\nda Ilha Tartaruga!") cobre 4.425
  lugares com 115 textos; o resto são as falas de cada jogador ao ser recrutado (disputa, batalha de futebol,
  número mínimo de jogadores, garota no grupo). Lugares como nas falas já feitas (Ilha Tartaruga/Condor/Pavão/
  Hidra/Lince, Área italiana, bairro de lojas, Associação de Futebol, Tóquio Norte/Sul, G-Mart, loja de técnicas);
  ビッグな波 = grande onda (Grandes Ondas), 天空の使徒 = Mensageiros do Céu, 魔界 = inferno, オーガ = Ogro, as
  falas em inglês dos americanos e do time de Surfe em inglês mesmo ("Ready, go!", "You lose!"). Não vistos no jogo
- [x] Scout e rotas de batalha, 3611/3613/3618 (v1.18): 1.326 lugares em japonês (269 textos únicos: os NPCs das
  escolas e cidades, as dicas do Scout Premium, os torneios, as rotas extra e premium, a máquina das rotas extras, o
  G-Hunter Hiro, os cervos de Nara), 204 que o CyberLife deixou em inglês (a máquina de contratação, os convites para
  as rotas e torneios, Chaos/Prominence/Diamond Dust) e 1 que só existia na base. 超次元トーナメント = Torneio
  Especial, エクストラ対戦ルート = rota extra de jogos, プレミアム対戦ルート = rota premium, 対戦トーナメント = modo
  torneio, エキシビション対戦ルート = rota de exibição, イナズマ２ = IE2; nas dicas de scout, os nomes das tabelas
  (Rinka, IQ, IC, Geibo, Daikko, Zagomel, Nyuui). Não vistos no jogo
- [x] NPCs das cidades, 36xx (1.343): feitos o 3610 e o 3615 (v1.18: a Raimon, a cidade de Inazuma e as escolas
  do Japão; 202 textos únicos em 480 lugares, mais 46 que o CyberLife deixou em inglês: a máquina de contratação e
  os convites das escolas para o jogo extra) e o 3617 (v1.18: as crianças, os idosos, os lojistas, os médicos e
  os policiais das cidades; 433 únicos em 654 lugares, mais 7 do CyberLife em inglês nas lojas), o 3616 (v1.18:
  os NPCs de Liocott e das cidades do Japão, os gatos, os cachorros e os coelhos, o Pyonta e o dono; 624 únicos em
  1.030 lugares, mais 1 em inglês) e o 3620 (17 mensagens). O `extract` não acha mais falas em japonês nos 36xx;
  o levantamento ainda conta 996 caracteres que não são falas que o `text.py` leia
  Nas dicas do Scout Premium, os nomes da lista de jogadores (Lika, Shimizu, Tsugunaga, Sugaya, Natsuyaki,
  Susumu, Saiji); 2→3 escrito "2-3" (Scout Premium 2-3, Itens Premium 2-3)
- [x] Eventos extras 3250/3251 (v1.18): o passado do Fideo na Itália (com a Rushe) e o do Rococó (com o Levin
  Murdoch e o mestre), 170 falas em japonês e 3 do CyberLife que o `check` não aceitava (uma com o "Í" quebrado).
  Nomes como nas falas da história (Rushe, Blasi, Levin Murdoch, Rococó, Satoru); a narração, o locutor e as
  mensagens de caderno e de 11 jogadores reaproveitam a tradução das mesmas frases da história. Não vistos no jogo
- [x] Blog (v1.18, `blogpost.dat`/`blogres.dat`): 30 títulos, 30 posts e 30 comentários, além dos 15 do CyberLife
  (exportados para `blogpost.json`/`blogres.json`). O `text.py` ganhou o conversor (tabelas de registros em
  `script/`, formato `BLOG`); ver as regras técnicas.
- [x] Os 10 posts automáticos do blog (v1.24): recrutado pelo scout ou por contratação, quem entrou ou saiu do
  time, downloads de jogador e de item (título e texto, 20 lugares). O `func_ov018_0211b288` troca o `%s` pelo nome
  completo (`unitbase.dat` +0x00) e o segundo pelo nome das listas (+0x1C; nos downloads de item, o nome do item
  duas vezes), copiados como estão; por isso o `BLOG` grava o `%s` em ASCII (ver as regras técnicas). O nome fica
  numa linha só dele: até 27 letras em meia largura, uns 150 px.
- [x] Imagens do blog (v1.21): o cabeçalho em inglês do CyberLife e os rótulos em japonês. O título
  サッカーブログ ("Football Blog") virou "Futblog", o nome que o CyberLife deu ao blog nos posts e na história, com as
  letras do próprio CyberLife (`stamps/blog-title.png`, pela edição nova `draw`) nas cores do original; os balões
  (`BLUP_W00`) "As notícias da / Inazuma Japan para / todos vocês! / Confira sempre!"; a aba コメント, que o
  CyberLife chamou de "Story", "Comentários" (`FONT8`, a aba alargada); トピックス "Tópicos"; os botões
  まえへ/つぎへ/とじる "Ant."/"Próx."/"Sair", normais e apertados. Vistos no jogo (menu → Dados → Blog).

### Fase 5: volume (cerca de 6.500 únicos, 117 mil caracteres)

- [x] Falas dos jogadores nas partidas, 3700 (v1.20): os 19.797 lugares, 4.167 textos únicos, em 826
  eventos (um por jogador, com as mesmas 24 situações: gol a favor, gol contra, gol contra de cada lado, chute
  defendido, intervalo na frente/empatado/atrás, fim, pênaltis). Cada time com o seu jeito de falar: os tiques
  viraram equivalentes ("sô", "uai", "tchê", "oxe", "aru", "po~", "croac", "uga", "Kukuku"), o inglês dos
  americanos e dos surfistas ficou em inglês ("Oh my God!", "Ready, go!"), os robôs em maiúsculas e os provérbios
  do Reize como provérbios. Nomes como no diálogo (Endo, Satoru para quem o chama pelo nome, Kido, Goenji,
  Tsunami, Fubuki, Lendários Super Onze, Academia Alius, pedra Alius, Anjos Caídos). Não vistos no jogo
- [x] Perfis dos jogadores, `unitbase.STR` (v1.20): os 2.374 lugares (2.315 textos), em duas etapas
  (registros 1–860 e 861–2.374): a Raimon, a Imperial e os times do Futebol Frontier, a Zeus, o bairro, as
  escolas do Japão, a Academia Alius, a Floresta, a Novo Imperial, a Hakuren, Kyoto, Osaka, Okinawa, os times do
  FFI (Austrália, Catar, Coreia, Inglaterra, Itália, Argentina, EUA, Brasil, Time Garshield, Cotarl, França,
  Espanha, Alemanha, África do Sul), o Ogro, os Mensageiros do Céu, o Exército Infernal Z e os genéricos. Em
  pares: até ~60 letras em 2 linhas (cada letra conta 2 bytes, o acento leva a seguinte, 127 com o NUL); sem
  "º" e "Í", que a fonte não tem. Nomes como no diálogo (Endo, Kido, Ichinose, Burn, Diamond Dust, Prominence,
  pedra Alius, Garshield, Rococó). O mesmo japonês, o mesmo texto. Visto no jogo o do Endo e o do Someoka

### Fase 6: conferir no jogo

- [ ] As imagens da v1.31 no jogo: nomes dos times na partida (placar, escalação, "Formação"), campos, botões do
  menu do título, títulos dos capítulos, tabelas e chaves do torneio, "A seguir..." e "Pegue a caneta!"
- [ ] As telas do tutorial da v1.32 (`pic3d/script/tt*`, 86) no jogo

- [x] Galeria de vídeos: título nº 1 e o mais largo vistos no jogo (v1.4)
- [x] Abertura (v1.15): as 22 legendas vistas no jogo, centradas, com acentos; a mais larga (238 px) inteira
- [x] Descrição de técnica vista no jogo (v1.5): em pares, sem pixel entre as letras, com acento (menu →
  Bag → Técnicas, sessão `bug4` no quadro 44000)
- [ ] Descrições de itens e táticas no jogo (mesma janela e mesmo leitor das técnicas; a bolsa da sessão de teste
  está vazia) e os nomes dos itens (em texto comum, como o CyberLife os deixou)
- [ ] Fichário de técnicas (`ov112`, `sp_binder`) e condições das rotas de batalha (`ov104`): o código usa o
  leitor de furigana (por isso em pares), mas as telas não foram vistas
- [ ] Os outros 217 objetivos (só simulados; oito desenhados no jogo)
- [ ] Os outros 57 títulos da galeria (bloqueados no save de teste)
- [ ] Mensagens do menu de slots (v1.7): só na prévia. Estragar as duas cópias de um slot numa cópia do save
  (bytes 0x200 e 0x8200) só faz o slot aparecer vazio, sem aviso; falta saber o que o jogo confere para
  mostrar o `ATDN_BG00`/`01`. As de falha ao carregar/salvar dependem de erro na mídia (forçar no HLE do save?).
- [ ] Coleção (v1.7): só na prévia. No save do teste ela aparece como "???" e não abre.
- [x] Menu "Conectar" (v1.7): visto no jogo o menu principal, o submenu Download e a janela "Esta função
  ainda não está liberada" (em Superlink 2→3). Não vistos: os botões premium, Segredo e as outras três janelas.
- [x] Telas de comunicação (v1.8): vistas no jogo a tela de partida, Procurar rival (os três "Jogar com o
  time de rede"), Montar time (Time de rede 1–3), o submenu Download e as faixas de cima "Partida" e "Baixar
  via Wi-Fi". Não vistos: Nível do time, Time A/B, os selos, Você/Rival/Mestre e as janelas Sim/Não
  (precisam de outro DS), e as cópias nos outros arquivos.
- [x] Menus do time (v1.9): vistos no jogo a tela dos Amigos (faixa Amigos, X Dados, Trocar, Menu, Fim, OK,
  Sair), a ordenação (faixa Ordem/Nome, B Amigos). Não vistos: Equipamento, as telas da Formação (o save do
  teste abre só o submenu), Copiar/Abrir e as janelas Sim/Não e "Número da camisa". O perfil do Kageto aparece
  como "?から?まれた??の???" (kanji fora da fonte): é o `unitbase.STR` sem tradução (fase 5).
- [x] Menus em texto (v1.10): vistos no jogo o menu de campo e o submenu da Formação, o cartão da tela de cima
  ("Título" não cabe na aba: "Tít."; Garra e Amizade embaixo), o menu Y e a ordenação dos Amigos com a lista de
  atributos, e a janela "Precisamos de Endo!" (em pares). "Dispensar" está apagado no save do teste. Não vistos:
  os comandos da partida, a mochila, o aprender técnicas e as outras janelas.
- [ ] Tutorial das ligações (v1.8): só na prévia. No save do teste o Superlink 2→3 e o Link Premium Ogre
  estão bloqueados ("Esta função ainda não está liberada").
- [ ] Títulos do jogador (v1.8): vistos no cartão do Passing ("Onze rival"). Quem lê a tabela é o `ov000`,
  carregado sempre; falta ver se aparecem em outra tela (menu de status?) e se lá o texto comum funciona.
- [x] Cartão de perfil do Passing (v1.8): visto no jogo (Desafio Passing → Configurar). As janelas do `MTSWis`,
  `MTSWip`/`MPSWip` e `WC_MSG` não (precisam do Spark/Bomber ou de outro DS).
- [x] Desafio Passing (v1.8): vistos no jogo o menu, os quatro desafios, a tela Configurar e a janela Sim/Não
  de "Baixar dados de time". Não vistos: as janelas de aviso, Registros/Torneio e as instruções do `SRD_O60`.
- [x] Aviso do Passing (v1.8): visto no jogo (Conectar → Desafio Passing → A). Os painéis de download não:
  não aparecem nem no submenu Download nem em "Baixar dados de time"; devem vir depois de um download.
- [x] Fichário (v1.11): vista no jogo a ficha do Iinoya (Contatos, Tóq. N, "Recrute para ver os dados!"). Os
  valores vão em texto comum numa fonte menor que a de 12 px, centralizados num campo de ~88 px. Não vistos: os
  outros métodos e lugares (o save do teste só tem o Iinoya), a busca e o resultado do scout e o mapa de
  contatos (ainda bloqueados nesse save: os "????" do submenu Dados).
- [x] Recordes (v1.13): vistos no jogo (menu → Sistema → Recordes). No original os rótulos têm duas linhas
  ("ミニバトル" / "　対戦回数"), mas em texto comum o jogo para no `\n` (testado, também com o espaço de largura
  cheia na frente): ficaram numa linha só, como o CyberLife fez. Não vistos: o torneio, as copas, a loja e o
  ensino de técnicas.
- [ ] Status nos treinos e tempos da partida (v1.14): só no `check`. Ver no jogo um treino (o resultado do
  `ov096`, a mensagem do `ov064`) e uma partida (os tempos do `ov001`: se não aparecerem, o desenho é o leitor de
  furigana e eles vão em pares).
- [ ] Mensagens dos baús e das portas (v1.12): só no `check`. Os baús ficam nos objetos de cada mapa (o
  `treasurebox.dat` só diz o item e a quantidade, em registros de 16 bytes); falta achar um perto do save do
  teste. Conferir que o texto comum aparece inteiro e que as leituras que sobraram não aparecem.
- [ ] Mensagens dos overlays: a primeira vista no jogo foi a "Precisamos de Endo!" do `ov044` (v1.10), em pares
  como as da galeria. A formação do save de teste não deixou provocar os avisos do `ov057`.
- [ ] Rótulos de quem fala nas partidas 34010007 e 34010022 (`mch.pkb`)
- [ ] Posts automáticos do blog (v1.24): só no `check` e nos bytes gerados (`%s` = `25 73`). Ver no jogo depois de
  recrutar alguém pelo scout: o nome em meia largura passa pelo gancho `ruby_parse` (v1.23), ainda não visto
- [ ] Imagens da partida no `common.pkb` (v1.25): só "Técnica" visto no jogo (disputa numa batalha de campo do save
  de teste). As faixas de fim de tempo, os balões dos jogadores, Rever, Garra e as abas do `mln_p02` só no `check`
- [ ] Partida (v1.28): vistos no jogo os botões "Dodge"/"Charge" e "Tempo limite" na disputa (batalha de campo do
  save de teste). Não vistos: os rótulos de técnica e de tática (com marca e os longos, sobre as listras), as
  faixas de instrução, "Impedimento"/"Falta" e os letreiros de resultado (a batalha precisa terminar)
- [ ] Avisos da jogada e nomes de lugares do `mbv_c` (v1.29): só no `check`. Ver no jogo um aviso numa disputa e o
  nome de um lugar
- [ ] Nomes das técnicas e táticas nas animações (v1.27): só no `check`. Ver no jogo uma técnica numa disputa
  (batalha de campo do save de teste) e uma tática
- [ ] Botões fora dos modelos e janelas do jogo-treino (v1.26): só no `check`. Ver no jogo o fichário de técnicas
  (`WAZA_B01`), o tutorial (`SYDN_B00`), o torneio (`TMD_B08`), as janelas do jogo-treino (`PRRD_W00`/`W03`); os
  do Passing e da troca (`PIDN_B00`, `PSDN_B00`/`B05`, `WTDN_B00`) precisam de comunicação
- [ ] Título da loja (v1.23): "Comprar: G-Mart Inazuma" só no `check`. Ver no jogo uma loja (comprar e vender) e se o
  verbo em texto comum aparece pelo leitor de furigana
- [ ] Descrições dos treinos (`ov045`), título da lista de técnicas (`ov070`), rótulos de status do `ov109`/`ov110`,
  "Equipar" do `ov053` e "Mestre" do cartão (v1.23): só no `check`
- [x] Objetivos das batalhas de rua (`gamerule.dat`, v1.5): vistos no jogo, em pares e com acento ("Objective"
  na tela de cima da batalha; sessão `bug3`, quadro 35300)
- [ ] Os outros leitores do `command.STR` (`ov045`, `ov063`, `ov080`) mostram as descrições igual ao `ov109`?
- [ ] Se os nomes do mapa dos jogos-treino e das condições premium aparecem para o jogador. Cada um vem ao lado
  do id do time, item ou jogador, e o jogo pode tirar o nome mostrado das tabelas principais. O `ov089`
  escolhe entre `premiumcondition.dat` e `_hurri.dat` pelo byte 0x020A0640+0x89.
- [ ] Onde as leituras em kana dos nomes aparecem (busca, ordenação?), e só então decidir se traduzir
- [ ] Se os nomes do `fieldinf.dat` aparecem para o jogador. São 149 locais em registros de 0x180 bytes, com
  o nome em +0x90 (no máximo 20 bytes; `func_0206f834` lê o registro). Parecem rótulos internos: vários estão
  cortados no meio da palavra ("…グラウン"), há nomes de treinos e minibatalhas, e nem o patch em inglês os
  traduziu.
- [ ] Imagens: o mod mexe em 92 dos 250 arquivos de `pic2d` e em 296 dos 567 de `pic3d`, e em nenhum dos 15
  de `obj2d`. Os que sobraram precisam de inspeção visual para ver quais têm texto. O `image.py` ainda não lê
  as texturas de 1, 2 e 8 bpp (uns 210 quadros, quase todos dos mapas `gmapNN`); os pacotes de imagens com nome
  em hash (`common.pkb`, `mbv_c.pkb`, `tcv_c.pkb`…) ele lê desde a v1.25, e os PackNum de imagens 2D listados no
  `PACK_CELLS` (`pic2d/cmd/mbd_c.pkb`, `tcd_c.pkb`) desde a v1.28.
- [x] Galeria no jogo (v1.6, save do teste do Windows): Extras, a lista, a tela dos vídeos, a de gerar senha
  (pergunta, senha, OK) e o aviso de saves, vistos. Não vistos: a ligação com o filme (`movielink`) e a com
  celular, que aparecem como "???" nesse save.

### Fora do mod (precisa de mudança no port)

- [ ] ARM9 (15 textos): um mod não pode mudá-lo hoje (`from-dump`/`check` exigem o ARM9 do retail)
- [x] Lugar, rótulo e objetivo gravados no save em outra versão (save de antes do mod, ou feito com o mod e
  carregado sem ele, com "????"): o port troca pelos textos dos scripts em uso ao desenhar a faixa de cima (ver
  `MODS.pt-BR.md`, "Textos gravados no save"). O card da tela de carregar só muda depois de salvar de novo
- [x] Objetivos dos opcodes 0x2019, 0x201A, 0x201C e 0x2024 (v1.18): o `text.py` só reconhecia os do 0x201D, então
  esses não passavam pelo `objective_fit` ("Converse com o pessoal!" aparecia como "Converse cam", com letras
  sobrepostas). Agora são 225 objetivos, não 102. Dos 123 novos, uns 80 estavam no inglês do CyberLife e o resto
  com espaços postos à mão no meio das palavras ("garo to"): traduzidos do japonês, no padrão dos outros, com o
  mesmo texto onde o japonês é o mesmo. Vistos no jogo "Velhos amigos! Converse com eles!" (32011600, 0x201C) e
  "Agora é a batalha final!" (32112400, 0x201A)
- [x] Janelas de texto com furigana (v1.20): perfis, descrições e mensagens dos overlays são desenhados
  8 linhas abaixo do lugar pedido, a faixa das leituras; a tradução não tem leituras e a primeira linha ficava
  baixa demais. O port (`hle.cpp`, `ruby_window`) sobe o texto sem leitura 5 dessas 8 linhas e o põe 4 px mais à
  esquerda (ajustado no jogo). Visto no
  jogo na tela dos Amigos (perfil do Endo)

### Outros idiomas e ferramentas

- [x] A tradução no formato de idioma (2026-10-31, [`TRANSLATING.pt-BR.md`](TRANSLATING.pt-BR.md)): `translations/pt-BR/language.json`,
  o mod gerado pelo `tools/translate.py` sobre a base do CyberLife v1.0, as fontes em PNG e o texto do CyberLife
  exportado para os JSON (10.078 falas, 437 delas strings dos scripts que o CyberLife aumentou; 15.697 no total).
  O `build` dá o mesmo texto do mod em todos os 79.610 lugares. Só o PT-BR (e as cópias dele) usa a base do
  CyberLife; um idioma novo parte do jogo original, com as letras latinas do PT-BR como camada sobre as fontes do
  jogo
- [x] Para idiomas sobre o jogo original (2026-10-31): nomes dos jogadores (`unitbase.dat`, `unitbase_npc.dat`;
  5.729 do CyberLife exportados) e perfis (`unitbase.STR`, em pares) no `text.py`; strings dos scripts podem
  crescer até a maior japonesa da mesma instrução (`ssd_rewrite`). O texto inteiro do PT-BR cabe sobre o jogo
- [x] Nomes do `unitbase` do CyberLife só na base (v1.30): o nome das listas (`unitbase.dat` +0x1C) foi medido no
  jogo com uma régua: na lista dos Amigos vai de x = 49 até a chave em x = 112, e passou a ter essa caixa no
  `RECORD_BOXES` (64 px, contra os 53 do maior japonês). Entraram os 39 que cabem, como o CyberLife os pôs, menos
  os errados: ゼル = "Zel" (como no outro registro dele, não "Ryuuichirou"), レオーネ = "Leone" (sem o `\n` que
  sobrava), おきのしま = "Okinoshima" (e o nome completo "Okinoshima Sou"; estava "Akinoshima"), e ケネデ/ビアンカ =
  "Kenede"/"Bianka" (o apelido, porque o sobrenome não cabe). Os rótulos dos NPCs (`unitbase_npc.dat` +0x10, até 51
  px) seguem o japonês: かさみ１ = "Kasami 1", かさみお１ = "Kasami F1" (Haku, Manyu, Yoka, Oumi, Shintei/Shin, Swim;
  o "Yokato F1" virou "Yoka F1"), e こうちょう = Principal, てんちょう = Manager, じょうほう = Informant, リカママ/ケンママ/
  ふどうはは = Rika/Ken/Akio mum, きょうお３ = Lady T. 3, しずか = Shizuka, マック = Mac, no inglês da tabela.
  Ficaram na base 3 nomes que não dá para encurtar: Matsubayashi (65 px, a última letra embaixo da chave), Onigawara
  e Satanathos (NPCs, 1 e 3 px além do maior japonês)
- [ ] Nomes das listas na `FONT8`: os cartões da tela de cima (Amigos) e o lado esquerdo da disputa cortam o nome
  depois de 10 letras, e o lado direito da disputa em 40 px (o maior japonês tem 37). Vale também para os nomes
  que o `check` já aceitava: 64 passam de 40 px e alguns têm 11 letras ("Fujibayashi", "Hashiratani"). Decidir se
  se encurta ou se fica assim
- [x] As 130 falas da história (3201–3211) e das partidas (`mcht`) que só existiam na base (v1.18): 80 tinham 4
  ou 5 linhas numa caixa depois da quebra automática do jogo, outras passavam 1–2 bytes por causa dos espaços que o
  CyberLife deixou no fim, e algumas usavam bytes que só a fonte do CyberLife desenha (ligaduras como "al" e "ar",
  letras italianas como "ì") ou tinham lixo no fim. 100 foram corrigidas sem mudar o texto (sem os espaços do fim,
  com as linhas refeitas pela quebra do jogo e uma caixa nova com `\f` quando passava de 3 linhas); 30 à mão, e
  nas que o CyberLife pôs outro texto (a fala do Tsunami no `mcht`, "Nós voltamos logo!" para 行ってくるな
  フユッペ) a tradução segue o japonês.
- [x] As 52 legendas dos vídeos que só existiam na base (v1.18): passavam no `check`, mas o `subtitled` as
  gravaria com outros bytes (o 0xCF depois de um acento, onde o CyberLife pôs o espaço comum). Com a regra do
  espaço comum, 48 saem idênticas à base; as outras 4 diferem só no "…" sozinho, num espaço de largura cheia e num
  acento no fim.
- [x] As outras 148 que só existiam na base (v1.30): o `todo` de hoje não lista mais os rótulos de overlays nem
  os perfis; dos 108 nomes do `unitbase` ficaram 3 (item acima). `translate.py todo pt-BR` os lista como "only in
  the base"
- [ ] Permissão do CyberLife para o texto e as fontes deles irem em texto puro e PNG no repositório (até a v1.15,
  só em patches)
- [ ] Release: conferir que o `mods/CyberLifePlus` é o resultado do `translate.py build pt-BR` (hoje um teste só
  confere o `mod.ini` com o `language.json`)

### Créditos e pacote

- [ ] Créditos do CyberLife com os nomes dos membros, links e a versão da tradução

## Padrão da tradução

O diálogo usa os nomes da dublagem brasileira, e não os das tabelas (que vieram de um patch em inglês). Antes de
traduzir um nome, veja como ele aparece nas falas já traduzidas.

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

Decididos na v1.1 (não havia tradução antes): ねっけつポイント = pontos de garra; ねっけつ特訓 = treino de garra;
イナズマシンボル = Símbolo Inazuma; ゆうじょうポイント = pontos de amizade; ペンギーゴ = Penguigo; いやしのハーブ = Erva
Curativa; ピンバッチ = broche; 松風 天馬 = Tenma Matsukaze; 空野 葵 = Aoi Sorano; 如月 まこ = Mako Kisaragi;
稲妻ＫＦＣ = Inazuma KFC.

**Nomes de técnicas (e táticas): não se traduzem, mas ficam em romaji legível**, como "Majin the Hand": palavra
em japonês vira romaji ("Sabaki no Tettsui", "Tsuchidaruma", "Ushiro no Shoumen"), palavra em katakana que vem do
inglês fica em inglês ("God Hand", "Pegasus Shot", "Phantom Shoot"), e ごう vira "gou" sem hífen ("Koutei Penguin
2gou", "Inazuma 1gou"). O mesmo nome na lista de técnicas (`command.STR`) e no caderno (`item.dat`). As falas do
diálogo (que seguem a dublagem, "Mão Fantasma") ficam como estão.

**Nomes de time nas tabelas** (v1.5): katakana que vem do inglês fica em inglês ("Gemini Storm", "The Woods",
"Dark Emperors", "Unicorn"); nome próprio japonês fica em romaji, como no diálogo ("Senbayama", "Manyuuji",
"Zetsu Yoroshiku"); os que a dublagem traduziu seguem a tabela acima (Novo Japão, Grandes Ondas, O Reino, Império,
Orfeu, Time K, Time Garshield, Anjos Caídos, Leões do Deserto, Dragões de Fogo, Mensageiros do Céu, Exército
Infernal Z, Alien A/B); 帝国 = Imperial, 真・帝国学園 = Novo Imperial, 尾刈斗 = Sobrenatural, 野生 = Selvagem,
ネオ雷門 = Nova Raimon, オーガ = Ogre (como nos itens). Descrições viram português: 代表 = Seleção (da Ásia, da
Europa, Mundial…), 選抜 = Combinado (Comb. quando não cabe), 女子選抜 = Seleção Feminina, ベンチーズ = Reservas,
キャッピキャピ = Patricinhas, ○メガネ○ = Quatro Olhos, 雷門ＯＢ = Ex-alunos Raimon, システム予約 = Reservado. Nos
rótulos do mapa (93 px) e do fichário (90 px), abreviar o que não couber ("Cav. da Rainha", "Peq. Gigantes",
"Mensag. do Céu").

**Nomes de lugares** (v1.29, do `ClearCondition`, `BinderData_AREA` e diálogo): a escola como lugar ganha
"Instituto" (帝国学園 = Instituto Imperial, 真・帝国学園 = Novo Instituto Imperial, 星の使徒グラウンド = Campo do Instituto
Alien); as outras escolas pelo nome do time. ～スタジアム = Estádio ～, com o bicho em português como a ilha (Hidra,
Lince, Pavão, Condor, Tartaruga; Ｆ = Fronteira, Titanic e Ogre ficam). 河川敷 = Beira do rio, 商店街の空き地 = Terreno do
bairro de lojas, シカ公園 = Parque dos Cervos, 樹海 = Floresta do Fuji, 裏山 = Colina Oculta, ナニワランド = Naniwaland,
ガルシルド邸 = Mansão Garshield, ヘブンズガーデン = Jardim Celestial, デモンズゲート = Portão Demoníaco, 伝説の地 = Terra
lendária, ～エリア = Área ～ (italiana, do Brasil…).

Decididos na v1.2 (itens): ウェア/ユニフォーム = uniforme; スパイク/シューズ = chuteira; グローブ = luvas; ミサンガ =
pulseira; ペンダント = pingente; 秘伝書 = caderno de técnica (de chute, defesa, goleiro, ataque). Status: キック =
Chute, ガード = Defesa, ボディ = Físico, コントロール = Controle, ガッツ = Coragem, スピード = Velocidade, スタミナ =
Resistência. Elementos: 火 = Fogo, 風 = Vento, 林 = Floresta, 山 = Montanha. Times nos nomes: 帝国 = Imperial, 尾刈斗
= Sobrenatural, 野生 = Selvagem (os outros pelo nome, como no diálogo). Os menus do jogo ainda dizem "Kick", "Guard"
etc. (vieram do patch em inglês) e devem seguir esta lista quando forem traduzidos.

## Regras técnicas do texto

- **Onde a fala fica:** o script de evento (`eve.pkb`) aponta cada fala com uma string `"@deslocamento,tamanho"`.
  O tamanho é o da fala mais os registros de furigana que vêm depois dela. Uma fala traduzida pode ocupar esse
  espaço todo (o cabeçalho do registro fica intacto e o texto vai até o NUL), mas não pode passar dele. Em 41
  entradas a tradução original mudou as falas de lugar e atualizou essas referências (às vezes sem mudar o
  tamanho da entrada): vale sempre o que o script do mod aponta, e não a posição no original japonês.
- **Acentos:** um byte cada, no lugar do kana de meia largura: à B1, á B2, â B3, ã B4, ç B8, é BA, ê BB, í BE,
  ó C4, ô C5, õ C6, ú CA; À D0, Á D1, Â D2, Ã D3, Ç D7, É D9, Ê DA, Ó AB, Ô AC, Õ AD, Ú A2. `º` e `ª` não existem
  na fonte.
- **Caixa de diálogo:** `\n` quebra a linha e `\f` começa outra caixa. O jogo também quebra sozinho as linhas que
  passam de ~226 px (a fonte de 12 px avança a largura do glifo + 1), mas só mostra **3 linhas por caixa**: a
  quarta some.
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
- **Objetivos** (a faixa "Objetivo" da tela de cima e o card do save): são o registro 3 dos comandos 0x2019,
  0x201A, 0x201C, 0x201D e 0x2024 dos scripts (`eve.pkb`). O jogo desenha o texto em 4 sprites de 64 px colocados a cada 60 px, pensados para 5
  letras japonesas de 12 px cada. Uma letra só passa para o sprite seguinte quando não cabe nos 64, então
  com letras estreitas os últimos 4 px de um sprite caem em cima do começo do próximo (era o "t" sobre o "e" em
  "aconteceu"). O espaço de 1 px entre letras vem antes de cada letra, menos da primeira de um sprite.
  O `text.py` reconhece esses objetivos, simula o desenho (`objective_layout`) e, ao gravar, põe espaçadores
  de 1 px junto dos espaços para que nenhuma letra fique por cima de outra e o vão entre palavras continue com
  pelo menos 4 px (`objective_fit`). O espaçador é o código 0xDF da `FONT12` (nenhum texto o usa), que o
  `apply` deixa sem largura. O 0xCF é o espaço do CyberLife (4 px), usado nas legendas, scripts e tabelas dele
  como "letra, 0xCF, letra": não mexer.
  Escreva o objetivo normalmente no `.json`; se o `check` recusar, troque palavras (os espaçadores também
  ocupam bytes). No jogo original cada sprite mostra o texto 1 px abaixo do anterior; o port corrige isso (hook
  do `Font_DrawString`, ver o diário de 2026-10-24).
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
  passa pelo leitor de furigana, e o CyberLife escreveu como nas legendas; o `text.py` grava assim (`BLOG`), com
  `\n` como a quebra de linha de verdade. O espaço depois de um acento fica um espaço comum (`B2 20`, como o
  CyberLife): com o 0xCF ali, o post aparecia, mas o comentário embaixo dele sumia (visto no jogo). Tamanho medido na tela (Dados → Blog → tocar no post): título em uma linha de 200 px (a lista de posts),
  texto em 5 linhas de 186 px (de x = 63 a 251), comentário em 2 linhas de 190 px (de x = 2 a 193). Nos posts
  automáticos o `func_ov018_0211b288` copia o texto para outro buffer: um byte de 0x80 para cima vai com o seguinte,
  e só um `%` sozinho seguido de `s` vira o nome. O `BLOG` grava o `%s` em ASCII e, antes dele, o espaço ou o acento
  vai com o 0xDF como par (senão levaria o `%`).
- **Nomes das lojas (`logic/ShopName.dat:linha`):** uma linha por loja, separadas por CR LF (`LINE_FILES` no
  `text.py`); o jogo lê o arquivo inteiro, e o `apply` o refaz. O `ov062` desenha "Comprar"/"Vender" (`ov062:0x7120`,
  `0x7128`, texto comum) e a linha, pelo leitor de furigana, numa tela de 128 px sem pixel entre as letras: a linha
  vai em pares, com até 94 px (o que sobra depois de "Comprar"), e começa com ": ".
- **Overlays (menus e mensagens no código):** o código recompilado guarda o endereço de cada string, então a
  tradução fica no mesmo lugar e cabe até o NUL e o alinhamento de 4 bytes da original (as palavras zeradas
  seguintes podem ser dados). O `text.py` só pega as strings para as quais a overlay tem um ponteiro e que estão
  fora do código (`tools/mod.py code_ranges`). As mensagens vão para as janelas do `ov016`, que passam pelo mesmo
  leitor de furigana da galeria: são gravadas em pares (`PAIRED`). Um acento carrega a letra seguinte no par, e
  `%s` fica inteiro para o `sprintf`. Por isso o CyberLife escreveu as mensagens dele em largura cheia. Regras:
  as linhas e a largura (com 1 px entre letras) das mensagens originais do mesmo overlay. Os rótulos de botão
  com vizinhos em meia largura (`PLAIN_LABELS` no `text.py`) vão como texto comum, com 12 px por letra do
  original; os de um mesmo menu ou coluna (`MENUS`) cabem na largura do rótulo original mais largo dele. Nas
  telas de rótulos (`LABEL_OVERLAYS`: scout e fichário) tudo vai como texto comum, menos as mensagens de
  `LABEL_MESSAGES`. As mensagens do `ov131` (`DIALOG_OVERLAYS`) seguem as regras da caixa de diálogo, com a
  quebra gravada como o byte 0x0A, como no original (nos scripts ela é o `\n` de 2 bytes). O rótulo em texto
  comum tem uma linha só: o desenho para no `\n`. As strings do
  `ov000` (`MENU_OVERLAYS`) são todas de menu, em texto comum, e lá um ponteiro pode dar uma lista inteira: o
  código passa a primeira string e a quantidade, e o jogo acha as outras depois de cada NUL (o CyberLife as
  tirou do lugar). Cada string da lista tem o seu lugar (o deslocamento no original), e o `apply` reescreve a
  lista em sequência, sem NUL a mais, no espaço dela toda (até o próximo ponteiro); a que não tem tradução vai
  como o mod a tem. Lugar: `ovNNN:0xdeslocamento` (`overlays.json`). Senhas comparadas com o que o jogador digita
  ficam em japonês (`""`): "ゆうきがあれば" (`ov055`), "なつみぶか"/"ぜうすくろ" (`ov016`), "てんま" (`ov028`),
  "トンコツ" (`ov131`). No port, o leitor de furigana mostra também o ASCII solto (gancho `ruby_parse`, v1.23), então um texto comum
  passa por ele (os verbos da loja, `LABEL_RULES`); fora do port ele sumiria. Nem toda mensagem de overlay passa
  pelo leitor: a do `ov044` ("Precisamos de Endo!") não passa.
- **Descrições das técnicas (`command.STR:deslocamento` no original):** o índice fica em 0x1A do registro do
  `command.dat`. O `ov109` lê item (`item.dat` +0x2A), técnica e tática (`tacticscmd.dat`, registros de 0x14,
  +0x0E) no mesmo buffer: em pares, 2 linhas na largura das descrições de itens e técnicas (200 px).
- **Fichário de técnicas (`sp_binder.dat:registro`):** o `sp_binder.dat` tem 2 bytes de contagem e 378 registros
  de 12 bytes, com o id do item em +2 e o deslocamento em bytes da descrição no `sp_binder.STR` em +10 (as
  strings ficam coladas, sem passos de 32). O `ov112` copia a descrição para 0x100 bytes e a desenha com o leitor
  de furigana: em pares, até 255 bytes, 2 linhas de 189 px. O `apply` refaz o `sp_binder.STR` inteiro, uma string
  depois da outra, e grava os deslocamentos novos (`put_binder`).
- **Tabelas de registros fixos** (`RECORDS` no `text.py`; lugar `arquivo:deslocamento do campo`): a string fica
  no campo dela. `PracticeGame0F`–`9F.dat`: 34 registros de 0x4A bytes, com dois nomes (22 bytes) em +0x0C e
  +0x26, cada um depois do id (+0x0A, +0x24); a largura é a dos dois campos nas dez tabelas.
  `premiumcondition.dat`: 200 registros de 0x3C bytes, time em +0x04 (24); `premiumcondition_hurri.dat`: 0x40
  bytes, time em +0x04 (24). `BinderData_O.dat`: 0x1C bytes, nome em +0x04
  (18). `BinderData_AREA.dat`: 36 registros de 0x20 bytes, lugar em +0x04 (20). `gamerule.dat`: 64 registros de 0x120 bytes, objetivo em +0x20 (64 bytes, em pares; é o "Objective" das
  batalhas de rua). `ClearCondition.dat`/`OpenCondition.dat`: 256 registros de 0x51 bytes, texto em +0x01
  (80 bytes, em pares: cerca de 39 letras). `TournamentName01`–`16.dat`: 3 registros de 0x14 bytes, nome em +0x00
  (19 bytes); o `ov022` e o `ov072` desenham o nome e depois "カップ", e a largura soma os 36 px desse sufixo
  (`RECORD_AFTER`). A tradução põe "Copa" no começo do nome, e o sufixo virou um espaço.
- **Imagens (`images.json`, `tools/image.py`):** os menus desenhados (botões, faixas, avisos) são imagens. pic3d
  guarda as texturas num par `.SPL` (índice) + `.SPD` (dados), cada uma um PAC comprimido (LZ10) com a textura
  de 4 bpp, a paleta e os quadros (os pedaços que o menu mostra: um botão normal, selecionado, apagado…). pic2d
  guarda num `.SPF_` (índice e dados num arquivo só, LZ10) ou num `.pac_` sozinho, com paleta, mapa de tiles 8×8
  e tiles; o mapa não diz a largura, que o `export` adivinha pelas emendas (`"width"` fixa). Alguns pic3d são
  pacotes `.pkh`/`.pkb` com índice em hash: registros de 16 bytes (CRC32 do nome em minúsculas, offset, tamanho e
  a primeira palavra da entrada), em ordem de hash, entradas LZ10 alinhadas em 16; os nomes conhecidos ficam em
  `HASHED_NAMES` (`tools/ntr/image.py`). As edições partem
  da imagem retail (japonesa) e trocam só as entradas editadas no arquivo do mod: `erase` apaga o texto
  (cores de tinta → o pixel não-tinta mais perto na linha, ou cada linha com a cor de uma coluna limpa, ou
  `under`: o pixel de outra imagem com o mesmo fundo, ou `fill`: tudo de uma cor), e `text` escreve com a `FONT12` do mod, centralizado, com
  sombra (direita e abaixo) ou contorno, como os rótulos originais; `draw` põe por cima um PNG pequeno da tradução
  (letras desenhadas à mão; o transparente mantém a imagem, então a arte do jogo não vai para o repositório);
  `keep` devolve um retângulo como a base (o CyberLife) o deixou, para trocar só uma parte de uma imagem que ele
  mudou em outros lugares. `"frames"` repete a edição nos quadros de
  uma textura. Botões B pequenos (48 px) usam "Sair": "Voltar" não cabe com a sombra.
- `%s` (nome) precisa continuar na fala. Os marcadores de furigana (`%1F`…) saem na tradução.
- **Jogadores:** `unitbase.dat` tem 2.582 registros de 0x68 bytes: nome completo em +0x00 (28 bytes), o nome das
  listas em +0x1C (16; no jogo, o apelido em kana: "えんどう", "マックス"), a leitura em +0x2C (32) e, em +0x66, o
  índice (× 32) do perfil no `unitbase.STR`. O CyberLife pôs o sobrenome em +0x1C e o apelido em kana em +0x2C.
  `unitbase_npc.dat`: 512 registros de 0x50, nome em +0x00, nome curto em +0x10 (16 cada) e leitura em +0x20
  (32). Cada campo é medido contra os originais dele (`FIELD_RULES`). O perfil é desenhado pelo leitor de furigana
  (visto no jogo: em pares aparece inteiro) e vai como as descrições: o que não cabe vai para o fim do `.STR` e o
  `unitbase.dat` passa a apontar para lá. Os japoneses têm até 110 bytes com o furigana.
- **Strings que crescem nos scripts:** o `apply` reescreve o script (`ssd_rewrite`): o registro aumenta (alinhado
  em 4, até 252 bytes), os seguintes andam e o cabeçalho ganha os tamanhos novos (palavra 2 = arquivo, palavra 5 =
  dados); o código não muda, porque a instrução acha as strings pelo id do registro. O limite de uma string é a
  maior japonesa da mesma instrução (`script_rooms`): lugar (0x4037) 23 bytes, objetivo (0x2019–0x201D, 0x2024) 38 a 43. Como o
  CyberLife fez nos 393 scripts que aumentou.
- **Strings dos scripts (`eve.pkb`, `mch.pkb`):** cada uma pertence a uma instrução, e o comando diz o que ela é.
  0x3019 mostra quem fala ("Senhor K", "Hibiki"); 0x2019, 0x201A, 0x201C, 0x201D e 0x2024 dão o objetivo; 0x3070 só escreve no log de depuração
  ("■試合終了", "PK GK左ボール左×") e o `text.py` deixa essas de fora, também no levantamento.
- `evet.pkb` e `mcht.pkb` não são comprimidos; o `eve.pkb` e o `mch.pkb` são LZ10 por entrada, e ao mudar uma
  entrada é preciso recomprimir e refazer os deslocamentos do `.pkh` (alinhados em 16; o campo 0x1C do `.pkh` é
  o maior tamanho guardado).

## Como continuar a tradução

A tradução PT-BR é um mod do tipo tradução, como qualquer outro idioma ([`TRANSLATING.pt-BR.md`](TRANSLATING.pt-BR.md)): tudo fica em
`translations/pt-BR/` e o `mods/CyberLifePlus/` é **gerado** dela pelo `tools/translate.py`, sobre a base do
CyberLife (`translations/bases/CyberLife/`, o v1.0 deles). Não edite o `mods/CyberLifePlus/` à mão: o que não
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
python3 tools/text.py extract boej.pak mods/CyberLifePlus build/text --only 3300 \
    --translations translations/pt-BR
#    (ou: translate.py todo pt-BR --japanese --only 3300, que também lista as 148 falas que só a base tem)

# 2. como um nome ou termo já aparece nas falas prontas (nomes e técnicas: siga o diálogo, não as tabelas)
python3 tools/text.py lookup build/text 綱海 ゴッドハンド

# 3. escreva o português em translations/pt-BR/texts/3300.json e confira (fontes, falas e imagens)
python3 tools/translate.py check pt-BR

# 4. suba o "version" do translations/pt-BR/language.json, gere o mod em mods/CyberLifePlus e meça de novo
python3 tools/translate.py build pt-BR --install
python3 tools/text.py survey boej.pak mods/CyberLifePlus
```

O `check` recusa a fala que não cabe no espaço, que passa de 3 linhas na caixa (com a quebra automática do
jogo), que perde um `%s` ou que usa um caractere fora da fonte. O `build` parte da base, grava as fontes, as falas
e as imagens como patches, gera o `mod.ini` do `language.json` e confere o mod (`mod.py check`); o `--install`
troca `files/`, `overlays/` e `mod.ini` do `mods/CyberLifePlus/` e deixa os READMEs. O `text.py` cobre o
diálogo (`evet`, `mcht`) e as strings dos scripts (`eve`, `mch`), os itens (`item.dat`, `item.STR`), as táticas
(`tacticscmd.STR`), os títulos do jogador (`rpgtitle.STR`), as técnicas (`command.dat`) e a galeria de vídeos
(`movie_view_f.dat`), as legendas dos vídeos (`movie/txt`), as tabelas de registros (`RECORDS`) e as strings dos
overlays, os jogadores (`unitbase*`) e os nomes das lojas (`ShopName.dat`). Uma tabela que ele não cobre (`BattleRouteTitle.dat`…) precisa de um conversor novo no `text.py` antes de
ser traduzida: uma edição à mão no mod se perde no próximo `build`.

O texto das imagens fica em `translations/pt-BR/images.json` (formato no começo do `tools/image.py`); para achar o
texto e as coordenadas:

```sh
# as imagens em PNG (índices de cor do jogo); só em build/
python3 tools/image.py export boej.pak mods/CyberLifePlus build/images/retail --retail --only 'pic3d/option'
# depois de escrever as edições: o que não cabe, e uma prévia das imagens editadas
python3 tools/image.py check boej.pak mods/CyberLifePlus translations/pt-BR --png build/images/check
```

## Limites do levantamento

É uma estimativa: o diálogo e as strings dos scripts são lidos pelo formato, mas as tabelas, os overlays e os
outros pacotes são lidos procurando strings Shift-JIS terminadas em NUL, e textos com só kanji (nomes) podem
ficar de fora quando estão no meio de código. Uma string do mod que começa no meio de uma string original (depois
do NUL de uma tradução mais curta) é sobra e não conta; no `command.STR` só contam as strings que o
`command.dat` aponta.
