# Roadmap

*In English: [`ROADMAP.md`](ROADMAP.md).*

O que está planejado para o port, mais ou menos por prioridade. Nada aqui tem data, e um item desmarcado é um plano,
não uma promessa. Três áreas têm um plano detalhado próprio, e esta página só aponta para elas:

| Área | Plano |
|---|---|
| GPU, anti-aliasing e upscalers | [`GRAPHICS.pt-BR.md`](graphics/GRAPHICS.pt-BR.md) |
| Filtros, pacotes de texturas e o visual "remaster" | [`REMASTER.pt-BR.md`](graphics/REMASTER.pt-BR.md) |
| O que falta da tradução PT-BR | [`TRANSLATION-STATUS.pt-BR.md`](modding/TRANSLATION-STATUS.pt-BR.md) |

## Próximos: segurança dos saves e das releases

### Proteção do save

O `save_flush()` (`runtime/src/arm7_card.cpp`) já grava num arquivo temporário e renomeia, mas não confere se a
gravação deu certo: com o disco cheio, um arquivo truncado poderia tomar o lugar de um save bom.

- [ ] Conferir a gravação e o fechamento antes de renomear; se falhar, manter o save antigo e avisar o jogador
- [ ] Guardar o save de antes da sessão como `<save>.bak`, copiado na primeira gravação da sessão
- [ ] Restaurar o `.bak` pela página Carregar jogo do launcher
- [ ] Testes para a gravação que falha e para o `.bak`

### Testes a cada push

Hoje os testes só rodam no workflow da release (numa tag ou à mão).

- [ ] Um workflow que roda `tools/tests` a cada push e pull request, em Linux e Windows (não precisa da ROM)
- [ ] Compilar nele o `ntr-recomp`, o runtime e o launcher, para um erro de build aparecer antes da tag
- [ ] Conferir se os arquivos gerados (`shaders_embedded.h`) batem com as fontes

### Releases verificáveis (VirusTotal e hashes)

Cada release já tem um `sha256sums.txt`, mas o jogador precisa abri-lo, e nada cobre os `.exe` de dentro do `.zip`.

- [ ] O workflow da release envia ao VirusTotal o `.zip` e os executáveis dele (`ie3-launcher.exe`, `ntr-recomp.exe`)
- [ ] Notas da release com uma tabela: arquivo, SHA-256 e o link do relatório no VirusTotal
- [ ] O SHA-256 dos executáveis também no `sha256sums.txt`
- [ ] A chave da API só como secret do repositório; sem ela, ou com o VirusTotal fora do ar, a release sai mesmo assim
  e as notas dizem que faltou a verificação
- [ ] Uma seção curta no README sobre conferir o download e sobre o aviso do Windows para programas sem assinatura

O `boej.exe` fica de fora: é compilado no PC de cada jogador, nunca é distribuído e contém o código do jogo.

## Próximos: idioma do jogo como opção

Hoje uma tradução é um mod: um `.zip` separado para baixar, adicionar e ligar. O objetivo é o idioma ser **uma
configuração do port**, com as traduções oficiais já dentro da release.

- [ ] Uma opção **Idioma do jogo** (`[game] language`), no launcher e no menu de pausa: Japonês (original) ou Português
  (Brasil), e outros idiomas conforme forem feitos. Separada do idioma da interface (`[ui] language`)
- [ ] Traduções oficiais dentro da release e atualizadas com ela, ainda só como patches, sem dados do jogo
- [ ] A escolha oferecida na primeira preparação do jogo, sugerida pelo idioma do sistema
- [ ] O idioma aplicado por baixo dos mods, para os outros mods funcionarem em cima de qualquer idioma
- [ ] Traduções feitas por outras pessoas (`type = translation`) aparecem na mesma lista, sem nada novo para quem
  traduz: continua editando só `.json` e `.png` ([`TRANSLATING.pt-BR.md`](modding/TRANSLATING.pt-BR.md))
- [ ] Quem já usa o mod CyberLifePlus passa para a opção automaticamente, sem a tradução aplicada duas vezes
- [ ] As opções próprias do idioma, como a fonte HD, junto da configuração
- [ ] Avisar quando um save ou savestate foi feito em outro idioma: savestates só abrem com os mesmos mods, e um save
  feito com uma tradução mostra "????" em alguns nomes sem ela ([`MODS.pt-BR.md`](modding/MODS.pt-BR.md))
- [ ] Os créditos do CyberLife visíveis no launcher, não só no README do mod

A decidir: se trocar o idioma exige reiniciar o jogo (o mais simples, como nos mods de hoje) e se o `.zip` continua
sendo publicado à parte.

## A investigar: precisão

- [ ] **Profundidade de polígonos planos:** o `draw_polygon` (`runtime/src/gpu3d.cpp`) soma as profundidades dos três
  vértices com pesos, e o arredondamento pode fazer polígonos coplanares vazarem um no outro pelas diagonais dos
  triângulos. Procurar na tela de Formação e, se acontecer, interpolar a partir do primeiro vértice
- [ ] **Leitura além do fim do cartucho:** no hardware ela volta ao início; aqui retorna `0xFF` (`runtime/src/io.cpp`,
  `nitro.cpp`). No Inazuma Eleven 2 isso acionava a proteção contra cópia. Registrar no log se este jogo faz isso e
  voltar ao início como o console

## Depois

### Gráficos

- [ ] **Widescreen de verdade:** campo de visão maior no 3D, em vez de só reorganizar as telas (Fase 3 do
  [`REMASTER.pt-BR.md`](graphics/REMASTER.pt-BR.md)); inclui o que o jogo deixa de desenhar fora da imagem 4:3
- [ ] **3D na GPU**, opcional, com o renderizador por software como referência (Fase 2 do
  [`GRAPHICS.pt-BR.md`](graphics/GRAPHICS.pt-BR.md)); depois dele, anti-aliasing melhor, TAA, FSR e DLSS

### Plataformas, mods e conquistas

- [ ] Release para Linux (hoje só compilando)
- [ ] Conquistas pelo estado ao vivo do jogo (hoje são conferidas no save)
- [ ] Mods: formatos documentados, texturas em alta resolução e um editor de técnicas

## Feito

- [x] Recompilador ARMv5TE/Thumb → C++ (`ntr-recomp`): ARM9, ITCM e 133 overlays
- [x] Runtime: memória, IRQ, timers, DMA, overlays e threads em fibers; BIOS, NitroSDK e ARM7 em HLE
- [x] Vídeo 2D e 3D por software, áudio (16 canais a 32 kHz) e vídeos Mobiclip
- [x] Launcher sem nada do jogo: o jogo é recompilado no PC do jogador
- [x] Mods: troca de arquivos e dos dados das overlays, inteiros ou em patches BPS (sem dados do jogo)
- [x] Savestates, rewind, avanço rápido, conquistas locais e Discord Rich Presence
- [x] FXAA, SMAA e FSR 1 sobre a apresentação em Vulkan e Direct3D 12
