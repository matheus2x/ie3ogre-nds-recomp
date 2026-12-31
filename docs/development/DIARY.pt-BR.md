# Diário de implementação

*In English: [`DIARY.md`](DIARY.md) (a short summary; the diary itself is only in Portuguese).*

Registro cronológico do que foi feito, descoberto e decidido. As entradas mais novas ficam no fim.
Endereços são de RAM do DS, a menos que digam outra coisa.

---

## 2026-10-21: Análise inicial e plano

**ROM de entrada.** Dump próprio, modificado: menus em português (`Menu / Dados / Sistema`) e tamanho
declarado no header de 0x1BF74804 (~469 MB), que é atípico para DS.
SHA-1 do arquivo: `a70e9a336f6ea8ff78003938dcd024533f034a68`.

**Header.** `INAZUMA11`, código `BOEJ`, maker `HF`, unitcode 0 (NTR puro, não TWL).

**ARM9**
- Carregado em 0x02000000, entry 0x02000800.
- Comprimido com BLZ até 0x020628E8. Descomprimido tem 0x976B8 bytes.
- Module params em ARM9+0xB88; NitroCode em +0xBA4, gravado como `0xDEC00621, 0x2106C0DE`.
- NitroSDK `0x05047531`, ou seja 5.4 relstep 30001.
- Código estático até 0x02093920. Depois vêm os blocos de autoload: ITCM em 0x01FF8000 (0x3D20 bytes) e DTCM em 0x027E0000 (0x60 + 0x20 de bss).
- BSS estático vai de 0x02093920 a 0x020BCB40, e é aí que começa o primeiro slot de overlay.

**ARM7.** Carregado em 0x02380000 com 0x2642C bytes. É o componente padrão do SDK (string `2.88.00`) e vai inteiro para HLE.

**Overlays.** 133 overlays do ARM9, todos com BLZ, em 6 slots:

| Slot | Overlays | Observação |
|---|---|---|
| 0x020BCB40 | 16 (0–15) | o ov015 é Wi-Fi/DWC |
| 0x020EDE60 | 2 (16–17) | |
| 0x02119F00 | 74 (18–91) | overlays de cena |
| 0x02124D00 | 34 (92–125) | |
| 0x0212A9C0 | 5 (126–130) | |
| 0x0213ACC0 | 2 (131–132) | o ov132 é a lógica da partida |

O plano inicial dizia "7 slots", mas a contagem certa é 6.

**SDKs linkados (tags `[SDK+…]`)**
- NINTENDO: BACKUP, WiFi 3.3, DWC-DL 5.3 PATCH2
- UBIQUITOUS: CPS, SSL
- Actimagine Mobiclip 1.2.1
- Pelas strings, também há NitroSystem: nsbmd/nsbtx e `sound_data.sdat`.

**BIOS.** No ARM9 há 17 stubs Thumb `swi N; bx lr` entre 0x0200006A e 0x0200078C. A tabela completa está no plano.

**NitroFS.** 1852 arquivos.
- Pastas: `/data_iz/{bfmt,effect3d,face2d,font,logic,map2d,model,movie,obj2d,pic2d,pic3d,script,sound,spr}` e `/dwc/utility.bin`.
- Formatos:
  - `.pkb/.pkh`: packs com cabeçalho "PackNum"
  - `.pac_` e `*_`: LZ10 (cabeçalho 0x10)
  - SFP (`.SPF_/.SPD/.SPL`)
  - SSD (scripts)
  - `sadl` (`.SAD`): streams de áudio
  - `.mods`: vídeos Mobiclip
  - `.NFTR`: fontes

**Decisão.** Não existe decomp de IE3. Por isso o caminho é a recompilação estática ARM → C, como no FFCCEOT-Recomp, e não a compilação de uma decomp, como no khdays-port.

**Ferramentas.** Ghidra 12.1.4 via REA. O ARM9 foi aberto como raw ARM em 0x02000000 e a auto-análise achou 3132 funções.

---

## 2026-10-21: Fase 1, ferramentas de extração

**Repositório**
- `git init`.
- `.gitignore` bloqueia ROMs (`*.nds`), saves e `build/`. Nenhum dado do jogo é versionado.
- `config/boej/rom.json` guarda só metadados (endereços, tamanhos, SHA-1).

**Código**
- `tools/ntr/blz.py`: descompressor BLZ que valida o footer.
- `tools/ntr/rom.py`:
  - `Rom` faz o parse de header, FAT e FNT (em Shift-JIS) e da tabela de overlays.
  - `module_params()` localiza os module params pelo NitroCode.
  - `arm9_decompressed()` descomprime o ARM9.
  - `autoloads()` separa ITCM e DTCM.
  - `overlay_decompressed()` descomprime cada overlay.
- `tools/extract.py`: CLI que grava em `build/extract/` e gera `config/boej/rom.json`. Recusa ROMs que não sejam BOEJ/HF, falha se o tamanho descomprimido de um overlay não bater com a tabela e não escreve fora do diretório de saída.
- `tools/tests/test_ntr.py`: testes com ROM e streams BLZ sintéticos, sem precisar de dados do jogo.

**Resultado**
- Os 4 testes passam.
- A extração gera 453 MB em `build/extract/`.
- O ARM9 descomprimido é idêntico byte a byte ao da análise inicial (SHA-1 `fdf67406…`).
- O tamanho das 133 overlays bate com a tabela.

**Bug encontrado.** A ordem das palavras do NitroCode no arquivo é `DEC00621` e depois `2106C0DE`. Eu tinha colocado ao contrário.

**Próximos passos**
1. Carregar no Ghidra um mapa completo de memória: ARM9 estático, ITCM, DTCM e um overlay por slot, para nomear funções do SDK.
2. Descobrir se o som usa o driver padrão do SDK (SDAT) ou um driver Level-5 (`sadl`/`sound.pkb`).
3. Mapear o loader de overlays (`FS_LoadOverlay`) e os `sinit` de cada overlay.

---

## 2026-10-21: README estruturado

- O README foi reescrito no formato do FFCCEOT-Recomp, com uma tabela de dumps suportados (região, código, dump, SHA-1).
- O objetivo final ficou registrado: releases plug and play em que o usuário seleciona o próprio dump e o programa confere o SHA-1, extrai e prepara tudo localmente.
- O SHA-1 do dump retail japonês sem modificações ainda está **a confirmar**. Ele será o alvo principal, enquanto o dump modificado (PT-BR) é o de desenvolvimento.
- Pendência: decidir se o verificador da release vai aceitar o dump modificado ou só o retail. Os overlays e o ARM9 podem ser diferentes entre os dois.

---

## 2026-10-21: Dump retail e suporte a várias variantes

**Novo dump.** Chegou o dump do cartucho original, sem modificações:
- arquivo `Inazuma Eleven 3 - Sekai e no Chousen!! - The Ogre (Japan).nds`
- 536.870.912 bytes
- SHA-1 `9380f1d7ee75e7c6ef24f1b76c88ecdc85088957`

Ele passa a ser a **referência canônica** (`retail`). O dump anterior virou a variante `fan-translation`.

**Comparação retail × tradução** (`tools/compare_dumps.py`)
- ARM9 descomprimido: **idêntico** nos dois (SHA-1 `fdf67406…`).
- ARM7: idêntico.
- Header: mudam os offsets de ARM7/FNT/FAT/banner (deslocados em 0x400), o tamanho declarado (retail 0x1BFC3DAC, tradução 0x1BF74804) e os CRCs.
- Overlays: mudaram 33 das 133. Os slots e os endereços de `sinit` são os mesmos. Em 24 delas o `ram_size` diminuiu alguns bytes (textos mais curtos). As diferenças são strings Shift-JIS trocadas por ASCII (por exemplo `Transfer`, `Run exp.`, `Error`) e tabelas de dados. No ov129 há uma mudança de 3 bytes a cada 0xA0, o que parece uma tabela de structs.
- NitroFS: mesmos 1852 arquivos, 512 com conteúdo diferente. São fontes (`FONT*.NFTR`), `logic/*.dat/.STR`, textos de cutscene (`movie/txt`), 2 vídeos `.mods` e texturas.

**Conclusão.** A tradução não mexe em código, então o recompilador pode partir só do retail, e os dados de cada variante vêm do dump do próprio usuário em tempo de execução. Ainda falta confirmar isso no Ghidra: em 7 overlays (0, 20, 46, 49, 56, 65, 129) a primeira diferença fica antes de `sinit_start`. Pelo conteúdo parecem `.rodata` (strings e tabelas), já que nos binários do CodeWarrior a `.rodata` vem antes da `.init`, mas é preciso conferir se nenhuma cai dentro de uma função.

**Decisão: retail e modificadas.**
1. O código é recompilado a partir do retail. Endereços de funções, hooks e símbolos ficam em configs do retail.
2. Uma variante modificada só é aceita se o código for igual ao do retail. O verificador de release vai checar isso por hash de função ou de faixa de código, e não pelo hash do dump inteiro.
3. Os dados (overlays inteiras, arquivos) sempre vêm do dump do usuário.

**Mudanças nas ferramentas**
- `config/boej/dumps.json`: catálogo de dumps conhecidos (variante, região, nome, tamanho, SHA-1).
- `tools/extract.py`:
  - identifica o dump pelo SHA-1, grava em `build/extract/<variante>/` e gera `config/boej/layout/<variante>.json`;
  - recusa dump desconhecido (a menos que se passe `--allow-unknown`);
  - lança erro, em vez de seguir, quando o tamanho de uma overlay não bate.
- `config/boej/rom.json` foi substituído por `layout/retail.json` e `layout/fan-translation.json`.
- `tools/compare_dumps.py`: compara dois dumps (ARM9/ARM7, faixas de diferença por overlay, arquivos) e exporta JSON.
- Agora são 8 testes, todos passando. Os dois dumps são extraídos sem erro.
- README: tabela de dumps com SHA-1 real e a política para retail e modificadas.

**Próximos passos (atualizados)**
1. No Ghidra, montar o mapa de memória do **retail** (ARM9 estático, ITCM, DTCM, overlays por slot) e nomear as funções do SDK.
2. Usar o mapa de funções para confirmar que as diferenças da tradução estão só em dados.
3. Descobrir se o som usa SDAT/SND padrão ou um driver Level-5.

---

## 2026-10-21: Fase 2, mapa de memória no Ghidra e identificação do SDK

**Ferramentas novas**
- **ds-decomp (`dsd`) v0.12.1**, instalado via `cargo install --git … --tag v0.12.1 --root ~/tools/ds-decomp-0.12.1`. O pipeline exige exatamente essa versão.
  - `dsd init` encontrou 16.054 funções (15.873 ARM e 181 Thumb) no ARM9, no ITCM e nas 133 overlays.
  - Também gerou as seções de cada módulo (`.text/.rodata/.init/.ctor/.data/.bss`) e as relocações (chamadas e literais).
  - A config fica versionada em `config/boej/dsd/` (8,7 MB, só endereços) e é a fonte da verdade dos símbolos.
  - As 2 assinaturas embutidas do dsd (`FS_LoadOverlay`/`FS_UnloadOverlay`) **não batem** com o SDK 5.4 deste jogo.
- **`tools/analyze.py`** reúne os passos de análise:
  - `dsd <retail.nds>` roda dsd extract + init. Só aceita o dump retail e não sobrescreve a config sem `--force`.
  - `names` aplica `config/boej/names.tsv` aos `symbols.txt` do dsd. Recusa nomes duplicados e endereços sem função.
  - `ghidra` monta o projeto headless em `build/ghidra/boej.gpr` (ARM:LE:32:v5t). O script é `tools/ghidra/ImportBoej.java`.
  - `decompile <alvo>…` decompila funções avulsas (`tools/ghidra/Decompile.java`).
  - `export <bloco>…` decompila blocos inteiros para `build/ghidra/export/<bloco>.c` (`tools/ghidra/ExportC.java`).

**Mapa de memória no Ghidra**
- `ram` 0x02000000: só o módulo estático, até 0x02093920.
- `itcm` 0x01FF8000 e `dtcm` 0x027E0000.
- Uma overlay block por overlay (`ov000`…`ov132`), cada uma no seu espaço de endereços.
- O modo ARM/Thumb de cada função é definido antes de qualquer desmontagem; senão há conflito de contexto.
- Resultado: 16.037 funções e 7.689 rótulos, sem falhas.
- Limitação: chamadas de uma overlay para outra (por exemplo ov089 → 0x0210EFAC, no slot do ov016/017) aparecem como "memória inexistente", porque o Ghidra não sabe qual overlay está carregada. O `relocs.txt` do dsd indica o módulo alvo e pode alimentar essas referências depois.
- O REA não abre projetos `.gpr`, então as consultas são feitas pelos scripts headless acima.

**DS Protect no ov129.** O dsd detecta e descriptografa funções protegidas pelo DS Protect (antipirataria) no ov129. O símbolo traz `dsprot=(…)` para indicar isso.
- O Ghidra usa a cópia descriptografada do dsd.
- As diferenças do ov129 na tradução são 3 bytes no offset 0x6D das 4 primeiras funções protegidas (blocos de 0xA0). Isso é um **crack do DS Protect**, não tradução. No port o DS Protect vai ser neutralizado de qualquer jeito, então essa diferença não pesa.
- O `dsd rom extract` **falha** no dump da tradução ("length-distance pair … outside of decompressed stream"). O `tools/extract.py` lida com ele normalmente.

**Diferenças da tradução por seção** (com as seções do dsd). Todas as 33 overlays alteradas mudam só `.data`/`.rodata`, com duas exceções:
- ov051 e ov065: alguns bytes caem fora das seções (padding e o byte extra no fim do ov065).
- ov129: `.text`, que é o crack do DS Protect descrito acima.

A pendência da fase 1 está resolvida: **a tradução não altera código do jogo**.

**Identificação do SDK** (`config/boej/names.tsv`, 232 nomes por enquanto). A identificação foi manual, comparando o pseudo-C exportado com a estrutura dos fontes do NitroSDK, o uso de registradores e a sequência de chamadas. Cada linha registra a evidência.
- **crt0**: `_start`, `init_cp15`, `MIi_UncompressBackward`, `do_autoload`, `_fp_init`, `__call_static_initializers`, `main` e `NitroMain` (0x02029C08).
- **OS**: IRQ, threads, contexto, mensagens, mutex, cache, arena/heap, tick, alarm/valarm, interrupções, `OS_Init` (sequência conferida com o SDK) e reset.
- **ITCM**: `OS_IrqHandler` (0x01FF8000), `OS_IrqHandler_ThreadSwitch` e o caminho de reset.
- **CARD**: init, locks de recurso, comandos de ROM (0xB5/0xB7/0xB8) e `CARDi_ReadRom` (0x0201121C).
- **FS**: overlays (`FS_LoadOverlay` 0x0200E580, `FS_StartOverlay`, `FS_EndOverlay`…). O boot carrega o **ov126** a partir da `NitroMain`.
- **PXI**: `PXI_Init`, `PXI_SetFifoRecvCallback` e `PXI_SendWordByFifo` (0x02015B04).
- **GX**: só o básico (`GX_Init`, DispOn/Off, modos), porque o modelo de hardware cobre o resto.

**Serviços do ARM7 usados pelo jogo** (tags PXI com callback registrado ou envio, no esquema EX=0 do SDK 5):

| Tag | Serviço | Função no ARM9 |
|---|---|---|
| 5 | RTC | `RTC_Init` |
| 6 | Touch | `TP_Init` |
| 7 | Som | `SNDi_InitPxi`, `SND_FlushCommand` |
| 8 | PM (energia) | `PM_Init` |
| 10 | Wi-Fi (WMW) | `WM_Init` |
| 11 | Cartão/FS | `CARDi_*` |
| 12 | Reset do OS | `OS_InitReset` |
| 13 / 17 | Slot-2 (CTRDG / CTRDG_PHI) | `CTRDG_Init` |
| 14 | Remoção do cartão | `CARD_InitPulledOutCallback` |

As tags 3 (NVRAM) e 9 (MIC) não aparecem no ARM9 estático; falta conferir nas overlays.

**Decisões para o HLE** (que vão guiar o recompilador)
1. **Fronteira com o ARM7 = PXI.** O runtime intercepta `PXI_SendWordByFifo` por tag e responde pelos callbacks registrados. O ARM7 não é recompilado.
2. **Threads e contexto**: `OS_SaveContext`, `OS_LoadContext`, `OS_IrqHandler_ThreadSwitch` e `OSi_RescheduleThread` não funcionam como C recompilado, porque trocam a pilha. Vão virar HLE com fibers/corrotinas no host.
3. **Espera**: `OS_Halt`, `OS_WaitIrq`, `OS_WaitVBlankIntr` e `OSi_WaitVCount0` passam a ceder ao scheduler de frames do runtime.
4. **ROM**: o hook fica em `CARDi_ReadRom` (cópia direta da imagem da ROM do usuário). O cartão não é emulado.
5. **Overlays**: `FS_StartOverlay`/`FS_EndOverlay` ativam e desativam o código recompilado de cada overlay.
6. **Cache** (`DC_*`/`IC_*`): no-op.

**Próximos passos**
1. Nomear o restante do SDK que importa para o HLE: MI (DMA/cópias), SND, TP, RTC, PM, CTRDG e a API de arquivos do FS. Depois, as funções de NitroSystem (NNS) e Mobiclip.
2. Referências entre overlays no Ghidra, a partir do `relocs.txt`.
3. Tabela de quais overlays ficam carregadas juntas (slot × cena), necessária para o dispatcher de chamadas indiretas.
4. Começar o `ntr-recomp` (decoder ARMv5TE/Thumb + emissor C) usando os limites de função do dsd.

---

## 2026-10-21: Fase 2, mais nomes do SDK (384 no total)

**Nomes novos** (todos em `config/boej/names.tsv`, cada um com a evidência)
- **MI**: DMA (`MI_DmaFill32`/`Copy32`/`Copy16` e as versões assíncronas, `MI_WaitDma`, `MI_StopDma`), cópias pela CPU (`MIi_CpuCopy*`, `MI_CpuFill8`, `MI_CpuCopy8`), `MI_SwapWord`, `MI_UncompressLZ8`, `MI_UncompressHuffman` e `MI_SetWramBank`. No ITCM, `MIi_DmaSetParameters`.
- **FX/CP**: `FX_Div`, `FX_Inv`, `FX_Sqrt` e as variantes assíncronas; `VEC_*`; `FX_Atan2Idx`; `CP_SaveContext`/`CP_RestoreContext`; `MTX_Identity*`; `MATH_CountPopulation`.
- **RTC**: `RTC_GetDate`/`Time`/`DateTime` e as versões assíncronas. Os comandos PXI que o ARM7 precisa responder são 0x10 (data+hora), 0x11 (data) e 0x12 (hora).
- **SND**: `SND_Init`, o pool de comandos (`SND_CommandInit`: 256 comandos de 0x18 bytes), alloc/push/flush/reply e os envoltórios da API, cada um com seu `SND_COMMAND_*` (1–3, 6, 7, 9, 12–21, 25–27, 31, 32). Isso é a especificação do driver de som que o ARM7 em HLE vai ter que executar.
- **TP**: amostragem simples e automática, calibração, `TP_WaitBusy`.
- **PM**: `PMi_CommonCallback`, `PM_GoSleepMode`, LCD power.
- **FS** (API de arquivos do `fs_file.c`): `FSi_SendCommand`, `FS_OpenFile`/`Ex`, `FS_ReadFile`, `FS_SeekFile`, `FS_CloseFile`, `FS_ConvertPathToFileID`, `FS_GetFileLength`/`Position` e `FSi_ReadRomDirect` (o arquivo ROM chama `CARDi_ReadRom`).
- **CARD (backup)**: `CARD_IdentifyBackup`, `CARDi_RequestStreamCommand` e `CARD_GetResultCode`.
  - O jogo identifica o backup como **0x1001 = EEPROM de 64 KB**, então o `.sav` do port tem 64 KB.
  - As leituras usam o comando 6. As escritas usam o comando 8 em EEPROM/FRAM e o 7 em FLASH.
  - As funções de save do próprio jogo ficam em 0x02063408 (identify), 0x020634B0 (read) e 0x02063554 (write).
- **Runtime do CodeWarrior**:
  - inteiros de 64 bits: `_ll_mul`, `_ll_sdiv`, `_ll_mod`, `_ull_div` e `_ull_mod`;
  - divisão de 32 bits: `_s32_div_f` e `_u32_div_f`.
  - O `_ll_sdiv` e o `_ull_mod` são **entradas no meio** de outra função; o dsd os registra como `label`, e `analyze.py names` agora aceita rótulos.
  - Todas essas rotinas são candidatas a operação nativa no recompilador.
- **MSL**: `memcpy`, `memmove`, `memset`, `memchr`, `memcmp`, `__fill_mem`, `wcstombs`.
- **NitroSystem FND**: listas (`NNS_FndInitList`, `Append`, `Prepend`, `Insert`, `Remove`, `GetNext`, `GetPrev`). É o primeiro trecho de NNS, em 0x0201769C.

**Correções**
- `SND_AllocCommand` e `SND_RecvCommandReply` estavam trocados. O envoltório `SNDi_PushCommandImpl` chama 0x0200BD98, que verifica disponibilidade e aloca, então esse endereço é a `SND_AllocCommand`.

**Ferramentas**
- `tools/analyze.py asm <alvo>…` mostra a desmontagem pelo Ghidra (`tools/ghidra/Disasm.java`). Não há `objdump` para ARM no sistema.
- `analyze.py decompile` e `asm` usam o mesmo executor de consultas.

**Como está organizado o ARM9 estático** (estimativa)
- 0x02000000–0x02017400: NitroSDK.
- 0x0201769C em diante: NitroSystem.
- Por volta de 0x0201D000–0x02022000: runtime do CodeWarrior e MSL (ponto flutuante em software, divisão, printf).
- Por volta de 0x02029000 em diante: código do jogo (`NitroMain` fica em 0x02029C08).

**Pendente**
- As rotinas de ponto flutuante em software (por volta de 0x0201E678–0x02020AF8) vão ser identificadas **empiricamente**: rodar cada uma com vetores de teste, quando o recompilador existir, em vez de chutar nomes pelo pseudo-C.
- Também faltam: o restante de GX/G2/G3 e das VRAM banks, CTRDG, WM, NNS (G2D/G3D/SND/heaps) e Mobiclip.

---

## 2026-10-22: Etapa 3, recompilador e runtime (primeiro marco atingido)

**Decisão.** Recompilador e runtime em C++20, seguindo o modelo do FFCCEOT-Recomp.

**Pipeline**
1. `tools/analyze.py manifest` gera `build/recomp/manifest.tsv` a partir do dsd, com módulos, seções, funções, entradas no meio de funções (`label`) e a lista HLE (`config/boej/hle.tsv`).
2. `ntr-recomp` (em `recompiler/`) gera `build/recomp/gen`:
   - os blocos `<módulo>_<n>.cpp`;
   - o `funcs.h`;
   - o `registry.cpp`, com a tabela de funções de cada módulo para as chamadas indiretas.
3. O CMake compila tudo junto com o runtime (`runtime/`) no executável `game/boej`.
4. `tools/build.py` faz os três passos de uma vez.

**Recompilador**
- Análise de fluxo por função (alcançabilidade), de modo que os literal pools não são decodificados como código.
- Labels e `goto` para desvios locais. Cada instrução vira um bloco C++ e condições viram `if`.
- **Instruções ARM**: processamento de dados com barrel shifter e carry; MUL/MLA; multiplicações longas; multiplicações DSP (SMLAxy…); QADD; CLZ; LDR/STR, halfword e LDRD/STRD; LDM/STM; SWP; MRS/MSR; MCR/MRC; SWI; BLX.
- **Instruções Thumb**: o conjunto v5 completo.
- **Chamadas**: BL vira chamada direta C++ quando o alvo é conhecido. Alvos no slot de outra overlay vão para `call_indirect`. Desvio para fora da função vira tail call.
- **Retornos**: `bx lr`, `pop {pc}`, `ldmia sp!,{..,pc}`, `ldr pc,[sp],#4` e `mov pc, lr` viram `return`.
- **Jump tables**: tanto `addls pc, pc, rN, lsl #2` quanto `ldr pc, [pc, rN, lsl #2]` viram `switch`.
  - Bug encontrado: o limite vinha do `cmp` mais próximo, mas o CodeWarrior também emite `cmp rN,#max; bgt; cmp rN,#0; addge pc…`.
  - Agora o limite vem do `cmp` seguido de `bhi`/`bgt`, ou do próprio despacho `ls`/`le`; senão, da contagem dos `b` da tabela.
  - Esse bug deixava o `__strtoul` do MSL em laço infinito.
- **Literal pools**: as cargas viram constantes, porque o código vem do retail.
- **Tempo emulado**: todo desvio para trás decrementa `c.budget`; quando ele zera, o runtime roda `poll()`, que avança o tempo e entrega IRQs. É isso que faz espera ativa em RAM terminar.
- **HLE**: funções em `hle.tsv` viram `hle_<id>(c, &orig_…)`, e o hook pode chamar a versão original recompilada.
- **Números**: 16.057 funções e 747 mil instruções, em menos de 1 s. Só 1 caso não tratado ("fell off function end"). A build do código gerado leva ~80 s com 16 núcleos (`-O1`).

**Runtime**
- **Memória**: tabela de páginas de 4 KiB para leitura e escrita, com RAM principal espelhada, ITCM, DTCM, WRAM, paleta, VRAM (só a visão LCDC por enquanto) e OAM. Um caminho lento trata o MMIO.
- **I/O**: arquivo de registradores mais DIV/SQRT, DISPSTAT/VCOUNT, timers, IF (escrever 1 limpa), DMA imediato, IPC/PXI e o barramento do cartão (respostas a 0xB8 e 0xB7).
- **Tempo**: ciclos emulados e scanlines (VBlank/HBlank/VCount); timers com IRQ de overflow.
- **CPU**: modos com bancos de r13/r14/SPSR, CP15 (ID, cache e TCM) e BIOS em HLE (Div, Sqrt, CpuSet, CpuFastSet, CRC16, LZ77, RL, IsDebugger).
- **Boot fiel ao firmware**: o ARM9 **comprimido** é copiado da ROM do usuário, e o crt0 do jogo o descomprime e faz o autoload. O header vai para 0x027FFE00, e as configurações do usuário (inclusive a calibração do touch) para 0x027FFC80.
- **Threads em fibers do host** (ucontext no Linux, Fibers no Windows):
  - `OS_SaveContext`/`OS_LoadContext` guardam e retomam o estado da CPU por fiber.
  - Um contexto novo cria uma fiber que começa no pc do contexto.
  - `OS_InitContext` descarta a fiber associada a um `OSThread` reaproveitado.
- **IRQ**: `OS_IrqHandler` virou HLE completo em C++. O original usa `lr = OS_IrqHandler_ThreadSwitch` para encadear a troca de thread, e isso não sobrevive como chamada do host. A troca de thread dentro da IRQ libera as IRQs para a nova thread.
- **Overlays**: `FS_StartOverlay`/`FS_EndOverlay` marcam qual overlay ocupa cada slot. Todas as 133 estão sempre recompiladas.
- **Cartão**: só `CARDi_ReadRomWithCPU` (cópia direta da ROM) e `CARDi_TryReadCardDma` (devolve 0) foram substituídas. A lógica de tarefa e callback do SDK roda original, na thread do cartão.
- **ARM7 em HLE**:
  - handshake do IPCSYNC e bitmap de tags prontas em 0x02FFFF8C;
  - **cartão/backup** (tag 11): INIT com ponteiro compartilhado, leitura, escrita, verificação e apagamento sobre `saves/boej.sav` (64 KB), com escrita atômica (arquivo temporário e rename);
  - **touch** (tag 6): por enquanto sempre "sem toque";
  - **som** (tag 7): só conta os comandos e avança o `finishCommandTag` (o ponteiro dele fica em 0x02095920).
- **Depuração**:
  - `NTR_TRACE` mantém um buffer circular das últimas funções, impresso ao receber SIGINT/SIGTERM;
  - logs por variável de ambiente: `NTR_LOG_IRQ`, `NTR_LOG_THREAD`, `NTR_LOG_CARD`, `NTR_LOG_SND`.

**Resultado**
- O boot do dump retail executa o crt0, `OS_Init` (PXI, threads, cartão, PM, CTRDG) e `NitroMain`.
- Carrega as overlays 130, 16, 126, 131 e 5 e cria 10 threads.
- Atende as IRQs de VBlank e timer, lê o save inteiro e chega a escrever na VRAM do motor B (0x0620xxxx). Isso dá 12 mil escritas "não mapeadas", porque o mapeamento dos bancos de VRAM ainda não existe.
- Não há travamento nem instrução não tratada até esse ponto.

**Limitações conhecidas**
- O tempo emulado avança rápido demais: cerca de 48 mil VBlanks em 20 s. Ainda falta sincronizar com o relógio do host.
- `OS_SaveContext` não salva o contexto do divisor (CP) do jogo.
- O DMA de modos temporizados (VBlank, HBlank, GX FIFO) roda na hora.
- O GPU 2D/3D, o mapeamento de VRAM e o áudio não existem. RTC, PM, WM e CTRDG ainda só registram os pedidos.
- Pendente desde a Fase 2: identificar as rotinas de ponto flutuante em software. O teste diferencial com Unicorn ainda não foi montado.

**Próximos passos**
1. Mapeamento dos bancos de VRAM (VRAMCNT) e renderização 2D/3D (melonDS como referência, ou um renderer próprio), com janela SDL3.
2. Ritmo de quadros em 60 Hz, sincronizado com o host.
3. Entrada (teclas e touch) e RTC.
4. Driver de som do ARM7 em HLE (SDAT/sequências, streams `sadl`).
5. Teste diferencial por função contra Unicorn.

---

## 2026-10-22: Build para Windows com MinGW-w64 (compilação cruzada)

- Pacote `mingw-w64-gcc` 16.2.0 no WSL (Arch).
- `cmake/toolchains/mingw-w64-x86_64.cmake` linka estaticamente libstdc++, libgcc e winpthread. O `boej.exe` depende só de `KERNEL32` e das DLLs do UCRT (`api-ms-win-crt-*`), que vêm com o Windows 10 e 11.
- `NTR_BUILD_RECOMPILER=OFF` na build cruzada. O `ntr-recomp` é uma ferramenta do host de build e sempre vem da build nativa.
- O código gerado precisa de `-Wa,-mbig-obj` no MinGW, por causa do limite de seções do COFF.
- Portabilidade: o `trace.cpp` usava `_exit` de `unistd.h`; agora usa `std::_Exit`.
- `tools/build.py --windows [--dist DIR]`: compila o recompilador nativo, gera o código, faz a compilação cruzada do jogo e copia o `.exe`.

**Resultado.** O `boej.exe` rodou pelo interop do WSL e chegou ao mesmo ponto da build Linux: overlays 130, 16, 126, 131 e 5, 10 threads, escritas na VRAM do motor B. Isso valida as fibers no Windows (`ConvertThreadToFiber`/`CreateFiber`/`SwitchToFiber`).

**Observação.** Um processo Windows que lê a ROM de 512 MB por `\\wsl$` leva mais de 20 s só para carregá-la.
- Recomendação: deixar a ROM num disco do Windows.
- Melhoria futura: mapear a ROM em memória (mmap / `CreateFileMapping`) em vez de ler o arquivo inteiro.

---

## 2026-10-22: Etapa 4: vídeo 2D, janela SDL3, entrada e ritmo de 60 Hz

**VRAM** (`runtime/src/vram.cpp`)
- O `VRAMCNT_A..I` coloca cada banco na área dada pelos campos MST/OFS: BG/OBJ dos motores A e B, LCDC, texturas, paletas de textura e paletas estendidas de BG/OBJ.
- Cada área é uma "view" em grânulos de 16 KiB. As páginas da CPU em 0x06000000-0x068A3FFF são refeitas a cada escrita em `VRAMCNT`, com espelhamento por janela de 2 MiB.
- VRAM sem banco lê 0 e ignora escritas, sem log (as 12 mil escritas "não mapeadas" da etapa 3 sumiram).

**Renderizador 2D** (`runtime/src/gpu2d.cpp`): uma linha por vez, quando o LCD começa a desenhá-la.
- **BGs:** texto (4/8 bpp, paletas estendidas), afim, estendidos (mapa de 16 bits, bitmap de 256 cores e cor direta) e bitmap grande.
- **OBJs:** de tiles 1D/2D, bitmap, afins e de tamanho duplo, semitransparentes e janela de OBJ.
- **Composição:** janelas 0/1/OBJ, alpha blending, clarear/escurecer, brilho mestre, modo de exibição de VRAM e captura de tela.
- Os pontos de referência de BG2/BG3 são recarregados no VBlank e em escritas, e avançam por dmx/dmy a cada linha.
- `POWCNT1` decide qual motor vai para a tela de cima.
- Ainda falta: 3D (o BG0 em modo 3D fica transparente), mosaico e o modo de exibição da memória principal.

**Janela e entrada** (`runtime/src/host.cpp`, SDL3)
- As duas telas ficam empilhadas, com letterbox e escala inteira inicial 2×. O ritmo é de 59,826 Hz pelo relógio do host, com ressincronização se ficar mais de 4 quadros atrasado.
- Entrada:
  - teclado e controle (SDL gamepad) vão para o `KEYINPUT`;
  - X/Y passam pelo ARM7;
  - o mouse na tela de baixo vira toque, convertido em ADC pela mesma calibração das configurações do usuário.
- Modo sem janela (`NTR_HEADLESS`), roteiro de entrada (`NTR_INPUT`), BMP de um quadro (`NTR_SCREENSHOT_FRAME`) e saída automática (`NTR_EXIT_FRAME`). Assim dá para testar sem interação: 600 quadros levam ~3 s.
- Depuração: `NTR_PEEK=endereço:tamanho` imprime memória a cada quadro; `NTR_PROFILE=a-b` (build `--trace`) conta as funções chamadas numa janela de quadros.

**Bugs do ARM7 em HLE** (o aviso anti-pirataria aparecia, mas não aceitava toque):
1. `HW_BUTTON_XY_BUF` (0x027FFFA8) não é o EXTKEYIN cru, e sim o layout do `PAD_Read`: X no bit 10, Y no 11, debug no 13 (1 = solto) e tampa fechada no 15. Com o valor errado, o jogo via X+Y+DEBUG sempre apertados.
2. O ARM7 incrementa o contador de VBlank em 0x027FFC3C (`OS_GetVBlankCount`), e ninguém fazia isso. O jogo mede o tempo de cada quadro por ele (delta em 0x0209A110). O temporizador da cena do aviso (3600 quadros, ou 30 depois do toque) nunca andava.
- O caminho foi: o toque chega certo ao jogo (x=127, y=95) → despachante 0x0202AB80 → cena da ov005 (0x020BD63C marca o toque; o vtable+0x64 põe +0x22 = 1) → máquina de estados 0x020BD1FC, que espera o temporizador.

**Tarefas cooperativas do jogo** (`runtime/src/task.cpp`)
- O motor do jogo tem um escalonador próprio de 16 tarefas, cada uma com sua pilha (0x0206EDC0-0x0206F0B0):
  - `Task_RunAll` retoma cada tarefa uma vez por quadro;
  - `Task_Yield` empilha r0-r11/lr, salva o sp e troca para a pilha do escalonador;
  - `Task_Exit` encerra a tarefa.
- Para retomar, ele salta para o meio de `Task_Yield` (0x0206EE98), onde o código recompilado não tem entrada.
- Virou HLE sobre fibers, como as threads do SDK:
  - cada tarefa é uma fiber;
  - o primeiro quadro emula o frame inicial montado por `Task_Create`;
  - um slot reaproveitado (sp diferente do que deixamos) descarta a fiber antiga.
- Ganhou `fiber_destroy`. Endereços: sp do escalonador 0x020B9D4C, tarefa atual 0x020B9D50, tabela de sp 0x020B9D54, entradas 0x020B9D94.

**Blob de código e recompilador**
- A ov127 (abertura) chama por ponteiro um blob em 0x02130754 que o dsd classificou como dados. Ele começa com `b 0x02131E44` e é o decodificador **Mobiclip** (os vídeos são `data_iz/movie/*.mods`).
- O blob é assembly escrito à mão e usa:
  - `add rX, pc, #k` para achar rotinas;
  - `add lr, pc, #k` + `bx rX` como chamada;
  - `add pc, rT, rB` sobre tabelas de offsets relativos, com `lr` apontando para um ponto de retorno adiante.
- Mudanças no recompilador:
  - `config/boej/code_blobs.tsv` declara regiões de código vistas como dados (o manifesto emite cada uma como função);
  - passada de descoberta: alvos diretos de BL/B sem entrada que caem dentro de uma função, e endereços `pc`-relativos dentro de blobs, viram entradas alternativas, repetindo até estabilizar (5 passadas, +38 entradas);
  - `add lr, pc` / `mov lr, pc` logo antes de `bx rM` / `mov pc, rM` que volta para a instrução seguinte vira chamada, e não salto final.
- As tabelas de offsets com `lr` adiantado ainda não são tratadas. Por isso, por enquanto, o blob inteiro é HLE (`hle_mobiclip_skip`): devolve 0 bytes consumidos, e os contadores de quadros do jogo levam o vídeo até o fim.
- A abertura toca em preto, só com a letra da música renderizada pelo motor 2D.

**Build para Windows**
- O CMake baixa o `SDL3-devel-3.4.18-mingw` (FetchContent) e o `--dist` copia o `SDL3.dll` junto do `.exe`.
- A toolchain ganhou `CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY`: sem isso, o `find_package(SDL3)` achava o SDL3 do Linux.

**Resultado**
- Boot → aviso anti-pirataria (tela de baixo) → toque → abertura (vídeo pulado, letra visível) → **tela de título** (logo em cima; "はじめから" sobre o mapa-múndi embaixo) → abertura de novo, em modo demonstração.
- Na janela, o ritmo fica em 60 fps, com ~50% de um núcleo. O `boej.exe` chega ao mesmo ponto pelo interop do WSL.

**Próximos passos**
1. Motor 3D (GX FIFO, geometria, rasterização) para o campo e as partidas. O título já usa só 2D.
2. Decodificador Mobiclip nativo (o `libavcodec/mobiclip.c` serve de referência) no lugar do blob, com o áudio do vídeo.
3. RTC, driver de som do ARM7 e mapeamento da ROM em memória (o carregamento por `\\wsl$` é lento).

---

## 2026-10-22: Pacote de dados: o dump só é usado na preparação

O pedido: usar a ROM só no processo inicial de cada usuário, e depois rodar sem ela.

**Pacote `boej.pak`** (formato em `tools/ntr/pak.py`)
- Guarda as regiões da ROM que o jogo pode ler, nos offsets originais:
  - header e área segura (0-0x4000);
  - ARM9 e ARM7;
  - FNT, FAT e tabelas de overlay;
  - banner e todos os arquivos do FAT.
- Regiões a menos de 4 KiB umas das outras viram uma só. Cada região tem o offset na ROM, o tamanho e a posição no pacote, alinhada a 4 KiB. Fora das regiões, a leitura devolve 0xFF, como o espaço vazio do cartucho.
- O cabeçalho guarda o código do jogo e o SHA-1 do dump de origem.
- No BOEJ retail, tudo fica contíguo até 0x1BFC3DAC: uma única região de 448 MiB (a ROM tem 512 MiB).
- O jogo lê o cartucho por offset (boot, `CARDi_ReadRomWithCPU`, comando 0xB7). Por isso, manter os offsets dispensou qualquer mudança no lado do jogo.
- O `tools/extract.py` gera o pacote em 2 s, mas só para o dump retail: o código é recompilado dele, e a tradução de fãs muda dados dentro das overlays.

**Runtime** (`runtime/src/rom.cpp`)
- Lê o pacote ou um `.nds` por mmap (`MapViewOfFile` no Windows), no lugar de carregar o arquivo inteiro em um `std::vector`. A interface virou `rom_read`/`rom_read32`.
- Sem argumentos, o `boej` procura o `boej.pak` na pasta do executável (`SDL_GetBasePath`) e depois na pasta atual. O erro explica como gerar o pacote.
- O `tools/build.py` faz um hardlink do pacote ao lado do executável. No `--dist`, copia o pacote, mas só quando ele mudou.

**Verificação**
- Rodando de outra pasta, sem argumentos, o quadro 8000 (tela de título) saiu idêntico byte a byte ao da execução com o `.nds`.
- O `boej.exe` no Windows, sem argumentos, faz 600 quadros em 2,2 s, contra 27,6 s antes: a ROM não é mais lida inteira por `\\wsl$`.
- Novo teste unitário: ida e volta do pacote com uma ROM sintética.

---

## 2026-10-22: Etapa 5: motor 3D

**Do título à história**: tocar em "はじめから" revelou dois bugs nas overlays.
- `overlay_set_active` marcava as páginas de 4 KiB a partir da base sem alinhar. A ov032 (0x02119F00, 0x8C0 bytes) não marcava a página 0x0211A, onde fica o `__sinit`, e a chamada indireta falhava.
- O jogo chama uma função da ov032 logo depois do `FS_EndOverlay`. No hardware o código continua na memória até outra overlay ocupar o lugar. Agora o `FS_EndOverlay` não desativa nada: cada página fica com a última overlay carregada nela.
- Depois disso vêm o aviso sobre ferramentas de modificação de save, a tela de nome (teclado por toque) e a abertura da história. Nesse ponto, `DISPCNT` A = 0x00010F08 (BG0 em 3D) e `POWCNT1` = 0x020F (motor A na tela de baixo).

**Geometria** (`runtime/src/gpu3d.cpp`)
- FIFO empacotado (0x04000400-0x0400043F, comandos sem parâmetro executados na hora) e portas diretas (0x04000440-0x040005FF), com buffers de parâmetros separados. Misturar os dois corrompia as matrizes.
- Pilhas de projeção, posição/vetor (31 níveis, flag de erro) e textura, com MTX_MODE 0-3. SCALE não afeta a matriz de vetor.
- Matrizes em 20.12, aplicadas a vetores linha. A matriz de clip é pos × proj, recalculada só quando muda.
- Vértices: VTX_16/10/XY/XZ/YZ/DIFF, COLOR, NORMAL com iluminação (4 luzes, difusa/ambiente/especular/emissão e tabela de brilho) e os modos de transformação de TEXCOORD (por texcoord, normal ou vértice).
- Polígonos: triângulos, quads e as duas strips (a triangle strip inverte a ordem nos ímpares; a quad strip usa v0 v1 v3 v2).
- Facing pelo produto vetorial em espaço de clip, como no melonDS. Culling pelos bits 6/7.
- Polígonos que cruzam o plano distante são descartados, salvo pelo bit 12. Recorte Sutherland-Hodgman nos 6 planos, em seguida viewport.
- BOX_TEST (conservador), POS_TEST, VEC_TEST, RAM_COUNT, CLIPMTX_RESULT/VECMTX_RESULT e GXSTAT (pilhas, erro, FIFO sempre vazio). A IRQ do GXSTAT dispara sempre que habilitada.

**Renderização**
- O `SWAP_BUFFERS` renderiza a lista no back buffer, que aparece no próximo VBlank. Assim, comandos enviados depois do swap já entram no quadro seguinte, como no hardware.
- Ordem: os opacos primeiro, depois os translúcidos, ordenados por Y (ou na ordem de envio, com o bit 0).
- Rasterização em leque de triângulos, com funções de aresta e interpolação perspectiva-correta (1/w) de cor e texcoords. Buffer Z (z/w → 24 bits) ou W.
- Os 7 formatos de textura (incluindo 4x4 comprimido), com repeat/flip/clamp. Modulate, decal, toon/highlight e sombra (stencil por polígono de ID 0).
- Alpha test, blending, regra de ID de translúcidos, atualização de profundidade dos translúcidos (bit 11), edge marking, névoa (tabela com interpolação, modo só-alpha) e cor/profundidade de limpeza.
- Ainda falta: anti-aliasing, wireframe (alpha 0 não desenha), polígonos de 1 ponto e o plano traseiro em bitmap.
- No 2D, o BG0 em modo 3D mostra o quadro 3D (rolado pelo BG0HOFS). Pixels translúcidos se misturam com a camada de baixo pelo próprio alpha. A captura de tela com fonte "só 3D" também usa o quadro 3D.

**Resultado**
- A abertura da história mostra a cidade em 3D: texturas, sprites-billboard, sombras dos personagens e a câmera em movimento, com os diálogos em 2D por cima.
- Depois vem a exploração livre, com o personagem andando pelo direcional.
- ~250 quadros/s sem janela na cena 3D, e a build de Windows funciona.
- A tela de cima fica preta nessas cenas por escolha do jogo (brilho mestre do motor B = 0x8010).

**Ferramentas**
- `NTR_LOG_3D`: polígonos, culling, recorte e histograma de comandos a cada 60 swaps.
- `NTR_SCREENSHOT_FRAMES`: vários quadros numa execução, com `%d` no caminho.
- `NTR_PEEK` lê MMIO do arquivo de registradores. Ler DISPSTAT pelo caminho normal avançava o tempo e reentrava no VBlank.

---

## 2026-10-22: Etapa 6: som

**O que o jogo usa.** Nos primeiros 12 mil quadros, o ARM9 mandou só 6 comandos SND:
- `SHARED_WORK`;
- `LOCK_CHANNEL 0xFFFF` (trava os 16 canais);
- `SETUP_ALARM` (alarme 0, 0x1474 ticks ≈ 10 ms, id 2) e `START_TIMER` só desse alarme.

Ou seja: o jogo não usa o sequenciador do SDK. Ele tem um mixer próprio no ARM9, ritmado por alarmes do driver de som, e esperava o primeiro alarme para começar. O HLE anterior só confirmava os comandos, então nunca começava.

**Driver** (`runtime/src/arm7_sound.cpp`, reescrito)
- Os alarmes contam em tempo emulado (1 tick = 64 ciclos do barramento). A mensagem PXI tem o formato do callback do ARM9 (`SNDi_PxiFifoCallback` → 0x0200C330): nº do alarme | id << 8. O id é conferido do lado do ARM9.
- Os empacotamentos vêm da descompilação das funções `SND_*` do ARM9:
  - PCM: `ch | timer<<16`, endereço, `len | shift<<22 | vol<<24`, `loopStart | pan<<16 | formato<<24 | loop<<26`, com tamanhos em palavras;
  - PSG/ruído: `vol | shift<<8`, `pan | timer<<8`, duty;
  - captura: destino, tamanho, flags nos bits 27-31;
  - `CHANNEL_TIMER/VOLUME/PAN` por máscara;
  - `START/STOP_TIMER` com máscaras de canal, captura e alarme.
- Pegadinha: o `timer` dos comandos é o **período** (512 → 32728 Hz). O valor do registrador (0x10000 − período) é calculado no ARM7.
- Canais: PCM8, PCM16, IMA-ADPCM (cabeçalho de 4 bytes, estado salvo no início do loop), PSG com duty de 8 passos e ruído por LFSR de 15 bits. Volume com divisor (1/2/4/16) e pan.
- Repetição, one-shot e captura do mix. O status dos canais vai para o shared work (+8) e o finished-command tag avança a cada lista.
- Os comandos do sequenciador (0-11) só geram um aviso, e o jogo não os usa.

**Mixer e saída**
- 32768 Hz estéreo, gerados a partir do tempo emulado (`sound_advance` no `advance_time`). As amostras saem por quadro para um `SDL_AudioStream`, que descarta o excesso quando o jogo roda acima da velocidade real.
- `NTR_WAV` grava a saída para testes sem janela; `NTR_MUTE` desliga o dispositivo; `NTR_DUMP_SND` lista cada comando.

**Como o jogo toca** (pelo dump de comandos):
- Música e vozes: o ARM9 mixa num anel PCM16 de 1024 amostras em loop nos canais 8/9 (32728 Hz) e reabastece meio anel a cada alarme de 0x2000 ticks.
- Áudio dos vídeos Mobiclip: blocos IMA-ADPCM one-shot nos canais 0/1. A música da abertura toca, embora a imagem ainda seja pulada.
- Efeitos: canais disparados com milhares de `CHANNEL_TIMER/VOLUME`.

**Verificação** (sem ouvir, pelo WAV):
- 8000 quadros geram 133,7 s de áudio, o mesmo que 8000/59,83.
- Espectrogramas mostram o jingle do aviso, a música da abertura, a do título, e música e efeitos na história.
- A razão RMS(derivada)/RMS = 0,30 indica sinal musical, não ruído.
- Nenhum comando sem implementação até a exploração.
- O `boej.exe` também grava o WAV.

---

## 2026-10-22: Etapa 7: vídeos Mobiclip

**Como o jogo toca os vídeos** (ov127, pela descompilação)
- O player do jogo lê o contêiner `.mods` (cabeçalho `MODSN3\n`, 256x192, 20 ou 24 fps). Cada quadro traz no fim a palavra do próximo: tamanho em `>> 14`.
- O decodificador recebe só o estado (r0) e devolve os bytes consumidos. O estado tem:
  - +0: ponteiro para os dados do quadro;
  - +4/+8: largura e altura;
  - +0x0C..+0x20: 6 planos Y (o atual e 5 referências);
  - +0x24..+0x38: 6 planos de croma, com Co e Cg lado a lado (128 + 128 bytes por linha);
  - +0x3C/+0x44: tabelas copiadas pelo jogo.
- A conversão YCoCg → RGB555 (`func_ov127_0212a9c0`) e o filtro de blocos (`0x0212c018`) são código C normal do jogo, já recompilado.
- Todos os 63 vídeos do jogo são 256x192, de uma tela só. A tela de cima preta durante a abertura é o comportamento esperado.

**O problema**
- O decodificador é o blob de assembly escrito à mão em 0x02130754 (0x659C bytes).
- Ele chama sub-rotinas pondo em `lr` um ponto de retorno mais adiante e saltando por tabelas de offsets (`add pc, rT, rB`). O modelo recompilado (`bx lr` = retorno da função C++) não consegue seguir isso.

**Solução: interpretador ARM** (`runtime/src/interp.cpp`)
- Interpretador ARMv5TE em estado ARM:
  - processamento de dados com todos os shifts;
  - MRS/MSR;
  - MUL/MLA e multiplicações longas, multiplicações DSP (SMLAxy etc.), QADD/QSUB, CLZ, SWP;
  - LDR/STR, LDRH/LDRSB/LDRSH/LDRD/STRD, LDM/STM;
  - B/BL/BX/BLX, SWI e MCR/MRC.
- `interpret_arm(c, entry)` executa até voltar ao `lr` da entrada. Ele busca as instruções da memória do guest, então funcionaria também com o código copiado para a ITCM.
- Thumb e LDM/STM no banco de usuário param com `unhandled` (o blob não usa).
- O hook `mobiclip_skip` virou `mobiclip_decode`, que roda o blob original no interpretador. É bit a bit o decodificador do jogo, sem reimplementar o codec.

**Resultado**
- A abertura (`op00f.mods`, 2000 quadros a 20 fps) toca inteira com imagem:
  - logo Mobiclip;
  - cenas animadas com a letra;
  - logo do jogo;
  - tela de título no fim, como antes.
- As cores conferem (conversão YCoCg do próprio jogo).
- Custo: 3000 quadros em modo rápido passaram de 6,7 s para 8,7 s, ~0,7 ms por quadro de jogo. O orçamento é de 16,7 ms.
- O build para Windows compila.

---

## 2026-10-22: Etapa 8: relógio (RTC)

**Protocolo** (pela descompilação de `RTCi_SendPxiCommand` e `RTCi_CallbackFromPxi`)
- O ARM9 manda o comando nos bits 8-14 da tag 5. O ARM7 responde `comando << 8 | resultado` (0 = sucesso). Respostas com `0x30xx` seriam a interrupção de alarme.
- As leituras ficam em memória compartilhada (literais em 0x0200B464-0x0200B470):
  - 0x02FFFDE8, data: ano BCD desde 2000 (bits 0-7), mês (8-12), dia (16-21), dia da semana (24-26). O SDK recalcula o dia da semana a partir da data.
  - 0x02FFFDEC, hora: horas (0-5), minutos (8-14), segundos (16-22), em 24 horas.
- Comandos: 0x10 data+hora, 0x11 data, 0x12 hora. O resto (status, alarmes e escritas, como o 0x27 que grava o status de alarme) é só confirmado.

**Implementação** (`runtime/src/arm7_rtc.cpp`)
- Usa a hora local do PC. Uma leitura é deixada na memória já no boot, como faz o firmware.
- `NTR_RTC="AAAA-MM-DD HH:MM:SS"` parte de um momento fixo e avança com o tempo emulado (ciclos / 33.513.982), para testes reproduzíveis.
- A tag 5 saiu da lista de serviços que só registram pedidos.

**Quem usa o relógio:** as overlays 15 (várias chamadas a `RTC_GetDate`/`RTC_GetDateTime`), 17 e 131 (`RTC_GetTime`). Nenhuma delas pede a hora no caminho testado até a exploração livre.

**Verificação**
- Chamada temporária ao `RTC_GetDateTime` do próprio jogo (com IRQ do PXI e callback do SDK), feita de dentro do escalonador de tarefas e removida depois.
- Hora do PC: 2026-10-22, quinta-feira (dia 4), 17:02:06.
- Com `NTR_RTC="2010-07-01 23:59:58"`: 2010-07-02, sexta-feira, 00:00:11. A virada do dia e o dia da semana estão certos.
- Builds Linux e Windows compilam.

---

## 2026-10-22: Atalhos para testar mais rápido

O pedido: um atalho de avanço rápido e outro para passar as mensagens.

**Atalhos** (`runtime/src/host.cpp`)

| Atalho | Teclado | Controle |
|---|---|---|
| Acelerar | Tab segurado (já existia) ou F2 liga/desliga | gatilho direito |
| A automático | C segurado ou F3 liga/desliga | gatilho esquerdo |

- **Acelerar** tira o limite de 59,83 Hz. A janela só redesenha 1 de cada 4 quadros, para o desenho não segurar a velocidade. O jogo continua renderizando todos os quadros.
- **A automático:** A fica 3 quadros apertado e 3 solto, então o jogo vê um novo toque a cada 6 quadros. Ele soma com o teclado, o controle e o `NTR_INPUT`. Como também confirma menus, convém desligá-lo antes de escolhas.
- O título da janela mostra `[>> acelerado]` e `[A automatico]` quando estão ligados.

**Verificação**
- Teste temporário (removido depois) injetou F2 e F3 como eventos SDL na janela.
- O A automático alterna certo: quadros 12-14 com A, 15-17 sem.
- Acelerado com janela: 1500 quadros em 6,1 s, cerca de 245 fps, ~4x o normal.
- Ao desligar no quadro 1500, volta a 60 fps.
- Windows compila.

---

## 2026-10-22: Diagnóstico: log em arquivo, gravação de sessão, F8 e watchdog

O relato: na parte do flashback do Endo, a tela fica toda branca e o jogo parece travar. O terminal só mostrava overlays (… 0, 127, 126, 129, 126), sem erro. O pedido: logs melhores e em arquivo.

**Primeira análise**
- O roteiro de teste para na exploração livre (quadro ~14000). Não alcança o flashback sem saber o caminho.
- A única instrução não traduzida da ov129 (que carrega logo antes) é dado depois de um desvio sempre tomado (`__sinit`). Não é a causa.
- A sequência do log mostra um vídeo (ov127 e a thread do player) tocando antes da ov129.
- Sem reproduzir, a causa fica em aberto. A solução foi dar ferramentas para que uma sessão real possa ser repetida aqui.

**`runtime/src/diag.cpp`**
- **Log em arquivo:** `boej.log` ao lado do executável. `NTR_LOG_FILE` muda o caminho; vazio desliga.
  - Cada linha leva o número do quadro.
  - `NTR_LOG` vira `log_printf` (terminal + arquivo, com mutex e flush por linha). `log_detail` só vai para o arquivo.
  - A sessão anterior fica em `boej.old.log`.
  - Os erros do `main` (pak ausente, janela) também vão para o log.
- **Arquivos abertos:** hooks em `FS_OpenFileEx` (caminho) e `FS_OpenFileFast` (id) registram cada arquivo, só no arquivo de log.
- **Falhas:** handlers de SIGSEGV/SIGILL/SIGFPE/SIGABRT, e `SetUnhandledExceptionFilter` no Windows. Gravam o quadro e um dump de estado.
- **Watchdog** (só com janela): uma thread nota se passam 5 s sem quadro, grava um dump e avisa quando os quadros voltam.
- **Dump de estado** (também no F8, junto com uma captura de tela):
  - DISPCNT, MASTER_BRIGHT, POWCNT1, BLDCNT/BLDALPHA/BLDY dos dois motores;
  - VRAMCNT, DISP3DCNT, IME/IE/IF;
  - overlays ativas (`overlay_active_list` em cpu.cpp);
  - tarefa atual do jogo;
  - threads do SDK com o estado de cada uma (OSThreadInfo em 0x01FF81AC: +4 atual, lista por +0x68, estado em +0x64).
- **Gravação de sessão:** `boej-replay.txt` no formato do `NTR_INPUT` (um intervalo por linha, gravado assim que termina).
  - O cabeçalho traz `# rtc <início do relógio>` e o save de partida, copiado para `boej-replay.sav`.
  - Grava sempre que há janela e nenhuma entrada roteirizada; `NTR_RECORD` força a gravação.
  - `NTR_REPLAY=arquivo` repete a sessão.
  - O estado gravado no quadro F é o que o jogo vê até o quadro F+1: depois dos eventos, ou do roteiro sem janela.

**Determinismo**
- O relógio agora sempre parte de um instante fixo e avança com o tempo emulado. O início é a hora do PC no boot, ou `NTR_RTC`, ou o que veio na gravação.
- Assim a execução depende só do início do relógio, do save e da entrada. O avanço rápido não muda nada, porque só tira o limite de ritmo.

**Verificação**
- Gravei o roteiro da história (14000 quadros) com `NTR_RECORD` e repeti pela gravação. As capturas dos quadros 9000 e 14000 ficaram **idênticas byte a byte**.
- `boej.log` com quadros e 324 aberturas de arquivo (`/data_iz/script/eve.pkb`, `/data_iz/sound/J14.SAD`…).
- SIGSEGV enviado a uma sessão com janela: `[fatal] … at frame 350` mais o dump completo no log.
- Watchdog: uma pausa temporária de 7 s no quadro 200 gerou o aviso e o dump, e "frames are coming again" no 235. A pausa foi removida depois.
- `boej.exe` numa pasta do C: grava `boej.log` e `boej-replay.txt` ao lado do executável.
- No MinGW, o atributo de formato virou `gnu_printf` (`NTR_PRINTF_FORMAT`), por causa do `%zu`.

**Próximo passo:** com o `boej-replay.txt` + `boej-replay.sav` (ou o `.old`) da sessão do flashback, repetir aqui até a tela branca e investigar com os dumps.

## 2026-10-22 — Tela branca no flashback do Endo: DS Protect (antipirataria)

**Reprodução.** O usuário jogou até o flashback (jogo novo, ~22000 quadros), apertou F8 na tela branca e mandou `boej.log` + `boej-replay.txt`. A repetição aqui deu a captura do quadro 21826 **idêntica byte a byte** à dele.
- Dump: `MASTER_BRIGHT A 4010 B 4010` (as duas telas em branco total), quadros normais, nenhuma thread presa. O fade de entrada nunca começava.
- Logo antes, a ov129 carregava. Ela é inteira DS Protect.

**Como o DS Protect é chamado** (ov131 0x021490F8, ao entrar na cena):
- Seis "portões" de 0x3C bytes (0x0212AD60…0x0212AE8C, e outros 11 iguais) põem em r12 o endereço de um bloco de parâmetros e saltam com `stmdb sp!,{r12}` … `ldmia sp!,{pc}` para 0x0212B7A8.
- Esse despachante descriptografa a função real (0x0212B610), chama, criptografa de novo (0x0212B6D0) e volta ao chamador.
- Cada detecção (0x0212A9C0…) soma o resultado de duas verificações. Se a soma não for múltipla de 241, chama o callback (r0) com r1 = função de penalidade da ov131 (0x02148FF8, 0x02149038, 0x02149078). As versões "Not" funcionam ao contrário.

**Três problemas, achados com hooks temporários (já removidos) que registravam o retorno dos portões e as penalidades:**
1. **Recompilador:** o `ldmia sp!,{pc}` virava `return`, então o portão voltava sem rodar nada e o jogo via o ponteiro do callback como resultado. Agora, numa função ARM que nunca guarda lr, um `ldmia sp!,{pc}` (só pc) é salto indireto. No código gerado, só os 17 portões da ov129 mudaram. A primeira versão, sem exigir "só pc", também mudava funções cujo lr é guardado por outro pedaço; foi descartada.
2. **Detecção de flashcart** (0x0212BACC): lê o cartucho direto (comando B7 via ROMCTRL) em 0x1000/0x1200/0x1400 e compara com 0x8000/0x8200/0x8400 lidos pelo SDK. Num cartucho real, B7 abaixo de 0x8000 devolve os dados de 0x8000 + (addr & 0x1FF). O `card_start` (io.cpp) agora faz igual.
3. **Detecção de emulador** (0x0212B824): falha com MAC zerado, ou com o MAC padrão dos emuladores 00:09:BF:00:00:31 junto com aniversário 1/1 e mensagem vazia. O boot agora grava o MAC 00:09:BF:4E:54:52 em 0x027FFCF4.

**Resultado:**
- Os seis portões passam e nenhuma penalidade é chamada.
- O flashback segue: o fade abre, e a fala da mãe ("…守! 守ー 起きなさい!") aparece e fica esperando o A, porque a gravação acaba ali.
- O roteiro da história continua idêntico byte a byte nos quadros 9000 e 14000.

## 2026-10-22 — Crash ao iniciar a primeira partida (contra os Outlaws, para salvar o Toramaru)

**Sintoma.** No quadro 30681, ao começar a partida, o log mostra `[cpu] unhandled at 0213A3AC: indirect call to unknown address`; lr 01FF9D30 (ITCM).

**Causa.** 0x0213A3AC é `func_ov126_0213a3ac`, e a ov126 continuava carregada. A tabela de overlays ativas era por página de 4 KiB:
- a ov126 termina em 0x0213ACC0 e a ov132 começa exatamente ali, na mesma página 0x0213A000;
- ao carregar a ov132 (quadro 29912), a página inteira passava a ser dela, e as funções da ov126 entre 0x0213A000 e 0x0213ACBF ficavam inalcançáveis.

**Correção** (cpu.cpp). A tabela agora tem um `uint16_t` por bloco de 32 bytes da RAM principal (alinhamento das overlays), 256 KiB no total.

**Verificação:**
- A repetição da sessão do usuário passa do quadro 30681 e a partida começa (placar 0×0, 15:00, campo com os jogadores).
- O roteiro da história continua idêntico byte a byte nos quadros 9000 e 14000.

## 2026-10-22 — Mapa da tela de cima não aparecia: tabela de `switch` cortada pelo recompilador

**Sintoma.** Na exploração, a tela de cima ficava preta. O dump mostrou o motor B (tela de cima) com BG0 + OBJ ativos, mas a VRAM de BG do banco H zerada e a OAM do motor B toda escondida.

**Investigação** (instrumentação temporária, já removida):
- Armadilha de escrita em BG/OBJ/OAM do motor B: depois da entrada no campo (quadro ~2136), só houve limpezas e a carga dos gráficos de OBJ. O desenho do mapa nunca acontecia, e o `map2d.pkb` (arquivo 398) nunca era aberto; só o índice `map2d.pkh`.
- Com o perfilador (`--trace`, `NTR_PROFILE`), achei o objeto do mapa (ov000, atualizado por `func_ov000_020c9110`). Ele ficava preso no estado 9: entrava com 9 e saía com 9.
- No original, `case 9` sempre termina em estado 3. O código gerado só tinha `case 0..2`.

**Causa.** `switch_case_count` (translator.cpp) só aceitava o `cmp rN, #max` logo antes do `addls pc, pc, rN, lsl #2`. Aqui havia um `mov r5, #1` no meio:
- sem o `cmp`, o recompilador contava a tabela até a primeira entrada que não fosse `b`;
- a entrada 3 é um `ldmia sp!, {…, pc}` (retorno), então só sobravam 3 casos, e os estados 3–9 caíam no default, que retorna.

**Correção.** O `cmp` vale até 24 bytes antes do dispatch condicional, desde que as instruções no meio sejam processamento de dados sem S, incondicionais e sem escrever em rN.
- Mudaram 10 tabelas no jogo, todas conferidas com o `cmp`: #9, #8, #8, #14, #9, #5, #5, #5, #6 e #8.
- Algumas tinham perdido casos reais, como a do mapa. Outras tinham casos a mais (código depois da tabela), o que era inofensivo.

**Resultado:**
- O mapa da tela de cima aparece: nome da área (住宅街 / 未来ストリート), o mapa com marcadores e o objetivo ("風丸たちと合流だ！スポーツショップへ！").
- Gravações feitas antes desta correção deixam de repetir a mesma sessão, porque agora o jogo se comporta de outro jeito.

**Ferramentas que ficaram:**
- O dump de estado agora traz os nove VRAMCNT (A–I) e BG0–3CNT dos dois motores.
- Cada captura de `NTR_SCREENSHOT_FRAMES` também grava o dump, como no F8.

## 2026-10-22 — Etapa 9: Wi-Fi/DWC e comunicação sem fio desativados

**Onde o jogo usa o rádio.** Três overlays chamam a biblioteca WM do SDK (main, 0x02011E14 em diante):
- ov015: DWC/Nintendo WFC (strings "NINTENDOWFC", "Wayport", "FREESPOT");
- ov017 e ov128: provavelmente a comunicação local (código Thumb).

Também há uma função do jogo em main (0x0203E004, chamada de 0x0204655C) que abre a sessão sem fio. Todas passam por `WM_Initialize` (0x020130B4).

**Protocolo** (lido no código):
- O ARM9 pega um buffer de comando de um pool (0x02096BE0, 10 × 0x100, bit 0x8000 = livre), escreve `[0]` = id da API e os argumentos, e manda o ponteiro pela FIFO com a tag 10 (WMW).
- O ARM7 escreve o resultado no mesmo buffer (`[1]` = código de erro) e devolve o ponteiro. O callback de recepção (0x02012344) chama a função registrada para aquela API.

**Problema.** O runtime registrava a tag 10 só para log. Assim o `WM_Init` achava a biblioteca do ARM7 pronta, e qualquer pedido ficaria sem resposta, com o jogo esperando para sempre.

**Decisão.** Não registrar a tag 10.
- O `WM_Init` (0x02011E14) testa `PXI_IsCallbackReady(10, ARM7)` antes de tudo e devolve 4 (`WM_ERRCODE_WM_DISABLE`). É a mesma resposta de um console cujo ARM7 não tem o sem fio. Nenhuma outra parte do jogo consulta a tag 10.
- O `WM_Initialize` repassa esse erro, e a função do jogo em 0x0203E004 trata qualquer resultado diferente de 2 (`OPERATING`) como falha e devolve 0.
- O DWC (ov015) inicializa pelo mesmo `WM_Initialize`, então a conexão Wi-Fi também falha logo no começo.
- Responder com erro a cada comando, em vez disso, levaria as máquinas de estado do WM a tentar `WM_End` e repetir. O "indisponível" logo no início é mais simples e fiel.

**Verificação:**
- Um teste temporário (já removido) chamou o `WM_Init` e o `WM_Initialize` do próprio jogo no quadro 300: os dois devolveram 4 na hora.
- O roteiro da história continua idêntico byte a byte no quadro 14000.
- Ainda não vi os menus de comunicação dentro do jogo. Eles pedem um save ou bem mais tempo de jogo; fica para o teste do usuário (a mensagem de erro do próprio jogo deve aparecer, sem travar).

## 2026-10-22 — Etapa 10: resolução interna do 3D, anti-aliasing e wireframe

**Resolução interna** (`NTR_3D_SCALE`, 1 a 4; padrão 2 com janela e 1 sem janela, para os testes continuarem no tamanho nativo):
- **3D** (gpu3d.cpp): os buffers de cor, alfa e atributos agora são do tamanho 256·N × 192·N, e os vértices são multiplicados por N só na rasterização. Na troca de quadro sai também uma cópia nativa (uma amostra no centro de cada pixel nativo), que é o que o motor 2D e a captura de tela do DS leem. O jogo vê a mesma imagem 3D em qualquer escala.
- **2D** (gpu2d.cpp): cada linha continua sendo desenhada e composta em 256 pixels.
  - Para a janela, as linhas do motor A que mostram 3D são compostas de novo em cada sub-linha: o 3D grande, as camadas 2D esticadas e os mesmos efeitos (alfa do 3D, blending, janelas, brilho mestre). O `compose` ganhou escala e uma fonte opcional para o BG0. O BG0HOFS é multiplicado por N.
  - As outras linhas (2D puro, motor B, tela desligada) são repetidas N×N.
- **Host:** `host_present(top, bottom, scale)`, com textura do tamanho certo criada sob demanda. As capturas (F12, F8 e as roteirizadas) saem no tamanho da janela.
- **Marcação de borda:** os vizinhos ficam a N pixels, para o contorno manter a espessura de 1 pixel nativo.

**Anti-aliasing** (DISP3DCNT bit 4; o jogo liga, com 0x1B):
- Cada pixel opaco guarda o que havia embaixo (cor e alfa) e a cobertura: 0,5 na borda do polígono e 1 a meio pixel para dentro. A distância é calculada só nos lados do polígono, não nas diagonais da triangulação em leque.
- Uma passada final mistura com o que está embaixo só nas silhuetas, isto é, onde um vizinho tem outro ID de polígono ou não é pixel opaco. Sobre o fundo vazio, a cobertura vira o alfa do 3D, e a camada 2D de baixo aparece.
- É uma aproximação, conservadora de propósito: bordas entre polígonos do mesmo modelo continuam sólidas, para não aparecerem emendas. No campo, a 1×, poucos pixels mudam.

**Wireframe** (alfa 0): antes esses polígonos eram ignorados. Agora só a borda é desenhada, opaca e com 1 pixel nativo de largura.

**Desempenho** (roteiro da história, 3000 quadros, sem janela): 3,2 ms/quadro a 1×, 4,0 a 2×, 5,0 a 3× e 6,5 a 4×. O orçamento é 16,7 ms.

**Verificação:**
- No campo (quadro 14000), a 2× e a 4× o cenário fica liso (calçada, meio-fio, poste, carro). Os personagens mantêm o pixel art da textura, e o ícone 2D é esticado.
- Telas 2D (quadro 9000) saem iguais em qualquer escala.
- A 1×, a imagem difere da versão anterior só em poucos pixels de silhueta (anti-aliasing).

**Ajuste: avanço rápido mais lento com a resolução maior.** O usuário notou que o avanço rápido ficou mais lento. A janela só mostra 1 de cada 4 quadros no avanço, mas todos eram renderizados a N× e recompostos em tamanho grande.
- Agora, durante o avanço, o 3D renderiza no tamanho nativo e a imagem grande não é montada (`host_fast_forward()`).
- A escala muda só no `render_frame`. O quadro da frente mantém o tamanho até a troca (`g_front_scale`), então ligar ou desligar o avanço não apaga a imagem.
- Teste com um gancho temporário (já removido) que ligava e desligava o avanço a cada 500 quadros: as capturas mudam de 512×768 para 256×384 e voltam, sem quadro em branco.
- No avanço, o custo volta ao do modo nativo (cerca de 3,2 ms por quadro, contra 4,0 ms a 2×).

## 2026-10-22 — Crash na tela de vitória, FPS baixo e som engasgando em cenas 3D pesadas

O usuário jogou do começo até a luta contra os que importunavam o Toramaru, apertou F8 nos pontos em que o som engasgava (quadros 16691, 20252 e 34869) e mandou o log e a gravação. A repetição bate byte a byte com as três capturas do F8.

**Crash no quadro 35591** (tela バトル勝利, ov083): `indirect call to unknown address` em 0x0211AD48.
- Era outra forma de `switch`: `cmp r0,#0xa; ldmiahi sp!,{…,pc}; mov r4,r8; add pc,pc,r0,lsl #2`. O limite vem de um retorno condicional (não de um `bhi`), o despacho é incondicional, e as primeiras entradas da tabela também são retornos. Sem o limite, o recompilador não reconheceu a tabela, e o caso 8 virou chamada para um endereço no meio da função.
- `switch_case_count` reescrito: para cada `cmp rN,#max` candidato, olha para a frente até o despacho. Ele vale se o despacho for LS/LE com as flags intactas, ou se houver uma saída HI/GT (desvio ou `ldm` com pc) logo depois dele com as flags intactas. Nada no caminho pode escrever em rN.
- A forma com sinal (`cmp r1,#9; bgt; cmp r1,#0; addge pc`) continua funcionando: a primeira versão parava no `cmp #0` e encolhia 4 tabelas; foi corrigida antes de seguir. No código gerado, só a tabela da ov083 mudou (casos 0–10).
- O teste de `ldr pc,[pc,rN,lsl #2]` usava a máscara `0x0FFF0FF0`, que nunca casava com `0x079FF100` (o compilador avisava). Agora é `0x0FFFFFF0`. O jogo não usa essa instrução, então nada mudou.
- Agora a tela de vitória mostra os pontos, os "level up" e o item (赤いコイン).

**FPS baixo e som engasgando.** Medição por quadro na repetição (sem janela, a 2×): média de 12,3 ms, 14.031 quadros acima de 16,7 ms e picos de 53 ms perto das marcas (mapa 3D do capítulo, flashback com imagens grandes translúcidas, supertécnica Dragon Crash). Com o `perf`, 78% do tempo estava no rasterizador (`draw_polygon` 49%, `sample` 29%) e 13% na recomposição a 2×. Quando um quadro passa de 16,7 ms o jogo atrasa e o buffer de som esvazia: o engasgo vinha daí.

Otimizações, mantendo a imagem idêntica:
- **Faixa por linha:** cada triângulo calcula, em cada linha, o intervalo de x onde os centros podem estar dentro (alargado em 1 pixel de cada lado). O teste exato por pixel continua o mesmo, por isso o resultado não muda.
- **Estado por quadro:** as views de textura e paleta são buscadas uma vez por quadro (antes, uma chamada por texel), o DISP3DCNT é lido uma vez por polígono e não mais por pixel, e `VramView::ptr` só divide quando o offset passa do tamanho.
- **Faixas em paralelo:** um pool de até 8 threads (`NTR_3D_THREADS`). A thread k desenha as linhas y com y % N == k, passando por todos os polígonos na ordem da lista, então a imagem é a mesma com qualquer N. O pós-processamento (marcação de borda, AA, névoa) roda numa segunda passada, depois que todas as faixas terminam, porque lê as linhas vizinhas. Ele agora escreve no lugar, já que lê só o buffer de atributos.
- O pool nunca é destruído e as threads ficam desanexadas: com o pool estático, a saída do programa travava ao destruí-lo com as threads esperando.

Resultado (sessão inteira, 36.000 quadros a 2×):

| | antes | 1 thread | multi-thread |
|---|---|---|---|
| média por quadro | 12,3 ms | 10,6 ms | 6,5 ms |
| quadros acima de 16,7 ms | 14.031 | 7.807 | 6 |
| perto das marcas (média / pico) | 23 / 53 ms | 19 / 42 ms | 7,7 / 14 ms |

- Imagens de referência (8 quadros pesados, a 1× e a 2×) **idênticas byte a byte** antes e depois. O roteiro da história continua idêntico no quadro 14000.

**Diagnóstico novo:** com janela, cada segundo que tiver quadros acima de 16,7 ms (fora do avanço rápido) gera `[perf] N frames took longer than 16.7 ms in the last second (worst X ms, frame F)` no `boej.log`. Testado no WSLg a 4× com uma thread só.

## 2026-10-23 — Crash ao abrir o menu de save, cópias curtas de memória e pontos invisíveis na recarga de TP

O usuário jogou até depois da primeira partida, apertou F8 num ponto azul de recarga de TP (quadro 91921, a caixa "ねっけつ ___P" sem o número) e o jogo fechou ao abrir o menu para salvar (quadro 105317). A repetição bate byte a byte com a captura do F8.

**Crash no menu (ov061, 0x0211A954).** Outra tabela de `switch` descartada: entre `cmp r1,#0xe` e `addls pc` havia um `ldrh r0,[r0]`. A regra só aceitava processamento de dados no meio, mas loads/stores não mexem nas flags. Agora `keeps_flags` aceita processamento de dados sem S e loads/stores de palavra e meia-palavra, e `writes_reg` também reconhece `ldrh` em rN. Isso também consertou uma tabela da ov016 (0x02106AC0, casos 0–4).

**Duff's device nas cópias do SDK** (0x02007A1C, 0x02007C60, 0x02007F50): para 1 a 8 bytes, entram no meio de uma sequência desenrolada com `rsb r3,r2,#8; add pc,pc,r3,lsl #2` (ou `lsl #3`). O limite vem de outro registrador, então nenhuma regra servia, e o salto viraria crash. Agora existe `straight_line_cases`: se a tabela não é de desvios, os casos são as entradas a cada 4 ou 8 bytes até a primeira saída incondicional, e nenhuma instrução no caminho pode ser desvio. Os três viraram `switch` de 9 casos (o 8 é o `bx lr`). O único `add pc` restante está nas divisões, que rodam em HLE. Uma varredura de todas as tabelas comparou o número de casos com o `cmp` que limita cada uma; as formas `cmp; bgt; subs; addpl` batem com X − base.

**Pontos invisíveis.** Investigação (ganchos temporários, já removidos):
- A tela de baixo do campo é **toda 3D** (com o 3D desligado fica preta). A caixa é um quadrilátero texturizado, e cada dígito é um quadrilátero de 8×16 com uma tira de textura de dígitos (0x6E836450, 8×256, 16 cores).
- No caminho foram descartadas outras causas: o `sprintf` do jogo (MSL, 0x02023C40) formata "%7d" certo; a conversão para caracteres largos (ov016 0x020F1F5C) também; a busca de glifos (`func_020182ac`) nunca falhou; as fontes têm os dígitos; nenhum DMA temporizado é usado.
- Os dígitos tinham **a mesma profundidade** do painel (204288) e chegavam depois dele na lista, então o teste "menor que" os rejeitava.

**Causa: faltava a ordenação de polígonos do hardware.** O DS desenha os opacos primeiro, ordenados pela linha de baixo e depois pela de cima, e os translúcidos depois, ordenados do mesmo jeito, exceto com o bit 0 do `SWAP_BUFFERS` (ordem manual). O port só ordenava os translúcidos e deixava os opacos na ordem de envio. Agora a chave é `(linha de baixo << 8) | linha de cima` em linhas inteiras, com `stable_sort`, para os empates manterem a ordem de envio. Os dígitos (até a linha 118) passam a ser desenhados antes do painel (até a 128), e o painel, na mesma profundidade, não os cobre.

**Resultado:**
- A caixa mostra "ねっけつ 203P".
- O menu de save abre. Os campos (nível do time, なかま, tempo, nome, vitórias) ficam em branco porque mostram o save que já existe no slot, e nessa sessão o jogo nunca tinha salvado. Falta conferir depois de salvar de verdade.
- O roteiro da história continua idêntico byte a byte no quadro 14000.

## 2026-10-23 — Etapa 11: configurações (`boej.ini`) e controles remapeáveis

**Arquivo de configurações** (`runtime/src/config.cpp`): `boej.ini` ao lado do executável (`NTR_CONFIG` escolhe outro). É um INI simples (`[seção]`, `chave = valor`, comentários com `;` ou `#`, chaves sem diferença de maiúsculas).
- Os padrões são o próprio texto do arquivo, embutido no executável. Ele é lido primeiro, e o arquivo do jogador por cima. Assim, um arquivo antigo ou com chaves apagadas continua recebendo o padrão no que faltar.
- Na primeira execução com janela, o arquivo é criado com esse texto, comentado em português.
- Valores inválidos vão para o `boej.log` com arquivo e linha (`[config] boej.ini:3: "9" is not a number from 1 to 4`), e o padrão é usado no lugar.
- Sem janela, o arquivo só é lido com `NTR_CONFIG`, para os testes e as repetições não dependerem das configurações de quem joga. As variáveis `NTR_SCALE`, `NTR_3D_SCALE` e `NTR_MUTE` continuam com prioridade.

**Opções:**
- `[video]`: `window_scale`, `resolution_3d` (1 a 4), `fullscreen`, `filter` (`nearest`/`linear`, a escala da textura no SDL) e `integer_scale` (`SDL_LOGICAL_PRESENTATION_INTEGER_SCALE`).
- `[audio]`: `volume` de 0 a 100 (ganho do `SDL_AudioStream`; o WAV do `NTR_WAV` não muda).
- `[keyboard]` e `[gamepad]`: uma linha por botão do DS e por atalho (`fast_forward`, `fast_forward_toggle`, `turbo`, `turbo_toggle`, `screenshot`, `debug_dump`, `fullscreen`), com várias entradas separadas por vírgula. Vazio desliga.
  - Teclas pelos nomes do SDL (`SDL_GetKeyFromName`).
  - Controle: botões pela posição (`south/east/west/north`, para "east" ser o mesmo botão em qualquer controle) ou pelos nomes do SDL (`start`, `back`, `dpup`...). Eixos com direção (`lefty-`), acionados a meio curso. Por padrão, o analógico esquerdo também move o direcional (novo).
- Atalho novo: **F11** alterna a tela cheia.

**Entrada reescrita no host:** cada fonte (teclado e controles) calcula a máscara das ações seguradas, e a combinação das duas define os botões do DS e os atalhos de segurar. Os atalhos de apertar (alternar, captura, F8, tela cheia) disparam na borda de subida da máscara combinada. Isso substituiu as teclas fixas (`key_bit`/`gamepad_bit`) e os campos separados do controle (`pad_keys`, `ff_pad`, `turbo_pad`).
- Os controles abertos ficam numa lista e são fechados quando desconectados (antes nunca eram).
- Ao perder o foco, a janela solta todas as teclas: o key-up vai para outra janela, e antes o botão ficava preso.

**Verificação:**
- O roteiro da história, sem janela, continua idêntico byte a byte nos quadros 9000 e 14000.
- Com janela (WSLg), sem arquivo: o `boej.ini` criado é igual ao texto embutido.
- Arquivo com erros de propósito (`resolution_3d = 9`, `filter = blurry`, `fullscreen = talvez`, tecla e eixo inexistentes, linha sem `=`): cada um gerou o aviso com a linha certa, o 3D ficou em 2× e a janela abriu a 3× (768×1152).
- Gancho temporário (já removido) que injetava eventos de teclado no SDL, com `A = K` e `B =`: K apertou A, Z não fez nada, ↑ apertou UP, perder o foco soltou tudo, F2 ligou o avanço e F11 ligou a tela cheia.
- Não testado: controle físico (não há um no WSL). O caminho é o mesmo das teclas, com o estado lido por `SDL_GetGamepadButton`/`SDL_GetGamepadAxis`.
- Build de Windows compilada sem avisos (copiada para `build/dist-win`).

**Próximo passo** pelo plano: release portátil para Windows (pacote com `boej.exe`, `SDL3.dll` e um jeito de gerar o `boej.pak` sem Python, a partir do dump do jogador).

## 2026-10-23 — Etapa 12: pacote portátil para Windows; o executável prepara o `boej.pak` sozinho

**Primeira execução sem Python** (`runtime/src/setup.cpp`, `host_first_run` em host.cpp):
- Sem `boej.pak`, o jogo, com janela, mostra uma mensagem ("Escolher o dump..." / "Sair") e abre o diálogo de arquivo do sistema (`SDL_ShowOpenFileDialog`, filtro `.nds`).
- Um `.nds` passado na linha de comando, que é o que acontece ao arrastá-lo para cima do `boej.exe`, faz o mesmo sem perguntar. Se o pacote já existe, um `.nds` na linha de comando roda direto, como antes (uso de desenvolvimento).
- O dump é conferido por SHA-1 (implementação própria; conferida com o `sha1sum` num arquivo de tamanho não múltiplo de 64). Só o retail gera pacote:
  - a tradução de fãs recebe "versão modificada que ainda não é suportada";
  - um arquivo qualquer recebe o SHA-1 encontrado e o esperado.
- O pacote é gravado ao lado do executável, por um `.tmp` renomeado no fim, no mesmo formato do `tools/ntr/pak.py` (mesmas faixas, fusão e alinhamento).
- O trabalho roda numa thread. A janela continua respondendo e mostra uma barra de progresso, com texto pela fonte de depuração do SDL (só ASCII). A metade inicial é o hash, a outra a gravação.
- Em erro, o diálogo volta a aparecer. Fechar a janela sai.
- A tabela de dumps conhecidos fica no C++. Um teste novo confere que ela bate com o `config/boej/dumps.json`.
- Para isso, a janela agora abre antes da ROM (`host_init` vem primeiro no `main`).

**Correções que a versão portátil pedia:**
- **Save ao lado do executável.** O padrão era `saves/boej.sav` relativo à pasta atual. Abrindo por um atalho, ou arrastando o dump para o executável, a pasta atual pode ser outra, e o save "sumiria". Agora é `<pasta do executável>/saves/boej.sav`. Um save que só exista em `saves/` da pasta atual, onde as versões anteriores gravavam, é copiado uma vez, e o original fica onde está.
- **Caminhos com acentos no Windows.** Com `std::string`, o `fopen`/`fs::path` interpretam o caminho na página de código ANSI. Então log, gravação da sessão, configurações, capturas e save falhariam numa pasta como `C:\Users\João`.
  - Agora há `fs_path`/`utf8_string`/`open_file` (UTF-8 → `_wfopen` no Windows), usados em todos esses lugares.
  - Os argumentos vêm de `CommandLineToArgvW`, convertidos para UTF-8.
- **Console:** aberto pelo Explorer, o console pertence só ao `boej.exe` (`GetConsoleProcessList` == 1) e é escondido (`FreeConsole`). De um terminal, a saída continua nele, e `NTR_CONSOLE=1` mantém o console.

**Build:** `tools/build.py --windows --zip` gera `build/ie3ogre-recomp-win64.zip` (14 MiB), com `boej.exe`, `SDL3.dll` e `LEIA-ME.txt` (`game/LEIA-ME.txt`: primeira vez, arquivos criados, controles). Ele não leva o `boej.pak`. O executável tem código do jogo recompilado, então o zip continua sendo de uso pessoal.

**Verificação:**
- Linux, executável copiado para uma pasta vazia, com o dump retail como argumento: o `boej.pak` gerado ficou **idêntico byte a byte** ao do `tools/extract.py`, e o jogo rodou 600 quadros a partir dele.
- Na segunda execução, sem argumentos, a partir de outra pasta atual com um `saves/boej.sav`: o save foi copiado para a pasta do executável e carregado.
- Erros (gancho temporário, já removido, chamando `pak_create` direto): tradução de fãs, arquivo aleatório de 1 MB e arquivo inexistente deram as mensagens certas, e nenhum `.tmp` ficou para trás.
- **Windows** (`boej.exe` do zip, via interop do WSL), numa pasta `%TEMP%\Jogo ção` com o dump `dump ção.nds`:
  - o pacote saiu idêntico byte a byte;
  - log, `boej.ini` e gravação da sessão foram criados na pasta com acento;
  - preparação + 300 quadros em 8 s;
  - a segunda execução, sem argumentos e sem o dump, abriu pelo pacote;
  - pasta apagada depois.
- O roteiro da história, sem janela, continua idêntico byte a byte nos quadros 9000 e 14000. Testes Python: 10, todos passando.
- **Não testado:** o caminho da mensagem e do diálogo de arquivo, que precisa de clique. Fica para o usuário conferir no Windows, abrindo o `boej.exe` numa pasta sem `boej.pak`.

## 2026-10-23 — Etapa 13: launcher e releases sem nada do jogo (formato do gen1recomp)

**O pedido.** Releases parecidas com as do [gen1recomp](https://github.com/bryanthaboi/gen1recomp):
- um pacote por plataforma, com o `sha256sums.txt`;
- nenhum dado do jogo no pacote;
- um launcher que pede a ROM uma vez, confere o SHA-1, prepara tudo e depois só abre o jogo;
- atualizações dentro do app.

A diferença: lá o motor é Lua escrito à mão, mas aqui o `boej.exe` *é* o código do jogo recompilado. As decisões do usuário:
1. o launcher recompila e compila **no PC do jogador**, e a release não leva nenhum código do jogo;
2. os dados ficam ao lado do executável;
3. a primeira versão tem configurações na interface, checagem de atualizações, release pelo CI e um espaço reservado para mods.

**Viabilidade, medida antes de escrever o launcher:**
- **Extração sem Python:** o `dsd rom extract` (v0.12.1, MIT, binário oficial para Windows) dá o ARM9, a ITCM/DTCM e as overlays já descomprimidas. A ov129 sai com as funções do DS Protect decifradas, a única overlay que precisa disso. Recompilando a partir dessa extração, o código gerado ficou **idêntico** ao atual. A única diferença nos módulos é o campo de tamanho comprimido nos module params, que o dsd zera e não é código.
- **Compilador do jogador:** llvm-mingw 20260922 (clang + libc++, Apache 2.0). O código gerado (918 mil linhas) compila sem nenhum aviso: 342 s de CPU, ou 27 s com 16 threads. O `boej.exe` resultante (28 MB, depende só do `SDL3.dll`) deu a mesma imagem da build GCC no Windows, com a mesma velocidade.

**Biblioteca `ntr-common`** (usada pelo jogo e pelo launcher), com o header `ntr/common.h`:
- `files.cpp`: o `map_file` e os auxiliares UTF-8 saíram do `rom.cpp`;
- `config.cpp`: ganhou `Config::set` e `config_save`, que regrava o texto padrão com os valores atuais e mantém comentários e ordem;
- `hash.cpp`: SHA-1 e SHA-256 novo;
- `setup.cpp`: `find_dump`, `sha1_file`, `dump_problem` e `pak_create`.

O `log_printf` é fornecido por cada programa. O SDL3 passou a ser procurado no CMake da raiz.

**Launcher** (`launcher/`, SDL3 + Dear ImGui v1.92.9b), com quatro abas:
- **Jogar:**
  - Sem `boej.pak`, pede o dump por um diálogo ou por arrastar para a janela. Depois faz, numa thread:
    1. `pak_create` (SHA-1 + pacote);
    2. `dsd rom extract`, guardando só `arm9/` e `arm9_overlays/` em `cache/modules/` (3,5 MB). O resto da extração é apagado;
    3. o llvm-mingw, baixado uma vez com o `curl.exe` do System32, conferido pelo SHA-256 do `sdk/toolchain.txt` e extraído com o `tar.exe` sem os alvos armv7/i686/aarch64 (525 MB instalado);
    4. o manifesto com `{modules}` trocado pelo caminho local, e o `ntr-recomp`;
    5. a compilação de 173 arquivos com todos os núcleos (código gerado primeiro);
    6. a ligação por arquivo de resposta (com `/`, porque o clang lê `\` como escape).
  - Barra de progresso, detalhes e "Cancelar". O `cache/build.stamp` guarda a versão do SDK e o compilador: depois de uma atualização o launcher pede "Preparar o jogo" de novo, sem o dump.
- **Configurações:** vídeo, áudio, a seção nova `[launcher]` (`check_updates`, `close_on_play`) e a tabela de controles. "Mudar" e "+" capturam a próxima tecla, ou o próximo botão ou eixo do controle; "x" desliga. Cada mudança grava o `boej.ini`.
- **Mods:** espaço reservado. Lista a pasta `mods/` e tem um botão para abri-la.
- **Atualizações:**
  - consulta `api.github.com/repos/matheus2x/ie3ogre-nds-recomp/releases/latest`;
  - baixa o `ie3ogre-recomp-<versão>-<plataforma>.zip` e o `sha256sums.txt`;
  - confere o SHA-256 e instala por cima, renomeando cada item antigo para `.old` (no Windows dá para renomear o exe em uso). Os `.old` são apagados na abertura seguinte.
  - Os dados do jogador não são tocados.
- **Processos sem console:** a função própria `run_process` (`CreateProcessW` com `CREATE_NO_WINDOW` no Windows, `posix_spawn` no Linux) captura a saída e devolve o código de saída. O `SDL_CreateProcess` em segundo plano perderia o código de saída.
- **Linha de comando:** `--prepare [dump]` e `--update` (o mesmo caminho da interface, sem janela). Para testes: `IE3_UPDATE_API`, `IE3_LAUNCHER_TAB` e `IE3_LAUNCHER_SHOT`.

**Release** (`tools/release.py`, `VERSION` = 0.1.0):
- O zip tem uma pasta `ie3ogre-recomp/` com:
  - o launcher, o `SDL3.dll`, `LEIA-ME.txt`, `TERCEIROS.txt` e `licenses/` (SDL3, ImGui e dsd, já que o MIT exige o texto da licença);
  - o `sdk/`: `ntr-recomp`, `dsd`, o manifesto com `{modules}`, as fontes do runtime e do `main.cpp`, os headers e a biblioteca de importação do SDL3, e o `toolchain.txt`.
- **8,4 MiB** para Windows. Não leva nenhum byte do jogo: o manifesto só tem endereços, tamanhos e nomes.
- O `analyze.py manifest --template` gera o manifesto sem o dump. O corpo é idêntico ao normal.
- O launcher e o `ntr-recomp` são compilados com o mesmo llvm-mingw (toolchain novo `cmake/toolchains/llvm-mingw-x86_64.cmake`, baixado e conferido em `build/tools/`). O `--zip` da etapa anterior saiu do `build.py`, porque levava o código do jogo.
- **CI** (`.github/workflows/release.yml`): numa tag `vX.Y.Z` que bate com o `VERSION`, roda os testes e o `release.py`, depois publica o zip e o `sha256sums.txt` com `gh release create`. Rodado à mão, só guarda o pacote como artefato.

**Bugs achados nos testes:**
- O `ntr-recomp` abria arquivos com `std::string` e falhava na pasta `IE3 Teste ção` no Windows. Agora usa caminhos UTF-8 e argumentos de `CommandLineToArgvW`.
- O toolchain do llvm-mingw não chegava aos projetos de teste do `try_compile`. Passou porque aqui a variável de ambiente estava definida, e falharia no CI; resolvido com `CMAKE_TRY_COMPILE_PLATFORM_VARIABLES`.

**Verificação:**
- **Linux** (release Linux descompactada numa pasta vazia, `--prepare` com o dump retail):
  - dump → pacote → dsd → recompilação (4,5 s) → compilação (47 s) → `boej` em 56 s;
  - o roteiro da história com esse `boej` ficou **idêntico byte a byte** nos quadros 9000 e 14000;
  - um segundo `--prepare` não refaz nada.
- **Windows** (release Windows, via interop do WSL, numa pasta com acento e um dump chamado `meu dump ção.nds`):
  - baixou o llvm-mingw real (182 MB), conferiu, instalou, recompilou (7 s) e compilou (35 s);
  - o roteiro da história com o `boej.exe` feito no Windows também ficou **idêntico byte a byte**.
- **Atualização** (release falsa 0.2.0 por `file://`):
  - baixou, conferiu, instalou e criou os `.old`, que sumiram na abertura seguinte;
  - em seguida o `--prepare` recompilou sem o dump;
  - com o `sha256sums.txt` adulterado, recusou com "Nada foi alterado", e o launcher e a versão continuaram os mesmos.
- **Interface:** capturas das abas no Linux (fonte padrão do ImGui) e no Windows (Segoe UI, escala 150%) mostram os acentos e o layout certos.
- **CI simulado:** numa cópia limpa só com os arquivos versionados, os testes passaram e o `release.py` baixou as ferramentas e gerou um pacote com os mesmos 134 arquivos.
- A build de desenvolvimento, a build GCC de Windows e o roteiro da história continuam iguais.
- **Pendências:**
  - o repositório é privado, então a API responde 404 e a aba mostra "não foi possível consultar". Isso funciona quando houver releases públicas;
  - o diálogo de arquivo e a captura de controle precisam de teste com clique e com um controle de verdade;
  - o workflow do CI ainda não rodou no GitHub.

**Notas de release automáticas** (`tools/changelog.py`):
- O workflow usava o `--generate-notes` do GitHub, que lista *pull requests*. Como os commits vão direto para a `main`, a release sairia só com o link de comparação.
- Agora o texto vem das mensagens de commit entre a tag `vX.Y.Z` anterior (`git describe --tags --match 'v[0-9]*'`) e a nova:
  - cada commit vira uma seção, com o título e o corpo já em tópicos, sem as linhas `Co-Authored-By`;
  - na primeira release, sem tag anterior, só os títulos.
- No fim vêm "Como instalar", a conferência do SHA-256 e o link de comparação.
- O workflow faz checkout com `fetch-depth: 0` (histórico e tags) e publica com `--notes-file`. Rodado à mão, mostra a prévia no resumo da execução.
- Testado com duas tags temporárias (já apagadas): achou a anterior, listou os dois commits do intervalo e gerou o link `compare/v0.0.1...v0.0.2`.

## 2026-10-23 — Menu de pausa no jogo, com as configurações do launcher

**O pedido:** abrir as configurações com Esc dentro do jogo, sem precisar reiniciar (ou com um botão de reiniciar no menu).

**Solução: menu de pausa no próprio jogo, em vez de abrir o launcher.** Quase tudo do `boej.ini` pode valer na hora:
- volume: ganho do `SDL_AudioStream`;
- filtro e ampliação inteira: modo da textura e apresentação lógica;
- tela cheia e tamanho da janela;
- resolução do 3D: o `gpu3d_set_scale` já trocava entre quadros, por causa do avanço rápido;
- controles: as associações são relidas.

Então o menu não precisa de reinício para nada. Mesmo assim, tem "Reiniciar o jogo".

**Biblioteca `ntr-ui`** (`runtime/ui/ui.cpp`, header `ntr/ui.h` sem tipos do ImGui):
- O painel de configurações saiu do `launcher/settings.cpp` (que virou uma casca de 20 linhas). O launcher e o jogo usam o mesmo código: seções, tabela de controles, captura de tecla/botão/eixo e "Restaurar o padrão".
- Também ficaram nela a inicialização do ImGui (fonte do sistema e escala) e o `pause_menu`.
- Dentro do jogo o painel esconde as opções do launcher e chama `on_change` depois de cada gravação.
- O ImGui passou a ser buscado no CMake do runtime (`ntr-ui` é ligada ao `ntr-runtime`).
- No controle, os nomes de posição aparecem curtos (`east`), com a explicação ("botão da direita: B no Xbox, A no Nintendo") num tooltip: a janela do jogo é estreita.

**No jogo** (`host.cpp`):
- Nova ação `menu`: padrão Esc no teclado e "guide" no controle, configurável como os outros atalhos.
- Ao apertar, o `host_present` entra no laço do menu e não volta até o jogador continuar. Nada do jogo avança, nem o relógio, e o áudio fica pausado (`SDL_PauseAudioStreamDevice`).
- Atrás do menu aparece o último quadro, escurecido, com a apresentação lógica desligada enquanto o menu está aberto.
- O `diag_frame` continua sendo chamado, para o watchdog não registrar um travamento.
- Ao voltar:
  - a apresentação é restaurada e o áudio retomado;
  - as teclas são recalculadas a partir do que está apertado, para nenhuma ficar presa;
  - o ritmo recomeça do instante atual.
- `apply_settings` aplica tudo depois de cada mudança. Tela cheia e tamanho da janela só mudam quando a própria opção muda, para não desfazer o F11 nem um redimensionamento manual. `NTR_SCALE` e `NTR_3D_SCALE` continuam com prioridade.
- **Reiniciar:** fecha a gravação da sessão e o log (`log_close`, novo), abre um processo novo com a mesma linha de comando (`host_set_command_line`, chamado pelo `main`; `SDL_CreateProcessWithProperties` em segundo plano) e sai. Assim o jogo novo guarda a sessão anterior em `boej.old.log` / `boej-replay.old.*`.
- "Reiniciar" e "Sair" pedem confirmação ("o progresso desde o último save será perdido").

**SDK da release:** passou a levar `sdk/ui/` e `sdk/imgui/` (o núcleo do ImGui mais os backends SDL3 e SDL_Renderer, já na lista de licenças). O launcher compila esses arquivos com o jogo: 180 arquivos em vez de 173. O zip do Windows foi de 8,4 para 9,2 MiB.

**Verificação** (ganchos temporários, já removidos, que apertavam Esc no quadro 300 e agiam dentro do menu):
- **Linux:**
  - o jogo pausou no quadro 300 e o menu apareceu sobre a tela escurecida (captura conferida);
  - mudar a resolução do 3D pelo caminho da interface gravou o `boej.ini` de teste;
  - a captura do quadro 410 saiu em 256×384, contra 512×768 antes, ou seja, mudou sem reiniciar;
  - Esc fechou o menu e o jogo seguiu.
- **Reiniciar, no Linux e no Windows:** a sessão antiga terminou com "paused at frame 300" / "restarting the game" no `.old.log`, e o jogo novo começou do quadro 0 e foi até o 600.
- **Release** (Linux, e Windows numa pasta com acento, com download novo do compilador): o launcher compilou os 180 arquivos (58 s / 47 s), e o roteiro da história com o `boej.exe` feito no Windows ficou idêntico byte a byte.
- O roteiro da história na build de desenvolvimento continua idêntico, e os testes Python passam.
- **Não testado:** o menu com cliques de verdade e com controle físico (navegação do ImGui pelo controle).

## 2026-10-23 — Tela larga 16:9 (padrão)

Pedido: por padrão, uma janela 16:9 dimensionada pela altura do monitor, com as duas telas do DS no terço da esquerda e uma cópia ampliada da tela de baixo no resto (como o layout "híbrido" do melonDS). O modo antigo (telas empilhadas e centralizadas, com bordas pretas) continua disponível nas configurações.

- **Opção nova** `video.wide_layout` (padrão `true`). Como os padrões embutidos são lidos antes do `boej.ini`, quem já tem o arquivo também passa a ver a tela larga e pode desligar no menu ou no launcher ("Tela larga (16:9, tela de baixo ampliada)").
- **Geometria** (`host.cpp`): tamanho lógico 2048×1152 (16:9). As telas empilhadas ficam em 3× (768×1152, 37,5% da largura) e a tela de baixo em 5× (1280×960) à direita, centralizada na vertical, com faixas pretas de 96 px em cima e embaixo. As duas escalas são inteiras e a proporção 4:3 é mantida. O print do melonDS esticava a imagem para não ter faixas; aqui preferi não distorcer.
- **Janela:** 85% da altura útil do monitor (`SDL_GetDisplayUsableBounds`), com largura = altura × 16/9, limitada a 95% da largura útil. Num monitor de 1440p a janela ficou com 2176×1224. Nesse modo o `window_scale` e o `integer_scale` não se aplicam: a escala inteira de 2048×1152 não caberia na maioria das janelas. Os dois controles ficam desabilitados no painel. Ligar ou desligar a tela larga no menu redimensiona e centraliza a janela (fora da tela cheia).
- **Desenho:** a função `draw_screens` é usada no quadro normal (com apresentação lógica) e no quadro escurecido atrás do menu de pausa (sem apresentação lógica, com o encaixe calculado à mão).
- **Toque:** o `to_touch` aceita as duas cópias da tela de baixo.
- As capturas (F12, `NTR_SCREENSHOT_FRAMES`) continuam com as telas empilhadas em 256×384×escala, para não mudar os testes.

**Verificação:** com um gancho temporário (já removido), gravei o que a janela mostrava no quadro 650 nos dois modos. Na tela larga saiu 2176×1224 com o layout esperado; no modo empilhado, 512×768 como antes.

**Não testado:** clique do mouse nas duas cópias da tela de baixo, alternar o modo pelo menu de pausa e o build do Windows.

**Ajuste pedido em seguida:** esticar a imagem como o melonDS, sem faixas pretas. O tamanho lógico passou a 2304×1296. As telas empilhadas ocupam exatamente o terço da esquerda (768×1296) e a tela de baixo ocupa os dois terços da direita (1536×1296). A proporção não é mais a do DS: os pixels ficam 12,5% mais altos. O toque continua mapeado pelas mesmas duas áreas.

## 2026-10-23 — Configurações mais limpas (launcher e menu de pausa)

Pedido: deixar as configurações menos poluídas e mais fáceis de alterar, tanto no launcher quanto no menu do Esc. As duas telas usam o mesmo painel (`runtime/ui/ui.cpp`), então a mudança vale para as duas.

- **Uma seção por vez:** no lugar dos cabeçalhos recolhíveis empilhados, há uma lista lateral (Vídeo, Áudio, Controles, Atalhos e, só no launcher, Launcher), e a seção escolhida aparece ao lado. A seção escolhida continua a mesma entre aberturas do menu.
- **Linhas rótulo → controle:** cada opção tem o nome à esquerda (com uma dica curta em cinza embaixo, quando ajuda) e o controle à direita, ocupando a coluna. Numa janela estreita (menos de 22 "em", como no modo empilhado de 512 px), o controle vai para baixo do rótulo.
- **Vídeo:** a caixa "Tela larga" virou um seletor "Layout" (Tela larga 16:9 / Telas empilhadas). Tamanho da janela e "Só múltiplos inteiros" só aparecem no modo empilhado, porque não valem na tela larga (antes ficavam desabilitados na tela).
- **Controles e atalhos:** cada ação tem um único botão que mostra o que está atribuído ("Right Shift / Backspace"). Antes eram três botõezinhos (Mudar, +, x) por célula. Um seletor Teclado | Controle no topo mostra uma coluna por vez. Ao clicar, a janela de captura mostra a atribuição atual, a opção "Manter as atuais e adicionar esta" (o antigo "+") e os botões "Remover todas" (o antigo "x") e "Cancelar (Esc)".
- **Menu de pausa:** sem barra de título. A lista lateral começa com "Pausado" e um botão "Continuar" em destaque, e termina com "Reiniciar" e "Sair do jogo" presos no fim (ambos ainda pedem confirmação). O tamanho é limitado a 52×36 "em", e a fonte cresce com a janela (`style.FontScaleMain`, entre 1× e 3×) para o menu ocupar uns 3/4 da altura. Antes, na janela 16:9 grande, o texto ficava minúsculo.
- **Estilo:** espaçamentos maiores, cantos arredondados, cores neutras e um azul de destaque (botões principais, item selecionado, marcações). Isso vale também para as outras abas do launcher.
- O rodapé tem "Restaurar o padrão" e o aviso "Tudo é salvo na hora." (ou "Salvo no boej.ini." depois de uma mudança), que some quando não cabe.
- `SettingsOptions` ganhou `nav_top` / `nav_bottom` / `nav_bottom_height`, por onde o menu de pausa põe as suas ações na lista lateral. O `host.cpp` agora preenche as opções campo a campo, para não gerar `-Wmissing-field-initializers`.

**Verificação** (capturas com `IE3_LAUNCHER_SHOT` e com ganchos temporários no jogo, já removidos, que abriam o menu no quadro 300 e a janela de captura de tecla):
- Launcher em 820×640: as seções Vídeo, Controles e Atalhos estão legíveis, sem cortes.
- Menu de pausa na tela larga (2176×1224) e no modo empilhado (512×768): a fonte foi escalada na tela larga, e no modo empilhado as linhas ficam uma embaixo da outra.
- A janela de captura aparece sobre a seção Controles.
- O build não gera avisos, e os testes Python passam.

**Não testado:** cliques e navegação por controle de verdade (trocar uma tecla de fato, a caixa "adicionar", "Remover todas") e o build do Windows.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com a release 0.1.2 gerada a partir deste código. Troquei o `sdk/`, o launcher e o `SDL3.dll` e mantive o `boej.ini`, o `boej.pak`, o `cache/` e o `toolchain/`. O `ie3-launcher.exe --prepare` recompilou o jogo no Windows (180 arquivos em 37 s; `build.stamp` 0.1.2).

## 2026-10-23 — Resolução do 3D: 4× sem travar e opções até 10×

Pedido: a 4× o FPS caía abaixo de 60 e o som engasgava. O usuário também pediu resoluções maiores, até 10× como no melonDS. Decisão (perguntada ao usuário): continuar com o renderizador em software, otimizar e abrir 1× a 10×. O melonDS só passa de 1× com o renderizador OpenGL.

**Medição antes** (roteiro da história, 14000 quadros, sem janela, Release): 3,0 ms/quadro a 1× e 10,2 ms a 4×. Com o `perf` a 4×, a thread principal ficava 100% ocupada e as threads de rasterização só ~10%. A recomposição 2D em alta resolução (`compose` 25%, `output_hi` 16%, `render_engine_line` 6%) rodava inteira na thread principal, uns 8 dos 10 ms. O som engasga porque cada quadro acima de 16,7 ms esvazia a fila.

**Mudanças:**
- **Imagem grande do motor 2D no VBlank, em paralelo** (gpu2d.cpp):
  - Cada linha do motor A com 3D guarda as duas camadas 2D mais altas de cada pixel nativo, sem o BG0 (`HiLine`/`HiPixel`), com uma chave de ordem (prioridade×6, OBJ antes dos BGs). Guarda também os registradores de efeito, o brilho mestre e o BG0HOFS da linha.
  - No VBlank, antes de o próximo quadro 3D ser trocado, cada pixel grande só encaixa o 3D entre essas duas camadas e aplica os mesmos efeitos. As 192 linhas são compostas no pool de threads.
  - O `compose` nativo foi dividido em `top_layers` + `finish_pixel`, usados pelos dois caminhos.
- **Pool compartilhado:** o `BandPool` saiu do gpu3d.cpp para `pool.h`/`pool.cpp`. O limite subiu de 8 para 16 threads (`NTR_3D_THREADS` continua valendo).
- **Uma escala por tela** (`host_present(top, top_scale, bottom, bottom_scale)`): uma tela sem 3D no quadro vai no tamanho nativo e a GPU amplia. Antes, o motor B era repetido N×N e enviado inteiro todo quadro. São duas texturas, e o `draw_screens` desenha cada uma no seu retângulo. As capturas (F12, `NTR_SCREENSHOT_FRAMES`) continuam no tamanho da resolução do 3D; a tela menor é ampliada repetindo pixels.
- **3D** (gpu3d.cpp):
  - Cada banda limpa as linhas que desenha (antes a limpeza era feita na thread principal). A partir de 4× a limpeza usa escrita não temporal (`_mm_stream_si128`).
  - Na troca de quadro, `std::swap` dos buffers em vez de copiar.
  - Cache de texturas a partir de 2×: cada (tex, pal) usado no quadro é decodificado uma vez, em paralelo, e o `sample` só faz o wrap e lê do vetor. O `sample` antigo virou `fetch` + wrap, e o cache usa o próprio `fetch`.
  - Os atributos agora ficam em planos: profundidade (`uint32_t`), flags (`uint16_t`: ID, borda, AA, névoa, translúcido, stencil) e o plano do AA (cor e alfa de baixo, cobertura). O plano do AA só é lido onde a flag de AA está ligada, então nunca é limpo. O pós-processamento varre só as flags.
  - A tabela de toon é lida uma vez por quadro (antes, duas chamadas a `memory()` por pixel).
- **Até 10×:** `kMax3dScale = 10`. O `resolution_3d` vai de 1 a 10. No painel (menu e launcher) a lista mostra o tamanho ("4× (1024×768)") e avisa que acima de 4× é preciso um processador com vários núcleos.
- **Folga no som:** quando a fila do SDL tem menos de um quadro de som (secou), entram 2 quadros de silêncio antes do próximo envio. Assim um quadro atrasado isolado não vira um engasgo atrás do outro. A latência sobe cerca de 33 ms só depois de um atraso.
- **Diagnóstico:** sem janela, ao sair, o log traz `[perf] N frames: X ms on average, worst Y ms (frame F), Z longer than 16.7 ms`.

**Resultado** (mesmo roteiro, sem janela; esta máquina tem 16 threads lógicas):

| escala | antes (média) | depois (média) | pior quadro | quadros > 16,7 ms |
|---|---|---|---|---|
| 1× | 3,0 ms | 3,1 ms | 15,9 ms | 0 |
| 4× | 10,2 ms | 4,4 ms | 19,3 ms | 2 |
| 4× (8 threads) | — | 4,7 ms | 19,9 ms | 3 |
| 6× (8 threads) | — | 6,2 ms | 31 ms | 1713 |
| 8× (8 threads) | — | 8,5 ms | 45 ms | 2614 |
| 10× | — | 10,0 ms | 63 ms | 2617 |
| 10× (8 threads) | — | 11,7 ms | 90 ms | 2615 |

- A 4× ficou folgado. De 6× para cima, o campo (quadros ~10500–14000) passa de 16,7 ms.
- Nas escalas altas o custo é o trabalho por pixel do `draw_polygon` + `sample`, espalhado entre interpolação, divisões e sombreamento (perfil por linha do fonte, compilando o gpu3d.cpp com `-g`). Os quadros pesados têm poucos polígonos (100–370), mas grandes e sobrepostos.
- A 10× são ~50 ms de CPU por quadro. Ir além disso pede um rasterizador SIMD ou um renderizador na GPU.
- A separação em planos e a escrita não temporal economizaram só ~3% de CPU a 10×: as amostras do `perf` nas limpezas exageravam o peso delas. O cache de texturas economiza ~5% de CPU a 2× e a 10×.

**Verificação:**
- 25 capturas **idênticas byte a byte** às do binário anterior:
  - roteiro da história nos quadros 3000, 6000, 9000, 12000 e 14000, a 1×, 2× e 4×;
  - sessão do bug3 (`build/debug/bug3`) nos quadros 16691, 20252, 25000, 30000 e 34869, a 1× e 4×.
- Testes Python: 10, todos passando. O `boej.exe` (MinGW) compila sem avisos.
- Com janela (WSLg, tela larga, 4×, roteiro até o quadro 12500, nada mais rodando): 16 segundos com algum quadro acima de 16,7 ms, 1 ou 2 por segundo, e o pior com 17,8 ms. Um teste anterior, rodando junto com builds e outras execuções, teve 30 por segundo no campo: era concorrência pela CPU.
- Desenho das duas texturas conferido com um gancho temporário (`SDL_RenderReadPixels` no quadro 11861, já removido). Na tela larga, a tela de cima vai nativa e ampliada, e a de baixo (3D) vai a 4× nos dois lugares. No modo empilhado, sai 512×768 certo.

**Não testado:** no Windows de verdade (desempenho e o envio das texturas pelo D3D), o som com engasgo de verdade (os testes rodaram mudos) e as escalas 5×–10× com janela.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.3 gerada deste código (ainda não é a 0.1.3 publicada).
- Troquei o `sdk/`, `licenses/`, o launcher, o `SDL3.dll` e os textos. Mantive `boej.ini`, `saves/`, `boej.pak`, `cache/` e `toolchain/`. Apaguei o `build.stamp` para forçar a recompilação.
- A primeira tentativa do `--prepare` falhou: o libc++ do llvm-mingw instancia o destrutor de `std::vector<HiLine>` na definição de `g_engines`, onde o `HiLine` ainda era só declarado (o GCC aceitava). As structs `Effects`/`HiPixel`/`HiLine` foram para antes do `Engine`.
- Na segunda tentativa, `boej.exe` recompilado em 43 s, sem avisos.
- Teste do `boej.exe` sem janela, pelo interop (roteiro da história até o quadro 12000, a 4×): 4,83 ms de média, pior quadro de 18,4 ms, 3 acima de 16,7 ms.

## 2026-10-23 — Velocidade do avanço rápido configurável

- Antes o avanço rápido não tinha limite: o `pace()` não esperava, e a janela recebia 1 a cada 4 quadros. Pelas medições sem janela (3,1 ms por quadro a 1×), isso dava ~5× em média nesta máquina, variando com a cena.
- Opção nova `[game] fast_forward_speed` no `boej.ini`: 2 a 10 vezes a velocidade normal, padrão 4. Sem opção ilimitada, a pedido do usuário. Um valor fora da faixa (o 0 de um ini antigo, por exemplo) gera um aviso no log e volta ao padrão.
- `pace()`: com o avanço rápido, o prazo de cada quadro passa a ser `kFrameNs / velocidade`. Se o processador não aguentar, vai no máximo que conseguir.
- A janela recebe 1 a cada N quadros (~60 imagens por segundo).
- Launcher e menu de pausa: combo "Velocidade ao acelerar" no topo da página Atalhos (2× a 10×). Vale na hora, pelo `apply_settings()`.
- README atualizado. `build/cmake-rel` compila. **Não testado com janela.**

## 2026-10-23 — Launcher volta quando o jogo fecha

- Pedido: ao fechar o jogo, o launcher reabre; opção para não reabrir, desmarcada por padrão.
- `start_process()` ganhou um `on_exit` opcional: uma thread espera o processo (`WaitForSingleObject` / `waitpid`) e o chama no fim. O launcher usa isso para empurrar um evento SDL próprio (`SDL_RegisterEvents`).
- Com `close_on_play` (padrão), o "Jogar" agora esconde a janela em vez de sair; escondido, o laço fica em `SDL_WaitEvent` sem desenhar. Quando o jogo fecha, a janela volta (`SDL_ShowWindow` + `SDL_RaiseWindow`) e o `boej.ini` é relido, porque o menu de pausa pode ter mudado as configurações.
- Opção nova `[launcher] stay_closed` (padrão `false`): com ela, o launcher fecha de vez como antes. Na página Launcher, "Não reabrir ao fechar o jogo" só aparece com "Fechar o launcher ao abrir o jogo" ligado.
- README atualizado. Launcher compila em `build/cmake-rel` e `build/cmake-win`. **Não testado com janela.**

## 2026-10-23 — Savestates (5 slots)

- Pedido: savestate com recarga, até 5 slots, cada um num arquivo em `savestates/` junto do executável.
- **O problema:** o estado do DS (RAM, VRAM, registradores) não basta. O código recompilado guarda a cadeia de chamadas do jogo nas pilhas do host, uma por fiber (threads do NitroSDK e tasks do motor). Recriar essas pilhas a partir do estado do guest não dá (o interpretador só faz ARM, e os quadros do host guardam valores próprios).
- **A solução:** copiar as pilhas das fibers e devolvê-las nos mesmos endereços:
  - `fiber.cpp` reescrito: troca de contexto própria em assembly (Win64 e System V; registradores salvos na própria pilha) no lugar de `CreateFiber`/`ucontext`. As pilhas são slots de 1 MiB (com 64 KiB de guarda) numa região reservada em endereço fixo (`0x200000000000`). No Windows o `StackBase`/`StackLimit` do TIB acompanha a fiber, como no `SwitchToFiber`.
  - O `boej` é ligado sem ASLR (`--disable-dynamicbase` no Windows, `-no-pie` no Linux; no CMake e no launcher) e sem stack protector (o canário muda a cada execução).
  - A thread principal do jogo passou a rodar numa fiber da região; a pilha da thread do SO fica só com o `savestate_run`, que faz o trabalho de salvar/carregar.
  - O pedido (atalho ou menu) vale no próximo `poll()`: a fiber que está rodando passa o controle à fiber principal (`savestate_poll`), com todas as fibers do jogo suspensas. Entre o `poll` e a troca não há ponteiros para o heap na pilha.
- **O que vai no arquivo** (`savestate.cpp`, cada módulo com seu `*_state(StateIo&)`): pilhas das fibers, toda a memória do DS, CPU (bancos, CP15, overlays ativos), tempo e timers, IRQ, contextos das threads e tasks, FIFO do cartão, PXI, 2D (linhas já desenhadas no quadro), 3D (geometria, lista de polígonos, quadro na tela e o renderizado esperando o VBlank), som (canais, captura, alarmes, amostras do quadro), cartão e início do relógio. Cabeçalho com uma identidade da build (data da compilação, endereços de funções, região das pilhas) e um hash do conteúdo. ~6 MB por slot.
- O save do próprio jogo (`saves/boej.sav`) fica de fora: carregar um savestate nunca volta o save do jogador.
- Carregar guarda uma cópia do estado atual antes; se o arquivo falhar no meio, ela volta. Arquivo de outra build: "de outra versão do jogo" (depois de uma atualização os slots antigos não abrem).
- `OS_InitContext` agora libera a fiber da thread antiga (antes vazava; com 128 slots fixos, precisava).
- **Interface:** F5 salva no slot escolhido, F9 carrega, F6/F7 trocam o slot (1 a 5), configuráveis em Atalhos. Mensagem no canto da tela por 2,5 s. Menu de pausa: página "Savestates" com a data de cada slot, Salvar (pede confirmação para substituir) e Carregar. Depois de carregar, a fila de som é limpa, o ritmo recomeça e a gravação de sessão para (não daria mais para reproduzi-la do boot).
- Testes: `NTR_STATE_SAVE=N` / `NTR_STATE_LOAD=N` (slot 1).
- **Testado** (sem janela, roteiro da história `bug3`): salvar no quadro N de um processo, carregar no quadro 10 de outro e seguir 600 quadros com a mesma entrada dá **a mesma imagem byte a byte** (e o mesmo áudio no teste do quadro 34000):
  - Linux: N = 3000, 9000, 15017, 21000, 27500, 30001, 34000 e 36000 (3D a 2× e 3×); carregar, salvar de novo e carregar esse segundo estado também; estado de 2× carregado a 1× e a 4× roda normal.
  - Windows (`boej.exe` do llvm-mingw, pelo interop): N = 3000 a 3× e 27500 a 4×.
  - Salvar não muda a execução (a imagem do quadro 900 é igual à de uma execução sem savestate).
- Com janela (Linux, WSLg): salvar e carregar por `NTR_STATE_*` funciona; a mensagem "Slot 1 salvo" e a página Savestates do menu aparecem certas (conferidas lendo a imagem do renderer, com um ajuste temporário). **Não testado:** apertar os atalhos e os botões de verdade, e no Windows com janela.

## 2026-10-23 — Lado das telas pequenas na tela larga

- Pedido: na tela larga (16:9), escolher se as duas telas pequenas ficam à esquerda (padrão, como antes) ou à direita.
- Opção nova `[video] wide_side` (`left` ou `right`, padrão `left`). No `host.cpp`, os retângulos fixos `kWideStack`/`kWideBottom` viraram `wide_stack()`/`wide_bottom()`, que dependem do lado; desenho e toque do mouse (nas duas cópias da tela de baixo) usam essas funções. A mensagem dos savestates vai para o canto de cima do lado das telas pequenas.
- Launcher e menu de pausa: combo "Telas pequenas" (À esquerda / À direita) logo abaixo de "Layout", só no modo tela larga. Vale na hora, pelo `apply_presentation()`.
- README atualizado. `build/cmake-rel` compila sem avisos.
- **Testado** com janela (WSLg, ajuste temporário lendo a imagem do renderer no quadro 600): com `right`, a tela de baixo ampliada fica à esquerda e as duas pequenas à direita; com `left`, igual a antes. Um clique em (50, 50) da janela vira toque com `right` e não com `left` (cai na tela de cima). **Não testado:** trocar pelo menu de pausa com o jogo rodando e o build do Windows.

## 2026-10-23 — Mods: troca de arquivos e dados das overlays, aba Mods e tools/mod.py

Pedido: a próxima etapa para facilitar a criação de mods. Os mods planejados pelo usuário são tradução, troca de sprites, upscaling e um gerenciador de técnicas (estilo Mini Hack). Esta etapa monta a base comum a todos: o jogo ler arquivos de mods sem mexer no `boej.pak`, o launcher gerenciar os mods e ferramentas para quem os cria. Formato e fluxo em [`docs/MODS.md`](../modding/MODS.md).

**Análise.**
- Todo acesso do jogo ao cartucho passa por `rom_read` (o `CARDi_ReadRomWithCPU` é HLE). Então dá para trocar arquivos do lado do host, sem tocar no código recompilado.
- A tradução de fãs (BAHAMUT) muda 512 arquivos e 33 overlays. Com os símbolos do ds-decomp, **nenhuma** diferença das overlays cai dentro de uma função, exceto na ov129 (DS Protect, cifrada na ROM). São só strings e tabelas.
- O tradutor embute em C as constantes dos literal pools (`ldr rX, [pc, #imm]` vira `c.r[X] = 0x...`). Por isso um mod que mude bytes de código ou de pools não teria efeito (ou teria meio efeito). É preciso conferir isso.
- A tradução encolhe o `ram_size` de 25 overlays na tabela de overlays e aumenta em 1 byte o da ov065. As overlays retail descomprimidas têm exatamente o `ram_size`.

**Runtime.**
- `ntr/nitro.h` + `nitro.cpp` (no `ntr-common`, compartilhado com o launcher): o `RomImage` (antes dentro do `rom.cpp`; .nds ou pacote, mapeado em memória), a FNT/FAT (`nitro_files`), a tabela de overlays (`nitro_overlays`, `nitro_overlay_image`) e o BLZ em C++.
- `rom.cpp`: camada de substituições (`rom_override`) por cima da imagem, aplicada em cada `rom_read`.
- `mods.cpp`:
  - lê `[mods] enabled` do `boej.ini` (ou `NTR_MODS`) e, de cada pasta, o `mod.ini`, `files/<caminho do NitroFS>` e `overlays/ovNNN.bin`;
  - os arquivos do mod ficam mapeados e são colocados em endereços da ROM depois do fim da imagem. Cópias da FAT e da tabela de overlays apontam para eles (overlay marcada como não comprimida e com `ram_size` = máximo entre o original e o do mod). O tamanho dos arquivos pode mudar;
  - uma overlay menor é completada com os bytes originais. A ov129 é recusada;
  - mod com erro fica de fora inteiro; caminho desconhecido vira aviso; quando dois mods trocam o mesmo arquivo, vale o que vem depois (com aviso). Tudo vai para o `boej.log` (`[mods]`).
- `boej --check-mods`: a mesma checagem para todas as pastas de `mods/`, em linhas separadas por tab, para o launcher. Não grava `boej.log` (`log_disable_file`).
- Savestates: a identidade inclui `mods_fingerprint()` (pastas, caminhos, tamanhos e datas dos arquivos, conteúdo das overlays). A mensagem virou "De outra versão do jogo ou com outros mods".
- `boej.ini`: seção nova `[mods]` com `enabled =`.

**Recompilador.** O `Module` marca cada byte lido durante a tradução (`baked`: instruções, literais e tabelas). O `registry.cpp` ganhou, por módulo, `kCode_<módulo>`: as faixas [início, fim) da união dos corpos das funções com esses bytes (`ModuleEntry::code`). O jogo compara a overlay do mod com a original nessas faixas e recusa o mod se algum byte mudou, informando o endereço. Na tradução, todas as 32 overlays (sem a 129) passam.

**Launcher (aba Mods, `launcher/mods.cpp`).**
- Lista as pastas de `mods/` com nome, versão, autor e descrição do `mod.ini`. Cada mod tem caixa para ligar, setas para a ordem e o estado (ok / avisos / com erro), que vem do `boej --check-mods` rodado em segundo plano.
- Detalhes do mod selecionado: erros, avisos, quantos arquivos e overlays ele troca, abrir a pasta e remover (com confirmação).
- **Instalar mod (.zip)** (botão ou arrastando o `.zip` para a janela), com `tar` no Windows e `unzip` no Linux, como na atualização. O `mod.ini` pode estar na raiz do zip ou numa pasta única; reinstalar atualiza a pasta.
- **Criar de um dump modificado:** compara o `.nds` com o `boej.pak` (arquivos pela FNT, overlays descomprimidas com o BLZ em C++) e cria a pasta do mod. Recusa se o ARM9 for diferente. Nome da pasta sem o número da lista de releases ("5421 - ") e sem cortar caracteres UTF-8.
- Linha de comando: `--install-mod <zip>` e `--mod-from-dump <nds>`. Teste: `IE3_LAUNCHER_MOD=<pasta>` seleciona um mod.
- `settings_set` grava o `boej.ini` (a lista `enabled`).

**`tools/mod.py`:** `new`, `unpack` (arquivos originais e overlays, do `boej.pak` ou do `.nds`), `from-dump`, `check` (com os tamanhos de função do ds-decomp) e `pack` (zip). Testes em `tools/tests/test_mod.py` (ROM sintética).

**Correção de build:** desde os savestates, o `boej.exe` não ligava com o MinGW (GCC) do `tools/build.py --windows`: o `ld` do GNU não aceita `--large-address-aware` em imagens de 64 bits, que já têm a flag. Agora a opção só vai para o Clang (llvm-mingw, que é o usado no PC do jogador).

**Verificação:**
- `tools/mod.py from-dump boej.pak <dump BAHAMUT>` gerou o mod com 512 arquivos e 32 overlays. O launcher (`--mod-from-dump`) gerou **os mesmos arquivos byte a byte** (só o `mod.ini` difere), o que confere o BLZ e a leitura da FNT em C++.
- Roteiro da história (sem janela), quadros 1500, 3000, 6000, 9000 e 14000: retail + mod de tradução deu imagens **idênticas byte a byte** às do dump traduzido rodado direto. Em relação ao retail sem mod, 4 dos 5 quadros diferem (o texto). No Windows (`boej.exe` do MinGW, pelo interop), os quadros 3000 e 9000 também ficaram idênticos.
- Mod de teste com um byte de código mudado na ov022 e um arquivo inexistente: erro "muda o código do jogo em 0x02119F10" e aviso do caminho, no jogo e na aba Mods (captura da janela conferida).
- Instalação de `.zip` no Linux e no Windows (pasta com acento no nome). Testes Python: 14, todos passando. Linux e Windows compilam sem avisos.
- Observação: na tradução BAHAMUT, nesse ponto da história, o texto das cenas aparece com "?" no lugar dos kanji (a fonte foi trocada). É igual no dump traduzido, então é da tradução e não do mod.

**Não testado:** cliques de verdade na aba Mods (ligar, setas, remover, diálogos de arquivo), o launcher do Windows com janela e o build pelo llvm-mingw no PC do jogador.

**Próximos passos** (em `docs/MODS.md`): patches por arquivo (mods sem dados do jogo), formatos documentados com conversores (texto, fonte, imagem, tabelas), pacotes de texturas por hash para o upscaling e um editor de técnicas que gere um mod.

## 2026-10-24 — README enxuto

- Pedido: README mais curto, só com o essencial, e considerando só o dump retail (a tradução de fãs sai da tabela; depois o código vai aceitar só o retail como base).
- README (297 → 111 linhas): o que é, estado, como jogar, dump suportado (só o retail), controles e atalhos, mods, como relatar problemas, funcionalidades resumidas, build mínimo, referências, contribuição e aviso legal.
- O que saiu foi para `docs/DESENVOLVIMENTO.md`: estrutura do repositório, análise com dsd/Ghidra, extração, configurações do `boej.ini`, arquivos de diagnóstico, build para Windows, release/CI e variáveis de ambiente. Acrescentei os comandos de mods do launcher e do jogo e o `NTR_MODS`, e corrigi valores que estavam velhos (`resolution_3d` e `NTR_3D_SCALE` vão até 10; o 3D usa até 16 threads).
- `docs/MODS.md` não cita mais a tabela de dumps do README. `tools/build.py` aponta para o novo documento.
- Ainda não mudou: o `config/boej/dumps.json`, o `setup.cpp` e o `compare_dumps.py` continuam conhecendo a tradução de fãs.

## 2026-10-24 — Mods em pasta ou .zip, direto na pasta mods/

- Pedido: cada mod é uma pasta **ou um .zip** dentro de `mods/`, ao lado do `.exe`; é ali que o jogador coloca os mods e de onde o launcher os lê.
- Antes, só pastas eram lidas, e o botão "Instalar" extraía o `.zip` com `tar`/`unzip`.
- **`ModPackage`** (`ntr/package.h` + `package.cpp`, no `ntr-common`):
  - trata pasta e zip do mesmo jeito: lista os arquivos a partir da raiz do mod;
  - num zip, a raiz é o topo ou a única pasta de cima (o que o `tools/mod.py pack` e o "Compactar" do Windows geram);
  - leitor de zip próprio, sem dependência nova: diretório central, entradas guardadas ou Deflate, CRC-32. Zip com senha e zip64 são recusados com mensagem;
  - inflate próprio no estilo do "puff" do zlib.
- **Jogo** (`mods.cpp`):
  - os nomes em `[mods] enabled` são o da pasta ou o do arquivo (`Tradução.zip`);
  - arquivos de pasta e entradas sem compressão ficam mapeados;
  - os comprimidos entram por `rom_override_lazy` (novo no `rom.cpp`): são descomprimidos uma única vez, por uma thread em segundo plano que começa ao abrir o jogo, ou na hora, se o jogo pedir um antes dela (`std::call_once`);
  - um arquivo danificado é lido como zeros, com erro no log;
  - `--check-mods` lista pastas e `.zip`, e descomprime tudo para conferir o CRC;
  - arquivos ao lado do `mod.ini` (leia-me, imagem) são ignorados; fora de `files/` e `overlays/`, geram aviso.
- **Desempenho:** a primeira versão descomprimia só na hora da leitura. O `pcm.pkb` da tradução (31 MB) gerou um quadro de 225 ms. Com a thread em segundo plano, o pior quadro voltou a 14 ms. A tradução inteira (77 MB descomprimidos) leva menos de 1 s, e um mod em zip ocupa RAM com o que descomprime.
- **Robustez:** um nome em `[mods] enabled` que não seja UTF-8 (um `boej.ini` salvo em ANSI) fazia o `std::filesystem` lançar exceção e derrubava o jogo. Agora o mod recebe um erro e o jogo abre sem ele. O `NTR_MODS` é lido com `SDL_getenv` (UTF-8 também no Windows).
- **Launcher:**
  - a lista mostra pastas e `.zip` de `mods/` e se atualiza sozinha (a cada ~1,5 s confere a pasta);
  - "Adicionar mod (.zip)", arrastar um `.zip` ou uma pasta para a janela e `--install-mod` apenas **copiam** para `mods/` (antes, extraíam), conferindo antes o `mod.ini`;
  - o `mod.ini` é lido de dentro do zip, e a lista mostra o nome do arquivo ao lado do nome do mod (dois mods podem ter o mesmo nome);
  - para um zip: "Mostrar na pasta mods", e "Remover" apaga o arquivo.
- `tools/mod.py check` aceita `.zip`. `ini_parse` novo em `config.cpp`. Docs: README, `docs/MODS.md`, `docs/DESENVOLVIMENTO.md`, `LEIA-ME.txt` e o comentário do `boej.ini`.

**Verificação:**
- Linux, roteiro da história, tradução como `.zip` (Deflate, mod dentro de uma pasta no zip): imagens **idênticas byte a byte** às do dump traduzido nos quadros 1500, 3000, 6000, 9000 e 14000.
- Windows (`boej.exe` do MinGW, pelo interop), `Tradução.zip` com acento no nome: quadros 3000 e 9000 idênticos.
- `--check-mods` com pasta, zip, zip corrompido ("não é um .zip válido") e zip sem `mod.ini` ("falta o mod.ini").
- `--install-mod` com pasta, com zip, com o zip que já está em `mods/` e com zip sem `mod.ini` (recusado). Captura da aba Mods conferida.
- Testes Python: 15, todos passando. Linux e Windows compilam sem avisos.

**Não testado:** cliques e arrastar de verdade no launcher, e o launcher do Windows com janela.

## 2026-10-24 — Patches BPS e o primeiro mod oficial: CyberLifePlus (tradução PT-BR)

- Pedido: uma pasta `mods/` no repositório, um mod oficial por pasta, cada um como `.zip` separado nas releases. O
  primeiro é a tradução PT-BR do dump traduzido (BAHAMUT), com o nome **CyberLifePlus**: a tradução é do grupo
  CyberLife, parada há meses, e vai ser continuada aqui com os créditos.
- Problema: o mod com arquivos inteiros tem 76 MB de dados do jogo modificados (545 arquivos), o que vai contra a
  regra de não versionar nem distribuir dados do jogo. Decisão (do usuário): fazer antes o passo 1 do roteiro de
  mods, **patches por arquivo**, e guardar o mod só em patches.
- **Formato:** BPS (beat / Floating IPS), conhecido de quem faz ROM hacks, com CRC-32 do original, do resultado e do
  patch. `files/<caminho>.bps` e `overlays/ovNNN.bin.bps` (sobre a overlay descomprimida).
- **`tools/ntr/bps.py`:** codificador guloso (trechos iguais na mesma posição, depois cópias achadas por um índice
  dos blocos de 8 bytes do original, preferindo o deslocamento da última cópia) e aplicador, que também lê
  TargetCopy (gerado por outras ferramentas). Uma primeira estimativa por XOR dava ~11 MB; o BPS deu 9,3 MB (5,8
  MB zipado). O que sobra é quase todo o `script/eve.pkb` (4,9 MB de patch para 12,6 MB), cujos scripts mudam de
  tamanho e deslocam tudo.
- **`tools/mod.py`:** `from-dump --patch`; `patch` (arquivos inteiros do mod viram patches; um arquivo inteiro vale
  mais que o patch do mesmo caminho, e um igual ao original sai junto com o patch); `expand` (cópia com os patches
  aplicados, para editar); `check` aplica os patches e confere. `pack` virou função, usada também pela release.
- **Jogo** (`mods.cpp` + `bps_apply`/`bps_sizes` em `package.cpp`): o patch é lido ao abrir (é pequeno), o tamanho
  final sai do cabeçalho e o tamanho do original é conferido; o resultado é feito pela mesma thread em segundo
  plano dos arquivos zipados (ou na hora, se o jogo pedir antes), sobre os bytes do `boej.pak`. `--check-mods`
  aplica tudo e confere os CRCs. Inteiro + patch do mesmo caminho no mesmo mod é erro.
- **`mods/CyberLifePlus/`:** gerado com `from-dump --patch` (512 arquivos e 32 overlays, 9,3 MB), `mod.ini` com os
  créditos (CyberLife, tradução original; matheus2x, continuação) e `LEIA-ME.md` com créditos, origem (SHA-1 dos
  dois dumps) e como continuar a tradução (`expand` → editar → `patch` → `check`).
- **Release:** `tools/release.py` empacota cada `mods/<nome>/` como `build/release/<nome>.zip` (nome fixo, para o
  mod continuar ligado quando o jogador troca o `.zip`) e o põe no `sha256sums.txt`; recusa um mod oficial com
  arquivo inteiro do jogo. O CI já publica `build/release/*.zip`; o updater do launcher procura o pacote pelo nome,
  então os zips a mais não atrapalham. As notas da release explicam os zips de mods. `mods/*.zip` no `.gitignore`.
- Docs: `docs/MODS.md` (patches, mods oficiais, distribuição em patches), README (tabela de mods oficiais),
  `docs/DESENVOLVIMENTO.md` e `LEIA-ME.txt` do launcher.

**Verificação:**
- `from-dump --patch` → `expand`: **idêntico byte a byte** ao `from-dump` com arquivos inteiros (512 arquivos, 32
  overlays). `expand` → `patch` de volta dá os mesmos `.bps`.
- Roteiro da história, quadros 1500, 3000, 6000, 9000 e 14000: mod em patches (pasta e `.zip`) com imagens
  **idênticas byte a byte** às do mod com arquivos inteiros.
- `--check-mods` e `mod.py check` com um mod com erros: patch de overlay danificado ("o patch está danificado
  (CRC)"), patch de um arquivo aplicado em outro ("para outra versão desse arquivo") e inteiro + patch do mesmo
  caminho.
- 600 quadros sem janela: 1,46 s sem mod, 1,44 s com arquivos inteiros, 1,50 s em patches (pasta), 1,58 s em
  patches (`.zip`).
- Testes Python: 19, todos passando (novo `tests/test_bps.py`). Linux (GCC), MinGW e llvm-mingw compilam sem avisos.

**Não testado:** a release completa pelo CI (só o `official_mods` foi rodado à parte) e o launcher do Windows com
o mod em patches.

**Pendente:** os créditos do CyberLife só têm o nome do grupo; faltam os nomes dos membros, links e a versão da
tradução original. Cada versão nova de um patch grande (o `eve.pkb`) aumenta o repositório em alguns MB; se
pesar, dá para passar `mods/**/*.bps` para o Git LFS.

## 2026-10-24 — Versão dos mods na release e no launcher

- Pedido: mostrar a versão do mod nas releases e no launcher.
- **Launcher:** a lista da aba Mods mostra `v<versão>` ao lado do nome (os detalhes já mostravam "versão X").
  O jogo também escreve a versão no `boej.log` (`[mods] CyberLifePlus v1.0: 512 files, 32 overlays`).
- **Release:** o nome do `.zip` continua fixo (`CyberLifePlus.zip`), para o mod continuar ligado no `boej.ini`
  quando o jogador troca o arquivo. A versão vai:
  - no rótulo do arquivo na página da release (`gh release create arquivo#rótulo`), "CyberLifePlus.zip — mod
    CyberLifePlus (tradução PT-BR), versão 1.0". O `tools/release.py` escreve `build/release/assets.txt` com
    `caminho#rótulo`, e o `release.yml` passa essa lista ao `gh`;
  - numa seção "Mods oficiais" das notas (`tools/changelog.py`, lendo os `mod.ini` da tag), com "atualizado nesta
    versão" quando a pasta do mod mudou desde a tag anterior.
- **Conferência:** a release é recusada se um mod oficial mudou desde a tag anterior e o `version` do `mod.ini`
  não mudou (ou se não tem `version`). `tools/mod.py` ganhou `ini()` para ler o `mod.ini`.

**Verificação:**
- Captura da aba Mods com o CyberLifePlus: "CyberLifePlus (tradução PT-BR) v1.0" na lista e "versão 1.0" nos
  detalhes.
- Num clone de teste: um commit que muda o mod sem mudar a versão faz o `release.py` parar com "changed since
  v0.1.7 but mod.ini still says version = 1.0"; com `version = 1.1`, sai o rótulo com "versão 1.1" e a nota
  "versão 1.1 … atualizado nesta versão".
- Linux e llvm-mingw compilam sem avisos; testes Python passando.

**Não testado:** o `gh release create` com os rótulos de verdade (só no próximo CI de tag).

## 2026-10-24 — Botão Remover na lista de mods e aviso de que o original não é mexido

- Pedido: um botão para remover um mod adicionado (apagando-o da pasta `mods`) e um aviso, ao adicionar e ao
  apagar, de que só a cópia dentro da pasta do jogo é mexida, e não o arquivo ou a pasta original.
- Antes, "Remover..." só existia nos detalhes, que só aparecem com um mod selecionado.
- **Launcher (`mods.cpp`):**
  - botão **Remover** em cada linha da lista, ao lado das setas, com tooltip; o dos detalhes continua;
  - os dois abrem a mesma confirmação ("Remover mod"), agora no nível da aba (`remove_dialog`, guiada por
    `g_remove`), com o nome do mod, o caminho em `mods/` e o aviso de que o original de onde ele foi copiado continua
    onde estava; Esc cancela. A mensagem depois de apagar repete o aviso;
  - aviso fixo no topo da aba ("Adicionar só copia… Remover só apaga essa cópia…"), tooltip no "Adicionar mod
    (.zip)…" e a mensagem depois de adicionar dizem que o original não foi alterado.
- Docs: `docs/MODS.md` e `LEIA-ME.txt`.

**Verificação:** capturas da aba (botão na linha e aviso quebrando a linha) e da confirmação (aberta por uma
alteração temporária no código, já desfeita). Linux e llvm-mingw compilam sem avisos.

**Não testado:** o clique de verdade em Apagar (o código que apaga é o mesmo de antes).

## 2026-10-24 — Levantamento do que falta traduzir no CyberLifePlus

- Pedido: mapear o que o mod de tradução ainda deixa em japonês e montar um roadmap com a porcentagem que falta.
  Só o levantamento; nada do mod mudou.
- Resultado e roadmap em `docs/TRADUCAO.md`. Resumo: **33 % do texto que o jogador lê está traduzido** (41 % dos
  textos únicos); a história dos capítulos 1–11 está em 91 %. O grosso do que falta: falas dos jogadores nas
  partidas (`evet` 3700, 0 %), perfis (`unitbase.STR`, 0 %), subeventos (`evet` 3300, 26 %) e NPCs (36xx, 3 %).
  Também sobraram ~1.200 falas e ~250 textos de tabela em inglês.
- **Formatos descobertos:**
  - a chave do `.pkh` é o número do evento em decimal (`eve31010000.ssd` → 31010000 = 0x01D92CD0);
  - `evet.pkb`/`mcht.pkb`: o texto dos diálogos. Registros `[u32 BE tamanho][texto\0 + preenchimento]`; cada fala
    tem marcadores `%nF` e é seguida de um registro de leitura (furigana) por marcador. A tradução tira os
    marcadores e deixa os registros de leitura;
  - SSD (`eve`, `mch`, `act`…): cabeçalho de 0x20 bytes, código (tamanho na palavra 4) e dados (palavra 5) com
    registros `[u16 id][u8 índice][u8 tamanho][conteúdo]`; o texto vai até o NUL, o resto é sobra do original;
  - tabelas `logic/*.STR` usam `[漢字/かな]` para furigana; os acentos da tradução são bytes únicos em
    0xA1–0xDF (o lugar do kana de meia largura: `ã` = 0xB4, `á` = 0xB2, `é` = 0xBA, `ê` = 0xBB).
- **Achado:** 822 falas traduzidas passam do fim do registro e escrevem por cima do tamanho do registro de furigana
  seguinte (por isso 15 entradas do `evet` nem andam mais pelos tamanhos). Falta ver no jogo se quebra algo.
- O scanner ficou fora do repositório (scripts temporários); dá para trazê-lo para `tools/` quando a tradução
  começar, para medir o progresso.

**Não testado:** nada foi visto no jogo; os números são de heurística (detalhes em `docs/TRADUCAO.md`). Imagens
com texto não entram na conta.

## 2026-10-24 — CyberLifePlus 1.1: fase 1 da tradução (a história inteira)

- Pedido: fazer a etapa 1 do roadmap de `docs/TRADUCAO.md`, seguindo o padrão da tradução existente para nomes
  de personagens e de técnicas.
- **Traduzido:** 1.281 falas em 366 entradas: o que faltava dos capítulos 1–11 (`evet` 3201–3211), o capítulo 12
  inteiro (3212, a prévia do GO com o Tenma), as aberturas (31xx), as mensagens de campo/lojas/máquina de
  busca/broches (35xx), o `mcht.pkb` (eventos durante as partidas) e as strings do `eve.pkb` (rótulos de quem
  fala, como "Kido?", e a máquina de recuperação). 50 linhas ficaram de fora de propósito (debug do `eve.pkb` e
  furigana sem uso). Falas longas idênticas a falas que o CyberLife já tinha traduzido foram reaproveitadas; as
  curtas não, porque a tradução original às vezes redistribuiu o conteúdo entre falas vizinhas.
- **Padrão:** os nomes vêm das falas já traduzidas, não das tabelas: o diálogo segue a dublagem brasileira
  ("Super Onze", "Mão Fantasma", "Cavaleiros da Rainha"), e as tabelas vieram de um patch em inglês ("Inazuma
  Japan", "God Hand"). Glossário e termos novos em `docs/TRADUCAO.md`.
- **Formatos descobertos:**
  - o `eve.pkb` aponta cada fala com `"@deslocamento,tamanho"`, e o tamanho é a fala + os registros de furigana
    seguintes. A fala traduzida pode usar esse espaço todo: é o que o CyberLife já fazia nas falas que "passavam"
    do registro;
  - em 41 entradas o CyberLife mudou as falas de lugar e atualizou essas referências, às vezes sem mudar o
    tamanho da entrada. A primeira aplicação desta versão escrevia nas posições do original japonês e, em 17
    dessas entradas, gravou 61 falas onde o jogo não lê (por cima de falas já traduzidas). Achado ao passar o
    trabalho para `tools/text.py`; o mod foi refeito a partir da v1.0 com as posições do script. 33 dessas falas
    já estavam traduzidas pelo CyberLife (o japonês visto era sobra num espaço sem uso) e saíram;
  - tabela de acentos tirada da fonte traduzida (`FONT12.NFTR`): ã = B4, ç = B8 etc. (lista no `TRADUCAO.md`);
  - o jogo quebra sozinho as linhas largas (~226 px), mas mostra só 3 linhas por caixa (testado no jogo com uma
    fala de 321 px: virou duas linhas, e a quarta linha não apareceu);
  - `evet`/`mcht` guardam as entradas sem compressão (edição no lugar, mesmo tamanho); o `eve.pkb` é LZ10 por
    entrada, com o `.pkh` alinhado em 16.
- `mod.ini`: versão 1.1. `LEIA-ME.md`: seção de versões e o novo jeito de continuar a tradução.

**Verificação:**
- `tools/text.py check`: 1.281 falas sem problema (cabem no espaço, até 3 linhas por caixa com a quebra
  automática, `%s` mantido, só caracteres da fonte).
- Comparado com a v1.0: das 92.112 posições de texto (falas e strings dos scripts), mudaram exatamente as 1.281
  traduzidas, e cada uma tem o texto da tradução; todas as outras estão iguais. `mod.py check`: ok.
- `text.py survey`: 29 % → 32 % do texto (com repetições), 39 % → 44 % dos textos únicos; capítulos 1–11,
  capítulo 12, 31xx, 35xx e `mcht` em 100 %.
- Roteiro da história até o quadro 14000: quadros 9500, 11000, 12500 e 14000 **idênticos byte a byte** aos da v1.0
  (o prólogo não mudou). O compressor LZ10, usado em 40 entradas do prólogo, também deu capturas idênticas.

**Não testado:** nenhuma das falas novas foi vista no jogo; o roteiro gravado para no quadro ~14000, antes delas.
O teste com a fala de 321 px confirma o mecanismo (escrever no espaço da fala, quebra automática), e o `check`
aplica as mesmas regras a todas.

**Achado à parte:** encerrar o jogo muito cedo (`NTR_EXIT_FRAME=5`) com mods em patch mostra erros falsos de
"não é um patch BPS válido" para o CyberLifePlus; com 300 quadros não aparece nenhum. Parece corrida entre o
encerramento e a verificação dos patches em segundo plano.

## 2026-10-24 — `tools/text.py`: ferramentas da tradução no repositório

- Pedido: trazer para `tools/` as ferramentas usadas na fase 1, sem versionar o texto japonês.
- **`tools/ntr/lz10.py`:** LZ10 (descompressão e compressão gulosa, sem distância 1).
- **`tools/ntr/text.py`:** formatos (pacotes `.pkh`/`.pkb`, dados e referências `@off,len` dos scripts SSD,
  listas de falas do `evet`/`mcht`), codificação com a tabela de acentos, larguras da fonte NFTR, quebra
  automática da caixa e as regras de uma fala (`problems`).
- **`tools/text.py`:** `survey` (quanto falta, por área), `extract` (as falas em japonês com o espaço de cada uma
  e as falas traduzidas em volta), `lookup` (como um termo já foi traduzido), `check` e `apply` (grava a
  tradução no mod como patches, regravando só o que mudou). As falas do `evet` são achadas pelas referências do
  script do mod, o que revelou o erro de posição da v1.1 (entrada anterior) e mais 12 falas da máquina de busca
  que faltavam (traduzidas).
- **`translations/CyberLifePlus/`:** a tradução da fase 1, um `.json` por grupo, com o lugar de cada fala
  (`"evet:32120100:4"`) e o português.
- **Sem texto do jogo no repositório:** o `text.py` recusa traduções com japonês, `extract`/`lookup` só escrevem
  dentro de `build/` (ignorada pelo git) e o `tools/tests/test_text.py` confere que `translations/` não tem
  japonês. As listas da fase 1 (com o japonês) ficaram só no scratchpad desta sessão.
- Docs: `docs/TRADUCAO.md` (números do método novo, passo a passo), LEIA-ME do mod e a tabela de pastas do
  `DESENVOLVIMENTO.md`.

**Verificação:** testes Python: 29, todos passando (novo `test_text.py`: LZ10, acentos, falas e espaço,
pacotes, referências, regras de uma fala, trava contra japonês em `translations/`, `extract` só em `build/`).
`text.py apply` refez a v1.1 a partir da v1.0 (comparação na entrada anterior).

## 2026-10-24 — CyberLifePlus 1.2: fase 2 da tradução, itens e táticas

- Pedido: continuar com a próxima etapa da tradução (fase 2 do roadmap de `docs/TRADUCAO.md`).
- **Formatos descobertos** (no Ghidra):
  - `item.dat`: 1024 registros de 0x2C bytes embaralhados. `func_02071458` carrega o arquivo e
    `func_020748c8` desfaz o embaralhamento (XOR 0xAD, rotação de 2 bits para a direita e trocas de bytes a
    distâncias 2, 4, 6 e 1). O nome do item fica em 0x00–0x1F e o índice da descrição em 0x2A;
  - `item.STR` e `tacticscmd.STR`: textos em passos de 32 bytes. Quem mostra a descrição lê 0x80 bytes a partir
    de índice × 32 (`func_ov110_02124f70` e `func_ov094_02125484` para itens, `func_ov123_02124d84` para táticas).
    Furigana `[漢字/かな]`, quebra de linha com o byte 0x0A;
  - os nomes dos itens estavam em inglês (vindos do patch em inglês) e o levantamento não os via, por causa do
    embaralhamento.
- **`tools/text.py`** passou a cobrir essas tabelas: lugares `item.dat:registro`, `item.STR:deslocamento` e
  `tacticscmd.STR:deslocamento`. A tradução fica no lugar do original, com o espaço até o texto seguinte (e no
  máximo 128 bytes). Como não se sabe se o jogo quebra as linhas dessas janelas, o `check` exige que cada linha
  caiba na largura da linha mais larga da tabela (`item.STR`: 2 linhas de 200 px; nomes: 1 de 133 px). Novo
  `extract --redo`, que também lista o que o mod tem em outra língua. O `survey` agora lê o `item.dat`.
- **Traduzido:** 820 descrições de itens, 434 nomes de itens (do inglês) e as 43 táticas (nomes e descrições).
  As descrições dos 349 cadernos de técnicas seguem uma fórmula ("Fogo  TP 46  1 jog." / "Caderno de técnica de
  chute") e foram geradas por regra; as outras foram escritas à mão. Termos novos (status, elementos, tipos de
  item) no glossário do `TRADUCAO.md`.
- **Ficaram como estavam, de propósito:** os nomes dos cadernos de técnicas (são os nomes das técnicas), das
  táticas e das habilidades (46 itens). As técnicas aparecem com os mesmos nomes em inglês no `command.STR`, e a
  troca deve ser feita junto, seguindo os nomes do diálogo ("Mão Fantasma"). Os nomes das táticas no
  `tacticscmd.STR`, que estavam em japonês, receberam os mesmos nomes em inglês dos itens. Os menus continuam
  dizendo "Kick", "Guard" etc.
- `mod.ini`: versão 1.2. `LEIA-ME.md`: versão e o que o `text.py` cobre.

**Verificação:**
- `text.py check`: 2.578 linhas sem problema (1.281 da fase 1 + 1.297 novas).
- Comparação com o mod de antes: no `item.dat`, só mudaram os nomes traduzidos (o resto de cada registro está
  igual, já desembaralhado); `item.STR` e `tacticscmd.STR` são iguais ao original, a não ser pelas traduções nos
  lugares esperados.
- Testes Python: 32, todos passando (novos: embaralhamento do `item.dat` ida e volta, textos do `.STR`, regras
  das tabelas). `mod.py check`: ok.
- `text.py survey`: 34,4 % do texto (com repetições) e 47,1 % dos textos únicos; descrições de itens 99,8 % (os
  22 caracteres que sobram são 2 textos que nenhum item usa) e táticas 100 %.

**Não testado:** nada disto foi visto no jogo. O roteiro gravado não chega a nenhum menu de itens. Falta confirmar
que as janelas de itens mostram bem o texto de meia largura com acentos (os nomes em inglês do CyberLife já
eram de meia largura) e se o jogo quebra linhas longas nessas janelas.

## 2026-10-24 — CyberLifePlus 1.2: nomes de técnicas em romaji

- Pedido: técnicas não precisam de tradução, mas devem ficar em romaji legível (ex.: "Majin the Hand").
- **Achado:** a lista de técnicas do jogo (`command.STR`, do CyberLife) tinha traduções do inglês ("Divine
  Stamp" para さばきのてっつい, "Dirt Ball", "Table-Turner", "Teleport Shot"), erros ("Mughen the Hand", "Greet
  Barrier Reef", "Safety Fist") e 4 habilidades ainda em japonês (風のごとし！…). Os nomes dos cadernos nos itens
  nem sempre batiam com ela ("Tenma Shot" no item, "Pegasus Shot" na lista).
- **Regra** (no `TRADUCAO.md`): japonês vira romaji, katakana que vem do inglês fica em inglês, ごう = "gou" sem
  hífen (com hífen, "Koutei Penguin 2-gou" passava da largura). Mesmo nome na lista e no caderno.
- **`command.dat`:** registros de 0x24 bytes, índice do nome no `command.STR` em 0x18 e da descrição em 0x1A (sem
  embaralhamento). O `text.py` passou a cobrir esses nomes (`command.dat:registro`): escreve em largura cheia,
  como o CyberLife, e o nome que não cabe no lugar vai para o fim do arquivo, com o índice novo. Largura máxima
  124 px (o nome mais largo do CyberLife, "Honoo no Kazamidori").
- **Revisado:** 360 nomes da lista (72 trocados, incluindo as 4 habilidades: "Kaze no Gotoshi!" etc.), os 349
  cadernos e as táticas com nome japonês ("Muteki no Yari", "Andes no Arijigoku", "Engetsu no Jin") nos itens e
  no `tacticscmd.STR`. As outras habilidades e os comandos básicos (Feint, Tackle…) ficaram como estavam.

**Verificação:** `text.py check`: 3.291 linhas sem problema. No `command.dat` só mudaram 8 índices de nome (os
nomes que foram para o fim do arquivo); todos os nomes lidos pelo índice são os da tradução, e as descrições
continuam as mesmas. Rodar o `apply` de novo não muda nada. Testes Python: 33, todos passando (novos: largura
cheia e a mudança de lugar de um nome). `mod.py check`: ok.

**Não testado:** nada visto no jogo, nem a lista de técnicas nem os itens.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada da 0.1.3 para uma release 0.1.8
gerada deste código (`tools/release.py`). Troquei o launcher, o `SDL3.dll`, o `sdk/`, `licenses/`, `LEIA-ME.txt` e
`TERCEIROS.txt`; mantive `boej.ini`, `boej.pak`, `cache/`, `toolchain/`, `saves/` e os replays. Criei `mods/` com o
`CyberLifePlus.zip` (versão 1.2, com os itens e as técnicas desta sessão). O `ie3-launcher.exe --prepare` recompilou
o jogo (185 arquivos em 36 s; `build.stamp` 0.1.8). O mod ainda precisa ser ligado na aba Mods.

## 2026-10-24 — Objetivos da tela de cima: letras sobrepostas e textos em inglês

- Pedido: no teste do Windows, o objetivo "O que aconteceu? Vá averiguar!" aparecia com o "t" sobre o "e" e o
  "v" sobre o "e"; o card do save tinha textos em japonês; na digitação do nome do save, as letras não caem
  nos quadradinhos.
- **Card do save em japonês:** o card mostra o lugar e o objetivo gravados no save, e o save era de antes do
  mod. Os dois textos já estavam traduzidos no mod ("Futuro - Rua", o objetivo); um save novo mostra em
  português (o usuário confirmou).
- **Objetivos:** são as strings do comando 0x201D dos scripts (`[u16 id][u16 tamanho][u16 opcode]…`; a string é
  o registro 3 da instrução). São 102, e uns 80 ainda estavam em **inglês** (do patch em inglês), alguns com
  espaços no meio das palavras ("para tre inar"), que eram a tentativa do CyberLife de contornar o problema.
- **Como o jogo desenha o objetivo** (medido no jogo com textos de teste, pela sessão gravada do usuário e
  capturas; a OAM mostra 4 sprites 64×32 em x = 8, 68, 128, 188): o texto vai em 4 sprites de 64 px colocados a
  cada 60 px. O espaço de 1 px entre letras vem antes de cada letra, menos da primeira de um sprite, e uma
  letra só passa para o sprite seguinte quando não cabe nos 64 px. Em japonês (5 letras de 12 px por sprite)
  isso nunca aparece; com letras estreitas, os últimos 4 px de um sprite caem sobre o começo do próximo. Cada
  sprite desce 1 px em relação ao anterior, também no japonês original. O modelo reproduz as posições
  medidas em 6 textos de teste, pixel a pixel.
- **Correção, sem mexer em código:** o `text.py` reconhece os objetivos, simula o desenho
  (`objective_layout`) e grava cada um com espaçadores de 1 px junto dos espaços onde é preciso
  (`objective_fit`), para que nenhuma letra fique sobre outra e o vão entre palavras tenha pelo menos 4 px. O
  espaçador é o código 0xCF da `FONT12` (um glifo vazio que nenhum texto do jogo usa), que o `apply` deixa com
  largura 0 (avança 1 px). Um espaçador no começo de um sprite não conta; um espaço conta.
- **Traduzido:** os 102 objetivos, a partir do japonês, com os nomes do diálogo (Estádio Pavão, Ilha Hidra,
  Fideo, Restaurante Tora…). Alguns ficaram mais curtos por causa do espaço de cada string, que também
  precisa caber os espaçadores.
- **Nome do save:** o campo desenha o nome inteiro com a fonte proporcional, e os quadradinhos são de 12 px (uma
  letra japonesa). O teclado do CyberLife digita letras de meia largura. Não dá para alinhar só com dados: as
  letras de largura cheia da fonte traduzida também são proporcionais (e servem aos nomes das técnicas).
  Ficou anotado como limitação; resolver pede mudar o código do campo de nome.
- `mod.ini`: versão 1.3. `LEIA-ME.md` e `TRADUCAO.md` (regras dos objetivos).

**Verificação:**
- Pela sessão gravada do usuário (quadro 4405), seis objetivos traduzidos foram desenhados no jogo (no lugar do
  primeiro objetivo): nenhuma letra sobreposta, vãos entre palavras de 4 px ou mais. O zip final da 1.3 dá a
  mesma imagem ("Que barulho é esse? Vamos ver!").
- `text.py check`: 3.393 linhas sem problema. Testes Python: 35, todos passando (novos: posições medidas no
  jogo e o ajuste). `mod.py check`: ok.
- Pasta de teste do Windows: `mods\CyberLifePlus.zip` trocado pela 1.3.

**Não testado:** os outros 101 objetivos só foram simulados (o simulador reproduz as medições, e seis foram
desenhados no jogo). Saves antigos continuam mostrando o objetivo antigo no card até salvar de novo.

## 2026-10-24 — Nome do save: uma letra por quadrado (hook no runtime)

- Pedido: corrigir o campo do nome do save para cada letra (japonesa ou não) cair no seu quadrado. Corrige a
  limitação anotada na entrada anterior; a correção é no código do port, não no mod.
- **Medido** (sessão gravada do teste, quadros 1075/1110, nome "ＺＺＺＷＭＣ"): os quadrados ficam em
  x = 96 + 13·k, com 12 px cada. O teclado grava letras de **largura cheia** em SJIS (no buffer `0x0209A460`: `82 79`
  = Ｚ), no modo latino e no japonês. A nota anterior estava errada: não são letras de meia largura.
- **Como o jogo desenha:** `func_ov055_0211b07c` limpa o bitmap do campo e chama, em `0x0211B13C` (`blx r5`), o
  método +8 da classe de fonte (vtable `0x0208FFEC`), `func_02042e4c`, que desenha a string com espaçamento 2. Cada
  letra avança pelo 3º byte do CWDH + 2. Achei a função comparando os perfis (`NTR_PROFILE`) de quadros com e
  sem digitação.
- **Causa:** na `FONT12` original, 2.127 das letras têm avanço 11, e 11 + 2 = 13, o passo dos quadrados. Na fonte
  traduzida o avanço é proporcional (Ｚ = 6, ア = 10), então até os kana saem do lugar.
- **Correção:** nomes novos em `names.tsv` (`Font_DrawString`, `Font_GlyphIndex`, `Font_GlyphWidths`) e o hook
  `font_draw_string` (`hle.tsv`, `hle.cpp`). Só quando a chamada vem do campo de nome (retorno `0x0211B140`,
  overlay 55 ativa nessa página e a instrução `blx r5` no lugar), o hook desenha uma letra por chamada, no
  quadrado k. Letra com avanço 11 fica onde o jogo a põe; as outras são centralizadas pela tinta (esquerda e
  largura do CWDH). Para isso, o nome é cortado no próprio buffer, um byte de cada vez, e o byte é restaurado
  em seguida. Nas outras chamadas, o original roda direto. Novo `overlay_active_at` no `cpu.cpp`.

**Verificação:**
- Com o CyberLifePlus: "ZZZWMC" e, no modo "Jap" do teclado (toques acrescentados à sessão), "あき". Todas as
  letras ficam dentro do quadrado, com 3 px de cada lado no Z, e no pior caso 1 px de um lado e 2 do outro
  (W, あ).
- Sem mod (fonte japonesa): os quadros 1075 e 1110 saem idênticos, pixel a pixel, aos do build de antes do hook.
- Windows: release 0.1.8 gerada deste código, na pasta de teste (launcher, `sdk/`, `licenses/`, leia-me). Apaguei
  o `cache\build.stamp` para o `--prepare` recompilar (mesma versão), e ele levou 60 s. O `boej.exe` dá a mesma
  imagem do Linux no quadro 1220.
- Testes Python: 35, todos passando.

**Não testado:** os modos do campo que começam em x = 5 (valor 4, 5 ou 6 em `0x0209A458`) não apareceram na
sessão. O hook soma o quadrado ao x que recebe, então deve valer para eles também.

## 2026-10-24 — Mods oficiais na release como `mod-<nome>-<versão>.zip`, e o launcher atualiza o mod no lugar

- Pedido: o asset de cada mod oficial na release passa a se chamar `mod-<nome>-<versão>.zip` (a versão do
  `mod.ini`), por exemplo `mod-CyberLifePlus-1.3.zip`, no lugar de `CyberLifePlus.zip`.
- `tools/release.py` (nome do zip e rótulo), `tools/changelog.py` (seção "Mods oficiais"), `docs/MODS.md`,
  `docs/DESENVOLVIMENTO.md` e `launcher/LEIA-ME.txt`. O `LEIA-ME.md` do CyberLifePlus ainda fala em
  `CyberLifePlus.zip`: mudá-lo exigiria uma versão nova do mod (a release recusa um mod alterado com a mesma
  versão). Fica para a próxima versão do mod.
- O `[mods] enabled` guarda o nome do arquivo, então trocar o `.zip` por uma versão nova deixaria o mod
  desligado. Pedido seguinte: o launcher resolve isso (`launcher/mods.cpp`), reconhecendo o mesmo mod pelo
  `name` do `mod.ini`:
  - **Adicionar** (botão, arrastar ou `--install-mod`): as outras cópias do mesmo mod com versão igual ou mais
    velha são apagadas da pasta `mods`, e o novo fica no lugar delas na lista (ligado, se estavam). Uma versão
    mais velha que a da pasta entra desligada e não apaga nada.
  - **Colocado à mão** na pasta: na próxima listagem, uma versão mais nova de um mod ligado fica no lugar dele, e
    o antigo continua na pasta, desligado.
  - As versões são comparadas número a número ("1.10" é mais nova que "1.9").
  - Ao abrir o `boej` direto, sem o launcher, nada disso acontece.

**Verificação:** `tools/release.py` gera `mod-CyberLifePlus-1.3.zip`, com o mesmo nome no `assets.txt` e no
`sha256sums.txt`; as notas (`changelog.py`) citam `mod-CyberLifePlus-1.3.zip`. Testes Python: 35, todos passando.
A tag v0.1.9 já foi enviada com o nome antigo (`CyberLifePlus.zip`); o nome novo vale a partir da próxima release.

Launcher (Linux, numa pasta de teste com zips só com o `mod.ini`): `--install-mod` de `mod-CyberLifePlus-1.3.zip`
com o `CyberLifePlus.zip` 1.3 ligado (troca o antigo e mantém a ordem dos ligados, `…, Outro.zip`), depois da 1.4
(troca a 1.3) e da 1.2 (entra desligada, a 1.4 continua). Com a 1.10 posta à mão, a aba Mods (captura) a liga no
lugar da 1.4, que fica desligada. Não testado: adicionar pelo botão e arrastar na janela (o mesmo código do
`--install-mod`, aplicado na listagem seguinte).

## 2026-10-24 — Release: o mod aparece só com o nome do arquivo

- Problema: na release 0.1.10, o mod aparecia como "mod-CyberLifePlus-1.3.zip — mod CyberLifePlus (tradução
  PT-BR), versão 1.3.zip". O `release.py` passava um rótulo (`caminho#rótulo` no `assets.txt`) ao
  `gh release create`, e a página mostra o rótulo no lugar do nome. Com a versão já no nome do arquivo, o rótulo
  sobrava.
- Correção: o `assets.txt` lista só os caminhos, e a página mostra `mod-CyberLifePlus-1.3.zip`. Ajustados o
  comentário do `release.yml`, `docs/MODS.md` e `docs/DESENVOLVIMENTO.md`.
- Verificação: `tools/release.py` gera o `assets.txt` sem rótulos. Na release 0.1.10 já publicada, tirei o rótulo
  do asset pela API (`PATCH releases/assets/<id>`, `label` vazio); agora ela mostra só `mod-CyberLifePlus-1.3.zip`.

## 2026-10-24 — CyberLifePlus 1.4: títulos da galeria de vídeos

- Pedido: seguir com os próximos passos da tradução. Pelo roadmap, o resto da fase 2, a começar por "locais e
  cenas" (`fieldinf.dat`, `movie_view_f.dat`).
- **`movie_view_f.dat`** (galeria de vídeos: Continuar → Gallery → Game Video): 58 registros de 0x74 bytes, com
  id, nome do vídeo em +0x02, número ("ＮＯ．１") em +0x0C e título com furigana em +0x1B. Confirmado em
  `ov037` (`0x0211BA84`/`0x0211BA88` somam 0x0C e 0x1B ao registro).
- **`fieldinf.dat`** ficou de fora: 149 nomes de locais em registros de 0x180 bytes (nome em +0x90, até 20
  bytes; `func_0206f834` lê o registro). Parecem rótulos internos: nomes cortados no meio ("…グラウン"), treinos
  e minibatalhas, e o patch em inglês também não os traduziu. Fica na fase 5 (ver no jogo antes).
- **Galeria em branco:** com os títulos em ASCII, a caixa mostrava só o "NO.1". Testes no jogo (save do teste
  do Windows, sessão headless até a galeria) e a leitura do código explicaram o problema. O furigana é lido por
  `func_ov016_020f24e8` com `char` com sinal: todo byte ≥ 0x80 conta como primeiro de dois e é copiado junto com
  o seguinte, e o resto do ASCII é jogado fora. Achei a função cruzando o `NTR_PROFILE` (build com
  `NTR_TRACE`) com as funções que comparam com `[` e `/`. Um acento de 1 byte desalinha os pares, e então a
  segunda metade de "Ａ" (0x60) cai como ASCII e some. Isso explica o "：Ａ" que virou outros símbolos num
  dos testes.
- **Correção no `text.py`:** nova forma de tabela `PAIRED` (`paired()` em `tools/ntr/text.py`). Cada caractere
  de 1 byte vai em par com o espaçador 0xCF, que não desenha nada: ASCII vira `CF c`, acento vira `b CF`. O
  `Font_DrawString` desenha o resultado normalmente, com espaço e pontuação de meia largura. A flag de largura
  cheia das tabelas virou `WIDE` (a lista de técnicas). O `apply` também grava a `FONT12` com o espaçador sem
  tinta quando há títulos da galeria. Lugar novo: `movie_view_f.dat:registro`.
- A caixa não põe o pixel entre as letras (`Font.measure(s, gap)`), e um título de teste de 229 px, de x = 16
  até perto da borda, apareceu inteiro: esse é o limite do `check`. Como os pares dobram os bytes, cabem umas
  44 letras nos 88 bytes. As letras ficam coladas, como o "NO.1" do CyberLife. Pensei num segundo espaçador de
  1 px, mas exigiria mais um código de 1 byte na fonte, e não dá para garantir que nenhum texto o use.
- **Traduzido:** os 58 títulos (`translations/CyberLifePlus/movie_view_f.json`). Os nomes seguem as falas em
  português: Estádio Hidra, Yamaneko, Pavão, Condor, Tartaruga e Titanic, Ilha Liocott, Ogros, Senhor K,
  Hidetoshi Nakata, Michiya Kudou. Técnicas em romaji/inglês, como na lista: Tiger Drive, Snow Angel,
  Tatsumaki Otoshi, Grand Fire, Pegasus Shot, Strike Samba.
- `survey`: as duas áreas foram separadas. Títulos da galeria: 100 %. Nomes de locais: 0 % (984 caracteres).
  Total: 34,5 % com repetições e 47,3 % dos textos únicos.
- `mod.ini` 1.4. O `LEIA-ME.md` do mod ganhou a versão e o nome novo do zip (`mod-CyberLifePlus-<versão>.zip`,
  pendente desde a entrada da release 0.1.10). Também atualizei o `docs/TRADUCAO.md`.

**Verificação:**
- No jogo (Linux, `build/cmake-rel`, save do teste do Windows), o título nº 1 aparece como "Inazuma Eleven 3:
  abertura". O título mais largo ("As lágrimas de Kageyama e os óculos de Kido") e um texto de 229 px foram
  postos no registro 0 para teste: aparecem inteiros, com os acentos. Os outros 57 títulos estão bloqueados
  nesse save (capítulo 1); não foram vistos, mas seguem as mesmas regras.
- No arquivo, só os títulos mudaram (o cabeçalho dos 58 registros está igual ao original).
- `text.py check`: 3.451 linhas sem problema. Testes Python: 36, todos passando (novo: a forma `PAIRED`).
  `mod.py check`: ok.
- Pasta de teste do Windows: `mods\mod-CyberLifePlus-1.4.zip` ao lado do `CyberLifePlus.zip` (1.3). Pela
  regra do launcher, a 1.4 fica ligada no lugar da 1.3.

**Achados para depois:** o menu da galeria está em inglês ("Gallery", "Game Video", "Web Identifiant", "Choose
the video you want to replay.", "Play", "Quit", "Back"), assim como o aviso sobre saves alterados que aparece
ao carregar. Com um save de antes do mod, a faixa de cima do jogo mostra o lugar e o objetivo gravados em
japonês ("?? ストリート"), como o card do save.

## 2026-10-24 — `TRADUCAO.md`: checklist da tradução

- Pedido: o `docs/TRADUCAO.md` deve ter um checklist do que já foi feito e do que está previsto, e ganhar itens
  novos conforme as etapas revelam coisas.
- A seção "Roadmap" virou "Checklist", em listas `- [x]`/`- [ ]` por fase (1 a 5). O que estava espalhado
  também entrou: as notas "não testado" do diário (itens, técnicas, objetivos, galeria), os textos em inglês
  achados (menu da galeria, aviso de saves), os menus "Kick"/"Guard", as legendas e o aviso de ficção. Duas
  seções novas: "Fora do mod" (ARM9, saves antigos com o lugar e o objetivo em japonês) e "Créditos e pacote"
  (nomes dos membros do CyberLife, pendente desde a 1.0).
- A partir de agora, cada etapa da tradução marca o que terminou (com a versão do mod) e acrescenta o que
  descobriu.

## 2026-10-24 — CyberLifePlus 1.4: rótulos de quem fala nas partidas (`mch.pkb`)

- Pedido: o próximo item da fase 2, "rótulos de ação (27)". O número vinha do grupo "Outros scripts" do
  levantamento (`act/mch/mrobj/help.pkb`): 24 textos do `act.pkb` e 3 do `mch.pkb`.
- **O que cada string é**, pelo comando da instrução a que pertence (novo `ssd_opcodes` em `tools/ntr/text.py`):
  - 0x3070 escreve só no log de depuração. São todas as do `act.pkb` ("PK GK左ボール左×", "ブロック 成功",
    "■たくてぃくす1") e as "■■■ゲーム勝利■■■", "=%d" e "2009/7/" do `mch.pkb`. Ficam como estão;
  - 0x3019, registro 2, é o rótulo de quem fala, o mesmo que a fase 1 traduziu no `eve.pkb` ("Senhor K",
    "Daisuke?"). No `mch.pkb` sobravam ひびき, たえ e イチノセ, em 19 lugares das partidas 34010007 e 34010022.
- **`text.py`:** os scripts do `mch.pkb` entram como os do `eve.pkb` (`script_slots`, lugar
  `mch:entrada:deslocamento`). As strings do 0x3070 saem das listas e também do `survey`. As 45 linhas que o
  `eve.json` pulava com `""` eram todas desse comando e foram tiradas do arquivo. O `apply` recomprime a entrada
  quando ela era LZ10 (83 das 84 do `mch.pkb`), em vez de olhar o nome do pacote.
- **Traduzido:** Hibiki, Tae e Ichinose (`translations/CyberLifePlus/mch.json`), como no diálogo e no `eve.json`.
  Entra na 1.4, ainda não lançada.

**Verificação:** comparadas com o mod do último commit, só as duas entradas mudaram no `mch.pkb`. Nelas, só os
19 rótulos; o resto dos bytes descomprimidos está igual. Rodar o `apply` de novo não muda nada. `text.py check`:
3.470 linhas sem problema e 5 puladas (furigana sem uso). Testes Python: 37, todos passando (novo:
`ssd_opcodes`). `mod.py check`: ok. `survey`: "Outros scripts" 100 %; total 34,5 % com repetições e 47,3 % dos
textos únicos (os prints de depuração saíram da conta). O zip 1.4 da pasta de teste do Windows foi refeito.

**Não testado:** as duas partidas não foram vistas no jogo. O rótulo é desenhado como o do `eve.pkb`, que já
aparece em português.

## 2026-10-24 — CyberLifePlus 1.4: menus e mensagens nos overlays

- Pedido: o próximo item da fase 2, os menus nos overlays.
- **O que faltava:** 321 strings em japonês (236 diferentes) em 38 overlays, contando só as que estão fora do
  código e para as quais a própria overlay tem um ponteiro (o resto era código lido como texto). Quase tudo de
  comunicação (DS sem fio, Wi-Fi Connection, trocas, すれちがい, ligação com o Inazuma Eleven 2 e o
  Spark/Bomber), mais os avisos da formação (`ov057`), o quiz do `ov023` e as janelas de scout e itens premium.
- **Onde a tradução pode ficar:** o código recompilado guarda o endereço de cada string, então a tradução fica no
  lugar e cabe até o NUL e o alinhamento de 4 bytes da original. Só 4 traduções precisavam das palavras zeradas
  seguintes. Não usei esse espaço, porque essas palavras podem ser dados, e encurtei as 4.
- **Como as mensagens são desenhadas:** as janelas de mensagem dos overlays usam a classe do `ov016`
  (`func_ov016_020f2ab4` → `020f2184`/`020f2304` → `020f24e8`), o mesmo leitor de furigana da galeria, que
  descarta o ASCII. A prova veio das 76 strings que o CyberLife traduziu nos overlays: as mensagens ele sempre
  escreveu em largura cheia ("Ｅｑｕｉｐ　ｎｏｗ？"), os rótulos de botão em meia largura ("Defend"). A análise
  estática (de quem usa cada endereço até o leitor) não fechou, porque as strings passam por tabelas e objetos.
- **`text.py`:** novo grupo `ov` (lugar `ovNNN:0xdeslocamento`, `overlays.json`, `extract --only ov`).
  - As mensagens são gravadas em pares (`PAIRED`), com as linhas e a largura das mensagens originais do mesmo
    overlay (com 1 px entre letras, por segurança).
  - `paired()` ficou mais econômico: um acento carrega a letra seguinte no mesmo par. O `%s` fica inteiro para o
    `sprintf`, que roda antes do leitor.
  - Os rótulos com vizinhos em meia largura do CyberLife (`PLAIN_LABELS`: os botões do `ov050` e o "せめろ" do
    `ov057`) vão como texto comum, com 12 px por letra do original.
  - O `apply` grava os overlays como patches (`write_overlay`).
- **Traduzido:** 312 strings em 34 overlays. Sem tradução, de propósito:
  - senhas comparadas com o que o jogador digita: "ゆうきがあれば" (`ov055`), "なつみぶか"/"ぜうすくろ"
    (`ov016`), "てんま" (`ov028`), "トンコツ" (`ov131`);
  - rótulos curtos que não cabem em pares e cujo desenhista não sei: "そうび" (`ov053`), "かう"/"うる" (`ov062`),
    "カップ" (`ov072`), "ファイター" (`ov082`).

  Termos: Spark/Bomber, Inazuma Eleven 2, DS sem fio, Wi-Fi Connection, Passing (como o menu do CyberLife),
  troca, recrutar/scout, pontos de amizade, Mistre, Escaba, God Cannon. Os textos são curtos porque os pares dobram
  os bytes.

**Verificação:**
- No jogo, a galeria com um título de teste cheio de acentos e um `%s` ("Prenúncio às três: açúcar, é %s
  ônibus") aparece certa: os acentos que carregam letra e o alinhamento depois do `%s` funcionam. Nenhuma
  mensagem de overlay foi vista: na formação do save de teste (um jogador, sem formações para escolher) não deu
  para provocar os avisos do `ov057`; o menu do Y mostra os rótulos do CyberLife.
- Comparados com o mod do último commit, os 34 overlays só mudaram dentro dos espaços das strings traduzidas.
  Rodar o `apply` de novo não muda nada. `mod.py check`: ok (nenhum byte de código mudou).
- `text.py check`: 3.781 linhas sem problema e 15 puladas. Testes Python: 37, todos passando. `survey`: menus
  no código 95 %; total 35,2 % com repetições e 48,3 % dos textos únicos. Zip 1.4 da pasta de teste refeito.

**Achado:** nomes de jogador em meia largura ("Kanon") devem sumir nas mensagens com `%s` que passam pelo leitor
de furigana, inclusive nas do CyberLife. Entrou no checklist; a correção seria no port (o leitor) ou com nomes em
largura cheia.

## 2026-10-24 — Launcher compila com 80% dos núcleos; sliders do menu sem piscar

- Pedido: na recompilação, usar 80% dos núcleos (com todos, o PC fica lento); e o menu do Esc piscava ao mexer
  num slider das configurações.
- **Núcleos:** `compile_workers()` em `launcher/prepare.cpp` é 80% de `hardware_concurrency()`, no mínimo 1. Vale
  para as threads de compilação e para a mensagem "Compilando o jogo (N arquivos, M núcleos)".
- **Piscada:** a cada passo do arraste, o slider chamava `set()`, que grava o `boej.ini` e roda
  `apply_settings()`. Essa função refazia a apresentação lógica do SDL (o que perde um quadro) e, no tamanho da
  janela, redimensionava e recentralizava a janela a cada valor. Correção nos dois lados:
  - `slider_setting` (`runtime/ui/ui.cpp`): o slider mostra o próprio valor enquanto se move e só grava e
    aplica ao ser solto (`IsItemDeactivatedAfterEdit`). Usado no tamanho da janela e no volume;
  - `apply_presentation` (`runtime/src/host.cpp`) só chama `SDL_SetRenderLogicalPresentation` quando a
    largura, a altura ou o modo mudaram. Assim as outras opções (caixas de marcar, combos) também não perdem
    quadro.

**Verificação:** Linux (`build/cmake-rel`) e o pacote de Windows (`tools/release.py`) compilam sem avisos; o
`sdk/` do zip tem as duas mudanças. Não testado: o menu do Esc com a janela de verdade (o roteiro sem janela não
abre o menu) e a compilação no launcher com o número novo de núcleos. O zip foi copiado para a pasta de teste
do Windows, mas o jogo estava aberto e a instalação não foi atualizada.

## 2026-10-24 — Objetivo da tela de cima alinhado (hook no runtime)

- Pedido: no objetivo ("Hibiki está esperando! Vá à Raimon!"), a parte da direita descia um pouco e o texto
  ficava torto.
- **Causa (do jogo, não do mod):** a OAM mostra os 4 sprites do objetivo todos em y = 177; a escada está dentro
  deles. O objetivo é desenhado pelo `Font_DrawString` (`lr` = `0x020C739C`, em `func_ov000_020c72d4`) num quadro
  de 64×128 na VRAM de sprites. A função quebra a linha quando a letra não cabe nos 64 px, somando ao y a
  altura da fonte (12) mais o espaçamento entre linhas do objeto de fonte (campo +0x18, que ali vale 5): passo de
  17 linhas. Os sprites começam a cada 16 linhas do quadro (tiles 178/194/210/226, 512 bytes um do outro), então
  a linha k aparece 1 px mais baixa que a anterior. No japonês original também, mas quase não se nota.
  Achei a função pelo `NTR_PROFILE`, que agora lista todas as funções (antes parava em 1000), e por um log
  temporário dos argumentos do `Font_DrawString`.
- **Correção:** no hook `font_draw_string` (`runtime/src/hle.cpp`), a chamada do objetivo (retorno `0x020C739C`,
  overlay 0 ativa e `blx r4` no lugar) roda com espaçamento 4, e o valor original volta depois. Passo de 16: as
  linhas caem todas na mesma altura dos sprites. `hle.tsv` com a descrição nova.

**Verificação:** com o save do teste, a última linha com tinta de cada sprite do objetivo passou de 19/20/21
para 19/19/19 (comparado com o build de antes do hook). O espaçamento horizontal e os espaçadores do `text.py`
não mudam. Não testado: um objetivo em português no jogo (o save de teste guarda um objetivo antigo, em
japonês) e o objetivo do card do save na tela de Continuar, que pode ser outra chamada.

## 2026-10-24 — 3D desenhado no início do quadro: a letra velha que piscava ao abrir um diálogo

- Pedido: ao começar um diálogo, os primeiros caracteres aparecem errados e depois são trocados pelos da
  tradução; verificar se é isso mesmo.
- **Não é a tradução.** Quadro a quadro (sessão `story-replay.txt`): ao abrir uma caixa nova, a posição da
  primeira letra mostra por 2 quadros a primeira letra da fala anterior ("N" de "Não dá!" antes de "O que tá
  acontecendo?"). Quando as duas falas começam com a mesma letra, não se vê nada. Na primeira fala do jogo
  aparece um "ー", e o jogo sem mod faz o mesmo. O texto novo já está na memória nesse quadro (procurado
  nos savestates), então é imagem velha, não texto velho.
- **Causa (port):** a caixa de diálogo é 3D (o BG0 da tela de baixo), com o texto numa textura que o jogo
  atualiza no VBlank. O port desenhava o 3D no próprio comando SWAP_BUFFERS, no meio do quadro, lendo as
  texturas naquele instante. O hardware desenha a lista trocada durante o quadro seguinte, já com o que o jogo
  gravou no VBlank. Então toda textura atualizada no VBlank aparecia um quadro atrasada, e ao abrir a caixa
  sobrava a letra antiga.
- **Correção** (`runtime/src/gpu3d.cpp`, `timing.cpp`, `gpu2d.cpp`): o SWAP_BUFFERS só entrega a lista
  (`g.drawn`). O novo `gpu3d_frame_start()`, chamado no começo da linha 0, desenha essa lista e a põe na
  frente, no lugar do antigo `gpu3d_vblank()`. A latência de exibição é a mesma (a geometria do quadro N
  aparece no quadro N+1). O savestate guarda a lista pendente em vez do buffer de trás já desenhado; o
  formato mudou, mas um savestate já só vale para o mesmo build.
- De passagem: `NTR_PROFILE` lista todas as funções (antes parava em 1000).

**Verificação:** as duas aberturas de caixa testadas saem vazias e mostram direto o "O" certo. Sessão da história
comparada com o build anterior: os quadros 9000, 10500 e 12000 são idênticos pixel a pixel. Em 13000 e 14000
muda só o quadro da animação do personagem (textura animada, agora em dia com o hardware) e o objetivo (pela
correção de alinhamento anterior). Savestate salvo e carregado: a mesma diferença de 157 pixels que o build
anterior dá nesse teste (a corrida carregada não tem as entradas da sessão). Linux e Windows (MinGW) compilam
sem avisos.

## 2026-10-24 — Legendas dos vídeos sem espaço entre as palavras (regressão da 1.3)

- Pedido: em algumas cinemáticas, as palavras das legendas ficam grudadas ("MechamoUtsonomiya Toramaru!",
  "Eseeufizerisso?").
- **Causa (o mod, desde a 1.3):** as legendas (`movie/txt`: registros `[u32 quadro inicial][u32 final][u32
  tamanho][texto]`) passam pelo leitor de furigana, que descarta o ASCII. O CyberLife escreve as letras em
  largura cheia e cada espaço como "0xCF + letra seguinte" ("Ｍｅ" `CF` `c` "ｈａｍｏ"): o 0xCF é o espaço da fonte
  dele (avanço 3, 4 px com o pixel do jogo). Na 1.3 escolhi o 0xCF para o espaçador dos objetivos e o
  `fit_font` zerou a largura dele. Isso apagou esses espaços nas legendas (617), em scripts (142) e em tabelas
  (20).
- **Correção:** o `SPACER` passou para o 0xDF, que nenhum texto usa (contei nas falas, scripts, `.STR`,
  legendas e strings dos overlays). O `fit_font` zera o 0xDF e devolve ao 0xCF os valores do CyberLife
  (0, 0, 3); o `decode` mostra o 0xCF como espaço. Com o `apply`, a `FONT12`, os 102 objetivos, os títulos da
  galeria e os 34 overlays foram regravados com o 0xDF. Nenhuma tradução minha ficou com 0xCF. O mod continua
  na 1.4 (ainda não lançada).

**Verificação:** não achei como chegar no jogo a um vídeo com legenda do CyberLife (o da abertura usa outra
legenda, em japonês). Então os bytes da legenda do Toramaru (`a3m05c.dat`) foram postos no título da galeria,
que passa pelo mesmo leitor e pela mesma fonte: aparece "Me chamo Utsonomiya Toramaru!", com os espaços. O
objetivo do quadro 14000 da sessão da história e o título da galeria saem idênticos aos de antes da troca.
Testes Python: 37, todos passando. `text.py check` e `mod.py check`: ok.

## 2026-10-24 — Imagem cortada depois de fechar o menu do Esc (regressão dos sliders)

- Pedido: fora do menu do Esc, a imagem do jogo ficava maior que a janela, como se fosse preciso aumentá-la;
  dentro do menu, tudo cabia.
- **Causa:** o cache da apresentação lógica, que pus no `apply_presentation` para os sliders não piscarem. O
  `draw_paused_frame` desliga a apresentação lógica para desenhar o fundo do menu, e ao fechar o menu o
  `apply_presentation()` achava que nada tinha mudado e não a religava. O jogo ficava sem a escala.
- **Correção:** o `draw_paused_frame` invalida o cache (`g_host.presentation[2] = -1`) quando a desliga.

**Verificação:** Linux e Windows (MinGW) compilam. Não testado no jogo: o roteiro de entrada sem janela não
abre o menu.

## 2026-10-24 — Contorno preto nos efeitos translúcidos das técnicas (edge marking)

- Pedido: no Dragon Crash, o jato d'água aparecia com um traçado preto nas bordas que o emulador não mostra.
- **Causa:** o polígono translúcido gravava o próprio ID no atributo do pixel, por cima do ID do opaco. O
  edge marking via então "IDs diferentes" nas bordas do efeito e pintava a cor de contorno ali. No hardware
  (e no melonDS) o translúcido guarda o ID dele à parte, só para não se desenhar duas vezes no mesmo pixel.
  O edge marking e as sombras comparam só o ID do opaco.
- **Correção (`gpu3d.cpp`):** o ID no `g_flags` passa a ser só o do último opaco. O ID translúcido foi para um
  plano novo, `g_translucent_id`, lido só onde há `kTranslucent` (como o `g_coverage`, não precisa limpar).

**Verificação:** Linux e Windows (MinGW) compilam. Não testado no jogo: falta um save numa partida com a
técnica.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): a pedido, apaguei tudo menos `mods/` e
`saves/` (inclusive `boej.ini`, `boej.pak`, `cache/`, `toolchain/` e os replays) e pus a release 0.1.10 gerada
deste código (`tools/release.py`, já com a correção do edge marking). O launcher vai baixar o toolchain de novo,
refazer o `boej.pak` a partir da ROM e recompilar o jogo.

## 2026-10-25 — CyberLifePlus 1.5: o que sobrou nas outras tabelas

- Pedido: seguir com o próximo item da fase 2 da tradução ("O que sobrou nas outras tabelas").
- **Quase tudo era sobra.** Dos 1.268 caracteres que o `survey` contava em "outras tabelas", ~1.200 eram o fim de
  strings originais depois do NUL de uma tradução mais curta (373 sequências, 234 só no `games.STR`: "Marque um
  gol!\0ばえ！"), que o jogo nunca mostra. Mais 7 eram nomes de técnica em japonês que o CyberLife deixou no
  `command.STR` ao reorganizá-lo e que nenhum registro do `command.dat` aponta.
- **`survey`:** uma sequência do mod que começa no meio de uma string original não conta mais (`leftover`; o
  critério não exige bytes iguais ao original porque 11 sobras do `games.STR` têm o "！" trocado por "!" por
  uma tradução antiga mais longa). No `command.STR` só contam as strings apontadas pelo `command.dat`
  (`shown`). Com isso caíram também os nomes de jogadores (2.135 → 1.947) e os perfis (60.390 → 60.378). A 1.4
  medida assim dá 35,4 % e 48,4 %.
- **O que faltava de verdade, e os formatos:**
  - `command.STR`: as descrições das 4 técnicas que mudam o elemento (registros 78–81 do `command.dat`). As
    outras 383 descrições estão em inglês. O `ov109` lê a descrição do item (+0x2A), da técnica (+0x1A) e da
    tática (+0x0E) no mesmo buffer (0x80 bytes de índice × 32), então vão em texto comum, como as dos itens.
  - `gamerule.dat`: 64 registros de 0x120 bytes (carregados inteiros por `func_0206f950`), com o objetivo da
    minipartida em +0x20. 10 objetivos, 4 em japonês e 6 em inglês, em largura cheia com "0xCF + letra" no
    lugar do espaço, a forma que o CyberLife usava para o leitor de furigana. Gravei todos em pares (`PAIRED`),
    que funciona nos dois leitores.
  - `PracticeGame0F`–`9F.dat` (o mapa dos jogos-treino): 34 registros de 0x4A bytes, sem cabeçalho; posição no
    mapa, e dois nomes de 22 bytes em +0x0C e +0x26, cada um depois de um id (+0x0A, +0x24). São times
    adversários e prêmios: os ids batem com o `item.dat` (78 = chave do ginásio, 894 = Circle Play Drive, 214 =
    Heaven Drive…) e com jogadores (9 = Kuusuke Matsuno, record 0x68 do `unitbase.dat`). O CyberLife traduziu
    o primeiro nome (em inglês) e deixou o segundo em japonês. Os nomes vieram do que o mod já tem no
    `item.dat`/`unitbase.dat`; "なし" virou "Nenhum" nos dois campos.
  - `premiumcondition_hurri.dat`: 200 registros de 0x40 bytes, condição do jogador premium com o time em +0x04.
    O `ov089` lê este ou o `premiumcondition.dat` (traduzido pelo CyberLife) conforme o byte 0x020A0640+0x89.
    76 times: Raimon, Imperial, Ogre e Berryz (como "PistonBerryz" no `team.pkb`).
  - `BinderData_O.dat` (lido pelo `ov052`): registros de 0x1C bytes, nome em +0x04; faltava o Kasamino.
  - `ScoutSpCode.dat` (`ov131`): id do jogador + palavra que o jogador digita. Senhas, ficam em japonês.
- **`text.py`:** lugares novos `command.STR:deslocamento` (descrição, onde o mod a tem, com o espaço até a string
  seguinte e as regras das descrições originais: 2 linhas) e as tabelas de registros (`RECORDS`:
  `arquivo:deslocamento do campo`, a string no campo dela, a largura medida em todos os campos das tabelas do
  mesmo tipo). O `apply` agora ajusta a fonte para qualquer tabela em pares (a condição antiga só pegava a
  galeria, não os overlays nem o `gamerule`; a fonte já estava ajustada desde a 1.3).
- **Traduzido:** `gamerule.json` (10), `PracticeGame.json` (60), `premiumcondition_hurri.json` (76),
  `BinderData_O.json` (1) e 4 descrições em `command.json`. Mod na versão 1.5.

**Verificação:** `text.py check`: 3.932 linhas ok. Byte a byte, o `apply` só mudou os campos pretendidos (as
descrições terminam antes da string seguinte; os nomes ficam nos 22 bytes do campo). Testes Python: 39, todos
passando (novos: sobras e strings não usadas fora da conta, lugares das tabelas de registros). `mod.py check`:
ok. "Outras tabelas" no `survey`: 1.268 → 4 (a senha); total 35,4 % e 48,4 %. Nada disso foi visto no jogo:
falta um save num jogo-treino ou numa minipartida, e não se sabe se os nomes do mapa e das condições premium
aparecem (ficaram no checklist da fase 5).

## 2026-10-25 — Nomes de time das tabelas de registros, do inglês para o português (ainda 1.5)

- Pedido: seguir com o próximo item da fase 2 (o que acrescentei na etapa anterior: os nomes em inglês do mapa
  dos jogos-treino, do fichário e das condições premium).
- **`premiumcondition.dat`** entrou nas tabelas de registros: 200 registros de 0x3C bytes (o `_hurri` tem 0x40),
  time em +0x04. Antes eu tinha medido com 0x40, e os "nomes" pareciam cortados.
- **Regra dos nomes** (glossário do `TRADUCAO.md`): conferi no diálogo (`text.py lookup`) como cada time aparece.
  O diálogo deixa quase todos com o nome próprio (Senbayama, Epsilon, Gemini Storm, Dark Emperors) e traduz uns
  poucos (Novo Japão, Cavaleiros da Rainha, O Reino, Império, Time K, Time Garshield, Anjos Caídos, Leões do
  Deserto, Mensageiros do Céu, Exército Infernal Z, Instituto Alien). Fiquei com: katakana do inglês em inglês,
  nome japonês em romaji, os da dublagem como no diálogo, e as descrições do patch em inglês em português
  (代表 = Seleção, 選抜 = Combinado, ベンチーズ = Reservas, キャッピキャピ = Patricinhas, ○メガネ○ = Quatro Olhos). Corrigi
  erros do CyberLife no caminho ("Diamon dust", "Trus Pirates", "NAtional", "Osaka Gals Kai" num registro
  que é o Osaka Gals, "Team Zoolan" no lugar do Time Garshield, "Absolute Cero" para 絶・世路死苦 = Zetsu Yoroshiku).
- **Prêmios do mapa:** nos registros de tipo 2 (byte baixo do primeiro u16), o nome vem do `item.dat` do mod pelo
  id em +0x0A, para não divergir dos itens.
- **Largura:** não achei no `ov047` (a tela do mapa, que também lê o `PracticeGameCursor.dat`) onde o nome do
  registro seria desenhado; os campos são lidos por endereços calculados. Mantive a regra do `check` (a largura
  do nome japonês mais largo: 93 px no mapa, 90 no fichário) e abreviei o que passava ("Cav. da Rainha", "Peq.
  Gigantes", "Comb. Grupo A", "Perfect Zone P.", "Chave do laborat.", "Mensag. do Céu"). O fichário tem só 18
  bytes por nome, por isso "Exérc. Infernal Z".
- Traduzido: 162 nomes no `PracticeGame.json`, 71 no `BinderData_O.json` (69 + "Reservado" nos registros
  vazios) e 200 no novo `premiumcondition.json`. O mod continua na 1.5 (ainda não lançada).

**Verificação:** `text.py check`: 4.365 linhas ok. Comparado com o mod antes desta etapa, nenhum byte mudou fora
dos campos de nome. Testes Python: 39, todos passando. `mod.py check`: ok. O `survey` não muda (ele só conta
japonês). Não visto no jogo. Ficou de fora "ＬＥＶＥＬ－ＧＯ", que o CyberLife escreveu "Level 5": sem kana nem kanji, o
`text.py` não cria lugar para ele (no checklist).

## 2026-10-25 — Tabelas do inglês para o português, e as descrições que nunca apareceram no jogo (ainda 1.5)

- Pedido: seguir com o próximo item da fase 2 ("do inglês para o português": `sp_binder.STR`, descrições das
  técnicas, `ClearCondition.dat`, `OpenCondition.dat`, `games.STR`).
- **LEVEL-GO:** as tabelas de registros aceitam também nomes só com letras de largura cheia (antes só os com
  kana/kanji); "ＬＥＶＥＬ－ＧＯ" estava "Level 5" no mapa dos jogos-treino.
- **`games.STR` não é lido pelo jogo.** São 262 objetivos de batalha (205 "Score the first goal!"), mas nenhum
  overlay nem o ARM9 tem o caminho dele. Para saber de onde vem o objetivo da batalha, repeti a sessão `bug3`
  com o mod (quadro 35300, a batalha contra os que importunavam o Toramaru) trocando, numa cópia do mod, os
  textos do `games.STR` por "GAMES ação" e os do `gamerule.dat` por "RULE ação": aparece "RULE ação", em pares e
  com acento. Isso confirma no jogo a forma escolhida para o `gamerule.dat`. As anotações de desenvolvedor do
  `games.STR` ("…2010/4/8 j_kuramoto") passaram a contar como debug (fora da largura e do levantamento).
- **Descrições das técnicas (`command.STR`):** 343 seguem a fórmula dos cadernos e saíram iguais à primeira linha
  do caderno da mesma técnica no `item.json` (3 pela mesma regra); as 27 habilidades usam a frase da descrição
  do item; 10 que citam outra técnica viraram "Chute com Fire Tornado" etc.
- **Fichário de técnicas (`sp_binder`):** o `sp_binder.dat` (2 bytes de contagem, 378 registros de 12 bytes)
  aponta cada descrição pelo deslocamento em bytes (+10) no `sp_binder.STR`, com as strings coladas. O CyberLife
  só mudou esses deslocamentos. O `ov112` copia a descrição para 0x100 bytes e a desenha com `0x020F2184`, o
  leitor de furigana da galeria, que descarta ASCII: por isso o CyberLife escreveu tudo em largura cheia. Lugar
  novo `sp_binder.dat:registro`, em pares; o `apply` refaz o `.STR` e os deslocamentos (`put_binder`). As 378
  descrições foram escritas à mão a partir do japonês.
- **O bug da 1.2:** o `ov109`/`ov110` (telas de itens e técnicas) também chamam `0x020F2184`. Para ver no jogo,
  repeti a sessão `bug4` até o quadro 44000 (no campo), salvei um savestate e abri menu → Bag → Técnicas com
  entradas roteirizadas: a descrição do Seigi no Tekken aparecia como **"éc"**, só o acento com a letra colada
  nele. A janela de descrição usa o leitor de furigana, e as descrições em texto comum (itens e táticas desde a
  1.2, técnicas desta etapa) perdiam todo o ASCII. Com as descrições em pares, a mesma tela mostra "Vento TP 37
  1 jog. Soco 2 / Técnica de goleiro", sem pixel entre as letras.
- **Correção no `text.py`:** as descrições de `item.STR`, `command.STR` e `tacticscmd.STR` (índice em 0x0E do
  `tacticscmd.dat`, registros de 0x14) vão em pares. Em pares elas ocupam o dobro, então a que não cabe no
  lugar vai para o fim do `.STR` e os registros que apontam para ela mudam (`put_description`; o jogo lê 128
  bytes do arquivo, e o CyberLife já tinha feito o `command.STR` crescer). O lugar de uma descrição passa a ser
  o deslocamento no original (o `command.json` foi convertido) e o texto atual é lido onde o `.dat` do mod
  aponta, para que um segundo `apply` não mova de novo. A largura das descrições de técnica é a da janela das
  descrições de itens (200 px). Sete descrições de itens foram encurtadas para caber em 127 bytes.
  `item.STR` 79 → 129 KiB, `command.STR` 47 → 68 KiB, `tacticscmd.STR` 5,5 → 7,3 KiB.
- **`ClearCondition.dat`/`OpenCondition.dat`** (lidos pelo `ov104`, que também usa o leitor de furigana): 256
  registros de 0x51 bytes com o texto em +1 (80 bytes). Em pares cabem ~39 letras: "Vença com time de
  Fogo!", "Vença!\nNa Ilha Hidra!", "Ilha do Lince?\nPrecisa de um item!". Corrigi uma troca do CyberLife
  ("With only men!" para 女の子のキャラで勝て！, que pede só garotas). Lugares conforme o diálogo (Colina Oculta,
  Monte Magnitude, Ilha Hidra, Estádio Ogre).

**Verificação:** `text.py check`: 5.197 linhas ok; um segundo `apply` não muda nada. Testes Python: 41, todos
passando (novos: descrição que muda para o fim uma vez só, `sp_binder` refeito). `mod.py check`: ok. No jogo:
objetivo da batalha e descrição de técnica (acima). Não vistos: descrições de itens e táticas (a bolsa da sessão
está vazia, mas é a mesma janela e o mesmo leitor), o fichário (`ov112`) e as condições das rotas (`ov104`).
O teste deixou o savestate da pasta `build/cmake-rel/game/savestates/` (slot 1) no quadro 44000 da sessão `bug4`.

## 2026-10-25 — CyberLifePlus 1.6: imagens da galeria e o aviso de saves (`tools/image.py`)

- Pedido: seguir com a próxima etapa da tradução. Pelo checklist, o menu da galeria em inglês ("ver primeiro
  se é imagem ou texto") e o aviso de saves alterados.
- **É imagem.** Nenhuma das strings ("Gallery", "Game Video", "Choose the video…") existe como texto em
  overlays, tabelas ou scripts, nem em largura cheia ou em pares. Rodando o jogo sem janela com o save do teste
  (Continuar → botão de baixo), o log mostrou o `ov028` (que carrega `pic3d/option`) e depois o `ov037`
  (`menu_MovieView`) e o `ov025` (`password` + `pic2d/menu/pwup_bg00.pac_`). O botão "Gallery" é o
  `SFDN_B02/B03` do `pic2d/menu/MMSlot.SPF_` (no original "オプション"); o aviso, `pic2d/title/atdn_03/04.pac_`.
- **Formatos** (`tools/ntr/image.py`, documentados no cabeçalho):
  - SFP: "SFP\0", tamanho em 0x10, entradas (nome, tamanho, deslocamento / 0x20) a partir de 0x20; os dados
    num segundo bloco SFP com as entradas a partir de 0x400. pic3d separa índice (`.SPL`) e dados (`.SPD`);
    pic2d junta os dois num `.SPF_` comprimido (os dados logo depois do índice, cujo tamanho é o 0x10), menos o
    `MASTutorial.SPF_`, sem compressão.
  - PAC: contagem, (deslocamento, tamanho) de cada seção, e o fim − 0x20; seções alinhadas em 0x20. 3D (`.PAC_`,
    LZ10): textura linear de 4 bpp, paleta, e parâmetros (contagem de quadros, log2 da largura e da altura − 3,
    e (x, y, w, h) de cada quadro). 2D: paleta, mapa de células 8×8 (tile, espelhos, banco de paleta) e tiles de
    4 bpp (8 bpp com paleta de 256). O mapa não guarda a largura: `guess_width` escolhe a que tem menos
    trocas de cor nas emendas (acertou em todos os menus vistos).
  - Ida e volta (ler → gravar → ler) igual em 1.700 imagens do mod. Ficam de fora as texturas de 1, 2 e 8 bpp
    (~210, quase todas dos mapas `gmapNN`) e os pacotes de imagens com nome em hash (`pic3d/common.pkb`: 16 bytes
    por entrada, hash, deslocamento, tamanho e o cabeçalho LZ10).
- **`tools/image.py`:** `export` (PNG indexado de cada imagem, só em `build/`), `check` (com `--png` para a
  prévia) e `apply`. As edições ficam em `translations/CyberLifePlus/images.json` (arquivo → entrada → lista)
  e partem da imagem retail; o arquivo do mod só troca as entradas editadas e é refeito em ordem (o tamanho dos
  `.SPD`/`.SPF_` muda). `erase` apaga o texto (cores de tinta trocadas pelo pixel não-tinta mais perto na linha,
  linhas com a cor de uma coluna limpa, ou `under`: o pixel de outra imagem com o mesmo fundo — as duas telas do
  aviso têm o mesmo fundo com os textos em lugares diferentes, e uma limpa a outra sem estragar a bola e a
  silhueta). `text` desenha com os glifos da `FONT12` do mod (CGLP de 1 bpp, 11×12), com sombra à direita e
  abaixo ou contorno, nas cores dos rótulos originais; `frames` repete nos quadros (normal, selecionado,
  apagado). O `text.py` pula o `images.json`.
- **Traduzido do japonês** (o CyberLife tinha trocado sentidos): オプション → "Extras"; アニメーション → "Vídeos";
  ケータイ連動 → "Ligação com celular"; パスワード発行 → "Gerar senha" (era "Web Identifiant"); 劇場版イナズマイレブン連動
  → "Ligação com o filme" (era "Wifi secret code"); コレクション → "Coleção"; おたのしみ → "Surpresa"; みる/もどる →
  "Ver"/"Sair" (nos botões B de 48 px "Voltar" não cabe com sombra; nos de 96 px ficou "Voltar"); けってい →
  "Confirmar"; キャラクター A/B → "Personagem A/B"; ひでんしょ → "Caderno de técnica"; はい/いいえ → Sim/Não; o painel
  da senha, "Esta é a sua senha.", "Escolha o que você quer.", "Responda à pergunta da tela de cima!" e os
  dois avisos de dados alterados. 25 imagens em 8 arquivos. Mod na 1.6.
- **Achado:** muito mais texto em imagem do que o checklist dizia, quase tudo em inglês do CyberLife: mensagens
  de erro do menu de slots, a coleção, os menus de comunicação, os letreiros da partida (Half Time, Full Time…).
  Ficaram listados no checklist do `TRADUCAO.md`.

**Verificação:** no jogo (Linux, `build/cmake-rel`, sem janela, save do teste do Windows, mod `clp-dev`):
botão "Extras", a lista, a tela dos vídeos ("Escolha o vídeo que quer ver.", Ver, Sair), o aviso ao carregar e
a tela de gerar senha (painel, "Avançar", "Gerar a senha?" com Sim/Não, "Esta é a sua senha." e OK) aparecem
em português, sem resto do texto antigo. Não vistos: a ligação com o filme e a com celular ("???" nesse save).
Nos arquivos, só as entradas editadas mudaram (comparado com o mod do HEAD), e um segundo `apply` não muda nada.
Testes Python: 49, todos passando (novos: PAC 3D/2D ida e volta, tiles espelhados reaproveitados, largura do
mapa, SFP refeito, quadros e `erase`). `text.py check`, `image.py check` e `mod.py check`: ok.

## 2026-10-27 — CyberLifePlus 1.7: mensagens do menu de slots

- Pedido: seguir com a próxima etapa da tradução. Pelo checklist, as imagens em inglês, começando pelo menu de
  slots (`pic2d/menu/MMSlot.SPF_`).
- **O que estava em inglês.** Comparando o `export` do mod com o `--retail`, o CyberLife mudou 23 das 32
  imagens do arquivo; quase todas já estavam em português (carregando, salvando, "Deseja salvar o
  progresso?", Sim/Não, Aceitar, o card do slot, o "Sair"). Em inglês ficaram cinco: `SFDN_W02` ("Loading
  failed…"), `SFDN_W08` ("Saving failed…"), `SFDN_W09` e os avisos de save corrompido `ATDN_BG00`/`ATDN_BG01`.
- **O `W09` tinha outro sentido.** O CyberLife escreveu "You can play matches via DS wireless communications
  from chapter 2 onwards", mas o original diz セーブが失敗しました。もう一度セーブを行います。 ("a gravação falhou;
  vou gravar de novo"). Traduzi do japonês: "Falha ao salvar. / Tentando salvar de novo." O `ATDN_BG00` do
  original também diz mais que o inglês: o save do slot está corrompido e é para começar pelo 「はじめから」, que
  no mod é o botão "Novo Jogo" do título (`MTSIni.SPF_:STDN_I01`). O `ATDN_BG01` avisa que os dados
  recuperados podem ser antigos.
- **As edições** (`images.json`): nas janelas vermelhas o texto original é branco (15) sem sombra, com
  furigana cinza (13) que passa um pouco da borda de cima; `erase` com `ink: [15, 13]` a partir da coluna 23
  (o ícone da mão fica à esquerda, e no `ATDN` o ícone ocupa as linhas 7–18, por isso dois retângulos) e o
  texto em três linhas de 16 px, centrado, sem sombra como no original. Mod na 1.7.

**Verificação:** `image.py check` sem problemas e a prévia de cada imagem conferida (nada do texto antigo,
nada por cima do ícone); um segundo `apply` não muda o patch; `text.py check` (5.197 linhas), `mod.py check` e
os 49 testes Python: ok. No jogo, o menu de slots continua igual (card, "Extras", "Sair"). As mensagens novas
não foram vistas: estragar as duas cópias de um slot numa cópia do save (bytes 0x200 e 0x8200; o save tem duas
metades de 32 KiB) só faz o slot aparecer vazio, e estragar só a primeira não muda nada (o jogo usa a outra).
As de falha dependem de erro na mídia. Ficou no checklist.

**Próximo:** a coleção (`pic3d/collection`: Trailer, Artworks, Musics, as abas, Play/Stop/Back). Tem texturas
de 2 bpp (`BGMDN_I01`–`I03`) que o `image.py` ainda não lê.

## 2026-10-27 — Coleção em português (ainda 1.7)

- Pedido: seguir com a próxima etapa (a coleção, `pic3d/collection`). A etapa anterior ainda não foi
  commitada, então a coleção entra na mesma versão 1.7 do mod.
- **O que o CyberLife mudou:** 6 das 20 imagens, todas de 4 bpp. As três de 2 bpp (`BGMDN_I01`–`I03`) estão
  como no retail. Traduzi do japonês, não do inglês: プロモーション映像 → "Vídeo promocional" (era "Trailer IE3
  Spark/Bomber"), イラスト → "Ilustrações", BGM → "Músicas", バージョン1/2 → "Versão 1/2" (era "Trailer 1/2"),
  キャラクター → "Personagens", マップ → "Mapas", ひっさつわざ → "Técnicas", シークレットイラスト → "Ilustração
  secreta" (era "Artwork IE GO"), さいせい/ていし → "Tocar"/"Parar", もどる → "Sair". As abas das músicas
  (マップ/しあい/イベントBGM など) viram "Mapas", "Partidas", "Eventos" (no CyberLife, "places/action/story").
- **As edições:** os botões da lista (`CLDN_B01`/`B04`, 160×32 por quadro, 3 quadros por item: escuro, normal e
  claro) têm o fundo igual em cada linha, então o `erase` copia a coluna 33. O texto é branco com sombra 7
  (11 no quadro claro). O botão vermelho (`CLDN_B06`) tem contorno 5 e sombra 7. Para fazer isso, a mesma linha
  é desenhada duas vezes: primeiro com `outline`, depois com `shadow`. O `CLDN_B00` é idêntico ao `OPDN_B00`
  da galeria e usa as mesmas edições ("Sair"). No "Parar" do botão de 48 px, `gap: 0`. Nas abas
  (`BGMDN_BG01`, três faixas, uma para cada aba selecionada), o texto da aba selecionada é branco com
  contorno 5 e o das outras é 5 com sombra 11.
- **Teste no jogo sem janela:** o jogo só fica determinístico com `NTR_RTC` fixo (sem isso, as mesmas
  entradas caíam em telas diferentes). Com `NTR_RTC="2010-07-01 12:00:00"` e o save do teste: START no quadro
  400 (créditos do CyberLife, que esperam um botão), A no 900 (pula o vídeo; START não pula), menu do título no
  ~1000, A no 1150 e menu de slots no 1200. Salvei um savestate no quadro 1500 e, a partir dele,
  `NTR_STATE_LOAD=10` com DOWN no 60 e A no 100 abre a lista do Extras. Mas a Coleção aparece como "???"
  nesse save e não abre. Devolvi o savestate que já estava na pasta.

**Verificação:** `image.py check` sem problemas e a prévia de cada imagem conferida (as primeiras deixaram
restos nas bordas das abas e uma linha apagada debaixo do "Tocar" claro; corrigido). Um segundo `apply` não
muda os patches. `text.py check`, `mod.py check` e os 49 testes: ok. No jogo, não foi vista (bloqueada).

**Próximo:** as imagens de comunicação (`MTSWfDL`, `STSWic`, `MTSWiM`…: Match, Trade, Download…).

## 2026-10-27 — Menu "Conectar" em português (ainda 1.7)

- Pedido: mais uma etapa da tradução. Das imagens de comunicação (92 mudadas pelo CyberLife em 10 arquivos),
  peguei a que o jogador vê primeiro: o menu "Conectar" do título, `pic2d/MTSWiM.SPF_` (12 imagens).
- **Traduzido do japonês**, seguindo os termos que os overlays já usam: たいせん → "Partida", すれちがい果たし状 →
  "Desafio Passing" (os overlays dizem "Mande desafios pelo Passing"; o CyberLife tinha posto "Teamshare
  mode"), トレード → "Troca", ダウンロード → "Download", Wi-Fi せってい → "Configurar Wi-Fi", シークレット →
  "Segredo", もどる → "Sair"; Wi-Fi/ワイヤレス/チームデータ ダウンロード → "Baixar via Wi-Fi", "Baixar via DS sem fio",
  "Baixar dados de time"; 2→3スーパーリンク → "Superlink 2→3", オーガプレミアムリンク → "Link Premium Ogre";
  プレミアムスカウト/アイテム → "Scout Premium"/"Item Premium" (como no `ov089`/`ov090`). As quatro janelas: "Sem 11
  jogadores no time, não dá para jogar partidas.", "Para trocar, o time da história precisa ter 12 jogadores
  ou mais." (o original diz "na parte RPG"), "Esta função ainda não está liberada. Avance mais um pouco na
  história!" e "...não dá para usar esta função.".
- **As edições:** os botões são blocos de 32 linhas, 3 por item (normal, com borda branca e claro); cada linha
  do fundo é de uma cor só, então `erase` com `from` na primeira coluna depois da bola, sem passar do ícone do
  DS à direita. Sombra 10 (`WMD_B01`/`B02_`) ou 9 (`WMDN_B02`, `SLDN`), 12 no estado claro. O "Back" (`WMD_B00`)
  tem 36 células que o `export` arruma como 288×8; com `"width": 6` vira o botão de 48×48 com dois quadros,
  igual ao "Sair" da galeria. A mesma imagem está no `MTSSrd` e recebeu as mesmas edições. Os logotipos
  (`SLDN_T00`/`T01`) ficaram como estão (ver checklist: o T00 tem um "From C3 Corp" do CyberLife).
- **No jogo** (com `NTR_RTC` fixo): START 400, A 900, DOWN 1100 + A 1150 (Conectar), A 1550 (carregar o slot),
  A 1700 (Aceitar), A 1850 (aviso de saves) → menu "Conectar" por volta do quadro 2000. Vistos em português:
  o menu, o submenu Download e, ao escolher Superlink 2→3, a janela "Esta função ainda não está liberada".
  Ainda em inglês nessas telas: as faixas de cima ("Match", "Download from Nintendo WFC", "Superlink") e a tela
  de partida (Host, Join, Organise team…), que são do `MTSWic`/`MTSWfDL`.

**Verificação:** `image.py check` sem problemas e prévias conferidas; um segundo `apply` não muda os patches;
`text.py check`, `mod.py check` e os 49 testes: ok. O savestate da pasta foi devolvido.

**Próximo:** `MTSWic` (tela de partida e a faixa "Match") e as faixas do `MTSWfDL`.

## 2026-10-27 — Pasta `logs/` e sessões rastreáveis

Os arquivos de diagnóstico saíram da raiz do jogo e foram para `logs/`. Cada abertura do jogo agora é uma sessão
com nome de data e hora, com log e gravação próprios e um histórico de todas as sessões.

- **Layout:** `logs/launcher.log` (+ `launcher.old.log`), `logs/historico.txt`, `logs/sessoes/<sessão>.log`,
  `logs/replays/<sessão>.txt/.sav`. Ficam as 20 sessões mais recentes; o histórico nunca é apagado. Nome
  repetido (reiniciar no mesmo segundo) ganha `-2`. O `.old` do jogo deixou de existir.
- **Migração:** `logs_dir` (ntr-common, `files.cpp`), chamado pelo jogo e pelo launcher, cria a pasta e, na
  primeira vez, move para lá o `boej.log`, `boej.old.log`, `boej-replay.*` e `launcher.log` que estavam na raiz.
- **Log:** o prefixo de cada linha agora tem o quadro e a hora (`  1234 14:03:12| `). A hora só é formatada de
  novo quando o segundo muda. Linhas `[sessao]` marcam: início (versão de `sdk/version.txt` ou `dev`, mods em
  uso, save), gravação do save pelo jogo (escritas a menos de 60 quadros umas das outras contam como uma
  gravação), savestates, menu de pausa aberto e retomado, telas conhecidas, e o fim.
- **Histórico:** uma linha de início no primeiro quadro (quando o save e os mods já são conhecidos) e uma de
  fim com a duração, os quadros, o motivo (fechou a janela, saiu pelo menu, reiniciou pelo menu, falha),
  saves do jogo, savestates, segundos com queda de FPS, travamentos e a última tela. Um início sem fim
  significa que o jogo foi fechado à força. Execuções sem janela ou roteirizadas não entram no histórico.
- **Telas:** tabela overlay → nome em `cpu.cpp` (`kScreens`). Por enquanto só o ov028 (Extras); sem nome
  conhecido, a "última tela" mostra os overlays ativos. Tentei mapear título, slots e campo com a sessão sem
  janela, mas com o save de teste o jogo ficou nos créditos do CyberLife em duas de três execuções (a mesma
  entrada às vezes passa, às vezes não). Fica para depois.
- **Launcher:** botão "Abrir a pasta de logs"; as mensagens de erro apontam para `logs/launcher.log`.
- Docs: README, LEIA-ME, DESENVOLVIMENTO, MODS e o comentário do `boej.ini` padrão.

**Verificação:** duas sessões com janela (`NTR_EXIT_FRAME`) geraram dois logs, dois replays e quatro linhas no
histórico; os arquivos antigos da pasta de build foram movidos. Com 22 sessões falsas sobraram 20. Um
`NTR_REPLAY` não entrou no histórico. Com `NTR_STATE_SAVE` apareceram o marco do savestate e o resumo no fim;
o save em `saves/` aparece como caminho relativo. Builds nativo e Windows (jogo e launcher) sem avisos. O
savestate da pasta de build foi devolvido. O botão do launcher não foi testado com janela.

**Próximo:** nomes para mais telas (título, slots, campo, partida) na `kScreens`.

## 2026-10-27 — Rewind (voltar no tempo)

Segurar um atalho (R por padrão, remapeável no menu e no `boej.ini`) volta o jogo no tempo, como no mGBA.

- **Como funciona:** reaproveita os savestates (`all_state`, pilhas das fibers incluídas) e o mesmo caminho
  `poll()` → fiber principal. A cada 4 quadros o host pede uma captura em memória; segurando o atalho, cada
  quadro carrega o estado anterior e o jogo roda um quadro a partir dele (volta ~3× mais rápido do que anda).
  Sem estados sobrando, fica parado no mais antigo e avisa uma vez. O som fica mudo enquanto volta.
- **Memória:** o estado mais novo fica inteiro (~5,8 MiB); os anteriores são deltas reversos (XOR com o seguinte,
  sem os trechos de palavras zeradas). Na abertura cada delta ficou em ~100–120 KiB; teto de 256 MiB de deltas
  e `game.rewind_seconds` (padrão 30, 5–120). Captura levou ~1,1–1,5 ms.
- **Interações:** carregar um slot limpa o histórico; o primeiro passo do rewind encerra a gravação da entrada
  da sessão (como um load) e marca `[sessao] rewind` no log. Sem janela fica desligado, a não ser com
  `NTR_REWIND=primeiro-último` (quadros em que o atalho fica "segurado"), para testes.
- **Configuração:** `[game] rewind = true`, `rewind_seconds = 30`; atalho `rewind` em `[keyboard]` (R) e
  `[gamepad]` (vazio). Menu → Atalhos: liga/desliga, duração (10–120 s) e a tecla.
- Docs: README, LEIA-ME.

**Verificação:** sem janela, `NTR_REWIND=700-760` voltou da tela Mobiclip/Nintendo para o logo da Level-5 e o
jogo seguiu normalmente; `NTR_REWIND=250-400` esgotou o histórico e ficou no estado mais antigo, e depois o jogo
chegou ao menu do título; savestate salvo depois de um rewind carregou em outro processo, e o rewind depois do
load funcionou. Builds nativo e Windows sem avisos. Com janela (tecla, som, menu de Atalhos) ainda não testado.

## 2026-10-27 — CyberLifePlus 1.8: telas de comunicação

- Pedido: seguir com a próxima etapa da tradução. Pelo "Próximo" da etapa anterior: a tela de partida
  (`MTSWic`) e a de download (`MTSWfDL`). No caminho apareceram as faixas de título da tela de cima, que não
  estavam no levantamento.
- **O que o CyberLife mudou:** 20 imagens do `MTSWic` e 10 do `MTSWfDL`, todas em inglês. Algumas com sentido
  trocado: ユニフォームへんこう virou "Pitch & computer" e 対戦COMとグラウンド, "COM battle"; マスター, "Expert".
- **Traduzido do japonês**, com os termos dos overlays (つうしん → "rede", COM → "CPU"): ぼしゅうする →
  "Procurar rival" (a mensagem de cima já dizia "Procurando rival via DS sem fio"), さんかする → "Entrar",
  チームへんせい → "Montar time", チーム名とエンブレム → "Nome e emblema", ユニフォームへんこう → "Trocar uniforme",
  対戦COMとグラウンド → "CPU e campo", せっていをする → "Configurar", すぐにしあいをする → "Jogar agora",
  つうしんNのチーム(で たいせん) → "(Jogar com o) Time de rede N", チームレベル → "Nível do time", A/Bチーム → "Time
  A/B", さんか (selo) → "Joga", 自分/相手 → "Você"/"Rival", マスター → "Mestre", もどる/やめる → "Sair"/"Parar",
  キャンセル → "Cancelar", はい/いいえ → "Sim"/"Não". Nos botões pequenos "Confirmar" e "Comandos" não cabem
  (34 px depois do ícone): けってい → "OK", チェック → "Ver", コマンド → "Menu". Nos botões cinza do `MTSWfDL`,
  os mesmos nomes do menu "Conectar" (Partida, Troca, Download, Configurar Wi-Fi).
- **As faixas de cima** são o `STSWic:WMU_T00`: 16 faixas de 24 linhas, texto de uma cor só sem sombra (a de
  erro, vermelha, com o texto branco). Achei procurando "Match" (não é texto: não existe em nenhum arquivo).
- **As edições:** um gerador (no diretório temporário da sessão) montou as listas, já que são muitos botões
  com o mesmo padrão; o `images.json` continua no formato de uma edição por linha. Larguras que o `export`
  errou: `WTD_B03`/`B04` e `WMDN_B05`/`B06` (8 células), `WTD_B05` (7), `WTD_N01`/`WLDN_N02` (4),
  `WLDN_N03` (10), `WMDN_B00` (6). Onde o texto original passa por cima da bola (`WTD_B16`, `B19`), o `from`
  é a coluna depois do texto, não a de antes. Nos selos riscados (`WTD_B13`) o X fica e "Joga" vai por cima
  em `FONT8`, para o X continuar visível; os blocos claros desse arquivo ficam uma linha abaixo dos outros.
- **Imagens iguais em outros arquivos** (mesmo PNG no retail): as mesmas edições em `MTSWip`, `MPSWip`,
  `MMSWic`, `MPSWic`, `MTSWis`, `MTSSrd` (`SRD_B18`, `WMDN_W01`, `WMDN_B05`), `MPSPrd` e `MMProfd`. O
  `WMDN_B02` do `MTSWfDL` é igual ao do `MTSWiM` e reaproveita a lista dele.
- **Ficaram para depois:** os painéis de download (`WMDN_BG01`/`BG02`, com ilustração e furigana) e o aviso
  do Passing (`STSWic:SRU_W01`). No checklist.

**Verificação:** `image.py check` sem problemas (92 imagens) e a prévia de cada uma conferida (corrigidos:
linhas brancas no "CPU e campo" e no "Jogar com o time de rede", o "え" que sobrou no "Não" da janela verde,
o traço debaixo dos selos claros). Um segundo `apply` não muda os patches. `text.py check`, `mod.py check` e
os 49 testes: ok. No jogo (sem janela, `NTR_RTC` fixo, a partir da abertura): a tela de partida, Procurar
rival, Montar time, o submenu Download e as faixas "Partida" e "Baixar via Wi-Fi", em português. O
savestate gravado antes de reaplicar o mod não carregou depois (o jogo voltou para a abertura); o da pasta
foi devolvido.

**Próximo:** os painéis de download (`MTSWfDL:WMDN_BG01`/`BG02`) e o aviso do Passing (`STSWic:SRU_W01`), ou
seguir pelo `MTSSrd`.

## 2026-10-27 — Painéis de download e aviso do Passing (ainda 1.8)

- Pedido: a próxima etapa. Pelo "Próximo" anterior: os painéis de download (`MTSWfDL:WMDN_BG01`/`BG02`) e o
  aviso do Passing (`STSWic:SRU_W01`). A 1.8 ainda não foi commitada, então entram nela.
- **Os painéis são de 8 bpp**: as cores das edições são índices da paleta de 256 (o `dump` de 4 bpp
  enganava, mostrando só o nibble). Nada novo no `image.py`: `erase` por `ink` com as cores do texto, e o
  pixel mais perto que não é tinta refaz o fundo, que nesses painéis varia na horizontal (faixa verde em
  degradê, cabeçalho com o raio do "?").
- **Traduzido do japonês**, com os termos do diálogo (procurados no `pairs.json`): 人脈システム → "mapa de
  contatos", 商店街 → "bairro de lojas", スポーツショップ → "loja de esportes". `BG01`: ダウンロード / 新選手 →
  "Download" / "Novos jogadores"; 人脈システムを使って配信された選手を仲間にしよう！ → "Recrute os baixados pelo
  mapa de contatos!"; as duas caixas, "Quem vem pela Wi-Fi fica do lado de fora!" e "Quem vem pelo DS sem fio
  fica aqui!" (o furigana つうしん de cima da caixa da direita apagado à parte, sem tocar na mão). `BG02`:
  "Download" / "Itens", "Como conseguir itens de download" e "Os itens de download chegaram à loja de esportes
  no fim do bairro de lojas!". O título grande fica com a `FONT12` e contorno (o mod não tem fonte maior).
- **O aviso do Passing** (`SRU_W01`, 32 células de largura, o `export` adivinhava 64): "※No Passing, o jogo
  pode salvar sozinho. Então, durante a conexão, não desligue o DS nem tire o cartão do jogo." Três linhas de
  16 px, cor 15 sem sombra, como o original. Nenhuma das três imagens se repete em outro arquivo.

**Verificação:** `image.py check` sem problemas (95 imagens) e prévias conferidas; um segundo `apply` não muda
os patches; `text.py check`, `mod.py check` e os 49 testes: ok. No jogo (Conectar → Desafio Passing → A), o
aviso aparece em português na tela de cima. Os painéis não apareceram no submenu Download nem em "Baixar dados
de time". Vistos em inglês no caminho: o menu do Desafio Passing (`MTSSrd`: Teamshare Mode, Match, Settings,
Connect Team 1–3, Cooperative Team, Back) e a janela "Atualizar dados?" com Yes/No.

**Próximo:** o menu do Desafio Passing (`MTSSrd`) e a janela Yes/No de "Baixar dados de time".

## 2026-10-27 — Desafio Passing em português (ainda 1.8)

- Pedido: a próxima etapa. Pelo "Próximo" anterior: o menu do Desafio Passing (`MTSSrd`) e a janela Yes/No
  de "Baixar dados de time". A janela é o `SRD_W21` do próprio `MTSSrd` (a tela de "Baixar dados de time"
  usa esse arquivo, com a faixa `SRD_T21`).
- **O que o CyberLife mudou:** 25 imagens; 4 já tinham edições da etapa das telas de comunicação. Sobraram 21.
  Sentidos trocados: すれちがい果たし状 virou "Teamshare Mode", つうしんNのデータで果たし状 "Connect Team N" e
  もらったデータで果たし状 "Cooperative Team".
- **Traduzido do japonês**: 果たし状 → "desafio" (como no menu "Conectar"), つうしんNのデータで果たし状 → "Desafio com
  os dados de rede N", もらったデータで果たし状 → "Desafio com dados recebidos", プロフィールさくせい → "Criar
  perfil", プレイのきろく → "Registros", トーナメント → "Torneio", しあいをする → "Jogar", おわる → "Fim",
  ほぞん → "Salvar", ストーリーのチームで対戦 → "Jogar com o time da história", すれちがい通信をはじめます。 → "Iniciar o
  Passing?" (a janela tem Sim/Não), このチームとしあいをしますか？ → "Jogar com este time?", あなたの名前を入力してくだ
  さい。 / セーブする場所をえらんでください。 / どのチームで果たし状をだしますか？ → "Digite o seu nome." / "Escolha onde
  salvar." / "Com qual time vai mandar o desafio?". Os avisos de 11 jogadores e de nome e emblema seguem os do
  `ov004`; そのチームデータは利用できません。 → "Esses dados de time não podem ser usados.".
- **As edições:** os botões repetem os desenhos das telas de comunicação (os mesmos auxiliares do gerador). Nas
  janelas verdes, um script achou os botões pela borda (cor 11/10) e pelo contorno do texto (cor 2), e um
  auxiliar `green_btn` apaga e escreve a partir da borda. O `SRD_N31` é igual ao `WTD_N01` e reaproveita a
  lista dele; ao conferir a prévia ampliada, vi que o apagamento do "Mestre" ia só até a linha 11 e deixava as
  duas últimas linhas do texto antigo. Corrigido nos dois (e nas cópias do `MTSWip`/`MPSWip`).
- **Achados para depois:** o cartão de perfil da tela de cima (Desafio Passing → Configurar: Team level, Play
  Time, T. Name, Challenges, Friends) e as janelas de comunicação do `MTSWis`, `MTSWip`/`MPSWip` e
  `MPSWic:WC_MSG` (Congratulations..., Please wait..., Communication Error...). No checklist.

**Verificação:** `image.py check` sem problemas (116 imagens) e prévias conferidas; um segundo `apply` não muda
os patches; `text.py check`, `mod.py check` e os 49 testes: ok. No jogo (sem janela, `NTR_RTC` fixo): o menu do
Desafio Passing, os quatro desafios, a tela Configurar e a janela Sim/Não de "Baixar dados de time", em
português. Não vistos: os avisos, Registros/Torneio e as instruções do `SRD_O60`.

**Próximo:** o cartão de perfil da tela de cima e as janelas do `MTSWis`/`MTSWip`/`MPSWic`.

## 2026-10-27 — Cartão de perfil do Passing e janelas de comunicação (ainda 1.8)

- Pedido: a próxima etapa. Pelo "Próximo" anterior: o cartão de perfil da tela de cima e as janelas do
  `MTSWis`/`MTSWip`/`MPSWic`.
- **O cartão é do `SRSSru`** (tela de cima do Passing), não do `STSWic`: as janelas `WMUP_*` deste são só
  molduras. Para achar, listei as imagens que o CyberLife mudou e que ainda não têm edição (256, a lista
  completa fica para as próximas etapas).
- **Traduzido do japonês**: チームレベル → "Nível do time", プレイタイム → "Tempo de jogo", 時間/分 → "h"/"min",
  チーム名 → "Time" (o rótulo curto deixa lugar para o nome), 勝 → "V", もらった果たし状 → "Desafios recebidos",
  なかまにした選手 → "Recrutados" (as unidades 通 e 人 depois dos números foram tiradas), あたらしいチーム → "Novo
  time". As faixas do `SRU_T00` repetem as do `STSWic`. Janelas: クリアおめでとうございます！ → "Parabéns por zerar o
  jogo!", "Conecte-se com um Bomber/Spark que cumpra as condições e enfrente um time novo!", 通信しますか？ →
  "Conectar?", しばらくおまちください → "Aguarde um pouco...", 最強チームが待っている！マグニード山へ行ってみよう！
  → "O time mais forte está esperando! Vá até o Monte Magnitude!" (o nome do diálogo), ※とうじょうするのは一度だ
  けです。 → "※Ele só aparece uma vez.", 通信が切断されました → "A conexão caiu.", ほかの人の入力待ち →
  "Aguardando o rival", 通信相手からのドロータイム → "O rival está traçando jogadas" (ドロー é o traçar com a caneta
  nas partidas; o CyberLife tinha posto "Other player is in time out"), つぎへ → "Avançar".
- **As edições:** o cartão é texto branco sem sombra sobre faixas de uma cor só, apagado por `ink` em cada
  rótulo. As janelas do `MTSWis` têm os botões verdes de sempre, mas com contorno 6: o `green_btn` ganhou o
  parâmetro do contorno. O `WC_MSG` é igual nos 8 arquivos (`MPSWic`, `MPSAct`, `MPSBgn`, `MPSDrw`, `MPSFrm`,
  `MPSPIn`, `MPSPk`, `MPSPrd`) e recebeu a mesma lista. O `SRU_I01` (オーガ → "Ogre") já estava certo e ficou.

**Verificação:** `image.py check` sem problemas (143 imagens) e prévias conferidas; um segundo `apply` não muda
os patches; `text.py check`, `mod.py check` e os 49 testes: ok. No jogo, o cartão de perfil (Desafio Passing →
Configurar) em português. Ainda em inglês nele: "Eleven rivals", que é um título do jogador vindo de
`logic/rpgtitle.STR` (tabela em inglês; no checklist). As janelas de comunicação não foram vistas (precisam do
Spark/Bomber ou de outro DS).

**Próximo:** os títulos do jogador (`rpgtitle.STR`) ou as telas do `MTSPi`.

## 2026-10-27 — Títulos do jogador, `rpgtitle.STR` (ainda 1.8)

- Pedido: a próxima etapa. Pelo "Próximo" anterior: os títulos do jogador, que apareceram em inglês no cartão
  de perfil do Passing ("Eleven rivals").
- **A tabela:** `logic/rpgtitle.STR`, 40 títulos em passos de 32 bytes, lida pelo `ov000` (sempre carregado).
  O CyberLife os passou para um inglês com erros: 皇帝ペンギン virou "Penguin Process", ガチムチボディ "Body
  Continues", かれんなパッサー "Pretty pass".
- **`tools/text.py`:** `rpgtitle.STR` entrou em `TABLES` e no padrão dos lugares (`rpgtitle.STR:deslocamento`); o
  caminho genérico das tabelas `.STR` já cobre o resto (o texto fica no lugar do original, até o seguinte). As
  traduções ficam em `translations/CyberLifePlus/rpgtitle.json`. Texto comum, como o CyberLife deixou (o cartão
  o mostra assim, com acentos).
- **Traduzido do japonês**, com イレブン → "Onze" (como em "Super Onze"): ふくつのせいしん → "Espírito
  indomável", なんこうふらく → "Inexpugnável", こうていペンギン → "Pinguim-imperador", スッポンスタミナ → "Vigor de
  tartaruga", たいいくかいけい → "Atleta nato", ガチムチボディ → "Corpo sarado", キックのおに → "Demônio do chute",
  ガッツなイレブン → "Onze de garra", スピードいのち → "Vive de rapidez", ボールはともだち → "A bola é amiga",
  ライバルイレブン → "Onze rival", うわさのイレブン → "Onze badalado", ねっけつしょうねん → "Jovem esquentado",
  サッカーしょうねん → "Garoto do futebol", entre outros. O `check` limita à largura do título original mais
  largo (92 px): seis foram encurtados ("Guepardo veloz", "Drible encantador", "Onze esquentado"...).

**Verificação:** `text.py check` (5.237 linhas) sem problemas; um segundo `apply` não muda o patch, e o `apply`
só mudou o `rpgtitle.STR`; `mod.py check`, `image.py check` e os 49 testes: ok. No jogo, o cartão do Passing
mostra "Onze rival". Não sei se os títulos aparecem em outra tela (no checklist).

**Próximo:** as telas do `MTSPi` ou seguir pela lista das imagens que o CyberLife mudou e que ainda não têm
edição (256, quase todas fora da comunicação: menus do jogo, partida, título).

## 2026-10-27 — Tutorial do Superlink e do Link Premium Ogre (ainda 1.8)

- Pedido: a próxima etapa. Pelo "Próximo" anterior: as telas do `MTSPi`. São as oito páginas do tutorial das
  ligações com o IE2 (Superlink 2→3, `WPD_W00`–`W03`) e com o Spark/Bomber (Link Premium Ogre, `W04`–`W07`),
  256×192 de 8 bpp, e três botões. O CyberLife só tinha trocado o botão de cada página ("Accept", "Back"); todo
  o texto das ilustrações estava em japonês.
- **Cada página tem a sua paleta.** Para medir, exportei as páginas ampliadas com uma grade de coordenadas
  (`magick -draw`), e um script listou as cores de cada retângulo. Os papéis se repetem com outros índices
  (fundo, texto, sombra ou contorno, furigana): por exemplo, as caixas azul-claras são be/3a/9f/27 na página 1 e
  ea/02/7d/0d na página 5; o botão A é ce/c0/22 na 1 e e7/d6/50 na 4. O gerador tem um auxiliar por tipo de
  página (rótulos dos consoles, tela de título falsa, "para começar", o que a ligação traz) e só recebe as cores.
- **Traduzido do japonês**: もう一台のDSシリーズ本体 / 今この画面のDSシリーズ本体 → "Outro console DS" / "Este
  console DS"; "Prepare o Inazuma Eleven 2 (3 Spark/Bomber) no outro Nintendo DS. Quando chegar ao título...";
  イナズマイレブン2のタイトルで → "No título do Inazuma Eleven 2"; os botões da tela falsa com os nomes do menu de
  verdade (Conectar, Partida, Procurar, Entrar, Montar time, Nome/emblema); この画面まですすんだら… → "Chegando a
  esta tela..."; [さんかする]をスタート！ → "[Entrar] para começar!"; 通信が始まったら… → "Quando conectar...";
  こちらも通信を始めよう！ → "Conecte este console também!"; つうしんチーム16人 → "Time de rede (16)", com "Jogadores,
  Nível, Técnicas etc."; a explicação ("No Superlink 2→3 / No Link Premium Ogre, você recebe jogadores e itens
  especiais com base nos 16 jogadores do time de rede...") e "Monte o time de rede com os jogadores que você
  treinou e faça a ligação!"; つぎへ/はじめる/もどる/やめる → Avançar/Iniciar/Sair/Parar. Os destaques coloridos de
  選手 e アイテム no texto foram apagados com ele (o texto novo vai sem destaque).
- **Achados nas prévias:** o rótulo azul tem uma linha clara (cor b6) no meio, que é do desenho; o texto de
  baixo tem uma sombra na mesma cor, apagada só abaixo dessa linha. O furigana da caixa da página 8 era de outra
  cor que o da 4 (0d, não 22, que é a moldura). O selo もどる de 2 px da tela de título falsa ficou como está.

**Verificação:** `image.py check` sem problemas (154 imagens) e as oito páginas conferidas na prévia; um segundo
`apply` não muda os patches; `text.py check`, `mod.py check` e os 49 testes: ok. No jogo não deu para ver: no
save do teste as duas ligações estão bloqueadas.

**Próximo:** a lista das imagens que o CyberLife mudou e que ainda não têm edição (quase todas fora da
comunicação: menus do jogo, partida, título).

## 2026-10-27 — Aba Saves no launcher

- Pedido: uma aba no launcher para escolher qual save o jogo usa, com dados de cada save e a orientação de que
  os saves ficam na pasta `saves`.
- **Escolha no `boej.ini`:** chave nova `[game] save` (padrão `boej.sav`), lida em `arm7_card_init`. O
  `NTR_SAVE` continua com prioridade. Um nome com `/`, `\`, `:` ou `..` é recusado (log e volta ao `boej.sav`).
  A cópia do save antigo da pasta atual continua só para o `boej.sav`. Ficou no ini, e não num `NTR_SAVE`
  passado pelo launcher, para valer também abrindo o `boej.exe` direto e no "reiniciar" do menu de pausa.
- **Formato do save (engenharia reversa):**
  - Carga em `0x020617d8`: lê as duas metades de 32 KiB (`0x020634b0` → `CARDi_RequestStreamCommand`), confere
    `INAZUMA_ELEVEN3` em +4, decifra (`0x0205ffb0`, modo 0) 0x7F80 bytes (ou só 0x80 quando 0x80–0xFF estão
    zerados: save criado e nunca gravado) e usa a cópia mais nova pelo contador (+0x14, comparação de 8 bits).
  - **Cifra:** LCG `x*0x5D588B65+0x269EC3`. A chave (3 palavras) fica escondida em 12 posições do próprio bloco,
    sorteadas a partir da semente fixa `0xB5BDCF5A`; os bytes que estavam nessas posições vão para os 12 últimos.
    Com a chave: embaralhamento por trocas (tabela de 256 valores da 1ª palavra), XOR (2ª) e rotação de 0–7 bits
    (3ª). Os bytes 4–0x13 (o texto mágico) ficam de fora. Conferido em Python e depois em C++, nas duas cópias.
  - **Conteúdo:** fluxo de bits gravado a partir da tabela de tipos de `/data_iz/bfmt/cnvdat.bin` (versão 0x24,
    com os nomes dos campos), serializador em `0x02060b70`. Primeiro `SRecordInfo` (0x2E bytes; campos com a
    marca 0x2000, como `_dummy`, não são gravados), depois `st_data`, que começa por `SRecordHeader`: o resumo
    do card do slot (`playTime` em quadros, `chapterNo`, `Lv`, `teamMems`, `stockMems`, `money`, `username`,
    `teamname`, `titleIdx`, `winNum`, `PartyUnitNo`). Todos inteiros em bytes, então os offsets são fixos.
  - Conferido contra o card do slot no jogo (menu de slots, quadro 1300, save do teste): FoxPerks, nível 4,
    22 membros (`stockMems`), 0 h 45 min (164.380 quadros / 60), capítulo 1, time "???", 0 vitórias.
- **A aba** (`launcher/saves.cpp`, entre Mods e Atualizações): o texto sobre a pasta `saves`, "Abrir a pasta
  saves", "Novo save..." (nome de arquivo novo; o jogo começa do zero e cria o arquivo ao salvar), "Atualizar";
  a lista com um botão de rádio por save, nome do arquivo, "(em uso)", jogador, time, capítulo, nível, membros,
  tempo e vitórias, e a data de modificação. Arquivo sem a assinatura: "Não parece um save deste jogo" (não pode
  ser escolhido); save sem jogo gravado: "Vazio". A lista se refaz sozinha quando um arquivo muda. Arrastar um
  `.sav` para a janela copia para `saves/` (com " (2)" se o nome já existe) e abre a aba. Na aba Jogar, ao lado
  de "Jogar", "Save: <arquivo>" e um botão "Trocar". `IE3_LAUNCHER_TAB` agora vai de 0 a 4 (Saves = 3).
- Os nomes são Shift-JIS: convertidos com `MultiByteToWideChar(932)` no Windows e `iconv` (CP932) no Linux;
  letras e números de largura cheia viram ASCII. O launcher junta à fonte principal uma fonte japonesa do
  sistema (Yu Gothic, MS Gothic ou Meiryo; Noto CJK no Linux), carregada sob demanda, para kana e kanji.

**Verificação:** build Linux e Windows sem avisos. Pasta de teste com o save do teste, uma cópia, um arquivo
aleatório, um save "vazio" (0x80–0x7FFF zerados) e um save com nome e time em japonês (cifrado com o inverso da
rotina e conferido decifrando de novo): a aba mostra cada um certo, inclusive kana e kanji no launcher do Windows
(rodado pelo WSL). O jogo sem janela com `NTR_CONFIG` apontando `save = teste aba.sav` carregou
`saves/teste aba.sav`; com `save = ../boej.sav` recusou e usou `boej.sav`. A aba Jogar mostra o save em uso.
**Não testado:** clicar nos botões e arrastar um arquivo de verdade (só com captura automática da janela).
O `tools/release.py` (llvm-mingw, libc++) acusou um `std::to_string` ambíguo: lá o `count()` do relógio de
arquivos é `__int128`; virou `int64_t`. Com a release, atualizei a pasta de teste do Windows (de 0.1.10 para
0.1.16 com esta aba, mod CyberLifePlus 1.8), mantendo `boej.pak`, `cache/modules`, `toolchain/`, `saves/` e
`boej.ini`; `ie3-launcher.exe --prepare` compilou o `boej.exe` em 53 s, e o `--check-mods` e a aba Saves estão ok.

**Próximo:** se for útil, mostrar o título do jogador (`titleIdx`, de `rpgtitle.STR`) e os rostos do time
(`PartyUnitNo`), como o card do jogo.

## 2026-10-27 — Saves com o nome do jogador (ainda na aba Saves)

- Pedido: o `.sav` deve ter o nome do save dentro do jogo, normalizado (sem acentos nem caracteres especiais).
- **Nome:** o `username` do `SRecordHeader` (já em UTF-8): letras ASCII e números ficam, letras acentuadas perdem
  o acento, kana vira romaji Hepburn (combinações com ゃゅょ: キャ → kya, シャ → sha, ジョ → jo; っ dobra a consoante
  seguinte, ッチ → tchi; ー some), e o resto (espaço, símbolo, kanji) vira um `_` no máximo. Até 32 caracteres.
  Se não sobra nada (nome só em kanji), o arquivo fica como está.
- **Quando:** a cada vez que a lista de `saves/` muda (agora conferida a cada 1,5 s com a janela aberta, em
  qualquer aba). Só saves com jogo gravado; vazios e inválidos ficam com o nome que têm. Nome repetido ganha
  `_2`, `_3`...; um arquivo que já se chama `<nome>` ou `<nome>_<n>` (sem diferenciar maiúsculas, por causa do
  Windows) não é mexido de novo. Renomeando o save em uso, o `[game] save` do `boej.ini` acompanha.
- **Com o jogo aberto, nada é renomeado:** ele gravaria de novo no nome antigo. `game_process_running()`
  (`process.cpp`) procura um `boej.exe` (Toolhelp32 no Windows) ou `boej` (`/proc/*/comm` no Linux), aberto pelo
  launcher ou não; a renomeação fica para quando ele fechar.
- **"Novo save..."** não pede mais nome: confirma e escolhe `novo.sav` (ou `novo_2.sav`...), que ganha o nome do
  jogador depois do primeiro save no jogo.

**Verificação:** pasta de teste com o save do teste, uma cópia, saves com nomes em kana (いなずま　タロウ,
キャッチ　ひゃく, ジョー・シュート), um só em kanji (雷門), um em letras de largura cheia (Ｍａｒｋ　Ｅｖａｎｓ！), um vazio e um
inválido, e `save = japones.sav` no ini: virou `FoxPerks.sav`, `FoxPerks_2.sav`, `inazuma_tarou.sav`,
`kyatchi_hyaku.sav`, `jo_shuto.sav`, `Mark_Evans.sav`; `c.sav`, `vazio.sav` e `lixo.sav` ficaram; o ini passou a
`inazuma_tarou.sav`. Uma segunda execução não renomeou nada. No Linux, com um processo `boej` aberto, um save
novo esperou e foi renomeado (`FoxPerks_3.sav`) depois que ele fechou. Build Windows: as mesmas renomeações.
**Não testado:** a espera com o jogo aberto no Windows.

## 2026-10-27 — Nome dos saves: `<nome>-<n>.sav`

- Pedido: o nome do `.sav` sempre todo em minúsculas, tudo junto, com `-<número>`; por exemplo, o save do
  FoxPerks (o único dele) vira `foxperks-1.sav`.
- `file_name_for` agora só junta letras e números em minúsculas (espaços, símbolos e kanji somem, sem `_`), e a
  numeração começa em 1 e sempre aparece: `foxperks-1.sav`, `foxperks-2.sav`... Um arquivo que já está em
  `<nome>-<n>.sav` fica como está (o número não é refeito; apagar um save pode deixar um buraco na sequência).
  Se só as maiúsculas estão erradas (`FOXPERKS-5.sav`), vira `foxperks-5.sav`: no Windows o nome novo "já
  existe" (o sistema de arquivos não diferencia), por isso esse caso vai direto para o rename. A comparação com
  o `[game] save` também ignora maiúsculas no Windows.

**Verificação:** Linux, na pasta de teste anterior: `FoxPerks*.sav` → `foxperks-1/2/3.sav`, `FOXPERKS-9.sav` →
`foxperks-9.sav`, `inazuma_tarou` → `inazumatarou-1`, `Mark_Evans` → `markevans-1`, `jo_shuto` → `joshuto-1`,
`kyatchi_hyaku` → `kyatchihyaku-1`; o ini acompanhou; a segunda execução não mudou nada. Build Windows (pelo WSL):
o mesmo, inclusive `FOXPERKS-5.sav` → `foxperks-5.sav`, e o ini foi para `foxperks-1.sav`.

## 2026-10-27 — "Novo save" cria um slot na lista

- Pedido: o botão de novo save deve criar um slot na lista (um `.sav` temporário em `saves/`) para o jogador
  escolher, em vez de já trocar o save em uso.
- **O arquivo:** `novo-<n>.sav` (o primeiro número livre), 64 KB de `0xFF`, o mesmo conteúdo com que o runtime
  começa sem save (`g_save` em `arm7_card.cpp`) e o de um cartucho novo. Para o jogo é igual a não ter save. O
  primeiro save dentro do jogo o preenche, e então o launcher o renomeia com o nome do jogador.
- **Na lista:** um arquivo todo `0xFF` é "Save novo" (válido, dá para escolher), com a dica de marcar em Usar e
  começar um Novo Jogo. Os saves novos vêm no topo da lista, para o que acabou de ser criado aparecer. O botão
  não abre mais janela nem troca o save em uso; a mensagem diz o nome criado.

**Verificação:** a aba (build Windows) com um `novo-1.sav` em branco: aparece no topo como "Save novo" e com o
botão de usar ativo. No jogo sem janela, o mesmo arquivo e um save inexistente dão a mesma tela no quadro 1300
(o aviso de primeira execução), byte a byte. **Não testado:** o clique no botão (a criação do arquivo é a
mesma escrita do teste) e jogar até salvar num save novo.

## 2026-10-27 — "Novo save" com nome escolhido; texto da aba mais curto

- Pedido: a caixa de texto volta para o jogador dar o nome ao criar um save; os saves criados nessa tela não são
  renomeados com o nome do jogador; o texto do topo da aba fica curto (importar saves dumpados ou de outros
  emuladores, e guardar um backup).
- **"Novo save...":** abre a caixa "Nome do save" (+ `.sav`), recusa nome vazio, com `/ \ : * ? " < > | ,` ou
  de um arquivo que já existe, e "Criar" (ou Enter) grava o save em branco (64 KB de `0xFF`) com esse nome. Não
  troca o save em uso: ele aparece no topo da lista como "Save novo" para ser marcado em Usar.
- **Não renomeados:** os nomes criados assim entram em `[launcher] custom_saves` no `boej.ini` (lista separada por
  vírgula, chave nova nos padrões de `config.cpp`), e `rename_saves` pula esses arquivos (no Windows, sem
  diferenciar maiúsculas). A lista não é limpa quando um arquivo some: o jogo grava o save num arquivo
  temporário e troca, e nesse instante ele poderia parecer apagado.
- **Texto do topo:** "Você pode importar saves dumpados do cartucho ou de outros emuladores: coloque o .sav na
  pasta saves (ou arraste-o para esta janela). Guarde um backup antes, porque o jogo grava por cima."
- Teste: `IE3_LAUNCHER_NEW_SAVE=<nome>` abre a caixa já com o nome (como `IE3_LAUNCHER_TAB`).

**Verificação:** build Windows, pelo WSL: com `custom_saves = Meu Save.sav` e um `Meu Save.sav` com o jogo do
FoxPerks, ele ficou com o nome, e um `outro.sav` igual virou `foxperks-3.sav`. A caixa com "Segunda jogada" (ok),
"Meu Save" ("Já existe um save com esse nome.", Criar desligado) e "a/b" (aviso dos caracteres, Criar
desligado). O texto novo do topo conferido na captura. **Não testado:** o clique em Criar (a escrita do arquivo
é a mesma do passo anterior).

## 2026-10-27 — Aba Saves: ordem dos botões, colunas e linhas clicáveis

- Pedido: botões na ordem "Novo save" (sem reticências), "Abrir pasta de saves", "Atualizar"; colunas "Save",
  "Dados do save", "Última alteração"; linhas centralizadas na vertical, clique em qualquer lugar da linha para
  trocar o save e cursor de mãozinha no hover.
- **Linhas:** todas com a altura da mais alta (nome do arquivo e duas linhas de dados); o botão de rádio, os
  dados e a data são centralizados nela. Um `Selectable` com `SpanAllColumns | AllowOverlap` do tamanho da linha
  recebe o clique (o rádio por cima continua funcionando). O destaque próprio do `Selectable` deixava de fora o
  espaçamento da célula (uma faixa escura embaixo da linha); ficou transparente, e o destaque vem do fundo da
  linha (`TableSetBgColor`): azul discreto no save em uso, mais claro no hover. No hover de um save válido,
  `ImGuiMouseCursor_Hand` (o backend do SDL3 usa `SDL_SYSTEM_CURSOR_POINTER`); num arquivo inválido, a linha
  fica desligada e mostra o aviso.
- Os textos que falavam em "marcar em Usar" agora dizem para clicar no save (aba, mensagem de save criado e
  LEIA-ME).

**Verificação:** capturas da aba (build Windows, pelo WSL): ordem dos botões, nomes das colunas, alinhamento e o
destaque do save em uso cobrindo a linha toda. **Não testado:** o hover e o clique de verdade (a captura
automática não move o mouse).

## 2026-10-27 — Nome dos saves: o que o jogador escreve, não o do jogo

- Pedido (mudança de ideia): o `.sav` não usa mais o nome do jogador dentro do jogo; usa sempre o nome que o
  usuário der, no formato de hoje (minúsculas, só letras e números, `-<número>`). Um save importado (de fora para
  a pasta `saves`) é renomeado para o próprio nome dele nesse formato.
- **Regra única:** todo arquivo de `saves/` fica como `<nome>-<n>.sav`. O nome é sanitizado como antes
  (`file_name_for`: minúsculas, acentos tirados, kana em romaji, o resto some; se não sobra nada, `save`), e `n` é o
  primeiro número livre para esse nome. Um arquivo que já está no formato fica como está; só as maiúsculas
  erradas viram minúsculas, com o mesmo número.
  - "Novo save": o nome digitado; a caixa mostra o arquivo que vai ser criado ("Arquivo: segundajogada-1.sav") e
    desliga "Criar" quando o nome não tem letra nem número ("Use letras ou números no nome.").
  - Arrastado para a janela: copiado direto com o nome no formato (`Meu Save.sav` → `meusave-1.sav`).
  - Posto na pasta à mão (ou criado pelo jogo, como o `boej.sav` de uma instalação nova): renomeado na próxima
    passada da lista. Vale para qualquer `.sav`, mesmo inválido ou vazio. Continua não renomeando com o jogo
    aberto, e o `[game] save` acompanha.
- Saiu a renomeação pelo nome do jogador e, com ela, o `[launcher] custom_saves` (tirado dos padrões de
  `config.cpp`). Os saves que já tinham ganhado o nome do jogador (`foxperks-1.sav`...) já estão no formato e
  ficam como estão.

**Verificação:** Linux, pasta de teste: `Meu Save.sav` (em uso) → `meusave-1.sav` e o ini acompanhou;
`FOXPERKS-4.sav` → `foxperks-4.sav`; `José.sav` → `jose-1.sav`; `save_antigo (2).sav` → `saveantigo2-1.sav`;
`雷門.sav` → `save-1.sav`; `c.sav`, `lixo.sav`, `vazio.sav` → `c-1`, `lixo-1`, `vazio-1`; segunda execução sem
mudanças. Build Windows: as mesmas renomeações, e a caixa do Novo save com "Segunda Jogada!"
(`segundajogada-1.sav`), "FoxPerks" (`foxperks-4.sav`, o primeiro livre) e "!!!" (aviso, Criar desligado).
**Não testado:** arrastar um arquivo de verdade e o clique em Criar.

## 2026-10-27 — Aba Saves: os rostos do time

- Pedido: extrair do save os ícones dos personagens do time atual (os da Mochila > Amigos) e mostrá-los na
  coluna "Dados do save".
- **O time no save:** passa do cabeçalho; em `st_data` os campos são bits empacotados. O serializador
  (`0x02060b70`, modo 2 = ler) lê cada campo com a largura de bits da tabela (`cnvdat.bin`: byte alto da 4ª
  palavra; o baixo é o tamanho em memória, bit 7 = com sinal), LSB primeiro (`0x020609e4`), sem alinhar entre
  campos. Campos com a marca 0x2000 não são gravados; o tipo 3 (`*`) é uma struct anônima declarada em linha,
  que vai até uma entrada de tipo 0. Um percorredor em Python do esquema bateu com os offsets já conhecidos do
  `SRecordHeader` (`playTime` no byte 16, `username` no 28, `winNum` no 70) e com o `party_member` = `PartyUnitNo`
  do cabeçalho, lá no bit 89.867.
  - `TeamData.team_member[0].unitno_`: bit 89.483 de `st_data`, 16 × 12 bits (0 = vaga vazia). No save do teste,
    11 jogadores (= `teamMems`).
  - `UnitData.unit_save[100]`: a partir do bit 32.683, 562 bits cada; `unitNo` em +20 (12 bits) e `uniformno`
    (o número da camisa) em +507 (5 bits). O launcher ordena o time pela camisa. A tela de amigos do jogo usa
    outra ordem (a do `minnaSortType`, ao que parece); não foi replicada.
- **Os ícones:** na tela de amigos o jogo abre `/data_iz/pic3d/ih.pkh`/`ih.pkb` (visto no log, chegando ao menu
  com um savestate no campo: X abre o menu, A em "Amigos"). Esse `PackNum` tem entradas `(u32 chave, u32
  tamanho)` de 8 bytes a partir de 0x30, e o `.pkb` guarda a entrada `i` em `i * (u32 em 0x1C)` (0x260; 2377 × 0x260
  = o tamanho do arquivo). A chave é o número do jogador. Cada entrada é LZ10 de um PAC 3D: textura 32×32 de
  4 bpp, 16 cores (a 0 transparente) e os tamanhos. A área usada por todos os 2.376 ícones é x 4–28, y 7–27; o
  launcher recorta 25×23 a partir de (4, 6).
  - Os `face2d/fac` são os retratos dos diálogos (64×64, chave `unidade*100 + expressão`), não estes ícones.
- **No launcher:** `read_save` lê o time e as camisas; os ícones vêm do `boej.pak` da pasta (lidos uma vez,
  decodificados sob demanda e guardados como texturas do renderer; sem o `boej.pak`, a aba fica sem eles). Uma
  quarta linha da célula "Dados do save" mostra o time, em escala inteira (1× com a interface normal, 2× quando
  ela é ampliada). `saves_tab` passou a receber o renderer.

**Verificação:** os 11 ícones do save do teste, desenhados em Python pelas chaves, são os da tela de amigos do
jogo (captura no quadro 300 depois do savestate). Na aba: Linux (1×) e o build Windows pelo WSL (2×), em
todos os saves com jogo; os saves vazios ficam sem a linha. **Não testado:** um time com 16 jogadores.

## 2026-10-27 — Aba Saves: menos dados, nome do arquivo discreto

- Pedido: tirar dos dados do save o nome do time e o número de vitórias, e deixar o nome do arquivo mais sutil.
- A linha dos dados ficou "jogador · Capítulo N" e "Nível do time · membros · tempo de jogo" (o launcher não lê
  mais `teamname` nem `winNum`). O nome do arquivo e o "(em uso)" ficam em 85% do tamanho da fonte, o nome em
  cinza; a centralização da linha desconta a diferença de altura.

**Verificação:** captura da aba no build Windows (pelo WSL).

## 2026-10-27 — Aba Saves: relâmpago e linhas no visual do card do slot

- Pedido: no lugar do círculo azul de seleção, o quadradinho com o relâmpago do card de save do jogo; e cada
  linha com um visual que lembre o card.
- **Onde estão as peças:** no menu de slots o jogo abre `pic2d/menu/MMSlot.SPF_` e `pic2d/title/MTSIni.SPF_` (ids
  752 e 823 no log, convertidos pelo FNT). O fundo do card é `MMSlot:SFDN_BG00` (as cores: corpo 49,115,230; faixa
  do título 49,57,172; linhas e borda 16,74,172; painel do time 172,180,213 em cima e 131,148,189 embaixo). O
  relâmpago é `MMSlot:SFDN_I00`: 12 tiles de 4 bpp com mapa linear, que o exportador mostra como 96×8, mas são
  dois desenhos de 24×16 com 3×2 tiles (o azul e uma variante amarela/branca). O quadrado usa x 4–20, y 0–14.
- **No launcher:**
  - `load_icons` também lê o `MMSlot.SPF_` do `boej.pak` (SFP com LZ10; entrada `SFDN_I00.PAC`; PAC 2D: paleta,
    mapa, tiles) e monta o relâmpago (17×15). Coluna "Save": o relâmpago em 2× (ou mais, com a interface
    ampliada), aceso no save em uso, apagado (22%) nos outros e um pouco mais forte no hover.
  - `card()` desenha cada save com o `ImDrawList` nas cores do card: faixa com o nome do jogador (e o nome do
    arquivo pequeno à direita), "Nív. Equipe" / "Membros" e "Tempo de jogo … Horas … Min" com os números maiores
    e a linha escura embaixo, e "ChNN" ao lado do painel claro com os rostos do time. O save em uso tem a borda
    branca, como o slot escolhido no jogo. Save novo, vazio, de formato desconhecido ou inválido: o card com o
    título e uma mensagem (o inválido em cinza).
  - Os textos "(em uso)" e o destaque azul da linha saíram (o relâmpago e a borda branca dizem isso).

**Verificação:** capturas da aba no build Windows (pelo WSL), com save novo, o save em uso e os outros.
**Não testado:** hover e clique de verdade.

## 2026-10-27 — Ícone do Endou no boej.exe e no ie3-launcher.exe

- Pedido: usar uma arte do Endou (bandana, fundo azul) como ícone do jogo e do launcher.
- `game/icon.ico`: recorte quadrado de 600×600 (a partir de x 115, y 10) centrado no rosto, com 256, 128, 64, 48,
  32, 24 e 16 px (ImageMagick, `icon:auto-resize`). `game/icon.rc`: `1 ICON "icon.ico"` (o SDL3 usa o primeiro ícone
  do exe na janela, então a barra de tarefas pega o mesmo).
- CMake: `icon.rc` entra no `boej` e no `ie3-launcher` no Windows (o toolchain llvm-mingw já define `CMAKE_RC_COMPILER`).
- Build no PC do jogador (`launcher/prepare.cpp:build_game`): antes de ligar, o `x86_64-w64-mingw32-windres` (ao lado
  do clang++ do llvm-mingw) compila `sdk/game/icon.rc` para `obj/icon.o`, que entra no `objects.rsp`. Se falhar, só
  loga e o jogo sai sem ícone. `tools/release.py` copia `icon.rc` e `icon.ico` para `sdk/game/`.

**Verificação:** cross-build (llvm-mingw) do launcher e do jogo, com `llvm-readobj --coff-resources` mostrando ICON e
GROUP_ICON nos dois; o passo do launcher simulado com o windres local, ligando um exe de teste com o `icon.o`.
**Não testado:** o build pelo launcher no Windows de verdade e a aparência no Explorer/barra de tarefas.

## 2026-10-27 — Preparação para abrir o repositório: licença, README em inglês e revisão da documentação

- Pedido: revisar os `.md` e os arquivos em geral antes de deixar o repositório público, atualizar tabelas e
  textos e pôr no README o logo de `docs/assets/`, no estilo do IsaacRecomp e do naruto-rise-recomp.
- **Licença:** `LICENSE` com a MIT (escolha do usuário) para o código. Os READMEs deixam claro que a tradução em
  `mods/CyberLifePlus/` e `translations/` (base do CyberLife) e a arte do jogo (logo, ícone) ficam fora dela. O
  `tools/release.py` põe a licença em `licenses/ie3ogre-recomp.txt`; o `LEIA-ME.txt` da release ganhou o endereço do
  repositório e a licença, e o `TERCEIROS.txt` aponta para ela.
- **READMEs:** o README antigo virou `README.pt-BR.md` e o `README.md` agora é em inglês, os dois com o mesmo
  conteúdo e um link para o outro no topo: logo, badges (release, Windows, Linux só compilando, "requer o seu
  cartucho", MIT), atalhos, avisos (pré-alfa, jogo não incluído, uso de IA), tabela "no DS × neste port",
  funcionalidades (com a aba Saves, menu de pausa, logs de sessão e a release de Linux ainda por fazer), tabela das
  abas do launcher, como relatar problemas, tabela da documentação, contribuição, créditos e licença.
- **Revisão:** sem caminhos pessoais nem e-mails nos arquivos (fora do diário) e sem dados do jogo no histórico (os
  maiores blobs são os `.bps` do CyberLifePlus). `.tool-versions` (nodejs, sem uso no projeto) removido.
  `DESENVOLVIMENTO.md`: links para os dois READMEs e o `TRADUCAO.md`, `game/icon.*`, `docs/assets/` e o CI na tabela
  da estrutura. `TRADUCAO.md`: o `survey` da v1.8 dá os mesmos 35,4 % / 48,4 % da v1.5 (as v1.6–v1.8 traduziram
  imagens, fora da conta); a coluna virou "v1.5–v1.8", com a nota.

**Verificação:** links relativos de todos os `.md` conferidos por script; testes de `tools/tests` passando (49).
**Não testado:** o `tools/release.py` inteiro com a cópia da licença (fica para o CI ou a próxima release).

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada da 0.1.16 para uma release 0.1.17
gerada deste código (`tools/release.py`, com o ícone e a licença). Troquei o launcher, o `SDL3.dll`, o `sdk/`,
`licenses/`, `LEIA-ME.txt` e `TERCEIROS.txt`; mantive `boej.ini`, `boej.pak`, `cache/`, `toolchain/`, `saves/`, `logs/`
e `mods/` (o `mod-CyberLifePlus-1.8.zip` de lá é idêntico ao novo, mesmo SHA-256). O `ie3-launcher.exe --prepare`
recompilou o jogo no Windows (185 arquivos em 55 s, 63 s no total; `build.stamp` 0.1.17). O `windres.exe` do
llvm-mingw baixado existe e funcionou: o `boej.exe` feito no Windows e o launcher têm os recursos ICON e GROUP_ICON.

## 2026-10-27 — Launcher em inglês por padrão, com opção de português

- Pedido: o launcher em inglês por padrão, com uma opção de idioma que deixa tudo em português, como era.
- **Como:** `ntr-common` ganhou o idioma da interface (`ntr::Language`, `set_language`, `language()` e
  `L("English", "Português")`, que devolve o texto do idioma atual) e o `boej.ini` a seção `[ui]` com
  `language = en` (ou `pt`). Os textos ficam lado a lado no código; o português é exatamente o de antes. Um
  `boej.ini` antigo, sem a chave, abre em inglês. "Restaurar o padrão" não mexe no idioma.
- **Onde vale:** todo o launcher (abas, botões, mensagens dos passos de preparação, erros, atualizações, mods,
  saves, os filtros das caixas de abrir arquivo e o `mod.ini` do "Criar de um dump modificado"), o painel de
  configurações e o menu de pausa (o mesmo código, `runtime/ui/ui.cpp`), os avisos na tela do jogo (savestates,
  slot, rewind) e as mensagens de erro que o launcher mostra vindas do `ntr-common` (dump desconhecido, zip e BPS)
  e do `boej --check-mods` (que agora lê o idioma do `boej.ini` antes de tudo). As datas seguem o idioma
  (`2026-10-27 22:09` / `27/10/2026 22:09`). Os logs continuam como estavam.
- **Onde se troca:** um seletor "Language / Idioma" no canto da aba Play/Jogar (os dois nomes, para quem não lê o
  idioma atual achar) e uma linha "Language (Idioma)" em Configurações → Launcher. A troca vale na hora. O jogo lê
  o idioma ao abrir.
- IDs do ImGui que dependiam do texto (abas, popups, cabeçalho "Detalhes") ganharam `###id` fixo, para a troca de
  idioma não fechar nada nem perder o estado.
- **Docs:** `README.txt` (inglês) na release ao lado do `LEIA-ME.txt`, que ganhou a seção IDIOMA; READMEs com os
  nomes das abas em inglês e o aviso de como pôr em português; `[ui]` na tabela de configurações do
  `DESENVOLVIMENTO.md`.

**Verificação:** build nativo e cross-build Windows (launcher e jogo) sem avisos; testes de `tools/tests` (49).
Capturas do launcher Windows numa pasta temporária, com as cinco abas em inglês e em português, e o seletor de
idioma nos dois.
**Não testado:** o menu de pausa e os avisos dentro do jogo (só compilados), e a troca pelo seletor com clique de
verdade (as capturas usam o `boej.ini`).

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.17 gerada deste
código, com o idioma do launcher e o `README.txt`. Troquei o launcher, o `SDL3.dll`, o `sdk/`, `licenses/` e os três
`.txt`; o resto ficou (o mod 1.8 de lá é idêntico ao novo). Como a versão não mudou e o código do jogo mudou (menu de
pausa e avisos), apaguei o `cache/build.stamp` para forçar a recompilação: `--prepare` refez o `boej.exe` em 48 s, já
com as mensagens em inglês. O `boej.ini` de lá não tem `[ui]`, então o launcher abre em inglês.

## 2026-10-29 — Menus do time: Amigos, Equipamento e Formação (mod 1.9)

- Pedido: a próxima etapa da tradução. Pelo "Próximo" de 2026-10-27: a lista das imagens que o CyberLife mudou e
  que ainda não têm edição nossa.
- **Levantamento:** `export` do mod e do `--retail` inteiros (`build/images-diff/`) e comparação dos PNGs: 597
  imagens diferem sem edição nossa (o checklist dizia ~90). Quase todas em `pic3d` (loja, troca, torneio,
  técnicas, treino, scout, uniforme, fichário…) e nas telas da partida e menus de `pic2d`. Escolhi os três
  menus do time, que se abrem o tempo todo e são o item "Kick/Guard" do checklist: `pic3d/menu_minna`,
  `menu_equip` e `menu_hensei` (30 imagens).
- **Gerador** (no scratchpad, como os das etapas anteriores): cada "vaga" diz o retângulo do texto antigo, a
  coluna limpa e o texto novo; ele acha em cada quadro as cores do texto (a mais "de borda" é o contorno, e se
  o corpo tem contorno à esquerda/acima é `outline`, senão `shadow`), escolhe `from` quando a linha é lisa e
  `ink` quando há desenho atrás (os quadros escuros têm a bola em 9/8 atrás do texto: com `from` ela some), e
  escreve no `images.json` no formato atual. Para achar onde está o texto, a diferença retail × CyberLife de
  cada quadro dá os retângulos.
- **Traduções** (do japonês; termos do diálogo e do glossário): なかま → Amigos (o diálogo já manda o jogador
  ao menu "Amigos"), じょうほう → Dados, せいれつ → Ordem, a lista de ordenação com os status do glossário
  (Nome, Apelido, Nível, Chute, Físico, Controle, Defesa, Velocidade, Resistência, Coragem), いれかえ → Trocar,
  けってい → OK, コマンド → Menu, おわる/もどる/やめる → Fim/Sair/Parar, ゼッケンナンバー → Número da camisa,
  そうび → Equipamento, へんこう → Mudar, チェンジ → Trocar, シューズ/アクセサリ/グローブ → Chuteira/Acessório/Luvas
  (as abas de 48 px com a `FONT8`), ページ → pág, チーム → Time, チームへんせい → Montar time, ストーリー/つうしん →
  História/Rede, コピー → Copiar, ひらく → Abrir (o CyberLife tinha "Open"; a leitura do botão não ficou clara
  nos pixels). "Mudar", "Trocar" (X), "Copiar" e o "Amigos" do botão B usam `gap: 0` para caber.
- **No jogo** (save `foxperks-1`, savestate no menu de campo, depois devolvido): a tela dos Amigos mostra a faixa
  Amigos, X Dados, Trocar, Menu, Fim, OK e Sair; ordenando, a faixa "Ordem / Nome" e "B Amigos", que volta à
  ordem do time (o CyberLife tinha posto "Unsort"). Achados em inglês que são texto, não imagem: o submenu da
  Formação (Story, Battle, Time 1–3), o menu Y dos Amigos (Sort by, Bib number, Dismiss, Equip, Special
  moves, Items) e a lista dele (Name, Nickname, Level, Ability), e a janela "power ofEndo is ok.". O perfil do
  Kageto aparece com "??" (o `unitbase.STR`, fase 4). Tudo no checklist.

**Verificação:** `image.py check` sem problemas (184 imagens), prévias conferidas; `mod.py check`, `text.py check`
e os 49 testes: ok. `survey`: 35,4 % / 48,4 %, como antes (imagens ficam fora da conta).
**Não testado no jogo:** Equipamento, as telas da Formação, Copiar/Abrir e as janelas Sim/Não e "Número da camisa".

**Próximo:** os menus em texto achados agora (submenu da Formação, menu Y dos Amigos) ou seguir pelas imagens,
começando pela loja (`pic3d/shop`) e pelo menu de técnicas (`menu_special_comand`).

## 2026-10-29 — Menus em texto do time e do campo (mod 1.10)

- Pedido: a próxima tarefa do mod. Pelo "Próximo" anterior: os menus em texto achados na v1.9.
- **Onde estão:** nos overlays, como strings que o CyberLife escreveu em inglês (o `survey` as conta como
  traduzidas). `extract --only ov --redo` lista 337 assim. O menu de campo e seus submenus ficam no `ov000`, e o
  menu Y e a ordenação dos Amigos no `ov044`.
- **Listas do `ov000`:** o código passa ao desenhista de menu (`0x020CEA64`, por `fn_ov000_020d0ae4`) o endereço
  da primeira string e a quantidade (5 para o submenu da Formação), e o jogo acha as outras depois de cada NUL.
  Só a primeira tem ponteiro; o CyberLife reescreveu as listas com outros comprimentos, e elas funcionam no
  jogo. O `text.py` passou a ver essas listas (`overlay_lists`, só nos `MENU_OVERLAYS`): cada string tem o seu
  lugar (o deslocamento no original), o espaço é o da lista toda, o `check` confere o total e o `apply`
  reescreve a lista em sequência. Limitei aos overlays de menu porque, nos outros, depois de uma string com
  ponteiro vêm caminhos de arquivo e formatos (`/data_iz/...`, `%3d%`) que não podem sair do lugar. A lista
  da じょうほう termina em "ＦＦＩ", que não é japonês: a lista anda até o próximo ponteiro, não até o fim do
  japonês. Teste novo em `test_text.py`.
- **Texto comum ou em pares:** onde o CyberLife escreveu em meia largura ("Sort by"), o desenho é de texto
  comum; onde escreveu em largura cheia ("ｐｏｗｅｒ　ｏｆ"), é o leitor de furigana (pares). Os rótulos entraram
  em `PLAIN_LABELS` (e o `ov000` inteiro em `MENU_OVERLAYS`); os do menu Y e da ordenação dos Amigos dividem a
  largura do mais largo do menu (`MENUS`, 72 px de ニックネーム/コントロール). As mensagens ficaram em pares,
  inclusive a "Do you want to dismiss %s ?", que o CyberLife escreveu em meia largura.
- **Traduções** (110 strings, do japonês, termos do glossário): もちもの → Mochila, せんじゅつ → Formação,
  ならびかえ → Ordenar, みんな → Todos, そうび → Equipar, ひっさつわざ → Técnicas, バトル → Batalha, つうしん１ → Rede
  1, へんせい → Escalação (no título do submenu, "Time": 48 px), 選手/技バインダー → Fichário/Fichário técn.,
  ケータイ → Celular, つうしん成績 → Resultados, きろく → Recordes, せってい → Opções ("Configurar" passa de 48 px),
  称号 → "Tít." (a aba tem 24 px: "Título" apareceu cortado no jogo), ねっけつ/ゆうじょう → Garra/Amizade,
  ゼッケン → Camisa, わかれる → Dispensar, のうりょく → Atributos; na partida まもれ → Defesa (ao lado do "Ataque"
  da v1.4), がんばれ → Vamos!, キーマン → Craque, 必殺タクティクス → Táticas; すてる → Largar, わざをおぼえる →
  Aprender, おまかせ → Auto. "今は%sの力がパーティに必要だ。" → "Precisamos\nde %s!". As mensagens em pares gastam
  2 bytes por letra, então várias foram encurtadas para caber.
- Ficaram para depois os outros ~250 textos em inglês dos overlays (scout, baús, torneio, recordes, treinos),
  listados no checklist; os nomes de status do `ov064` entram por `%s` numa mensagem em pares, e é preciso ver no
  jogo como o CyberLife os mostra antes de mudar.
- **No jogo** (savestate no campo, depois devolvido o original): menu de campo (Menu, Amigos, Mochila, Formação,
  Dados, Sistema, Salvar), submenu da Formação (História, Batalha, Rede 1–3), cartão da tela de cima (Nível do
  time, Amigos, Tít., Garra, Amizade), menu Y dos Amigos (Ordenar, Camisa, Dispensar, Equipar, Técnicas,
  Itens), ordenação (Nome, Apelido, Nível, Atributos) e a lista de atributos (Chute… Coragem), e a janela
  "Precisamos de Endo!" ao apertar A num jogador. "Dispensar" está apagado nesse save. Visto também: as
  imagens do status (tela de cima, do CyberLife) dizem "Corpo" para ボディ; anotado no checklist.

**Verificação:** `text.py check` (5.347 ok) e `apply` duas vezes (a segunda não muda nada); `mod.py check` ok;
`image.py check` sem problemas; 50 testes ok; `survey`: 35,4 % / 48,4 % (o inglês já contava como traduzido).
**Não testado no jogo:** os comandos da partida (`ov057`), a mochila (`ov059`), o aprender técnicas (`ov063`), o
"Tirar equip." (`ov056`) e as outras janelas.

**Próximo:** os outros textos em inglês dos overlays (começando pelo scout e mapa de contatos, `ov108`/`ov051`,
e pelas mensagens dos baús do `ov131`) ou as imagens da loja (`pic3d/shop`) e do menu de técnicas.

**Commits** (com a confirmação do usuário): a 1.9 e a 1.10 em commits separados ("CyberLifePlus 1.9…" e
"CyberLifePlus 1.10…"; os documentos da 1.9 montados no índice sem as partes da 1.10), depois a versão 0.1.19 com
a tag `v0.1.19` e o push para a main.

## 2026-10-29 — Conquistas locais, por save

Pedido: conquistas totalmente separadas do RetroAchievements, sem nada online, com um arquivo JSON por save
(status, data/hora e ícone). Decisões: conferir no save do jogo agora (a RAM ao vivo não está mapeada) e deixar
a estrutura pronta para uma fonte "ao vivo" depois; ícones em PNG nossos; aviso no jogo, página no menu de pausa
e aba no launcher. A lista de conquistas é proposta e só entra com aprovação: por ora há **uma** de exemplo
(`first_save`, "Pontapé inicial").

- **Leitura do save compartilhada** (`ntr/savedata.h`, `runtime/src/savedata.cpp`, em `ntr-common`): a
  decriptação e o resumo que estavam em `launcher/saves.cpp` passaram para cá; a aba Saves usa o módulo novo. Novo
  campo `units` (números de `UnitData.unit_save[]` diferentes de 0): nos dois saves de teste dá 22, igual a
  `members` (foxperks: cap. 1, nível 5, 0,8 h; runmelonds: cap. 11, nível 45, 22,9 h).
- **JSON** (`ntr/json.h`): leitor/escritor pequeno, sem biblioteca nova (o SDK do release não precisa de nada a
  mais). Objetos mantêm a ordem das chaves.
- **Núcleo** (`ntr/achievements.h`): definições em `achievements/achievements.json`, condições (`saved`,
  `chapter`, `level`, `members`, `play_hours`, `has_unit`, `all`/`any`), estado em
  `saves/<save>.achievements.json` gravado com arquivo temporário + rename. Desbloqueada não volta atrás;
  desbloqueadas que sumiram das definições ficam no arquivo. Data em ISO 8601 com fuso, pela hora real do PC (não
  pelo relógio do DS).
- **No jogo** (`runtime/src/achievements_game.cpp`): confere ao abrir e depois de cada save, quando as escritas
  no EEPROM param por 30 quadros (um save são várias escritas); no fechar/reiniciar, confere o que estava
  pendente. Aviso com ImGui por cima do jogo sem desligar a apresentação lógica (`ui::begin_overlay_frame`: escala
  1/fit, texto nítido em pixels da janela), 4,5 s com entrada e saída deslizando, `[ui] achievement_popups`.
  Menu de pausa: `SettingsOptions` aceita várias páginas extras (Savestates e Conquistas). PNG por
  `SDL_LoadPNG` (SDL 3.4).
- **Launcher**: aba Conquistas (save em uso primeiro, seletor dos outros, "Conferir este save" quando o jogo
  está fechado); a aba Saves renomeia o `.achievements.json` junto com o `.sav`. `tools/build.py` e
  `tools/release.py` levam a pasta `achievements/`.
- `NTR_WINDOW_SHOT=quadro:caminho`: captura da janela inteira (com o aviso), para conferir sem tela.

**Verificação:** jogo e launcher compilam sem avisos. Núcleo testado à parte nos dois saves (condições,
definição inválida descartada com log, segunda avaliação sem mudar a data). Sem janela, com cópia do save
foxperks: `first_save` desbloqueada no boot e o JSON gravado. Save em branco: nada desbloqueado. Com
`NTR_WINDOW_SHOT`: aviso no canto superior direito com ícone. Aba do launcher capturada com
`IE3_LAUNCHER_SHOT` (ícone, acentos, data). **Não testado:** o desbloqueio depois de um save feito
jogando (chegar a um ponto de salvar por roteiro não deu certo) e a página do menu de pausa na tela (usa a mesma
lista da aba do launcher).

**Próximo:** aprovar a lista de conquistas; testar salvando no jogo; depois, fontes ao vivo (RAM/hooks).

## 2026-10-29 — A lista de conquistas

Aprovada pelo usuário: as sugeridas, sem as de tempo de jogo; nas de recrutar, o capitão de cada time
enfrentado (se der para recrutar) e uma "All Stars" com os capitães das principais seleções.

- **Capítulos:** `EVENTINFO.TXT` lista os inícios de capítulo `eve31010000`–`eve31110000`: 11 capítulos. Ficaram
  "Capítulo 2" a "Capítulo 11". "Zerou a história" ficou de fora: o save tem só o número do capítulo, e não
  achei um sinal de fim de jogo (o save do runmelonds está no 11).
- **Números dos jogadores:** `unitbase.dat` tem 2.582 registros de 0x68 bytes, mas o número da unidade é o u16 em
  +0x4E (vai até 3946; os do mundial passam de 3000). `team.pkb`: 557 times de 0x160 bytes, nome em +0x00,
  **capitão em +0x2E** (confere: Endou, Kidou, Saginuma, Choi Chang Soo, Edgar, Mark Kruger, Fideo, Rococo,
  Baddap), 16 jogadores de 8 bytes a partir de +0x40 (u16 unidade, …).
- **Times enfrentados:** pelos textos das partidas (`mcht`, 3401xxxx): seleção (A × B, os nossos), Big Waves,
  Desert Lion, Neo Japan, Fire Dragon, Knights of Queen, Team K (disfarçado de Orpheus), The Empire, Unicorn,
  Orpheus, Team Garshield, The Kingdom, Little Gigant, Tenkuu no Shito, Makai Gundan Z, Dark Angel (capitão
  Desta, o mesmo do Makai Gundan Z: uma conquista só) e The Ogre. Há ainda revanches (Kingdom, Orpheus com Hide
  Nakata) que não entraram.
- **Recrutáveis:** os 15 capitães têm rosto na lista de amigos (`ih.pkh`, que só tem quem pode entrar no time;
  2.347 dos 2.428 jogadores com nome). `usearch.dat`/`unitno.dat` listam todos, então não ajudam. No save
  runmelonds há Demonio Strada (3110), capitão do Team K: esse é recrutável de fato. Os outros não confirmei no
  jogo.
- 36 conquistas em `achievements/achievements.json`; os capitães de Team K, Garshield, Tenkuu, Makai e Ogre
  ficam ocultos ("???"). Ícones por `tools/achievement_icons.py` (ImageMagick, Liberation Sans Bold): livro e
  número (capítulos), estrela (nível), cabeças (amigos), "C" de capitão com a sigla do time, três estrelas (All
  Stars).

**Verificação:** núcleo nos dois saves: foxperks (cap. 1) → primeiro save e 16 amigos; runmelonds (cap. 11,
nível 45) → capítulos 2–11, níveis 10 e 25, 16 amigos e capitão do Team K. Aba do launcher capturada com a lista.

## 2026-10-29 — README: as funcionalidades do port à vista

- As conquistas entraram no README (inglês e português): na frase do topo, numa linha própria da tabela, na aba
  do launcher, no atalho do menu de pausa e na pasta `saves/`.
- Reorganização: "Sobre" + "Funcionalidades" viraram **"O que o port acrescenta"**, logo depois dos avisos, uma
  tabela "No DS / Neste port" por área (gráficos, progresso, conquistas, velocidade, controles, interface,
  conteúdo, relatar problemas), com link no menu do topo. A explicação técnica e a lista de progresso (o que já
  funciona e o que falta, agora com "conquistas pelo estado ao vivo") desceram para **"Como funciona"**, antes
  de "Compilando".
- Depois, a pedido: saiu a linha em negrito com a lista de recursos no topo (a tabela logo abaixo já diz o mesmo),
  e os selos ficaram planos e cinza (`flat-square`, `labelColor=30363d`, `color=57606a`), três em vez de cinco:
  release, plataforma (Windows x64 · Linux compilando, num selo só) e licença. O "requer o seu cartucho" saiu: o
  aviso IMPORTANT já diz isso. Conferido baixando os selos do shields.io e vendo em fundo claro e escuro.

## 2026-10-29 — Sem os capitães do Big Waves e do Desert Lion

- O usuário tinha trocado à mão os ícones `captain_big_waves.png` e `captain_desert_lion.png`; antes do commit da
  0.1.20 eu os vi "faltando" e rodei `tools/achievement_icons.py`, que redesenhou **todos** os ícones por cima. A
  pedido, as duas conquistas e os dois ícones saíram (pouco relevantes); o All Stars passou a pedir os capitães
  das sete seleções do torneio mundial (Fire Dragon, Knights of Queen, The Empire, Unicorn, Orpheus, The Kingdom,
  Little Gigant). 34 conquistas.
- `tools/achievement_icons.py` agora só desenha os ícones que faltam; `--force` redesenha todos. Conferido: rodar
  sem `--force` não muda nenhum arquivo.

**Verificação:** núcleo com as 34 definições nos dois saves de teste.
- Depois, o usuário colocou os retratos dos 13 capitães nos `captain_*.png` (64×64, RGBA de 8 bits): saíram do
  gerador, que agora só desenha capítulos, nível, amigos e All Stars. O aviso legal do README passa a citar os
  retratos como arte da LEVEL-5, como o logo e o ícone do Endou.

## 2026-10-29 — Launcher minimalista, com a identidade do jogo

- **Sem abas:** a tela inicial segue o launcher do Goemon64Recomp. No alto ficam "RECOMPILED" em amarelo,
  "Inazuma Eleven **3**" grande (o 3 em magenta, como no logo) e o subtítulo. Embaixo à esquerda, um menu de
  itens grandes: a ação principal (Jogar, Escolher o dump ou Preparar o jogo, conforme `readiness()`, com o
  save em uso ao lado), Saves, Conquistas, Mods, Configurações, Atualizações ("versão nova!" em magenta) e Sair.
  No hover ou foco do teclado/controle, o item ganha um marcador amarelo, uma barra amarela e um brilho azul que
  some para a direita. O rodapé tem a versão, links pequenos (Pasta do jogo, Logs, Recompilar) e o idioma. O
  texto sobre o dump e o progresso da preparação ficam entre o título e o menu.
- **Fundo:** um raio e faixas diagonais (azul do card, amarelo, um fio magenta) desenhados em código, bem
  apagados, deslizando da direita ao abrir. Nada vem do jogo.
- **Páginas:** cada item abre a página com "< Voltar" (também Esc ou B do controle), o título em negrito e uma
  linha azul que começa em amarelo. O conteúdo das páginas não mudou. `IE3_LAUNCHER_TAB` mantém a numeração
  (0 = tela inicial … 5 = Conquistas).
- **Tema (ntr-ui, vale também no menu de pausa):** a paleta sai do card dos saves e do logo e fica em
  `ntr/ui.h` (`kBackground`, `kPrimary*`, `kHighlight`, `kMagenta`, `kSuccess`, `kError`). Cabeçalho e bordas
  das tabelas no índigo da faixa do card.
- **Fonte:** Rubik Regular e Bold (SIL OFL 1.1), embutida em `runtime/ui/fonts_embedded.h`, gerado por
  `tools/embed_font.py` a partir de `runtime/ui/fonts/`. São instâncias estáticas (400/700) da fonte variável
  do googlefonts/rubik, só com o alfabeto latino (57 KB cada). O header vai versionado porque o jogo compila o
  `sdk/ui/` no PC do jogador. A Chiaro do Goemon ficou de fora: não tem licença de redistribuição. O que falta
  na Rubik (o "→", por exemplo) vem de uma fonte do sistema mesclada nas duas; a fonte japonesa dos saves
  também é mesclada nas duas. A licença está em `TERCEIROS.txt`, e `release.py` copia o OFL para
  `licenses/rubik.txt`.
- Os textos que falavam em "aba" (launcher, READMEs, LEIA-ME/README.txt, MODS.md, DESENVOLVIMENTO.md) passaram
  a falar em página ou tela inicial.

**Verificação:** launcher e jogo compilam sem avisos, no Linux e no cruzado para Windows. Testes Python: 50 OK.
Capturas com `IE3_LAUNCHER_SHOT` em pastas de teste nos estados "precisa do dump" e "pronto", em inglês e em
português, mais as cinco páginas. O hover foi conferido com um gancho temporário, já removido. O menu de pausa
foi capturado com outro gancho temporário (abre no quadro 300 e salva a janela), também removido, rodando com
`SDL_VIDEO_DRIVER=offscreen`, porque no modo headless não há renderer. **Não testado:** a release completa
(`release.py`) e a compilação do jogo pelo SDK (`--prepare`); o header novo vai para `sdk/ui/` pelo mesmo
`copy_tree` dos outros `.h`.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada da 0.1.17 para uma release 0.1.21
gerada deste código (`tools/release.py` completo, que agora leva `sdk/ui/fonts_embedded.h` e `licenses/rubik.txt`).
Troquei o launcher, o `SDL3.dll`, o `sdk/` (o antigo apagado inteiro), `licenses/` e os três `.txt`, e acrescentei
`achievements/`, que faltava. Mantive `boej.ini`, `boej.pak`, `cache/`, `toolchain/`, `saves/`, `logs/` e `mods/`.
O mod passou de CyberLifePlus 1.8 para 1.10 com `ie3-launcher.exe --install-mod`: o antigo foi trocado e o novo
continua ligado no `boej.ini`. O `--prepare` recompilou o jogo no Windows (189 arquivos em 52 s, 60 s no total,
`build.stamp` 0.1.21). O `boej.exe --check-mods` aceita o mod 1.10. A tela inicial foi capturada no Windows
(escala de 150%, Rubik e versão 0.1.21).

## 2026-10-29 — Roadmap de gráficos: GPU, AA e upscalers

- **`docs/GRAFICOS.md`** (novo): plano para o jogador poder trocar o 3D por software por um renderizador na GPU
  e, em cima dele, AA melhor, TAA, FSR e DLSS. Nada implementado ainda. Começa pelo estado atual (rasterizador
  em bandas de `gpu3d.cpp`, `g_native` de 256×192 para o jogo e a captura, composição 2D na CPU, apresentação
  pelo SDL_Renderer) e pelos princípios: o software segue padrão e referência, o jogo não percebe o backend,
  tudo opcional com fallback.
- **Fases:** 0, apresentação pela SDL_GPU (Vulkan/D3D12/Metal) com uma interface `Presenter`; 1, FXAA/SMAA e
  FSR 1 sobre a imagem do software, com a máscara do 3D para não borrar o HUD; 2, rasterização na GPU (tabela
  de cada recurso do DS, 3D nativo de volta por leitura assíncrona, composição 2D + 3D na GPU); 3, MSAA, SSAA e
  contorno proporcional à escala; 4, jitter, vetores de movimento (o DS não identifica polígonos entre quadros:
  reprojeção da câmera, depois casamento de polígonos), TAA próprio, FSR 2/3, DLSS e XeSS. Frame generation
  fica de fora (lógica presa em 60 Hz).
- **Formato de checklist:** o documento inteiro é uma lista de itens por fase (os que já existem marcados), com
  as chaves previstas de `[video]` dentro de cada fase, o critério de pronto como item e as decisões em aberto
  (SDL_GPU sem acesso ao device nativo, licença do DLSS, SDKs opcionais, dois renderizadores, testes sem janela,
  WSL2) também como checklist.
- Links: item novo no roadmap do `README.md` e do `README.pt-BR.md`, e uma frase na linha `[video]` do
  `DESENVOLVIMENTO.md`.

## 2026-10-29 — Fase 0 dos gráficos: SDL_GPU e os filtros sharp e LCD

- **Caminho:** em vez de uma interface `Presenter` e do `imgui_impl_sdlgpu3`, o jogo usa o renderizador de GPU do
  SDL 3.4 (`SDL_CreateGPURenderer`), que roda o SDL_Renderer por cima da SDL_GPU. As telas, os avisos e o ImGui
  não mudam, e o `SDL_GPUDevice` fica acessível para as próximas fases. Roadmap (`GRAFICOS.md`) atualizado.
- **`[video] api`** (`auto`, `gpu`, `vulkan`, `d3d12`; `NTR_GPU_API` tem prioridade): `create_renderer` em
  `host.cpp`. `vulkan` e `d3d12` passam pelo `SDL_HINT_GPU_DRIVER`. Se a SDL_GPU não abrir, o log diz o motivo e o
  jogo usa o renderizador padrão. O log diz a API em uso, e o menu de pausa mostra essa API na linha "API gráfica".
  O padrão continua `auto`.
- **Filtros novos:** `sharp` amplia cada tela por um múltiplo inteiro (nearest) num render target próprio (um por
  lugar onde a tela aparece, refeito só quando o quadro muda) e reduz com linear até o tamanho mostrado. `lcd` é o
  `sharp` com uma grade 4×4 multiplicada por cima (`SDL_BLENDMODE_MOD`), uma célula por pixel do DS. Os dois
  funcionam em qualquer API, sem shader.
- **Configurações:** combo "API gráfica" (Direct3D 12 só no Windows) e os quatro filtros na página Vídeo do
  launcher e do menu de pausa. O `boej.ini` padrão ganhou `api` e os comentários novos de `filter`.

**Verificação:** compila sem avisos no Linux e no cruzado para Windows; testes Python: 50 OK. No WSL2 (sem driver
Vulkan) `api = gpu` cai para OpenGL com "No supported SDL_GPU backend found!". `sharp` e `lcd` conferidos por
captura da janela (`NTR_WINDOW_SHOT`) no layout largo e no empilhado. No Windows, numa pasta separada em `%TEMP%`:
D3D11, SDL_GPU/D3D12 e SDL_GPU/Vulkan abrem, e as capturas com `nearest` e com `lcd` saem idênticas pixel a pixel
entre as três. O menu de pausa foi capturado em D3D12 e Vulkan com um gancho temporário, já removido.
**Não testado:** a troca de layout ou de filtro com o menu aberto sobre a SDL_GPU, e o launcher, que continua no
renderizador padrão.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.22 gerada deste
código (`tools/release.py`). Troquei o launcher, o `SDL3.dll`, o `sdk/` (o antigo apagado inteiro), `licenses/`,
`achievements/` e os três `.txt`. Mantive `boej.ini`, `boej.pak`, `cache/`, `toolchain/`, `saves/`, `logs/` e
`mods/`. O `--prepare` recompilou o jogo no Windows (189 arquivos em 41 s, 49 s no total). Um teste rápido com
`NTR_GPU_API=vulkan` abriu com `SDL_GPU (vulkan)`. O `boej.ini` dela não tem a chave `api`, então vale o padrão
(`auto`) até ela ser escolhida em Vídeo.

## 2026-10-29 — Descrição das APIs gráficas e janelas mais largas

- **Página Vídeo:** abaixo do combo "API gráfica", um texto curto descreve a opção escolhida (automática = Direct3D
  11/OpenGL, a mais testada; SDL_GPU = Direct3D 12 no Windows e Vulkan no Linux; Vulkan e Direct3D 12 com o aviso
  de que, sem suporte, o jogo usa a automática).
- **Launcher:** janela inicial de 1040×640 (era 820×640), vezes a escala do monitor.
- **Menu de pausa:** largura máxima de 64 em (era 52), ainda limitada a 92% da janela.

**Verificação:** compila sem avisos; capturas do launcher (`IE3_LAUNCHER_SHOT`) com "SDL_GPU" e "Vulkan"
escolhidos, rolando a página com um ajuste temporário, já removido. Pasta de teste do Windows atualizada de novo
(launcher e `sdk/`). Como a versão não mudou, o `--prepare` achou que o jogo estava pronto: foi preciso apagar
`cache/build.stamp` (é o que o link "Recompilar" faz) para ele recompilar (49,5 s).

## 2026-10-29 — Chip "BETA" nas APIs da SDL_GPU

- "SDL_GPU (a melhor disponível)" virou só "SDL_GPU": repetia a ideia da "Automática".
- SDL_GPU, Vulkan e Direct3D 12 ganham um chip "BETA" (magenta, `draw_chip` em `ui.cpp`) no item da lista e ao
  lado do valor escolhido no combo. Por enquanto elas só mostram a imagem; nada mais usa a GPU. O combo virou
  `BeginCombo` + `Selectable`, e o chip é desenhado no draw list da janela depois do combo, por cima da moldura.
  Na lista, o chip desce meio `ItemSpacing.y`, porque o `Selectable` estende a área do item para cima.

**Verificação:** compila sem avisos; capturas do launcher com o combo fechado e aberto (rolagem e abertura por um
ajuste temporário com `imgui_internal.h`, já removido). Pasta de teste do Windows atualizada (launcher, `sdk/` e
`--prepare` depois de apagar `cache/build.stamp`, 52 s).

## 2026-10-29 — Descrição das APIs mais enxuta, em itálico

- Textos curtos: "Direct3D 11 no Windows, OpenGL no Linux. A mais testada." / "Direct3D 12 no Windows, Vulkan no
  Linux." / "Precisa de um driver de vídeo atualizado." / "A API do próprio Windows 10 e 11." (e em inglês).
- `italic_note` em `ui.cpp`: fonte a 88%, cor um pouco mais clara que as dicas (0.80, 0.84, 0.94) e itálico
  sintético. A Rubik embutida não tem itálico, então cada glifo (quad de 4 vértices) é inclinado em 0,2 a partir da
  base da própria linha. Assim funciona com quebra de linha, sem fonte nova.

**Verificação:** compila sem avisos; capturas do launcher com "Automática" e "Vulkan" (rolagem temporária, já
removida). Pasta de teste do Windows atualizada (launcher, `sdk/`, `--prepare` em 48 s).

## 2026-10-29 — API gráfica: Direct3D 11 e OpenGL no lugar de "SDL_GPU"

- A opção "SDL_GPU" (`api = gpu`) saiu: era só a SDL_GPU escolhendo entre Direct3D 12 e Vulkan, o que as opções
  `d3d12` e `vulkan` já cobrem. Entraram `d3d11` (só Windows) e `opengl`, que fixam o renderizador clássico do SDL
  nessa API (`SDL_CreateRenderer(window, "direct3d11"/"opengl")`).
- Ordem no combo: Automática, Direct3D 11, OpenGL, Vulkan (BETA), Direct3D 12 (BETA). No Linux, sem as duas de
  Direct3D. As opções viraram uma tabela (`ApiOption`: valor, nome, descrição, beta) em `ui.cpp`. Descrições:
  "A mais compatível no Windows.", "Funciona em quase todas as placas de vídeo.", e "Pela SDL_GPU. ..." nas duas
  em beta.
- `create_renderer`: se a escolhida não abrir, o log diz `api = X did not start: <erro>` e o jogo usa a padrão.
  `gpu` agora gera o aviso de valor desconhecido do `boej.ini` e vale como `auto`.

**Verificação:** compila sem avisos. Linux (WSL2): `opengl` abre; `d3d11` ("direct3d11 not available") e `vulkan`
caem para OpenGL; `gpu` gera o aviso. Windows, numa pasta separada em `%TEMP%` (já apagada): as cinco abrem
(direct3d11, direct3d11, opengl, SDL_GPU/vulkan, SDL_GPU/direct3d12). Com `nearest`, D3D11, Vulkan e D3D12 saem
idênticas à automática; OpenGL difere em 0,05% dos pixels. Captura do combo aberto (ajuste temporário, removido).

## 2026-10-29 — Ordem das APIs gráficas

- "Automática (a padrão do SDL)" virou só "Automática" (a descrição abaixo do combo já diz qual API ela usa).
- Ordem: Automática sempre primeiro, depois as outras em ordem alfabética: Direct3D 11, Direct3D 12 (BETA),
  OpenGL, Vulkan (BETA). No Linux: Automática, OpenGL, Vulkan.

**Verificação:** compila sem avisos; pasta de teste do Windows atualizada (launcher, `sdk/`, `--prepare`).

## 2026-10-29 — "Padrão" no lugar de "Automática"

- A primeira opção da API gráfica passou a se chamar "Padrão" (em inglês, "Default"). O valor no `boej.ini`
  continua `auto`.

**Verificação:** compila sem avisos; pasta de teste do Windows atualizada (launcher, `sdk/`, `--prepare`).

## 2026-10-29 — Scout, fichário e mapa de contatos em texto (mod 1.11)

- Pedido: a próxima tarefa do mod de tradução. Pelo "Próximo" da 1.10: os textos que o CyberLife deixou em
  inglês nos overlays, começando pelo scout e pelo mapa de contatos.
- **Onde estão:** `ov108` é a ficha do jogador no fichário (menu → Dados → Fichário: carrega `SMBinder1/2`), com
  tabelas de ponteiros para o método de recrutar (12 strings), o lugar (42, em várias tabelas: regiões do
  Japão, áreas de Liocott, ilhas) e a cor da moeda da máquina (3). `ov051` é a busca do scout (tabelas: o menu,
  os valores de 能力 com "なし" à frente, os rótulos das condições, as posições); `ov020`/`ov021`/`ov050` o
  resultado; `ov046` as mensagens do mapa de contatos (em pares, como o CyberLife as deixou em largura cheia).
- **`text.py`:** `LABEL_OVERLAYS` (`ov020`, `ov021`, `ov050`, `ov051`, `ov108`): telas de rótulos, todas as
  strings em texto comum, menos as mensagens de `LABEL_MESSAGES` (o "必要ゆうじょうＰ" do resultado e o "Recrute
  para ver os dados!" do fichário). `MENUS` ganhou as colunas: condições e valores da busca, métodos e lugares
  do fichário.
- **Traduções** (97 strings, do japonês; termos do diálogo): ひきぬき → Contratar, とくしゅ → Especial, 仲間不可 →
  Bloqueado, 人脈システム → Contatos, ガチャシステム → Máquina (o diálogo diz "Quer usar a máquina?"), as ilhas como
  no diálogo (Ilha Hidra, Ilha Lince, Ilha Condor, Ilha Pavão; "Tartaruga" sozinha: "Ilha Tartaruga" passa dos
  11 bytes), エントランスエリア → Centro de Liocott, マグニード山 → Mt. Magnitude, 北海道 → Hocaido (7 bytes), 北/南東京
  → Tóq. N/S, あか/あお/きいろ → Verm./Azul/Amarela (a cor da moeda), 頭がいい/足がはやい/体力じまん/手先がきよう →
  Esperto/Rápido/Resistente/Habilidoso, ほかをさがす → Buscar outro ("Procurar outro" passava 1 px).
- **No jogo** (savestate novo no campo; o original devolvido depois): a ficha do Iinoya mostra "Contatos",
  "Tóq. N" e a mensagem em pares. Os valores usam uma fonte menor que a de 12 px, centralizados num campo de
  ~88 px, então a conta do `check` (12 px por letra original) tem folga. As imagens do fichário são do CyberLife
  em inglês (Recruit mode, Where ?, Box, Coin color, Player Binder, os grupos), e o botão da busca por nome diz
  "By names ROM HANG !". Tudo no checklist.

**Verificação:** `text.py check` (5.447 ok) e `apply` duas vezes (a segunda não muda nada); `mod.py check` ok;
`image.py check` sem problemas; 50 testes ok; `survey`: 35,4 % / 48,4 % (o inglês já contava como traduzido).
**Não testado no jogo:** a busca e o resultado do scout e o mapa de contatos (bloqueados no save do teste), os
outros métodos e lugares da ficha.

**Próximo:** as mensagens dos baús do `ov131` (com os registros de furigana `%1F`), o torneio (`ov022`, `ov098`)
e os recordes (`ov031`), ou as imagens do fichário.

## 2026-10-29 — Mensagens dos baús e das portas (mod 1.12)

- Pedido: a próxima tarefa do mod de tradução. Pelo "Próximo" da 1.11: as mensagens do `ov131`.
- **Como o jogo monta as mensagens** (`fn_ov131` em 0x02149F98–0x0214A930, lido no código recompilado): o baú
  dá um item (`treasurebox.dat`: registros de 16 bytes com o id e a quantidade; 0x200 = pontos de amizade,
  0x201 = pontos de garra). A mensagem é colada com `strcat` (`fn_main_02014ee8`): o nome do item; para o
  caderno de técnica (tipo 0x0F) "の%3F秘伝書"; para as cartas (0x0E/0x11) "\nのフォーメーションカード" ou
  "\nのバトルカード"; para os outros, "\n"; para os pontos, "%2F熱血ポイント" + número + "\n"; e no fim
  "を%1F手に%1F入れた！". As leituras do furigana ("ひでんしょ", "て", "い"...) vão com `strcpy` para buffers à
  parte, um por marcador. A perda de pontos é "ねっけつＰ　" + número + "ポイント" + "\n" + o mesmo da amizade +
  "をうしなった！"; o fichário completo, "%2F選手バインダーコンプリート！\n" + item + "\n" + "を%1F手に%1F入れた！".
  Tudo vira um script de evento montado na hora (`fn_main_02045064`, comandos 0x30xx) e aparece na caixa de
  diálogo, como as falas do `evet`: texto comum, com quebra automática e 3 linhas.
- **`text.py`:** `DIALOG_OVERLAYS = {131}`: as strings levam as regras do diálogo (`table = None`). A quebra é o
  byte 0x0A, como no original, e não o `\n` de 2 bytes dos scripts; o `check` conta 1 byte por quebra nessas
  strings, e o `apply` grava com `table_bytes`.
- **Traduções** (17 strings e 7 leituras marcadas com `""`): sem os marcadores `%1F` (como no diálogo), as leituras
  ficam sem uso. O fim "を手に入れた！" serve para item, caderno, carta e pontos, então tem de valer para todos:
  "Você ganhou!" numa linha própria (as cartas ganharam um "\n" no fim, como os outros tipos). "Garra +"/"Amizade
  +" antes do número; " (caderno)" depois do nome da técnica (os nomes no `item.dat` são só a técnica); "Carta de
  formação" e "Carta batalha" (com o "de" passa dos 15 bytes; o diálogo já diz "batalha de cartas"). A perda:
  "Garra: N pontos" / "Amizade: N pontos" / "Você perdeu!". Também "Você não tem a chave desta porta.", "O baú
  estava vazio.", "Parece que uma porta se abriu." (igual à fala do diálogo), "<nome> vai sair do time." e
  "Fichário de jogadores completo!". "Error", "Passing", "Downloaded Team" e "Cancel" (はいし) ficaram: não sei
  onde aparecem.

**Verificação:** `text.py check` (5.464 ok, 22 pulados de propósito) e `apply` duas vezes; bytes conferidos no
`ov131` do mod (0x0A nas quebras); `mod.py check` ok; 50 testes ok; `survey`: 35,4 % / 48,4 %.
**Não testado no jogo:** nenhuma das mensagens. Os baús ficam nos objetos dos mapas, e não achei um perto do save
do teste.

**Próximo:** achar um baú para conferir o `ov131` no jogo; depois o torneio (`ov022`, `ov098`) e os recordes
(`ov031`), ou as imagens do fichário.

## 2026-10-29 — Torneios, recordes e mensagens em pares (mod 1.13)

- Pedido: a próxima tarefa do mod de tradução. Pelo "Próximo" da 1.12: o torneio (`ov022`, `ov098`) e os
  recordes (`ov031`). Entraram junto as mensagens em pares parecidas que ainda estavam em inglês: `ov042`,
  `ov062`, `ov065`, `ov068` e `ov083`.
- **As copas:** o "カップ" do `ov022` não é um rótulo solto: o código faz `"%s%s"` com o nome do
  `TournamentNameNN.dat` e "カップ" (e o "%sカップ" é um formato). O `ov072` (Passing) faz o mesmo, e era o
  "カップ" sem tradução do checklist. O CyberLife deixou os nomes com um espaço no fim ("Raimon Town " + "Cup").
  Em português o "Copa" vem antes, então ele foi para o nome: os 16 arquivos (3 registros de 0x14 bytes, nome
  em +0x00, 19 bytes) entraram em `RECORDS`, com `RECORD_AFTER` somando à largura os 36 px do sufixo, e o
  "カップ" virou um espaço (o "%sカップ" virou "%s"). Os 48 nomes seguem a regra das técnicas e corrigem o
  CyberLife: Fire Tornado, Rose Splash, Maou, Tamashii, Omega (estava "Epsilon"), Death Zone 2, Ogre, FF Japão
  e "Sobrenatural" para オカルト (o time 尾刈斗).
- **Recordes:** `ov031` entrou em `LABEL_OVERLAYS`, com as caixas num grupo de `MENUS`. No original os rótulos
  têm duas linhas ("ミニバトル" / "　対戦回数"; visto no jogo sem mod), mas em texto comum o jogo para no `\n`:
  testei "Mini-\nbatalhas", também com o espaço de largura cheia na frente da segunda linha, e só "Mini-"
  aparece. Ficaram numa linha só, como o CyberLife fez, e o rótulo comum do `text.py` voltou a ter 1 linha, agora
  com a largura medida por linha do original (antes o `\n` contava como letra).
- **Traduções** (60 strings dos overlays e 48 nomes): Rodada 1/2!, Rodada 1/2 OK!, Rumo à final!, "Que pena!
  Eliminado!\nEsperamos você na próxima!", os prêmios Exp./Garra/Amizade/Nada (num grupo de `MENUS`), "Jogar
  com a chave\natual/nova do torneio.", Tempo, Artilh., Mais jogos, Minibatalhas, Jogos nas rotas, Batalhas
  ganhas, Recrutados, Amigos agora, Fichário, Uniformes, "Usar o time do\nmodo história?", Equipar já?,
  "%s\n\nequipou %s" (sem o "!": não cabe em pares), "Não dá para levar mais.", Falta garra!, Já sabe essa
  técnica, Salvar e sair?, Sair sem salvar?. O `ov070` ficou: "(By Kind)" em meia largura e "（ｎａｍｅ）" em
  largura cheia no mesmo lugar não dizem qual é o desenhista.
- **No jogo:** os recordes (menu → Sistema → Recordes) com todos os rótulos inteiros. "Records of play",
  "Ranking" e "Finish" são imagens do CyberLife em inglês (checklist).

**Verificação:** `text.py check` (5.563 ok) e `apply` duas vezes; os nomes das copas conferidos nos arquivos do
mod (o byte em +0x13 de cada registro intacto); `mod.py check` ok; `image.py check` ok; 50 testes ok;
`survey`: 35,4 % / 48,4 % (overlays: 459 → 456 caracteres em japonês, o "カップ" do `ov072`).
**Não testado no jogo:** o torneio e as copas, a loja, o ensino de técnicas, o fim da partida e o `ov042`.

**Próximo:** os nomes de status nos treinos (`ov045`, `ov064`, `ov096`, `ov109`, `ov110`), que precisam ser vistos
no jogo, os tempos da partida (`ov001`), ou as imagens (fichário, recordes).

## 2026-10-29 — Status nos treinos e tempos da partida (mod 1.14)

- Pedido: a próxima tarefa do mod. Pelo "Próximo" da 1.13: os nomes de status nos treinos e os tempos da partida.
- **Onde os nomes entram:** `ov064` faz `sprintf` de "%sは%sが%s上がった！" com o jogador, o status e o valor, e a
  mensagem vai em pares (o CyberLife a escreveu em largura cheia, com os status em meia largura, que somem). O
  `ov096` (`fn_ov096_02125110`) copia da tabela em 0x10f8 um nome de status, ou "[経験値/けいけんち]が" nos treinos
  de experiência, e cola "がアップした！", "ふえたぞ！" ou "たくさんふえたぞ！"; o furigana no "経験値" mostra que é o
  leitor de furigana. O `ov109` tem duas tabelas: a segunda (com "キック力") vai para "チームの%sがアップ" (a janela
  das descrições, em pares); a primeira passa por `fn_ov109_0212586c` e não descobri onde aparece (a tela de
  status do jogador, Amigos → X, mostra os status como imagens do CyberLife: Chute, Corpo, Controle...).
- **Vagas:** os ponteiros desses nomes ficam em literal pools (dentro do código), então as strings não mudam de
  lugar: 7 bytes para キック/ボディ/ガード/ガッツ, 3 letras em pares. Ficaram siglas iguais em todo lugar: CHU, FIS
  (a fonte não tem "Í" maiúsculo), CON, DEF, VEL, RES, COR.
- **Traduções** (30 strings): "%s: %s +%s!" e "%s: %s +%s!\n%s: %s no máximo!" (`ov064`); "<sigla> subiu!",
  "Exp. subiu!" e "Exp. subiu muito!" (`ov096`); "Time: %s +" (`ov109`); 1T, 2T, 1P, 2P para 前半/後半/延前/延後
  (`ov001`, tabela em 0x2c4a4, rótulos comuns em `PLAIN_LABELS`; o CyberLife tinha HT1/HT2/ET1/ET2).
- Sobram 46 strings em inglês nos overlays, todas de desenhista ou contexto desconhecido (lista no checklist).

**Verificação:** `text.py check` (5.597 ok) e `apply` duas vezes; `mod.py check` ok; 50 testes ok; `survey`: 35,4 %
/ 48,4 % (o inglês já contava como traduzido).
**Não testado no jogo:** nada desta etapa (precisa de um treino e de uma partida).

**Próximo:** sem um jeito de chegar a treinos e partidas no teste, as strings que sobraram nos overlays dependem do
jogo. Dá para seguir pelas imagens (fichário, recordes, loja, menu de técnicas) ou começar a fase 3 (subeventos
3300, que têm ~960 falas em inglês).

## 2026-10-29 — Abertura: a letra da música em português (mod 1.15)

- Pedido: começar a traduzir a abertura inicial do jogo.
- **O que é:** o vídeo da abertura (`movie/op00f.mods`) mostra a letra da música com as legendas de
  `movie/txt/op00f.dat`: 22 linhas com furigana. O CyberLife só tinha mexido na primeira (um "hi!hi!hi! o." de
  teste). Como a `FONT12` dele não tem kanji, a abertura com o mod mostrava os kanji como "?".
- **Formato:** registros `[u32 quadro inicial][u32 final][u32 tamanho][texto, NUL, zeros até múltiplo de 4]`, até
  um quadro inicial 0xFFFFFFFF. O `func_ov016_020f2868` abre `/data_iz/movie/txt/%s.dat`, lê o arquivo inteiro e
  anda de registro em registro pelo tamanho, então uma legenda pode crescer. O texto passa pelo leitor de furigana
  da galeria (`func_ov016_020f24e8`).
- **`text.py`:** as legendas viraram mais uma tabela (`movie`, lugar `op00f.dat:registro`, grupo `movie` no
  `extract`); o `apply` refaz o arquivo com `subtitle_file` (`tools/ntr/text.py`). Tradução em
  `translations/CyberLifePlus/movie.json`.
- **O espaçador desloca as legendas:** gravadas em pares como a galeria (cada letra com o 0xDF), as linhas saíram
  deslocadas para a direita, e as longas cortadas ("…não mudo jama"). Medindo no quadro: o desenho põe 1 px
  depois de cada letra, também depois do 0xDF, mas a centralização não conta esse pixel (o meio de "Ha! Ha! Ha!
  Ha!" caía em x = 136, o de uma linha de 30 letras em 142; o japonês sem o mod fica em 128). A forma nova
  `subtitled` faz como o CyberLife: letras em largura cheia (proporcionais na fonte dele, com larguras quase iguais
  às ASCII), o espaço como o 0xCF em par com a letra seguinte em meia largura, o acento em par com a letra
  seguinte. Sem espaçador, as linhas ficam centradas (meio em x = 127,5–128). O `check` mede o que é desenhado
  (até 248 px) e recusa caracteres que a fonte não tem (as aspas não têm forma de largura cheia).
- **Tradução:** a letra adaptada para caber numa linha, sem rima: "Ha! Ha! Ha! Ha!" para o "ha ha ha 波ッ", "Com
  garra, vira furacão!!! Ha!", "A meta que eu escolhi, não mudo jamais", "Com os amigos, a força dobra, dobra,
  dobra", "Mas digo: Agora vai! Da próxima vai! Tudo bem!" (sem as aspas do 『』), "Garra!" para 気合い, "Homem tem
  fibra! Vamos com garra!", "Um relâmpago dramático e estiloso!"…
- Sobram 9 legendas em japonês em outras cenas (checklist).

**Verificação:** a abertura no jogo sem janela (save do teste, START no 400, sem pular o vídeo): as 22 legendas
aparecem inteiras, centradas e com os acentos; a mais larga ("Mas digo…", 238 px) cabe. `text.py check` (5.619 ok)
e `apply` duas vezes; `mod.py check` ok; 51 testes ok (um novo para `subtitled`/`subtitle_file`). O `survey` não
muda: as legendas continuam fora da conta.

**Próximo:** as 9 legendas que sobraram nas outras cenas e o aviso de ficção de um jogo novo.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): o `mods\mod-CyberLifePlus-1.10.zip` deu lugar
ao `mod-CyberLifePlus-1.15.zip` (`tools/mod.py pack`), e o `enabled` do `boej.ini` passou a apontar para ele. O
programa continua o da 0.1.22; só os dados do mod mudaram.

## 2026-10-30 — Fase 1 dos gráficos: máscara do 3D e FXAA (Vulkan)

- Pedido: seguir com a próxima etapa do `GRAFICOS.md` (Fase 1, pós-processamento sobre a imagem do software).
- **Máscara do 3D:** o byte de alpha dos quadros que vão para a janela agora diz onde o 3D é a camada de cima
  (0xFF) e onde não é (0). `gpu2d.cpp` marca `top3d` no `compose` (resolução nativa) e no `compose_hi_line` (3D
  ampliado); `output_pixels` aplica. As texturas das telas continuam XRGB8888, então D3D11, OpenGL e o
  `write_bmp` (24 bits) ignoram o alpha: a captura da janela no OpenGL sai idêntica com e sem o passe.
- **Shaders:** `runtime/shaders/fxaa.frag.hlsl` (FXAA, quality, a partir do 3.11). Entra pelo
  `SDL_GPURenderState` do SDL_Renderer (só no renderizador de GPU, `api = vulkan`/`d3d12`): o SDL liga o quadro
  em t0/s0 (space2) e os uniforms em b0 (space3), como nos exemplos do próprio SDL. `tools/shaders.py` compila
  para SPIR-V (glslc) e DXIL (dxc) e grava `runtime/src/shaders_embedded.h`, que vai no SDK como os outros `.h`.
  O dxc (DirectXShaderCompiler 1.9.2609, release para Linux, assina o DXIL sozinho) foi instalado pelo usuário
  em `~/tools/dxc-1.9.2609` (`~/tools/get-dxc.sh`), onde o `shaders.py` procura.
- **D3D12 preto:** a primeira versão com DXIL deixava as duas telas pretas. O SDL compila os shaders dele de
  HLSL para SPIR-V e de volta (SDL_shadercross), e o vertex shader no D3D12 sai com `TEXCOORD0` (cor) e
  `TEXCOORD1` (uv), não com `COLOR0`/`TEXCOORD0`. O D3D12 casa pelo nome da semântica, então o uv chegava errado.
  O FXAA passou a usar `TEXCOORD0`/`TEXCOORD1`; no SPIR-V nada muda (casa pela ordem).
- **Passe:** `screen_texture` em `host.cpp` desenha cada tela pelo FXAA num render target do tamanho do quadro
  (com o quadro em linear durante o passe), uma vez por quadro; o filtro de ampliação (nearest, linear, sharp,
  LCD) usa esse resultado. Pixels fora da máscara são copiados como estão. Com outra API, ou sem o shader da
  API (um header feito sem dxc), o log avisa uma vez e o passe fica desligado.
- **`[video] post_aa = off|fxaa`** (padrão `off`), no `boej.ini` padrão, com aviso de valor desconhecido, e na
  página Vídeo do launcher e do menu de pausa (combo "Anti-aliasing").
- **Resultado:** neste jogo o FXAA ajuda pouco. A tela de baixo do campo é 3D inteira, inclusive a mochila do HUD
  (a máscara gravada em imagem com um ajuste temporário, já removido, deu 1,0 de média nela e 0 no mapa 2D de
  cima). As texturas são pixel art e o FXAA toma os degraus dos texels por serrilhado: a borda da sombra fica
  lisa, mas os personagens e a mochila amolecem. Baixei o subpixel de 0,75 para 0,25 e subi o limiar de 0,125
  para 0,166; borra menos, mas ainda borra. Fica como opção, desligada por padrão.

**Verificação:** compila sem avisos no Linux e no cruzado para Windows; 51 testes ok. Linux (OpenGL): `post_aa =
fxaa` loga "post_aa needs api = vulkan or d3d12 (now opengl); off" e a captura do campo (quadro 3400, 3D em 2×)
sai idêntica à com `off`. Windows, numa pasta em `%TEMP%` (já apagada): Vulkan e D3D12 abrem o passe ("post_aa:
fxaa"), que muda 0,2% dos pixels, só na tela 3D (o mapa 2D de cima fica igual). Vulkan e D3D12 com FXAA diferem em
0,001% dos pixels; sem FXAA saem idênticos.
**Não testado:** HUD 2D sobre o 3D (nenhuma cena com isso foi capturada), a troca de `post_aa` com o menu de pausa
aberto e a página Vídeo em captura.

**Próximo:** decidir se o FXAA fica; FSR 1
(EASU + RCAS) ou SMAA, conferindo como cada um trata a pixel art.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.24 gerada deste
código (`tools/release.py`): launcher, `SDL3.dll`, `sdk/` (o antigo apagado inteiro, o novo com o
`shaders_embedded.h`), `licenses/`, `achievements/` e os três `.txt`. `boej.ini`, saves, savestates, mods e cache
mantidos. `--prepare` depois de apagar `cache/build.stamp`: 189 arquivos em 44 s, 52 s no total. O `boej.ini` dela
não tem `post_aa` (vale `off`) e está com `api = auto`.

**Teste do usuário** (pasta de teste, D3D12, `resolution_3d = 5`, partida com a Eternal Blizzard): quase nenhuma
diferença entre FXAA ligado e desligado. O log confirma que o passe estava ligado ("post_aa: fxaa"). Esperado: em
5× o FXAA trabalha no quadro de 1280×960, onde os degraus das bordas da geometria já são de um pixel, e quase
nada é ampliado depois. Os blocos que aparecem são os texels das texturas do DS ampliados sem filtro, que o FXAA
não deve tocar (e não toca, pelo limiar). O FXAA só aparece em 1× ou 2×.

## 2026-10-30 — Roadmap do mod remasterizador

- Pedido: por enquanto seguir com a estrutura geral de GPU (`GRAFICOS.md`) e deixar no radar um mod
  remasterizador, que use CPU e GPU, num `.md` próprio com checklist.
- **`docs/REMASTER.md`** (novo): o porquê (o teste do FXAA mostrou que o "visual de DS" em 3D alto vem das texturas
  e do 2D ampliados sem filtro), as regras (opcional, `g_native` e captura iguais, CPU e GPU, recursos do runtime
  separados do pacote de dados, release sem nada do jogo) e as fases: 0 base (ponto único das texturas, hash
  estável, cache, 2D em resolução alta); 1 filtros sem dados (bilinear, xBR/ScaleFX/MMPX, 2D, texto, mipmaps);
  2 pacotes de texturas por hash (despejo, formato no mod, paletas, texturas animadas, ferramenta, carga em
  segundo plano); 3 visual (cor de 8 bits, contorno, widescreen pela câmera, vídeos); 4 distribuição; decisões em
  aberto.
- Links no `GRAFICOS.md` (itens de filtro e texturas da Fase 2), no `MODS.md` (linha das texturas em alta
  resolução) e no `DESENVOLVIMENTO.md` (linha `[video]`).

## 2026-10-30 — Fase 1 dos gráficos: FSR 1 (EASU + RCAS)

- Pedido: seguir com a próxima etapa do `GRAFICOS.md`. Fiz o FSR 1 antes do SMAA: o SMAA, como o FXAA, só alisa
  bordas, e o teste do usuário mostrou que isso pouco aparece com o 3D alto; o FSR 1 é o item com ganho de
  desempenho (3D em 2× ou 3× na CPU, ampliado pela GPU).
- **Shaders:** `easu.frag.hlsl` e `rcas.frag.hlsl`, escritos a partir do algoritmo do `ffx_fsr1.h` (AMD
  FidelityFX FSR 1, MIT) em float, sem o empacotamento do original. EASU: 12 amostras, direção e comprimento da
  borda pelos quatro vizinhos, lóbulo tipo Lanczos esticado ao longo dela, resultado preso entre os quatro
  pixels mais próximos. Pixels 2D (máscara 0, pela amostra mais próxima) vão por sharp bilinear; a máscara segue
  no alpha. RCAS: nitidez de 0,2 stop abaixo do máximo (`kFsrSharpness`), só no 3D. Licença em
  `runtime/shaders/LICENSE-fidelityfx-fsr.txt`, copiada pelo `release.py` para `licenses/fidelityfx-fsr.txt`, e
  uma entrada no `TERCEIROS.txt`.
- **`host.cpp`:** os passes viraram `GpuPass` (shader, render state, aviso único no log) com `pass_state` e
  `run_pass` (render target refeito quando o tamanho muda, uma vez por quadro). `draw_fsr` faz EASU e RCAS para
  cada lugar onde a tela aparece (três, como o `sharp`), no tamanho em pixels da janela, e desenha pixel a
  pixel. Lugares menores que o quadro voltam para o filtro. O FXAA agora mantém a máscara no alpha, para vir
  antes do FSR.
- **`[video] upscaler = off|fsr1`** (padrão `off`), com aviso de valor desconhecido e o combo "Ampliação do 3D"
  na página Vídeo.
- **Resultado:** funciona, mas nas texturas de pixel art o EASU arredonda os blocos (aspecto de pintura a óleo nos
  olhos e no cabelo do personagem). As bordas da geometria (sombra) ficam lisas e o 2D fica nítido. Ficou como
  opção, e o `GRAFICOS.md` tem um item para decidir.

**Verificação:** compila sem avisos no Linux e no cruzado para Windows; Linux (OpenGL): "upscaler needs api =
vulkan or d3d12 (now opengl); off" e captura idêntica à sem FSR. Windows, numa pasta em `%TEMP%` (já apagada),
campo no quadro 3400, 3D em 2×: Vulkan e D3D12 abrem EASU e RCAS e diferem em 0,0006% dos pixels; FXAA + FSR
juntos abrem; comparação de perto com nearest em 2× e em 5× (personagem e sombra).
**Não testado:** desempenho medido, troca de `upscaler` com o menu de pausa aberto, layout empilhado, partida.

**Pasta de teste do Windows** atualizada com o FSR 1 (release 0.1.24 deste código: launcher, `SDL3.dll`, `sdk/` novo,
`licenses/` com o `fidelityfx-fsr.txt`, `achievements/`, `.txt`; `--prepare` em 53,5 s). O `boej.ini` dela está com
`api = d3d12`, `resolution_3d = 4` e sem `upscaler` (vale `off`).

## 2026-10-30 — Launcher: submenu de "Jogar" e "Carregar jogo" no lugar da página Saves

- Pedido: ao clicar em Jogar, um submenu com Novo jogo, Carregar jogo e Importar save; Carregar jogo desabilitado
  (mais apagado, com aviso discreto) quando não há saves; cards de save mais enxutos que abrem o jogo no save
  clicado; a opção Saves sai do menu principal.
- **Menu da tela inicial (`main.cpp`):** "Jogar" troca os itens do menu por Novo jogo, Carregar jogo, Importar save
  e Voltar (Esc / B também voltam). O estado é lido no começo do quadro, para não desenhar os dois menus no quadro
  do clique. Com teclado ou controle, o foco vai para o primeiro item quando o menu muda. Item desabilitado do
  `menu_item`: rótulo com 30% de opacidade e a nota menor e mais fraca ("nenhum save encontrado na pasta saves").
- **Novo jogo:** a caixa pede o nome (a mesma regra de nome de antes, `<nome>-<n>.sav`), grava `[game] save` e abre
  o jogo. Não cria mais o arquivo em branco: o runtime já começa com 0xFF quando o arquivo não existe
  (`arm7_card.cpp`), e assim não sobra save vazio se o jogador sair sem salvar.
- **Carregar jogo (`Screen::Load`, número 3 do `IE3_LAUNCHER_TAB`, no lugar de Saves):** só saves válidos com jogo
  salvo (`loadable`; formato desconhecido entra, com aviso no card). Card compacto: faixa com o nome do jogador
  (raio do cartão no save usado por último), arquivo e data à direita; embaixo, capítulo e nível, membros e tempo,
  e os rostos do time no painel claro, alinhado de um card para outro. Clique (ou A/Enter) grava `[game] save`,
  volta para a tela inicial e abre o jogo.
- **Importar save:** diálogo de arquivo (.sav); o caminho passa ao laço principal pelo mesmo mutex do dump, vai
  para `saves_drop` e a página Carregar jogo mostra o resultado. Arrastar um .sav também leva para essa página.
  `saves_drop` agora recusa arquivos que não são save deste jogo e avisa quando o save importado ainda não tem
  jogo.
- Removidos `saves_tab`, a tabela, `new_save` e o card grande; textos (README/LEIA-ME, DESENVOLVIMENTO, comentários do
  runtime e do `boej.ini`) atualizados. Variável de teste nova: `IE3_LAUNCHER_PLAY=1` abre o menu de Jogar
  (`IE3_LAUNCHER_NEW_SAVE` também, com a caixa).

**Verificação:** compila sem avisos no Linux e no cruzado para Windows. Capturas (`IE3_LAUNCHER_SHOT`) numa pasta de
teste com os saves foxperks-1 e runmelonds-1: menu principal sem Saves, submenu com e sem saves (Carregar jogo
apagado com o aviso), caixa do Novo jogo e a página Carregar jogo com o raio no save em uso.
**Não testado:** cliques de verdade (abrir o jogo por um card, Novo jogo até o jogo gravar, diálogo de importação)
e navegação por controle.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.25 deste código
(`tools/release.py`, com o submenu de Jogar): launcher, `SDL3.dll`, `sdk/` (o antigo apagado inteiro),
`licenses/`, `achievements/` e os três `.txt`. `boej.ini`, saves, savestates, mods e cache mantidos. `--prepare`:
189 arquivos em 43,8 s, 50,4 s no total.

**Menu principal:** Mods passou para cima de Conquistas (pedido do usuário). Captura conferida; launcher da pasta de teste do Windows trocado (sdk/ igual, sem recompilar).

## 2026-10-30 — Pausa com P, screenshots em `screenshots/` e Galeria no launcher

- Pedido: P pausa o jogo; um botão de screenshot; uma Galeria no launcher, com a pasta `screenshots` ao lado do
  executável.
- **Pausa (`host.cpp`):** ação nova `pause` (teclado `P`, controle vazio; em `config.cpp` e na página Atalhos do
  `ui.cpp`). `run_pause` para o jogo como o menu de pausa (dentro do `host_present`, som pausado, `diag_frame` para
  o watchdog), mostra o último quadro escurecido com "Pausado" e "Aperte P para continuar" (a primeira tecla ou
  botão da ação). P retoma; Esc sai da pausa e abre o menu; F12 e F11 continuam valendo. `is_menu_input` virou
  `is_action_input(ev, ação)`.
- **Screenshot:** a tecla que já existia (`screenshot`, F12) agora grava `screenshots/ie3-AAAAMMDD-HHMMSS.png`
  (`-2`, `-3`... no mesmo segundo) ao lado do executável, com `SDL_SavePNG` (SDL 3.4): as duas telas empilhadas no
  tamanho do 3D, como os BMPs de teste, a partir do último quadro mostrado (`g_host.shown`), o que também funciona
  com o jogo pausado. Toast "Captura: <arquivo>". O F8 continua gravando `boej-<quadro>.bmp`
  (`f12_frame` → `dump_shot_frame`).
- **Galeria (`launcher/gallery.cpp`, `Screen::Gallery`, `IE3_LAUNCHER_TAB=6`):** item entre Conquistas e
  Configurações. Grade de miniaturas (PNG e BMP, a mais nova primeiro, data embaixo), feitas duas por quadro e só as
  visíveis (`SDL_ScaleSurface` para 300 px de altura), refeitas quando o arquivo muda. Clique abre a imagem grande
  (ajustada à janela; pequenas por pixels inteiros), com ‹ › e setas, nome, data, "Abrir arquivo" e "Fechar" (Esc,
  B ou clique fora fecham; o `page_header` ganhou `keys` para o Esc não voltar da página junto). O launcher cria
  `screenshots/` ao abrir. `IE3_LAUNCHER_VIEW=1` abre a mais nova (teste).
- READMEs (raiz e release), LEIA-ME e DESENVOLVIMENTO atualizados; os READMEs da raiz ainda citavam a página
  Saves, trocada pela Galeria e pela explicação do Jogar.

**Verificação:** compila sem avisos (Linux e Windows). Capturas do launcher: menu com Galeria, grade com três PNGs
e o visualizador. Windows (pasta de teste, release 0.1.25 deste código, `--prepare` em 52,8 s depois de apagar o
`build.stamp`; save numa cópia em `%TEMP%`, teclas por `SendKeys`): P pausou ("paused at frame 757", "Pausado" na
tela), F12 com o jogo pausado e rodando gravou PNGs de 1280x1920 (3D em 5×), P retomou. O primeiro toque depois do
`AppActivate` do script sempre se perde (foco do Windows), em qualquer tecla.
**Não testado:** pausa por botão de controle (sem botão padrão), Galeria com muitas capturas, "Abrir arquivo".

**Pausa congelada (P P):** a pedido, dois toques rápidos em `pause` (até 350 ms, `kDoubleTapNs`) congelam a imagem
como o jogo a mostra (mesma apresentação lógica, sem escurecer nem texto); um P sozinho não faz nada nesse modo e só
P P de novo retoma. O P simples continua sendo a pausa com "Pausado", mas a tela só escurece depois dos 350 ms, para o
congelamento não piscar a mensagem. Evento "tela congelada" no log da sessão. Teste no Windows (pasta de teste
recompilada; `SendKeys`): P P → "tela congelada" sem escurecer; P → continua parado; P P → "jogo retomado"; P →
pausa escurecida com "Pausado"; P → retomado. As capturas da janela feitas pelo script saíram deslocadas (escala de
DPI) e foram apagadas.

**Menu sobre a pausa:** a pedido, Esc com o jogo pausado (P ou P P) abre o menu de pausa e, ao fechá-lo (Esc ou
Continuar), volta para a mesma pausa, com o som ainda parado. `run_menu(from_pause)` agora devolve `true` quando o
jogo precisa rodar mesmo assim (salvar ou carregar savestate no menu, feito no quadro do jogo): aí a pausa termina.
Teste no Windows (pasta de teste recompilada, `SendKeys` com 1,8 s entre teclas): P, Esc, Esc → "menu de pausa
fechado; continua pausado", P → retomado; P P, Esc, Esc → continua congelado, P → nada, P P → retomado. Numa
primeira rodada com 1,2 s entre as teclas, um P se perdeu; com mais intervalo, não se repetiu.

**Três capturas no layout 16:9:** a pedido, com `wide_layout` o F12 grava, com o mesmo nome-base, as telas do DS
(como antes), `-ampliada` (só a tela de baixo ampliada) e `-completa` (a coluna com as duas telas, do lado de
`wide_side`, e a tela ampliada). Saem dos pixels do último quadro (`blit_screen`, pixel mais próximo, esticados
como no layout: 2304x1296 unidades = 384x216 vezes a escala, com escala mínima 5, ou seja 1280x1080 e 1920x1080).
O sufixo `-2`, `-3`... vale para o grupo inteiro. Toast "Capturas: <nome> (3)". Galeria: miniaturas em fluxo, cada
uma com a largura do seu formato (pelo sufixo do nome até a miniatura existir), e as três da mesma tecla juntas, na
ordem DS → ampliada → completa. Teste no Windows (pasta de teste recompilada, 3D em 4×): F12 gerou 1024x1536,
1280x1080 e 1920x1080, conferidos; captura da Galeria com elas.

## 2026-10-30 — Discord Rich Presence

A pedido, o perfil do Discord mostra que a pessoa está jogando (`runtime/src/discord.cpp`):

- **Sem SDK:** fala direto com o app do Discord pelo IPC local, o mesmo protocolo dos SDKs oficiais (pipe
  `\\.\pipe\discord-ipc-0..9` no Windows; socket `discord-ipc-N` em `$XDG_RUNTIME_DIR`, `TMPDIR`... e nas pastas do
  Flatpak e do Snap no Linux). Mensagem = cabeçalho (opcode, tamanho, little-endian) + JSON: HANDSHAKE → READY,
  SET_ACTIVITY, PING → PONG, CLOSE. Nada vai pela internet e nenhuma biblioteca nova entra na release (o `prepare`
  do launcher já compila todo `.cpp` de `sdk/runtime`, e o Windows só precisa da kernel32).
- **Uma thread própria** (destacada, estado no heap que nunca é liberado, como o `BandPool`): o jogo só troca o
  "desejado" sob um mutex. Sem Discord aberto, tenta de novo a cada 20 s; ao Discord recusar o ID da aplicação,
  desiste até reabrir o jogo. Entre dois SET_ACTIVITY ficam 4 s (o Discord aceita 5 em 20 s), valendo o último.
  Fechar a conexão, ou o jogo sair, apaga o status.
- **O que aparece:** "Capítulo N" e "Time nível X · N jogadores" do save (no idioma do `[ui] language`), ou "Jogo
  novo"; "Pausado" durante a pausa (P) e o menu de pausa (guarda `DiscordPause`, contada porque o menu abre por
  cima da pausa); o tempo desde que o jogo abriu; o ícone da aplicação como imagem.
- **O save:** a mesma leitura das conquistas (`achievements_game.cpp`, ao abrir e depois de cada save, quando as
  gravações param) agora alimenta o Discord, e roda mesmo com as conquistas desligadas.
- **Configuração:** `[ui] discord_presence = true` e "Status no Discord" em Configurações → Atalhos (vale na hora,
  pelo `apply_settings`). Só em sessões de jogador (com janela e sem entradas roteirizadas).
  `NTR_DISCORD_APP_ID` troca o ID da aplicação; sem ID no código (`kAppId`), fica desligado.

**Verificação:** compila sem avisos (Linux e Windows). Linux, com um servidor IPC falso em Python no
`/run/user/1000/discord-ipc-0`: handshake, PONG e `{"details": "Chapter 1", "state": "Team level 5 · 22 players",
"timestamps": {"start": ...}}` (na época ainda com `assets`), e a conexão fechou com o jogo. Windows
(pasta em `%TEMP%`, save copiado), com o Discord de verdade aberto e um ID falso: o pipe abriu e o Discord
respondeu "Invalid Client ID", como esperado.
Depois, com a aplicação criada pelo usuário (ID 1565817315625533561 em `kAppId`): Windows, Discord de verdade,
30 s de jogo → "[discord] connected (foxperks)" e nenhum erro do SET_ACTIVITY no log.
**Imagem:** o usuário pôs a arte como ícone da aplicação; o status deixou de mandar `assets` (`large_image`
"logo" não existia nas artes), e sem eles o Discord mostra o ícone do app.
**Não testado:** "Pausado", troca de capítulo depois de salvar.

**Opção no launcher, desligada por padrão:** a pedido, `[ui] discord_presence` passa a vir `false` e "Status no
Discord" fica em Configurações → Launcher (`discord_row` em `ui.cpp`); no menu de pausa, que não tem a página
Launcher, continua em Atalhos, para ligar ou desligar durante o jogo. READMEs, LEIA-ME e DESENVOLVIMENTO dizem
como ligar. Captura do launcher (página aberta por uma troca temporária de `g_page`, já desfeita): a linha
aparece embaixo de "Não reabrir ao fechar o jogo", desligada.

**Ligado por padrão:** o usuário mudou de ideia: `[ui] discord_presence` volta a vir `true`; a opção continua em
Configurações → Launcher (e Atalhos no menu de pausa) para desligar. Documentação ajustada.

## 2026-10-30 — Lugar e objetivo do save em outro idioma (investigação)

- Pedido: com o CyberLifePlus desligado, um save feito com ele mostra o lugar, o rótulo e o objetivo da faixa de
  cima como "????". Investigar se o port consegue corrigir.
- **Causa:** o jogo grava esses textos prontos (não um índice), numa estrutura em `0x020AA044` (cópia em
  `0x021755C0`) que vai para o save. Com o mod, eles estão nos códigos de 1 byte da `FONT12` do mod; a `FONT12`
  original não tem esses desenhos. Conteúdo, medido com o save do usuário (`foxperks-1.sav`) num savestate:
  `+0x04` nome do mapa (`mr07b03_mn`), `+0x44` lugar ("Raimon"), `+0x64` quatro u32 (0x7F, 0x7B, 0x491F, 0x4BAE),
  `+0x76` rótulo ("Objetivo"), `+0x86` objetivo ("Converse com o pessoal!"). Depois do NUL ficam restos de textos
  mais longos.
- **De onde vem cada texto (todos de scripts `eve.pkb`):**
  - lugar: registro 3 do opcode **0x4037** (o registro 2 é o mapa; os argumentos têm os mesmos 0x7F, 0x7B, 0x491F,
    0x4BAE da estrutura). Ex.: evento 35040740, "雷門中　正門前" → "Raimon".
  - rótulo: registro 2 do opcode **0x402F** (690 instruções com "Objetivo" no mod).
  - objetivo: registro 3 do opcode 0x201D **e também do 0x201C** (o "Converse com o pessoal!" é um 0x201C do
    evento 32011600). O último argumento do 0x201D não identifica o texto (o mesmo número aparece em objetivos
    diferentes), então não há índice para refazer o objetivo: só o próprio texto.
  - O `text.py` só reconhece objetivos do 0x201D: os do 0x201C não passam pelo `objective_fit` (verificar).
- **Correção possível no port:** montar, a partir das instruções acima, uma tabela "texto de qualquer variante →
  texto ativo" (retail + o `eve.pkb` de cada mod em `mods/`, ligado ou não, pareando por evento, instrução e
  registro). Quando o jogo for montar a faixa de cima (funções do `ov000` que leem `0x020AA044`), trocar na
  estrutura os textos que não pertencem ao idioma ativo. Assim a faixa, o próximo save e o card (depois de
  salvar) ficam certos. O card da tela de carregar lê o save direto e só se corrige depois de salvar de novo.

**Não feito:** a correção. Savestate de teste restaurado.

## 2026-10-30 — Lugar e objetivo do save em outro idioma (correção)

- Pedido: implementar a correção investigada acima.
- **Tabela (`mods.cpp`):** `saved_texts_start`, chamado pelo `mods_apply` (também sem mods ligados), monta em
  segundo plano (`std::async`) a tabela "texto de outra versão → texto em uso". Fontes: o `eve.pkh`/`eve.pkb`
  do jogo e o de cada mod em `mods/` (pasta ou zip, ligado ou não; arquivo inteiro ou `.bps` sobre o original).
  Os scripts em uso seguem a regra do `mods_apply` (o último mod ligado vale, arquivo por arquivo). Cada entrada
  é descomprimida (LZ10, `lz10` novo) e os registros que vão para o save são pareados por (evento, instrução,
  registro): 0x4037 reg. 3, 0x402F reg. 2, 0x201C/0x201D reg. 3. Um texto que já é dos scripts em uso nunca é
  trocado.
- **Gancho (`hle.cpp`):** no `Font_DrawString`, as chamadas que desenham o lugar (retorno `0x020C7558`), o rótulo
  (`0x020C747C`) e o objetivo (`0x020C739C`) passam antes pelo `saved_text_fix`. Elas desenham de uma cópia da
  estrutura (`0x021755C0` no teste, mesmo layout de `0x020AA044`); a troca é feita nela e no mesmo campo de
  `0x020AA044` (se tiver o mesmo texto), limitada ao tamanho do campo (0x20, 0x10, 0x40; o maior texto dos
  scripts tem 20, 8 e 42 bytes). Assim o próximo save já sai com o texto certo.

**Verificação:** compila sem avisos (Linux e Windows). Sessões sem janela com o `foxperks-1.sav` do usuário
(feito com o mod 1.x), até o campo (quadro 3300):
- Sem o mod: a faixa mostra "雷門中　正門前", "もくてき" e "なつかしい顔ぶれ！！声をかけてみよう！" (antes, "????").
  Três trocas no log. A tabela ficou pronta em ~1 s (508 textos de outras versões).
- Com o mod: nenhuma troca, captura idêntica à de antes da mudança.
- `runmelonds-1.sav` com o mod: o objetivo, gravado por uma versão antiga do mod, virou o da versão atual
  ("Agora é a batalha final!").
**Não testado:** um save japonês de antes do mod carregado com ele (não havia um à mão; é o mesmo caminho do
código, com as versões trocadas), o card da tela de carregar depois de salvar de novo, e o Windows no jogo.

## 2026-10-31 — Traduções em qualquer idioma (fase 1: manifesto e charset)

- Pedido: deixar a tradução pronta para outras pessoas traduzirem para qualquer idioma, com um arquivo
  centralizador por idioma; quem traduz mexe só em JSON (e PNG), e os `.bps` saem sozinhos (no PC de quem faz o
  mod). Plano em fases: manifesto/charset, comando único `tools/translate.py`, fonte em PNG, imagens por PNG,
  exportar o PT-BR inteiro (também o texto do CyberLife) para JSON, documentação. Vídeos ficam no radar.
- **Charset:** as letras de 1 byte deixaram de ser fixas. `tools/ntr/text.py` tem `LETTERS` (as do PT-BR, como
  antes), `check_charset` e `set_charset(letras, spacer, space, plain)`, que troca as tabelas no lugar
  (`ACCENTS`, `_FROM_BYTE`, `_PLAIN`, `FAN_SPACE`): `encode`/`decode`/`paired`/`subtitled`/`fit_font` passam a
  usar as letras do idioma. As letras vão nos bytes 0xA1–0xDF (onde ficavam os kana de meia largura); não
  podem cair no espaçador nem no espaço de 4 px.
- **Manifesto:** `tools/language.py` lê `translations/<idioma>/language.json` (idioma, pasta do mod, nome,
  versão, autor, descrição, `charset`, `spacer`, `space`, `plain`, `texts`, `images`), com mensagens de erro
  para quem não conhece o código (chave desconhecida, byte inválido, letra repetida). Uma pasta sem manifesto
  é lida como antes. `text.py` (`load_translations`) e `image.py` (`edits_of`) leem os arquivos pelo manifesto
  e ativam o charset do idioma.
- **Pasta:** `translations/CyberLifePlus/` → `translations/pt-BR/` (textos em `texts/`, `images.json` na raiz) e
  `language.json` com o `mod.ini` atual. Caminhos atualizados no `TRADUCAO.md`, no `LEIA-ME.md` e nos
  docstrings.
- **Testes:** charset (letra de outro idioma, byte fora da faixa, byte repetido), manifesto (válido e seis
  inválidos), o "sem japonês" agora anda pelos idiomas (todo arquivo tem de estar no manifesto) e um teste que
  confere o `mod.ini` do mod oficial com o `language.json`. 54 testes ok.

**Verificação:** `text.py apply` + `image.py apply` com `translations/pt-BR` numa cópia de `mods/CyberLifePlus`:
5619 linhas ok, 184 imagens, e `diff -r` com o mod atual: idêntico (o mesmo resultado de antes da mudança).

## 2026-10-31 — Traduções em qualquer idioma (fase 3: fonte em PNG)

- **O que a fonte do CyberLife é:** não uma edição da do jogo, e sim outra fonte inteira. `FONT12`: NFTR versão
  1.2 com 535 letras (ASCII, hiragana, os bytes A1–DF, símbolos de 2 bytes e katakana), célula 11×12; a do jogo
  tem 2205 letras (com kanji), célula 11×11, e nenhuma letra ASCII. O mesmo no `FONT12T` (2 bpp) e no `FONT8`.
  Comparando o desenho (sem as margens), só 1 letra do `FONT12` e 5 do `FONT8` são iguais às do jogo: o resto é
  desenho do CyberLife. A `RUBI8` (furigana) é a do jogo.
- **`tools/ntr/png.py`:** leitor de PNG sem biblioteca (tons de cinza, RGB, indexado, com ou sem alfa, 1–16 bits,
  os 5 filtros; entrelaçado é recusado com mensagem), e o gravador indexado que estava no `ntr/image.py` (agora
  com fundo opaco opcional).
- **`tools/ntr/font.py`:** `Nftr` lê o NFTR inteiro (FINF das versões 1.1 e 1.2, CGLP, CWDH, CMAP dos tipos 0, 1 e
  2) e o grava de novo com a mesma disposição. Folha PNG: 16 letras por linha, grade vermelha, tinta escura,
  colunas fora da largura da letra num tom claro; ao ler, escuro é tinta e claro/transparente não é (2 bpp: a
  escuridão escolhe o tom). JSON: o cabeçalho e uma linha por letra (código, a letra quando é ASCII ou do
  charset, `left`/`width`/`advance`). Um código novo que nenhum bloco cobre vai para um bloco do tipo 2.
- **`tools/font.py`:** `export` (as fontes que o mod muda; a do jogo só em `build/`) e `check`. O manifesto ganhou
  `fonts` (pasta, `font/` por padrão).
- **PT-BR:** `translations/pt-BR/font/` com `FONT12`, `FONT12T` e `FONT8` (144 KB).

**Verificação:** as 7 fontes (4 do jogo, 3 do mod) voltam byte a byte por NFTR → `Nftr` → NFTR e por NFTR → JSON
+ PNG → NFTR; as 3 de `translations/pt-BR/font/` dão os mesmos bytes do mod. Testes novos sem ROM
(`test_font.py`: ida e volta nas duas versões, JSON + folha, folha RGB salva por um editor, código novo no
tipo 2, JSON inválido; PNG indexado e RGB). 60 testes ok.

## 2026-10-31 — Traduções em qualquer idioma (fases 2 e 5: base, `translate.py` e o PT-BR inteiro em JSON)

- **Base:** gerar do retail puro não dá sem um regravador de scripts: o CyberLife aumentou 393 scripts do `eve`
  (strings traduzidas maiores que as japonesas) e redistribuiu o espaço das falas em 41 entradas do `evet`; os
  IDs dos JSONs são posições nesse layout. Decidido com o usuário: todo idioma é gerado sobre o layout do
  CyberLife. `translations/bases/CyberLife/` tem os patches do v1.0 (de `26e92e2`, os mesmos blobs do histórico)
  e um `base.json` com a origem; o manifesto ganhou `"base": "CyberLife"`.
- **Experimento:** v1.0 + fontes + textos + imagens do `translations/pt-BR` = o mod atual, menos 3 tabelas
  (`command.STR`, `item.STR`, `tacticscmd.STR`) em que só mudam sobras sem referência (as descrições da v1.2 que
  ficaram no lugar original quando a v1.5 as regravou em pares no fim do arquivo); o que o jogo lê é igual.
- **`tools/translate.py`:** `new` (pasta do idioma com o manifesto, as fontes e o charset de outro idioma),
  `todo` (em `build/translate/<idioma>/todo/`: por grupo, o lugar, o espaço, o japonês e o texto de referência,
  e `.json` com a referência para copiar e traduzir; também as falas que só a base tem e, com `--japanese`, as
  ainda em japonês), `check` (fontes, falas e imagens sem gravar o mod) e `build` (base → fontes → falas →
  imagens → `mod.ini` gerado do manifesto → `mod.py check`; `--install` em `mods/<mod>`, mantendo o `LEIA-ME`;
  `--zip`). `text.py` e `image.py` ganharam `apply`/`check` como funções. O `mod.ini` gerado leva
  `type = translation` e `language = pt-BR` (o jogo e o launcher leem o `mod.ini` por chave e ignoram as novas).
- **`text.py export`:** as falas que o mod tem traduzidas e o JSON não, quando o `apply` as gravaria de volta
  com os mesmos bytes e o `check` as aceita (`written`/`as_written`/`line_problems`; nomes de técnica e legendas
  voltam de largura cheia para ASCII). Acrescenta no fim dos arquivos sem reformatar os existentes. Resultado:
  **9.641 falas** (25 arquivos novos: 3101–3112, 3250, 3251, 3300, 3510, 3610–3618, 3700, `games`), 15.260 no
  total. Ficam só na base 224 (o `check` não as aceita como estão: 4 linhas numa caixa, 1 byte a mais, sobras
  de bytes; legendas e rótulos de overlays escritos de outro jeito).
- **`apply` não regrava a fala que o mod já tem igual:** sem isso, exportar mudava bytes depois do NUL (o
  `apply` zera o resto do espaço, e as falas do CyberLife tinham sobras ali).

**Verificação:** `translate.py build pt-BR` (1 min 10 s) comparado com `mods/CyberLifePlus` em todos os 79.610
lugares de texto que o `text.py` conhece: 0 diferenças no que o jogo lê. Os `.bps` diferem em 16 tabelas só por
bytes depois do NUL (sobras do CyberLife mantidas onde a continuação reescreveu o mesmo texto, e as sobras da
v1.2). `check pt-BR`: 15.260 falas ok, 184 imagens ok (31 s). `new xx` + `todo xx --only 3204,item`: 2.351
lugares listados. 60 testes ok.

## 2026-10-31 — Traduções em qualquer idioma (fase 4: imagens por PNG)

- Até aqui uma tradução só **escrevia texto** sobre a imagem do jogo (`images.json`). Agora uma imagem inteira pode
  ser redesenhada: `translations/<idioma>/images/<arquivo>/<entrada>.png` (o mesmo caminho que o
  `image.py export` escreve; manifesto `pictures`, `images/` por padrão). As edições do `images.json` da mesma
  entrada são desenhadas por cima.
- **`Picture.draw_png`** (`tools/ntr/image.py`): lê qualquer PNG que um editor salve (do `ntr/png.py`) e volta
  cada pixel para um índice da paleta que ele pode usar (no 2D de 4 bpp, os 16 do banco da célula; no 3D, a
  textura). Se a cor é a mesma do pixel original, fica o índice dele (a ida e volta é exata mesmo com cores
  repetidas na paleta); transparente vira o índice 0 do banco; cor fora da paleta pega a mais próxima, com
  aviso da quantidade. Tamanho diferente do da imagem é erro.
- **`translate.py images <idioma>`:** exporta as imagens da base (ou do jogo, `--retail`) em PNG para
  `build/translate/<idioma>/images/`, no layout que a pasta `images/` espera.

**Verificação:** idioma de teste com o `OPDN_B02.PAC_` (`pic3d/option`) exportado da base e "editado" como RGBA
(um retângulo pintado): o `build` muda só o `option.SPL`/`.SPD`, a imagem do mod tem exatamente os pixels
desenhados e as outras 3 entradas do arquivo ficam iguais às da base. Testes sem ROM: textura 3D (o próprio PNG
do export não muda nada; cor da paleta; cor fora dela; transparente; tamanho errado) e 2D com banco de paleta;
`test_translate.py` (`mod.ini` gerado, `new`, nomes recusados, base desconhecida). 65 testes ok.

## 2026-10-31 — Traduções em qualquer idioma (fase 6: documentação, launcher e teste no jogo)

- **`docs/TRADUZIR.md`** (novo): o guia para quem traduz, só com `.json` e `.png`: passo a passo (`new` → letras e
  fonte → `todo` → `check` → `build`), a pasta do idioma, os campos do `language.json`, os bytes livres para as
  letras (A1–DF; quais o PT-BR usa; CF e DF reservados), como desenhar na folha da fonte, as regras dos textos,
  as duas formas de traduzir imagens, o que a base implica (o que não for traduzido aparece em português;
  créditos) e o que ainda não dá (vídeos, ARM9, gerar do retail puro, letras de 2 bytes).
- `TRADUCAO.md` ("Como continuar" agora pelo `translate.py`; o `mods/CyberLifePlus/` é gerado e não se edita à
  mão; checklist: seção "Outros idiomas e ferramentas" e o 0x201C visto no jogo), `MODS.md` (tipo tradução,
  `type`/`language` no `mod.ini`, próximos passos), `LEIA-ME.md` do mod, `DESENVOLVIMENTO.md` e os dois README.
- **`translate.py todo`** do próprio PT-BR lista só o que a base tem e (com `--japanese`) o que ainda está em
  japonês; no `.json` do `todo`, um lugar ainda em japonês leva o japonês (o `check` o recusa até ser traduzido;
  `""` o pularia em silêncio).
- **Launcher:** a página Mods lê `type` e `language` do `mod.ini`: "Tradução (pt-BR)" nos detalhes e o código do
  idioma ao lado da versão na lista. Compila sem avisos (Linux).

**Teste no jogo:** idioma `xx` com `ñ` no byte B5 (desenhado nas três fontes a partir do `n` e do til do `ã`) e
"Mochila"/"Dados" do menu de campo (listas do `ov000`) como "Mochiña"/"Daños"; `translate.py build xx --install`,
sessão sem janela com o `foxperks-1.sav` até o menu de campo (quadro 3450): os dois rótulos aparecem com o `ñ`
desenhado. Na faixa de cima, "Converse com o pessoal!" aparece como "cam" — igual com o mod atual (objetivo do
opcode 0x201C, já no checklist). Idioma e mod de teste apagados.

**Verificação final:** `translate.py build pt-BR` do zero: 15.260 falas ok, 184 imagens, `mod.py check` ok, e os
79.610 lugares de texto leem igual ao `mods/CyberLifePlus` atual. 65 testes ok.

**Não feito:** o executável do `translate.py` (PyInstaller) para quem não tem Python; conferir na release que o
`mods/CyberLifePlus` é o `build`; o `mods/CyberLifePlus` não foi reinstalado (o `build` dá o mesmo texto; os
bytes diferem só depois dos NUL). Nada commitado.

## 2026-10-31 — Idiomas novos sobre o jogo original (só o PT-BR na base do CyberLife)

- Pedido: só o PT-BR fica sobre a base do CyberLife; um idioma novo parte do jogo japonês, ou duplica o PT-BR e
  vai trocando. Decidido com o usuário: as letras latinas de um idioma novo começam como as do PT-BR.
- **Fonte em camada:** a fonte do jogo não tem ASCII. Um JSON de fonte com `"layer": true` tem só as letras do
  idioma; o `build` as desenha sobre a fonte da base (`Nftr.with_layer`): a célula fica a maior das duas (FONT12:
  11×11 do jogo → 11×12; FONT12T: 12×13), as letras do jogo são alinhadas no topo e mantêm os índices (a letra
  padrão do FINF continua certa), uma letra que o jogo já tem é trocada no lugar e uma nova entra no bloco de
  tipo 2; o cabeçalho (linha de base, altura) é o da camada. `Nftr.subset` e `font.py export --layer` tiram as
  letras latinas: ASCII, A1–DF, a pontuação de 0x8140–0x81FC (sem ela, `‥` e `，` das legendas faltavam) e as
  letras e números de largura cheia. Nada do jogo vai para o repositório.
- **`translate.py new`:** por padrão, sem `base` (o jogo), o charset do PT-BR e a camada latina (FONT12: 219
  letras; sobre o jogo, 2361). `--duplicate pt-BR` copia a pasta inteira, com a base.
- **`text.py place_map`:** os lugares do layout do CyberLife no do jogo (os registros de um script estão na mesma
  ordem nos dois; os ponteiros "@deslocamento,tamanho" também). O `todo` de um idioma sobre o jogo converte os
  lugares do PT-BR: 3.328 mudam, nenhum se perde.
- **Falha corrigida no `script_slots`:** nos 393 scripts que o CyberLife aumentou, o "original" de uma string era
  o próprio texto do mod (as posições não batem), então elas pareciam não traduzidas e o `export` as pulava (o
  "Raimon" da faixa de cima era uma). Agora o original é o registro de mesma ordem no jogo: o `export` trouxe mais
  437 strings (15.697 falas no PT-BR).

**Verificação:** idioma `es` sobre o jogo com o texto inteiro do PT-BR (lugares convertidos): 15.600 de 15.697
cabem; as 97 que não cabem são strings de script (nomes de lugar e objetivos que o CyberLife aumentou). `build`
(158 patches) e sessão sem janela até o menu de campo: faixa de cima com "Raimon" e o objetivo, cartão e menu em
português, com as letras da camada sobre a fonte do jogo; continuam em japonês as imagens (o `es` não as tinha),
os nomes dos jogadores e os perfis (sem conversor; no PT-BR vêm da base). `build pt-BR` depois do novo export: os
79.610 lugares leem igual ao mod atual. Teste apagado. Testes novos (camada sobre uma fonte, `subset`, `new`
sobre o jogo, `--duplicate`): 67 ok.

## 2026-10-31 — Nomes dos jogadores e strings de script que crescem (idiomas sobre o jogo original)

- Pedido: resolver as duas pendências de um idioma sobre o jogo: os nomes dos jogadores e as strings de script
  maiores que as japonesas.
- **Jogadores:** `unitbase.dat` (2.582 × 0x68): nome completo +0x00 (28), nome das listas +0x1C (16; no jogo, o
  apelido em kana), leitura +0x2C (32), índice do perfil (× 32 no `unitbase.STR`) em +0x66 (bate com 2.374
  strings). `unitbase_npc.dat` (512 × 0x50): nome +0x00, nome curto +0x10, leitura +0x20. Entraram em `RECORDS`,
  com a largura de cada campo medida só contra os originais dele (`FIELD_RULES`; misturar os campos deixava o nome
  com a largura da leitura). O `unitbase.STR` entrou como as descrições (`DESCRIPTIONS`, pares, relocável para o
  fim do `.STR`); os perfis japoneses têm até 110 bytes. O `export` trouxe 5.729 nomes do CyberLife (`unitbase.json`,
  `unitbase_npc.json`; 21.426 falas no PT-BR); ficam na base 44 perfis em largura cheia e 68 nomes 1–7 px mais
  largos que o maior japonês do campo.
- **Strings de script:** `ssd_rewrite` (`ntr/text.py`) reescreve o script com as strings novas: o registro
  aumenta (alinhado em 4, até 252), os seguintes andam, o cabeçalho ganha os tamanhos (palavras 2 e 5); o código
  fica igual (como o CyberLife fez: no 31200000, registro 123 de 40 → 48 bytes, palavras 2 e 5 + 8, código
  idêntico). O limite de cada string é a maior japonesa da mesma instrução (`script_rooms`): se o jogo copia o
  texto para um campo fixo, a maior japonesa cabe nele (lugar 0x4037: 23 bytes, campo do save 0x20; objetivo
  0x201C/0x201D: 43, campo 0x40). O `apply` junta as strings de cada script e o reescreve uma vez.

**Verificação:** idioma `es` sobre o jogo com o texto inteiro do PT-BR (lugares convertidos): as **21.426 falas
cabem** (antes 97 não cabiam). `build` (161 patches); nos 95 scripts que cresceram (até 12 bytes), o código, a
quantidade de registros, os ponteiros "@" e o cabeçalho batem com os do jogo. No jogo (`foxperks-1.sav`): o
cartão do jogador com "Satoru Endo"/"Endo", a lista dos Amigos em latim e um perfil de teste em português com
acentos, em pares, inteiro na caixa; com o `runmelonds-1.sav` (cap. 11), o campo com as falas em português e o
lugar gravado no save trocado pelo dos scripts (24 bytes). O título da rota de batalha continua em japonês
(`BattleRouteTitle.dat`, sem conversor, também no PT-BR). `build pt-BR`: os 91.265 lugares leem igual ao mod
atual. Teste do `ssd_rewrite` sem ROM; 68 testes ok. Idioma de teste apagado.

## 2026-10-31 — Documentos com nome em inglês, cada um em inglês e em português

- Pedido: todo `.md` com nome em inglês (`README.md` no lugar de `LEIA-ME.md`), o principal em inglês e a versão em
  português ao lado em `.pt-BR.md`, como o `README.md`/`README.pt-BR.md` da raiz. Decidido com o usuário: o diário só
  muda de nome (fica em português, com um `DIARY.md` curto em inglês que aponta para ele), e daqui em diante uma
  mudança num documento vai para as duas versões.
- **Nomes:** `DESENVOLVIMENTO.md` → `DEVELOPMENT`, `GRAFICOS.md` → `GRAPHICS`, `TRADUCAO.md` → `TRANSLATION-STATUS`,
  `TRADUZIR.md` → `TRANSLATING`, `MODS.md` e `REMASTER.md` (já em inglês), o `LEIA-ME.md` do CyberLifePlus →
  `README`; cada um como `X.pt-BR.md` (o texto de antes) e `X.md` (traduzido). `DIARY.md` → `DIARY.pt-BR.md`.
- **Referências:** nos documentos em português os links vão para as versões `.pt-BR.md`; no código, nos comentários
  e nos documentos em inglês, para as versões em inglês (`CMakeLists.txt`, `tools/*.py`, `mods/CyberLifePlus/mod.ini`).
  As notas da release (`tools/changelog.py`, em português) apontam para o `DIARY.pt-BR.md`, e as mensagens em
  português do launcher e o `launcher/LEIA-ME.txt` para o `MODS.pt-BR.md`. Os `.txt` da release (`LEIA-ME.txt`,
  `TERCEIROS.txt`) não são `.md` e ficaram. As entradas antigas do diário não foram reescritas (citam os nomes de
  quando foram escritas).
- O README em inglês deixou de dizer que a documentação é em português; os dois README listam o `TRANSLATING`.
  Cada versão tem no topo o link para a outra.

**Verificação:** todos os links relativos dos `.md` (menos o diário) apontam para arquivos que existem, fora os do
GitHub (`../../releases`, `../../issues`). Launcher compila sem avisos; 68 testes ok.

## 2026-10-31 — `docs/` em subpastas

- Pedido: organizar os `.md` de `docs/` em subpastas. Ficou `development/` (`DEVELOPMENT`, `DIARY`), `modding/`
  (`MODS`, `TRANSLATING`, `TRANSLATION-STATUS`) e `graphics/` (`GRAPHICS`, `REMASTER`), cada um com a versão
  `.pt-BR.md`; `assets/` continua onde estava (o README o usa).
- Os links relativos dos `.md` foram recalculados a partir do lugar novo de cada arquivo, e as menções a
  `docs/<nome>` no código, nos comentários, no launcher (mensagens e `LEIA-ME.txt`/`README.txt`), no
  `tools/changelog.py` e nos READMEs passaram para o caminho novo. As entradas antigas do diário ficaram como estavam.

**Verificação:** nenhum link relativo quebrado nos `.md` (fora os do GitHub, `../../releases` e `../../issues`);
nenhuma menção ao caminho antigo fora do diário; launcher compila sem avisos; 68 testes ok.

## 2026-10-31 — Fase 1 dos gráficos: SMAA 1x

- Pedido: seguir a próxima etapa do `GRAPHICS.md`. Os itens "decidir se o FXAA/FSR 1 ficam" são escolhas do
  usuário; o próximo item de código era o SMAA 1x (`post_aa = smaa`).
- **Shaders:** o `SMAA.hlsl` do iryoku/smaa (MIT, commit 71c806a) entra sem mudanças em `runtime/shaders/smaa/`, com
  o `AreaTex.h` e o `SearchTex.h`; licença em `runtime/shaders/LICENSE-smaa.txt` (o `release.py` copia para
  `licenses/smaa.txt`, e o `TERCEIROS.txt` ganhou a entrada). `smaa.hlsli` tem as macros de porte: o SDL liga cada
  textura com o seu sampler (t0/s0 é a textura desenhada, t1/s1 em diante as do render state), então a textura `x`
  é lida com `x_sampler`; cada passe diz qual é (`SMAA_PASS_EDGES`/`_WEIGHTS`/`_BLEND`) e os samplers das funções
  que ele não chama apontam para um sampler de mentira, que os compiladores descartam (conferido no SPIR-V e no
  DXIL). Preset high. Três passes: `smaa_edges` (bordas por luma; só conta borda entre dois pixels da máscara do 3D,
  então o HUD 2D nunca é misturado), `smaa_weights` (pesos, com as texturas de área e de busca) e `smaa_blend`
  (mistura; o 2D é copiado e a máscara segue no alpha, para o FSR 1 depois).
- **`tools/shaders.py`:** também tira os bytes do `AreaTex.h` (160×560, R8G8) e do `SearchTex.h` (64×16, R8) para o
  `shaders_embedded.h` (`kSmaaAreaTex`, `kSmaaSearchTex`); o header foi de 142 KB para 754 KB. Os shaders que já
  existiam saíram iguais.
- **`host.cpp`:** o `GpuPass` ganhou o número de samplers e as texturas extras do render state (`bound`); o
  `pass_state` refaz o render state quando elas mudam (a textura dos pesos é refeita quando o tamanho do quadro
  muda; o tamanho entra na comparação para um endereço reaproveitado não enganar). `smaa_lookup` cria as duas
  texturas de consulta (RGBA, pelo SDL_Renderer, e o `SDL_GPUTexture` por `SDL_PROP_TEXTURE_GPU_TEXTURE_POINTER`)
  e os samplers (área linear, busca point). `run_smaa` faz os três passes por tela; o de bordas limpa o alvo antes
  (o SMAA descarta os pixels sem borda; `run_pass` ganhou `clear`). Mudar o `post_aa` agora zera também o
  `post_frame`: com o jogo pausado o número do quadro não anda, e trocar FXAA por SMAA no menu podia deixar a
  imagem do passe anterior.
- **`[video] post_aa = off|fxaa|smaa`**: comentário do `boej.ini` padrão, aviso de valor desconhecido e o combo
  "Anti-aliasing" (launcher e menu de pausa) com SMAA.
- **Resultado** (campo, quadro 3400, sem mod): o SMAA alisa as linhas do campo, o muro inclinado e a borda da
  sombra melhor que o FXAA. Também amolece a pixel art do personagem, mais ou menos como o FXAA (no recorte do
  personagem em 1×, 2,0% dos pixels mudam com o SMAA e 1,5% com o FXAA). Na imagem inteira, em RGB, muda 0,25% dos
  pixels em 1× e 0,09% em 3×.

**Verificação:** compila sem avisos no Linux e no cruzado para Windows; 68 testes ok. Linux (OpenGL): "post_aa needs
api = vulkan or d3d12 (now opengl); off" (a primeira versão ficava desligada sem avisar; corrigido) e `post_aa = foo`
avisa "is not off, fxaa or smaa". Windows, numa pasta em `%TEMP%` (`ie3-smaa`, já apagada), layout empilhado em 3×: Vulkan e
D3D12 abrem os três passes; sem AA as duas APIs saem idênticas e com SMAA também (0 pixels de diferença). A tela de
cima (2D) não muda. Layout largo com o 3D em 2× e SMAA + FSR 1 juntos no D3D12: abre os cinco passes e a imagem
sai certa. Atenção ao comparar capturas da janela: o BMP traz o alpha (a máscara), que difere em ~30% dos pixels
entre `off` e um passe; comparar com `-alpha off`.
**Não testado:** troca de `post_aa` com o menu de pausa aberto, mudança de `resolution_3d` com o SMAA ligado (o
caminho que refaz o render state da mistura), partida e desempenho medido.

## 2026-10-31 — Página Vídeo: só combinações compatíveis e configurações avançadas

- Pedido: no launcher, só deixar escolher configurações compatíveis entre si, e separar as avançadas numa parte da
  página Vídeo que expande e esconde.
- **Avançadas:** a API gráfica, o anti-aliasing e a ampliação do 3D foram para "Configurações avançadas" (um
  `CollapsingHeader` no fim da página, em `runtime/ui/ui.cpp`, que o launcher e o menu de pausa usam). A seção
  começa fechada, ou aberta se algum dos três não estiver no padrão (`api = auto`, `post_aa`/`upscaler = off`), e
  guarda o estado enquanto o programa está aberto. A API vem primeiro, porque as outras duas dependem dela.
- **Compatibilidade:** o anti-aliasing e o FSR 1 só existem na SDL_GPU. Com outra API, os dois combos ficam
  desligados (cinza, mostrando "Desligado") com a nota "precisam de Vulkan ou Direct3D 12 na API gráfica"; escolher
  uma API que não é a SDL_GPU grava `post_aa = off` e `upscaler = off`. No jogo, se a API escolhida é SDL_GPU mas o
  jogo abriu com outra, a nota diz que valem quando o jogo abrir de novo. O filtro de ampliação continua livre com
  o FSR 1: ele ainda vale para o 2D e para os lugares que o FSR 1 não amplia (telas pequenas da tela larga com o 3D
  acima de 2×). As outras dependências já eram respeitadas (tamanho da janela e múltiplos inteiros só aparecem
  sem a tela larga; Direct3D 11/12 só no Windows).
- A dica do anti-aliasing passou a comparar FXAA e SMAA, e as dicas tiraram o "só com Vulkan ou Direct3D 12" (agora
  é a nota).

**Verificação:** jogo e launcher compilam sem avisos no Linux e no cruzado para Windows. Capturas do launcher
(`IE3_LAUNCHER_TAB=1`, `IE3_LAUNCHER_SHOT`, com uma rolagem temporária até o fim da página, já removida): com `api =
auto`, a seção fechada; com `vulkan` + `smaa`, aberta, com SMAA escolhido; com `opengl` + `smaa` (editado à mão),
aberta, os dois combos desligados mostrando "Desligado" e a nota.
**Não testado:** o menu de pausa (o mesmo código), clicar no cabeçalho e trocar de API pelo combo (o que desliga os
dois).

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.30 deste código
(`tools/release.py`, com o SMAA e a página Vídeo nova): launcher, `SDL3.dll`, `sdk/` (o antigo apagado inteiro),
`licenses/` (agora com o `smaa.txt`), `achievements/` e os três `.txt`. `boej.ini`, saves, savestates, mods e cache
mantidos (o mod ligado continua o `mod-CyberLifePlus-1.15.zip`). `--prepare` depois de apagar `cache/build.stamp`:
190 arquivos em 54,3 s, 62,2 s no total. O `boej.ini` dela está com `api = d3d12`, `resolution_3d = 4`, `post_aa` e
`upscaler = off`.

## 2026-10-31 — Página Vídeo: notas por opção e mais itens nas avançadas

- Pedido: no anti-aliasing e na ampliação do 3D, deixar só o começo da descrição e pôr uma nota sutil sobre a
  opção escolhida embaixo do combo; levar a resolução do 3D e o filtro de ampliação para as configurações
  avançadas; a seção escondida por padrão, aberta só se o usuário a deixou aberta da última vez.
- **Descrições:** anti-aliasing: "Suaviza os serrilhados do 3D; o HUD e os textos não mudam."; ampliação do 3D:
  "Amplia o 3D até o tamanho da janela.". Embaixo do combo, em itálico pequeno (`italic_note`, como a da API), uma
  frase por opção: Desligado / FXAA (leve, amolece o 3D inteiro, a pixel art também) / SMAA (alisa melhor as bordas
  da geometria e mexe menos no resto; a pixel art também amolece um pouco); Desligado (o filtro de ampliação amplia
  o 3D) / FSR 1 (perto de bem mais alto com o 3D em 2× ou 3×, substitui o filtro no 3D, pode arredondar a pixel
  art). Com uma API sem SDL_GPU, as notas por opção somem e fica só a de "precisam de Vulkan ou Direct3D 12".
- **Avançadas:** resolução do 3D, filtro de ampliação, API gráfica, anti-aliasing, ampliação do 3D, nessa ordem. O
  estado da seção agora fica no `boej.ini` (`[ui] video_advanced`, padrão `false`, com comentário no `boej.ini`
  padrão): clicar no cabeçalho grava. Sai a regra anterior de abrir sozinha quando algo não estava no padrão.

**Verificação:** jogo e launcher compilam sem avisos; o jogo lê `[ui] video_advanced` sem aviso. Capturas do
launcher (rolagem temporária, já removida): sem a chave e com `api = vulkan`, a seção fechada; com `video_advanced =
true`, aberta com as cinco linhas e as notas de SMAA e FSR 1; com `opengl`, os combos desligados e só a nota da API.
**Não testado:** clicar no cabeçalho (gravar o estado) e o menu de pausa.

**Pasta de teste do Windows** atualizada de novo (release 0.1.30 deste código: launcher, `SDL3.dll`, `sdk/`,
`licenses/`, `achievements/`, `.txt`; `boej.ini`, saves, savestates, mods e cache mantidos). `--prepare` depois de
apagar `cache/build.stamp`: 190 arquivos em 42,2 s, 49,2 s no total. O `boej.ini` dela não tem `video_advanced`
(vale `false`, a seção começa escondida).

## 2026-10-31 — Filtro de ampliação com nota por opção; "Presença no Discord"

- Pedido: descrição mais curta no filtro de ampliação, com uma nota por opção embaixo do combo como nos outros; na
  página Launcher, tirar a descrição do status no Discord e chamá-lo "Presença no Discord".
- **Filtro:** descrição "Como as telas são ampliadas até a janela."; notas: Nítido (pixels) = cada pixel vira um
  bloco nítido, em escalas não inteiras alguns saem maiores; Suavizado = mistura os pixels vizinhos, a imagem
  inteira fica macia; Nítido suave = pixels nítidos e todos do mesmo tamanho, só com as bordas suavizadas; LCD =
  nítido suave com a grade da tela do DS por cima.
- **Discord:** `discord_row` (página Launcher e Atalhos do menu de pausa) virou "Presença no Discord" / "Discord
  presence", sem descrição. O `LEIA-ME.txt` e o `README.txt` do launcher citam o nome novo.

**Verificação:** jogo e launcher compilam sem avisos; capturas do launcher (com ajustes temporários de rolagem e de
página, já removidos): o filtro em LCD com a nota embaixo, e a página Launcher com "Presença no Discord" sem
descrição. Pasta de teste do Windows atualizada de novo da mesma forma (`--prepare`: 190 arquivos em 42,2 s, 48,8 s
no total). **Não testado:** o menu de pausa.

## 2026-10-31 — Comparação das configurações de vídeo numa técnica

- Pedido: rodar a técnica do savestate do slot 2 da pasta de teste do Windows com várias configurações de vídeo e
  salvar uma captura de cada.
- Numa cópia em `%TEMP%` (já apagada; o slot 2 virou o slot 1 da cópia, o save `runmelonds-1.sav` copiado), com o
  `boej.exe` da pasta de teste e o mod 1.15: a técnica é a Jet Stream, seguida da defesa Great Barrier Reef e do
  gol (quadros ~10 a ~1450 depois de carregar). Onze configurações, cada uma rodando até o quadro 1450, com a
  janela gravada no quadro 100 (close no jogador, estádio atrás, texto 2D por cima): 1× nearest / sharp / LCD
  (D3D11), 1× SMAA, 4×, 4× FXAA, 4× SMAA, 2× FSR 1, 2× SMAA + FSR 1, 4× FSR 1, 4× SMAA + FSR 1 (D3D12). O log de
  cada uma confirma a API e os passes abertos.
- Saída em `C:\Games\ie3-teste\ie3ogre-recomp\screenshots\comparacao-tecnica\` (PNG, 2176×1224, alpha removido) e
  `comparacao-rosto.png` (o rosto recortado das onze, lado a lado). O aviso "Slot 1 loaded" aparece no canto da tela
  de cima em todas.

## 2026-10-31 — Objetivo do save em outro idioma: opcodes que faltavam

- Pedido: com o CyberLifePlus desligado, o `runmelonds-1.sav` (合宿所 1F) ainda mostra o objetivo como "????"; o
  lugar e o "もくてき" já eram corrigidos.
- **Causa:** decifrando o save, o objetivo gravado é "This is the final battle!" (linha que o CyberLife deixou em
  inglês). Ele é o registro 3 de um **0x201A** do evento 32112400 (original "さあ　これが最終決戦だ！"), e o
  `saved_strings` só pareava objetivos de 0x201C/0x201D. Varrendo o `eve.pkb` original, há objetivos (registro 3)
  em 0x2019 (8), 0x201A (9), 0x201C (105), 0x201D (102) e 0x2024 (1).
- **Correção (`mods.cpp`):** `kObjectiveOps` com os cinco opcodes; o registro 3 de qualquer um deles entra na tabela.

**Verificação:** compila sem avisos (Linux e Windows). Sessão sem janela com uma cópia do `runmelonds-1.sav`, até o
campo (A até o quadro 1700):
- Sem o mod: tabela com 522 textos de outras versões (antes 508); três trocas no quadro 1726 (objetivo de 25 para
  24 bytes); a faixa mostra "合宿所　1F", "もくてき" e "さあ　これが最終決戦だ！".
- Com o mod: nenhuma troca; "Alojamento 1P", "Objetivo" e "This is the final battle!".

**Pendente (fora desta mudança):** "This is the final battle!" continua sem tradução no PT-BR
(`eve:32112400:65412`), e o `ssd_objectives` do `tools/ntr/text.py` só reconhece 0x201D, então os objetivos dos
outros quatro opcodes não passam pelo `objective_fit`.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.31 deste código
(`tools/release.py`, com a correção acima; no `sdk/` só mudam o `mods.cpp` e o `version.txt`): launcher, `SDL3.dll`,
`sdk/` (o antigo apagado inteiro), `licenses/`, `achievements/` e os três `.txt`. `boej.ini`, saves, savestates, mods
e cache mantidos (o mod continua o `mod-CyberLifePlus-1.15.zip`). `--prepare` depois de apagar `cache/build.stamp`:
190 arquivos em 46,8 s, 53,8 s no total.

## 2026-11-04 — Objetivos dos outros opcodes no `text.py` (mod 1.18)

- Pedido: seguir com a próxima tarefa da tradução. Escolhida a pendência do passo anterior: o `ssd_objectives` do
  `tools/ntr/text.py` só reconhecia os objetivos do 0x201D, então os de 0x2019, 0x201A, 0x201C e 0x2024 não
  passavam pelo `objective_fit` (o "Converse cam" do `foxperks-1.sav`) e "This is the final battle!" seguia em
  inglês.
- **`text.py`:** `OBJECTIVE_OPS` com os cinco opcodes (os mesmos do `kObjectiveOps` do `mods.cpp`), e o
  `ssd_objectives` passou a usar o `ssd_opcodes` em vez de procurar `1D 20` de 4 em 4 bytes. Os 102 objetivos de
  antes continuam; são 225 agora.
- **Os 123 novos:** com a mudança, o `check` recusava 29 (os espaços que o `objective_fit` põe também ocupam
  bytes). Uns 80 estavam no inglês do CyberLife ("Training! Go to japan field!", "Remains evidences was robbed!") e
  os outros em português com espaços postos à mão no meio das palavras para fugir da sobreposição ("Ajude o garo
  to!", "Hibiki está es perando!"). Todos traduzidos do japonês no padrão dos objetivos do 0x201D (frases curtas,
  "Vá ao albergue", "Estádio Hidra/Pavão/Tartaruga", "Fale com a Aki"), com a mesma tradução quando o japonês já
  tinha uma (ex.: "Cadê o treinador? Pergunte à Aki!", "Treino! Vá ao rio!"). Cada um conferido com o
  `objective_fit` e o limite de bytes do lugar (38 a 43); os que passavam do limite foram encurtados ("Um guia do Catar! Ao
  alojamento!" nos lugares de 38 bytes).
- Mod CyberLifePlus **1.18** (`language.json`, README nos dois idiomas), gerado com `translate.py build pt-BR
  --install`: só mudam o `eve.pkb.bps` e o `eve.pkh.bps`.

**Verificação:** `translate.py check pt-BR`: 21.426 linhas ok, 0 com problema; testes do `tools/tests` (68) ok.
Sessões sem janela com o mod de dev (`clp-dev`) e cópias dos saves da pasta de teste do Windows: no
`foxperks-1.sav` (campo da Raimon, quadro 3400) o objetivo é "Velhos amigos! Converse com eles!", sem letras
sobrepostas; no `runmelonds-1.sav` (Alojamento 1P, quadro 2000) "Agora é a batalha final!" (o save guarda o texto
em inglês e o port troca pelo do mod em uso). **Não vistos no jogo:** os outros 121.

## 2026-11-04 — As 9 legendas de vídeo em japonês (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Escolhidas as 9 legendas dos vídeos (`movie/txt`) que o
  CyberLife deixou em japonês, em 8 cenas.
- O CyberLife juntou e reescreveu frases nessas cenas (várias legendas dele ficaram vazias, e o texto de uma vai
  para a seguinte), então cada tradução foi feita para fechar com as vizinhas, e não só com o japonês:
  - `a3m02a:28`, depois de "Fim de jogo!": "Vitória com um hat-trick!";
  - `a3m03a:2` (a Natsumi para o pai, entre "Sim, papai!" e "Tome cuidado!"): "Cuide de tudo por aqui.";
  - `a3m09a:3`: "Não fique parado!";
  - `a3m24a:0`, antes de "cerimônia de abertura" / "do Futebol Fronteira Internacional!": "Vai começar a";
  - `a3m35a:2`/`3`, antes de "e o que ele significava pra você!": "Lembre-se" / "do futebol";
  - `a3m38a:5`, depois de "Senhor Garshield, por favor,": "acompanhe-me até o seu lugar...";
  - `a3m84a:1`: "Começar o combate!", e o `a3m84a:0` do CyberLife ("Equipe Ogro!") virou "Time Ogre!" (glossário);
  - `a3m85a:5` (o Endo, assustado): "B-bisavô!?".
- Entram na 1.18 (ainda sem commit): README do mod nos dois idiomas e o checklist do TRANSLATION-STATUS.

**Verificação:** `translate.py check pt-BR`: 21.435 linhas ok, 0 com problema (cabem nos 248 px da legenda);
`build --install` muda só os 8 `.bps` de `movie/txt`. **Não visto no jogo:** as cenas são da história e a
galeria do save do teste não as libera.

## 2026-11-04 — Aviso de ficção (já traduzido) e eventos extras 3250/3251 (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit.
- **Aviso de ficção:** o texto não está em nenhum arquivo, overlay nem no ARM9 (busca dos bytes em Shift-JIS, com
  e sem LZ10). Numa sessão sem janela com um save novo (capturas a cada 100 quadros e o log `[fs] open file`), o
  aviso aparece no quadro ~3400 já em português: são as imagens `pic3d/script/atdn_02.pac_` ("Este jogo é uma obra
  fictícia…") e `mpd_m00.pac_` ("Os treinamentos e as técnicas especiais…"), que a base do CyberLife já muda. O item
  do checklist estava errado; marcado como feito.
- **Eventos extras 3250/3251** (fase 3), escolhidos no lugar: o passado do Fideo (cidade italiana, a Rushe cega na
  ponte, a promessa da cirurgia, a despedida da Orfeu no aeroporto) e o do Rococó (o cachorro, o mestre, os
  valentões, o Levin Murdoch, o aeroporto para Liocott). 170 falas em japonês (`translate.py todo pt-BR --japanese
  --only 3250,3251`) e 3 do CyberLife que só existiam na base (o `check` as recusava; uma tinha "IMPOSS<a6>VEL").
  - Nomes como na história: Rushe (o CyberLife a chama assim), Blasi, Levin Murdoch, Rococó, Satoru, "mestre".
    お兄ちゃん virou o nome (Fideo) ou "moço" quando ela ainda não o conhece.
  - 19 falas com o mesmo japonês de falas da história reaproveitam a tradução (a narração "E neste mesmo
    momento…", o locutor das eliminatórias, a fala das Grandes Ondas, o caderno de técnicas, os 11 jogadores, "Sim,
    mestre!" e o "Satoru Endo").
- As 221 falas só na base (eram 224) no checklist; README do mod nos dois idiomas.

**Verificação:** `translate.py check pt-BR`: 21.608 linhas ok, 0 com problema; o `todo` dos dois grupos ficou vazio;
`build --install` ok (versão 1.18). **Não visto no jogo:** os eventos extras (não se sabe ainda como abri-los a
partir do save do teste).

## 2026-11-04 — Blog: conversor no `text.py` e 90 textos (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Escolhido o blog (fase 3), que ainda não tinha conversor.
- **Formato:** `script/blogpost.dat`, 45 registros de 0x24E bytes (8 de cabeçalho, título em +0x08 com 66 bytes,
  texto em +0x4A com 516); `script/blogres.dat`, 64 comentários de 0x10A bytes (texto em +0x08, 258 bytes; 35 com
  texto). O CyberLife traduziu 5 posts e 5 comentários escrevendo como nas legendas dos vídeos (letras em largura
  cheia, o 0xCF em par com a letra seguinte), então o blog passa pelo leitor de furigana.
- **`text.py`:** `blogpost.dat` e `blogres.dat` em `RECORDS`, com `RECORD_DIRS` (a pasta `script/`, via
  `record_path`, também no `apply`) e `RECORD_BOXES` (linhas e largura por campo). Formato novo `BLOG` no
  `ntr/text.py`: o `subtitled` com `blog=True` aceita `\n` (quebra de linha de verdade; a legenda continua com uma
  linha só) e deixa um espaço comum depois de um acento. Teste novo em `test_subtitles`.
- **Larguras:** as do japonês (título 154 px, texto 6 × 172, comentário 2 × 161) recusavam as frases do CyberLife.
  Medidas na tela, numa sessão sem janela com o `foxperks-1.sav` (X, Dados, Blog, A, tocar no post em
  `TOUCH@150,53`): texto de x = 63 a 251, em 5 linhas pautadas; comentário de x = 2 a 193; título na lista de
  posts a partir de x = 30. Ficaram 1 × 200, 5 × 186 e 2 × 190; as 15 do CyberLife passam.
- **O comentário que sumia:** no primeiro build, o post do CyberLife aparecia igual, mas o comentário embaixo
  dele não. Os registros dos comentários não tinham mudado; nos posts, só mudava o espaço depois de um acento
  ("está no": o CyberLife grava `B2 20`, o `subtitled` gravava `B2 CF`). Com o `B2 20` (só no `BLOG`, para não
  mexer nas legendas já vistas no jogo), os 15 registros do CyberLife saem idênticos e a tela fica igual, byte a
  byte, à de antes.
- **Tradução:** os títulos e textos dos posts 15–44 (da Aki, da Haruna, da Fuyuka, da Natsumi e do Quatro Olhos,
  pelo jeito de falar) e os 30 comentários que faltavam. Nomes do diálogo: Satoru (マモルくん), Aphrodi, Dragões de
  Fogo, Hitomiko, Kurimatsu, Roniejo, Rococó, Cotarl, Time K, Time Garshield; 修練場 = centro de treinamento.
  Ficaram de fora os 10 posts automáticos (scout, contratação, entradas e saídas, downloads), cujo texto tem `%s`
  com o nome do jogador: no formato do blog o `%s` viraria largura cheia, e não se sabe como o nome entra ali.
- Docs: checklist do TRANSLATION-STATUS (blog feito, os posts automáticos e as imagens do blog pendentes, a regra
  técnica do blog, o levantamento em 88 %), as menções de "tabela sem conversor" no TRANSLATING e no MODS, nos
  dois idiomas, e o README do mod.

**Verificação:** `translate.py check pt-BR`: 21.713 linhas ok, 0 com problema; testes do `tools/tests` (68) ok;
`text.py survey`: blog em 88,1 % (3.443 → 409 caracteres em japonês). No jogo, o post e o comentário do CyberLife
iguais aos de antes (captura idêntica). **Não vistos no jogo:** os 90 textos novos (o save do teste só tem o
primeiro post).

## 2026-11-04 — Scout e rotas de batalha, 3611/3613/3618 (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Escolhido o grupo seguinte da fase 3.
- `translate.py todo pt-BR --japanese --only 3611,3613,3618`: 1.326 lugares em japonês, 269 textos únicos (o
  mesmo japonês ganha a mesma tradução; "こんにちは。" sozinho está em 58 lugares). 30 já tinham tradução em outro
  grupo (a máquina de busca do scout, o caderno de técnicas, os 11 jogadores) e foram reaproveitados, menos 4 que
  estavam em inglês do CyberLife.
- Os outros 239 traduzidos do japonês: os NPCs das escolas (Hakuren, Kasamino, Manyuuji e as lições dele, Yokato,
  Oumihara), das cidades de Liocott e do Japão (o G-Hunter Hiro, os cervos de Nara, os torcedores rivais, o caçador
  e o Velho da Montanha), as dicas do Scout Premium e de itens premium, os recepcionistas dos torneios, a máquina
  das rotas extras (que fala em pedaços, "VAMOS. AO. JOGO. EXTRA!"), os robôs do Dr. Killard, os soldados do
  Ogre, Chaos, Prominence e Diamond Dust. Termos: 超次元トーナメント = Torneio Especial (como na história),
  エクストラ対戦ルート = rota extra de jogos, プレミアム対戦ルート = rota premium, 対戦トーナメント = modo torneio,
  エキシビション対戦ルート = rota de exibição, イナズマ２ = IE2. Nas dicas de scout, os nomes como na lista de
  jogadores: Rinka (キャン), IQ, IC, Geibo, Daikko, Zagomel, Nyuui (ミルク).
- O `check` recusou 4: dois longos demais (encurtados) e dois com "º" ("1º andar"), que a fonte não tem
  ("primeiro andar").
- Depois, as falas que o CyberLife deixou em inglês nesses grupos: 37 textos únicos em 204 lugares (as 5 frases
  da máquina de contratação, em 32 lugares cada; "Ask me if you want rebattle this battleroad!"; "We had most
  training, Prominence."), traduzidas do japonês. "Mugen the Hand!" ficou (é a técnica). Mais a única fala que só
  existia na base (o guia do torneio, número 2).

**Verificação:** `translate.py check pt-BR`: 23.040 linhas ok, 0 com problema; o `todo` dos três grupos ficou
vazio; `text.py survey`: scout e rotas de batalha em 100 % (antes 16 %). **Não visto no jogo:** nenhum desses NPCs.

## 2026-11-04 — NPCs da Raimon e de Inazuma, 3610/3615 (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Os NPCs das cidades (36xx) são 2.164 lugares (3616: 1.030,
  3617: 654, 3615: 478, 3610: 2); feito o 3615 (Raimon, cidade de Inazuma, escolas do Japão) e o 3610.
- 202 textos únicos em 478 lugares, mais as 2 mensagens do 3610 ("%s vai junto com você!", "%s entrou no
  time!"). As 21 frases da máquina de busca do scout reaproveitam a tradução do passo anterior. O resto traduzido
  do japonês: o fã-clube do Goenji (em cada jogo, "mas o Fideo também é um charme"), os clubes da Raimon (rádio,
  jornal, tênis, dança limbo), as dicas de treino e de controle, as do Scout Premium e dos itens premium (nomes da
  lista de jogadores: Lika, Shimizu, Tsugunaga, Sugaya, Natsuyaki do Berryz, Susumu, Saiji; Desalmado), a menina
  dos trens, a docearia da vovó Oyone. 2→3 virou "2-3" (Scout Premium 2-3, Itens Premium 2-3). O trocadilho
  デザート (deserto/sobremesa) dos Leões do Deserto ficou "Soa como uma sobremesa gostosa!" / "Deserto não é
  sobremesa?".
- O `check` recusou 4 com "º" ("100º chute", "1º ano"): por extenso.
- Depois, 46 lugares que o CyberLife deixou em inglês nesses grupos: a máquina de contratação (35, com a tradução
  dos 361x) e os convites das escolas para o jogo extra ("Play versius Kidokawa!"), traduzidos do japonês.

**Verificação:** `translate.py check pt-BR`: 23.520 linhas ok, 0 com problema; o `todo` do 3610 e do 3615 ficou
vazio; `text.py survey`: NPCs das cidades em 20,8 % (antes 2,3 %). **Não visto no jogo:** uma sessão sem janela
andando para a direita no campo da Raimon (`foxperks-1.sav`) só chegou à Aki, que tem uma fala da história.

## 2026-11-04 — NPCs das cidades, 3617 (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Feito o 3617, o menor dos dois grupos de NPCs que faltavam.
- 654 lugares, 433 textos únicos ("こんにちは。" em 103 lugares): os idosos (o casal "dupla" de Vento, a senhora que
  fala dormindo), as crianças (do Super Onze, da Unicorn, do Roniejo, do Teres, o menino cujo pai esquece os jogos,
  a história de medo do ícone MAX), os lojistas, a Emi do maid café, os médicos e enfermeiras (o Dr. Goenji), os
  policiais ("Sou um policial sabichão!"), os da Imperial e as dicas de scout e itens (nomes da lista: Atarou,
  Usuke, Genda, Sakuma, Zohan, Koma, Kido; técnicas em romaji: God Cannon, Death Zone 2, Bunshin Death Zone,
  Bunshin Penguin). キーマン = craque (como no menu da partida), アラヤ監督 = treinador Araya, 影山総帥 =
  comandante Kageyama. Entrou também a única fala do grupo que só existia na base (os 4 tipos de minibatalha).
- O `check` recusou 12: 6 "じーっ…" e outras falas curtas sem espaço (11 bytes), três 1–2 bytes acima, e dois
  "2º andar" (por extenso).
- Depois, 7 falas de loja que o CyberLife deixou em inglês ("Welcome to the Big Shop!", "Thank you all!"),
  traduzidas do japonês.

**Verificação:** `translate.py check pt-BR`: 24.174 linhas ok, 0 com problema; o `todo` do 3617 ficou vazio;
`text.py survey`: NPCs das cidades em 47,7 % (antes 20,8 %). **Não visto no jogo.**

## 2026-11-04 — NPCs das cidades, 3616 e 3620 (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Feito o 3616, o último e maior grupo de NPCs: 1.030 lugares,
  624 textos únicos ("こんにちは。" em 64), traduzidos em três blocos e conferidos pela contagem de `%s`.
- Conteúdo: os moradores das áreas de Liocott (EUA, Itália, Argentina, Brasil, Inglaterra, Cotarl) e das cidades
  do Japão, os torcedores de cada seleção, o mordomo que leva à floresta e ao instituto, o pai que esquece os
  ingressos, os gatos ("Miau. (...)") e cachorros que dão dicas, o coelho Pyonta e o velho que o procura, e as
  dicas de scout e itens (Young Inazuma: Hibiki, Ukishima, Sombra; Torahama e Lika das Garotas de Osaka, o Quatro
  Olhos mais velho, Reize, Zel, Nero, IQ, Kimu; técnicas em romaji como nas listas; がくしゅう/なまける pelos nomes
  dos itens, Study e Slack off; 最後のノート = Caderno Definitivo, como na história).
- O `check` recusou 2 falas com 6 e 5 linhas numa caixa (também longas no japonês): divididas com `\f`.
- Mais 1 fala de loja em inglês do CyberLife ("Welcome! Go buy something.") e o 3620 (17 lugares: as mensagens de
  caderno, de quem entra no time e "Ponha o Endo à frente do grupo."), que o `extract` mostrou depois.

**Verificação:** `translate.py check pt-BR`: 25.221 linhas ok, 0 com problema; testes do `tools/tests` (68) ok;
`text.py extract --only 3610…3622`: nenhuma fala em japonês; `survey`: NPCs das cidades em 98,2 % (antes 47,7 %;
os 996 caracteres que sobram não são falas que o `text.py` leia). **Não visto no jogo.**

## 2026-11-04 — As falas do CyberLife que só existiam na base, história e partidas (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. Escolhido o item das falas do CyberLife que o `check` não aceita
  e que por isso só existiam na base (330 lugares em `translate.py todo pt-BR`): feitas as 130 de diálogo, da
  história (3201–3211) e das partidas (`mcht`).
- Um script com o `line_problems` mostrou o motivo de cada uma: 80 com 4 linhas e 3 com 5 numa caixa (a quebra
  automática de 226 px empurrava uma linha para fora), as outras 1–2 bytes acima do lugar.
- **Automático (100):** tirar os espaços e quebras que o CyberLife deixou no fim (é deles a maioria dos bytes a
  mais) e, se ainda falhasse, refazer as linhas com a mesma quebra do jogo (`Font.wrap`), abrindo outra caixa com
  `\f` quando passava de 3. O texto é o do CyberLife.
- **À mão (30):** bytes que só a fonte do CyberLife desenha (`<d6>` = "al", `<de>` = "ar", `<bd>` = "ì", `<d8>` =
  "È", `<a6>` = "Í", `<b5>`), lixo no fim (`<e0>`, `<b0>`…) e as que não cabiam. O italiano do Fideo e do Nakata
  ficou ("Non é vero!", "Chi é questa ragazza?", com "é" no lugar do "è" que a fonte não tem). Onde o CyberLife
  pôs outra fala, a tradução segue o japonês: 行ってくるな　フユッペ = "Já vou, Fuyuka. Descanse bastante." (era
  "Nós voltamos logo!"), a torcida "ICHINOSE! ICHINOSE!", a fala do Tsunami no `mcht:34010006:3480` ("Hã! Ah...
  perceberam?", onde o CyberLife tinha uma fala de outra cena, com 92 bytes para 23).
- Os JSON ganharam as 130 chaves perto das vizinhas, sem reordenar o resto. Conferido também que as tarefas
  anteriores desta sessão mantiveram a ordem das chaves (só mudaram os valores corrigidos).
- Ficam 200 só na base: 52 legendas, 36 rótulos de overlays e 112 do `unitbase`.

**Verificação:** `translate.py check pt-BR`: 25.351 linhas ok, 0 com problema; `todo pt-BR`: 200 lugares, nenhum da
história nem do `mcht`. **Não visto no jogo.**

## 2026-11-04 — As 52 legendas do CyberLife que só existiam na base (ainda mod 1.18)

- Pedido: mais uma tarefa da tradução, sem commit. As 52 legendas de vídeo da lista "only in the base".
- Todas passavam no `check`; o que as deixava fora do JSON é que o `subtitled` gravaria outros bytes. Comparando:
  em 47, o espaço depois de uma letra acentuada ("Já está", "Você tá"): o CyberLife grava `B2 20` (o acento em
  par com o espaço comum) e o `subtitled` gravava `B2 CF`. É a mesma diferença que fazia o comentário do blog
  sumir.
- **`ntr/text.py`:** o espaço comum depois de acento passou a valer também nas legendas, não só no `BLOG` (a
  quebra de linha continua só no blog). Teste novo em `test_subtitles`. Com isso, 48 das 52 saem idênticas à
  base; as 4 outras diferem só no "…" sozinho (o CyberLife usa o caractere de reticências, o `language.json`
  troca por "..."), num espaço de largura cheia e num acento no fim de linha. Entraram no `movie.json` perto
  das vizinhas.
- Isso muda a abertura (`op00f`), que tinha duas legendas com acento e espaço ("nada dá certo", "tá bom") e foi
  vista na v1.15 com o 0xCF. Sessão sem janela (`foxperks-1.sav`, START no 400, capturas a cada 100 quadros):
  nos quadros 3700 e 4900 as duas aparecem certas, com o espaço no lugar.

**Verificação:** `translate.py check pt-BR`: 25.403 linhas ok, 0 com problema; testes (68) ok; `todo pt-BR`: 148
lugares (36 dos overlays e 112 do `unitbase`). No jogo, a abertura com as legendas novas. **Não vistas no jogo:**
as legendas das outras cenas.

## 2026-11-04 — Imagens dos recordes (ainda mod 1.18)

- Pedido: mais uma tarefa da fase 2, sem commit. Escolhidas as imagens dos recordes, que o CyberLife deixou em
  inglês (`pic3d/menu_ranking`: "Records of play", "Best Kickers", "Most Participation", "Finish", "Back").
- Os índices da paleta, lidos dos PNG do `export --retail` com um leitor de PNG indexado no diretório da sessão:
  texto branco (15) com sombra 3 nos botões escuros e nas faixas; nos botões claros (o 2º quadro), sombra 13.
- `images.json`, `pic3d/menu_ranking`: `RCDN_T01` "Registros de jogo"; `RCDN_T02` "Artilheiros" e "Mais jogos"
  (como os rótulos do `ov031`); `RCDN_B02` "Fim"; `RCDN_B03` "Sair" ("Voltar" passava dos 26 px do botão, e os
  outros botões もどる do mod já dizem "Sair"). "Ranking" (`RCDN_B01`) ficou como o CyberLife deixou.
- Na primeira prévia (`image.py check --png`), os botões claros ficaram com um traço escuro embaixo do texto: nas
  últimas linhas o fundo é a mesma cor 13 da sombra, e o apagador com `ink: [15, 13]` trocou o fundo pela cor da
  borda. Essas linhas ganharam um `erase` à parte, só com `ink: [15]`. O bloco novo foi acrescentado no fim do
  `images.json`, sem mexer no resto.

**Verificação:** `image.py check`: 188 imagens, 0 problema; `build --install` muda só o `menu_ranking.SPD/SPL`. No
jogo (`foxperks-1.sav`, X, 4× baixo, A, A e A): a tela dos recordes com "Registros de jogo", "Ranking" e "Fim", e o
ranking com "Artilheiros", "Mais jogos" e "Sair". **Pendente:** o quadro da tela de cima do ranking, em inglês
("From football battles and matches").

## 2026-11-04 — Quadro da tela de cima do ranking (ainda mod 1.18)

- Pedido: mais uma tarefa, sem commit. A pendência do passo anterior: o quadro em inglês do CyberLife na tela de
  cima do ranking ("Ranking / From football battles and matches").
- O log `[fs] open file` ao entrar no ranking mostrou o `pic2d/menu/SMStat.SPF_`; o quadro é o `MSUP_W01`
  (ランキング / ※ミニバトル・しあいから集計). No original, as duas linhas são da cor 13, sem sombra, sobre o emblema
  da bola (cores 1 e 2); as áreas medidas nos pixels: x 99–157, y 17–27 e x 58–196, y 40–48.
- `images.json`, bloco novo no fim: apagar a cor 13 nas duas áreas e escrever "Ranking" (alinhado à esquerda em x
  = 99, logo depois da coroa, como o original) e "Das minibatalhas e dos jogos".
- No mesmo arquivo ficaram em inglês os selos `MSUP_F13` ("MAX Ability", "Ability+Boost"): anotados no checklist.

**Verificação:** `image.py check`: 189 imagens, 0 problema; `build --install` muda só o `SMStat.SPF_`. No jogo
(recordes → A), a tela de cima com "Ranking" e "Das minibatalhas e dos jogos".

## 2026-11-04 — "Físico" no status dos Amigos (ainda mod 1.18)

- Pedido: mais uma tarefa da fase 2, sem commit. O item do "Corpo" no lugar de "Físico" (ボディ) no status dos
  Amigos, na tela de cima.
- Pela tela dos Amigos no jogo e o log `[fs] open file`, os rótulos estão desenhados no fundo
  `pic2d/menu/msup_bg02.pac_`, uma imagem que o CyberLife trocou inteira (sem entrada no `images.json`). Como as
  edições partem do original, os oito rótulos foram refeitos sobre o japonês: texto da cor 15, sem contorno,
  alinhado à esquerda (x = 31 e 151, 2 px depois de onde o japonês começa, para não encostar nos ícones; a
  "Experiência" em x = 129), um a cada 16 px.
- Primeiro com os nomes inteiros do glossário; no jogo, "Resistência" encostou no valor (e "Velocidade" encostaria
  com três algarismos). Ficaram "Veloc." e "Resist.", como o CyberLife.
- Os outros fundos `msup_bg*` não têm esses rótulos; o `msup_bg05` (uniformes) tem "Choose a strip." em inglês,
  anotado no checklist.

**Verificação:** `image.py check` sem problemas; `build --install` muda só o `msup_bg02.pac_`. No jogo (menu →
Amigos), a tela de cima com Chute, Físico, Controle, Defesa, Veloc., Resist., Coragem e Experiência, sem encostar
nos ícones nem nos valores.

## 2026-11-04 — Nova fase no roadmap da tradução: fonte mais legível (só documentação)

- Pedido: uma fase no roadmap do mod de tradução para trocar o texto por uma fonte mais legível e menos
  pixelada, priorizada para não haver re-trabalho.
- Hoje o texto sai das NFTR do mod (`FONT12` 11×12, `FONT12T`, `FONT8`, 1 bpp), desenhadas pelo jogo no 2D
  nativo e esticadas na janela. O re-trabalho viria das métricas: a quebra das linhas, os espaçadores dos
  objetivos (`objective_fit`), as larguras em px das tabelas e dos overlays e as abreviações dependem da largura
  de cada letra.
- Decisão (com o usuário): as duas partes, com as métricas congeladas. Primeiro um redesenho no mod na mesma
  grade (2 bpp se o jogo aceitar cinzas em todos os caminhos); depois uma versão HD da mesma fonte desenhada pelo
  port na resolução da janela, que depende do 2D em resolução alta do `REMASTER`.
- `TRANSLATION-STATUS` (.md e .pt-BR.md): nova Fase 3, "fonte mais legível", antes do conteúdo opcional; as
  seguintes viraram 4 (conteúdo opcional), 5 (volume) e 6 (conferir no jogo), com as referências cruzadas
  atualizadas. O item "Texto" da Fase 1 do `REMASTER` (.md e .pt-BR.md) aponta para ela.

## 2026-11-04 — Fase 3 da tradução: métricas congeladas e o 2 bpp no jogo

- Pedido: começar a fase 3 (fonte mais legível). Feitos os dois primeiros itens; o redesenho ficou para depois de
  decidir com o usuário (ver o fim).
- **Métricas congeladas.** `Nftr.metrics()` (`tools/ntr/font.py`): célula, baseline, altura da linha (`finf[1]`)
  e `left`/`width`/`advance` por código. `tools/font.py freeze <idioma>` grava isso em `font/metrics.lock` (JSON
  com um código por linha, para o diff mostrar a letra; extensão `.lock` para o `language.py` não ler como fonte),
  e `check_lock` compara: mudança ou código sumido é problema, letra ou fonte nova só aviso. Entra no
  `font.py check`, num passo "fonts" do `translate.py check`/`build` e em `MetricsTest` (sem ROM, roda no CI). O
  teste dos arquivos versionados (`test_text.py`) aceita o `.lock`. Gravado o do PT-BR: 3 fontes, 1.605 códigos.
- Teste da trava: com o avanço do "A" da `FONT12` de 7 para 9, o `font.py check` aponta `41 [0, 7, 7] -> [0, 7, 9]`
  e o `translate.py check` acha falas com 4 linhas na caixa (32041500, 32070950): é o re-trabalho que a trava
  evita. O `report` do `translate.py` esconde linhas com "changed"; a mensagem diz "differ in".
- **2 bpp no jogo.** A fábrica `func_02029a24` abre as fontes (`FONT8`, `RUBI8`, `FONT12`, `FONT12T`) e cria as
  três primeiras com `func_02042188` (vtable 0x0208FFEC) e a `FONT12T` com `func_0206b9c4` (subclasse, vtable
  0x02091290). O `Font_DrawString` desenha cada letra pela vtable +0x10 (e as variantes +0x14/+0x18/+0x1C: 4 bpp
  em tiles, 4 bpp linear, 8 bpp em tiles, 8 bpp linear). Na classe base (`func_02042b4c`, `02042298`, `02042cf4`,
  `02042420`) o glifo é lido 1 bit por pixel e pinta uma cor só; na subclasse (`func_0206ba24`, `0206bc20`…), 2
  bits, com o valor 1 = cor do texto e 2/3 = os bytes +0x1C/+0x1D do objeto (contorno e sombra). Conclusão: sem
  cinzas na `FONT12`/`FONT8`; no 1× só dá para melhorar o traço em 1 bpp. As oito funções são o ponto único por
  onde passa cada letra: é ali que a fonte HD vai se pendurar.
- Docs: checklist da fase 3 (dois itens marcados, os outros ajustados), `TRANSLATING` (.md e .pt-BR.md) com as
  métricas congeladas e o 1 bpp.

**Verificação:** `python3 -m unittest discover -s tools/tests -t tools`: 70 testes, ok. `font.py check
translations/pt-BR`: 0 problemas. `translate.py check translations/pt-BR`: fonts ok, 25.403 falas ok, 190 imagens.

## 2026-11-04/05 — Texto em HD: as letras do jogo de novo, com uma fonte TrueType do mod

- Pedido: "fonte HD primeiro" (fase 3 da tradução), no lugar do redesenho em 1 bpp. Resultado: com o 3D acima de
  1× e `[video] hd_text` ligado, todo texto desenhado pelas fontes do jogo sai na resolução alta com uma fonte
  vetorial do mod, no mesmo lugar e com o mesmo espaço. Código em `runtime/src/text_hd.cpp`.
- **Onde estão as letras.** Um log temporário no `Font_DrawString` mostrou os dois destinos: direto na VRAM (o
  objetivo, `06601640`) e em buffers na RAM (`022eedac`, 224×128, 4 bpp) copiados por DMA (`→ 0600c4e0`). Mas só 17
  textos passavam por ali: o menu do campo não. As outras chamadas do `Font_GlyphIndex` levaram ao
  `func_02019170`, o `NNS_G2dCharCanvasDrawChar` da NitroSystem (canvas: +0 caracteres, +4/+8 tamanho em
  caracteres, +0xC bpp, +0x10 param, +0x14 vtable: 0x0208BF08 BG, 0x0208BF14 OBJ 1D, cujo índice de caractere
  vem do `func_020184f0`, portado). Esse hook nunca foi chamado nas telas vistas. O menu do campo é outra coisa: o
  log das funções de desenho mostrou o `Font_BlitLinear4` em buffers de 128 px (`0219c5a8`…) e o DMA os levava para
  `0685xxxx`, o banco C, textura: **os menus da tela de baixo são polígonos 3D com textura de 16 cores**.
- **Marcas.** Hooks (`hle.tsv`) nas quatro funções de desenho de cada classe (`Font_Blit*`, `Font2_Blit*`, nomes em
  `names.tsv`) e no `NNS_G2dCharCanvasDrawChar`: depois do original, cada pixel da caixa da letra (colunas
  desenhadas × linhas da célula) ganha uma marca `id << 16 | linha << 8 | coluna`; o id aponta para um anel de
  65.535 letras desenhadas (fonte, glyph, bitmap, cores de cada valor). As marcas ficam em páginas de 4 KiB criadas
  na primeira marca, dois por byte (os dois nibbles de 4 bpp), no espaço "RAM principal + `Memory::vram`" (pelo
  ponteiro do host, então valem qualquer que seja o mapeamento dos bancos). A fonte é identificada pelo objeto
  (`0x02099E8C` +0x44 FONT8, +0x90 RUBI8, +0xC4 FONT12, +0x50 FONT12T; conferido pela célula: 7×8 e 11×12).
- **Cópias.** O `run_dma` copia as marcas junto (ou limpa, no fill); hooks em `MIi_CpuCopy16/32/Fast`,
  `MI_CpuCopy8`, `memcpy` (copiam) e `MIi_CpuClear16/32/Fast`, `MI_CpuFill8`, `memset` (limpam). O que o jogo escreve
  de outro jeito por cima fica com marca velha: por isso a leitura confere a marca com o bitmap (o pixel tem a cor
  do valor do bitmap onde há tinta, e não a do preenchimento onde não há).
- **2D.** As camadas (BG texto, afim, bitmap; sprites) guardam a marca conferida de cada pixel, também onde a
  camada é transparente. `text_on_top` acha a letra que é a camada de cima. Na linha, `record_text` guarda para cada
  pixel a cor de cada valor da letra HD, tirada do pixel mais próximo da mesma letra que mostra esse valor (assim
  vêm os efeitos, a paleta e o fundo da caixa). Sem nenhum, `kNoColor` deixa o pixel nativo: isso resolveu os
  pontinhos de outras linhas do objetivo que o jogo esconde com a cor do painel (a primeira versão pegava a cor da
  paleta) e o verde do 3D atrás de uma letra "invisível" no painel de Garra (a primeira versão usava a camada de
  baixo). A imagem grande passa a existir também em quadros sem 3D quando há letras HD (`hi_frame`), e
  `compose_hi_text` desenha cada subpixel; nas linhas com 3D, as letras vão por cima das sub-linhas.
- **3D.** No cache de texturas (`decode_textures`), uma textura de 16 ou 256 cores com marcas ganha um `TexText`
  (marca e cor de cada valor por texel, a cor do vizinho mais próximo da mesma letra num raio de 3, ou
  `kKeepTexel`). O `sample` pergunta à letra HD pela fração do texel (espelhada nos modos flip).
- **Letra HD.** stb_truetype (cópia estática do `imstb_truetype.h` da ImGui), 8 amostras por pixel nativo, feita
  na primeira vez que a letra é desenhada (na thread da CPU; o 2D e o 3D só leem, por ponteiro atômico). Encaixe: a
  escala geral vem do "H" do jogo (altura da maiúscula); cada letra é ajustada à altura da tinta original (±35% da
  escala geral, para os traços não variarem), centrada nela e estreitada se passar da largura original + 1 px;
  cortada meio pixel além da tinta dos lados e 1 px em cima e embaixo. O primeiro encaixe só pela altura da
  maiúscula deixava o "i" da `FONT8` (o menu do campo usa a `FONT8`, ampliada 2× pelo quad) sem o pingo e baixo.
  Letra que a TrueType não tem (`stbtt_FindGlyphIndex` = 0: kana, kanji) fica nativa. Na `FONT12T` (2 bpp) o
  contorno HD é o preenchimento crescido 1 px.
- **Mod.** `hd/fonts.json` (fonte do jogo → arquivo e o caractere de cada glyph), lido pelo `mods.cpp`
  (`load_hd_fonts`; `hd/` não gera mais o aviso de "fora de files/ e overlays/"). Do lado das ferramentas:
  `"hd_fonts"` no `language.json`, `font.py codepoints`/`hd_files` (ASCII, o charset em A1–DF, Shift-JIS com a
  largura cheia levada à letra comum por NFKC; o espaçador e o espaço de 4 px ficam sem letra) e o
  `translate.py build` grava o `hd/` (com a licença ao lado da fonte, obrigatória) e o `install` o copia.
- **Fonte.** Comparadas em 3× (diálogo, cartão, menu 3D): Rubik (já no repositório), Atkinson Hyperlegible, Fira
  Sans, Noto Sans e Nunito, baixadas do repositório google/fonts (OFL). A Nunito variável abre no peso mais fino e o
  "l" quebrava. O usuário escolheu a **Atkinson Hyperlegible** (Braille Institute, OFL sem nome reservado):
  `translations/pt-BR/hd/AtkinsonHyperlegible-Regular.ttf` + `OFL.txt`, 485 glyphs mapeados em cada fonte.
- **Opção.** `[video] hd_text = true` (config.cpp), "Texto em HD" na página Vídeo avançada (launcher e menu de
  pausa), aplicada em `apply_presentation`; `NTR_HD_TEXT=0` desliga de vez e `NTR_HD_TEXT_DEBUG=1` pinta os pixels
  marcados (vermelho tinta, verde contorno, azul fundo da caixa) na imagem nativa.
- Savestate: as marcas não vão no estado; ao carregar, as linhas da imagem grande perdem o texto HD até o jogo
  redesenhar.
- Engano no caminho: para medir o custo, um `git stash` guardou tudo o que estava sem commit e o build quebrou (o
  código gerado já chamava os hooks novos); `git stash pop` devolveu tudo na hora.

**Verificação:** sessões sem janela com `NTR_3D_SCALE` 3, 4 e 8: diálogo da abertura de um jogo novo, objetivo,
cartão e menu do campo, card do save, tela de nome, "Garra/Amizade". Custo em 4× (a mesma sessão de 3.500
quadros): 6,44 ms por quadro sem a fonte HD, 6,61 com. `python3 -m unittest discover -s tools/tests -t tools`: 72
testes, ok. `translate.py build translations/pt-BR --install`: fonts ok, 25.403 falas ok; muda só o `hd/` do mod.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.33 deste código
(`tools/release.py --platform windows`, com o texto em HD): launcher, `SDL3.dll`, `sdk/` (o antigo apagado inteiro;
agora com o `text_hd.cpp`), `licenses/`, `achievements/` e os três `.txt`. O `mod-CyberLifePlus-1.15.zip` deu lugar
ao `mod-CyberLifePlus-1.18.zip` da mesma release (com o `hd/`: a Atkinson Hyperlegible, o `OFL.txt` e o
`fonts.json`). `boej.ini`, saves, savestates e cache mantidos; o `enabled` do `[mods]` estava vazio e ficou assim.
`--prepare` depois de apagar `cache/build.stamp`: 191 arquivos em 47,5 s, 55,9 s no total. `boej.exe --check-mods`:
o mod 1.18 sem erros nem avisos (517 arquivos, 61 overlays).

## 2026-11-05 — Opções de mod (aba Mods nas configurações) e a fonte HD como uma delas

- Pedido: coisas do mod configuráveis pelo jogador. Nas configurações (launcher e menu de pausa, Esc), uma aba
  Mods; um mod que permitir tem um submenu com as opções dele. A primeira: a fonte, num dropdown com "Padrão" (a
  fonte de antes, a pixelada do jogo) e a opção com o nome da fonte.
- **Declaração:** `settings.json` na raiz do mod (`ntr/mod_settings.h`, `runtime/src/mod_settings.cpp`, na
  `ntr-common` para o launcher e o jogo lerem igual): lista de opções de escolha (`id`, `label`, `hint`, `default`,
  `options`), com rótulos em texto ou `{"en", "pt"}`. A escolha fica no `boej.ini`, `[mod_settings]`,
  `<name do mod.ini> / <id> = <escolha>`: o nome é o que identifica um mod entre versões (o zip muda de nome a cada
  versão). O `config_save` só regravava as chaves do modelo; agora o modelo termina em `[mod_settings]` e as
  escolhas vão depois dele. Escolha desconhecida volta ao `default`.
- **Tela (`ui.cpp`):** `Page::Mods`, entre Atalhos e Launcher, nos dois lugares. Lista os mods com opções (no menu
  de pausa os em uso; no launcher todos os instalados, os desligados com "(desligado)" e um aviso no submenu); cada
  um abre o submenu com "< Mods" e uma linha com dropdown por opção. O launcher monta a lista
  (`mods_settings_list`) quando a pasta `mods/` ou o `[mods] enabled` mudam, olhando no máximo uma vez por segundo.
  Para testes, `NTR_UI_PAGE=mods` e `NTR_UI_MOD=<nome>` abrem a página e o submenu.
- **Fonte HD como opção:** o `hd/fonts.json` passou a ter conjuntos (`{"atkinson-hyperlegible": {"name": ...,
  "fonts": {"FONT12": ...}}}`); o `mods.cpp` carrega todos os conjuntos dos mods em uso (`text_hd_load` devolve um
  handle) e `mods_apply_settings` escolhe, fonte por fonte do jogo, o do último mod em uso conforme a opção
  `hd_font` (`default` = nenhuma; sem a opção, o primeiro conjunto) e chama `text_hd_use`. Isso roda depois de
  carregar os mods e a cada mudança no menu de pausa (`apply_settings`); ao trocar, as letras já desenhadas ganham a
  versão da fonte nova na hora (o anel de letras guarda o `cglp` de cada uma). Saíram o `[video] hd_text` e a caixa
  "Texto em HD" do Vídeo: quem escolhe agora é o mod.
- **Ferramentas:** `"hd_fonts"` do `language.json` passou a ser por nome (`{"Atkinson Hyperlegible": {"FONT12":
  ...}}`); o `font.py hd_files` gera o `hd/fonts.json` (id do nome: `atkinson-hyperlegible`) e o `settings.json`
  ("Fonte do texto (HD)": Padrão (a fonte pixelada do jogo) ou a fonte), e o `translate.py install` copia o
  `settings.json`.

**Verificação:** sem janela, com `NTR_CONFIG`: sem escolha o cartão sai com a fonte pixelada; com
`CyberLifePlus (tradução PT-BR) / hd_font = atkinson-hyperlegible`, em HD. Capturas do launcher de Linux
(`IE3_LAUNCHER_TAB=1`, `NTR_UI_PAGE=mods`): a lista com "CyberLifePlus (tradução PT-BR) v1.18 (desligado)" e o
submenu com "Fonte do texto (HD)" em "Padrão (a fonte pixelada do jogo)". Um programa ligado à `ntr-common` confirmou
a ida e a volta pelo `boej.ini` (e que escolha inválida volta ao padrão). 72 testes das ferramentas ok. A troca na
hora pelo menu de pausa não foi vista (sem clicar).

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada com uma release 0.1.33 deste código
com a aba Mods (launcher, `SDL3.dll`, `sdk/` trocado inteiro, `licenses/`, `achievements/`, os três `.txt`) e o
`mod-CyberLifePlus-1.18.zip` novo (com o `settings.json`). `--prepare`: 192 arquivos em 43,8 s, 51,0 s no total;
`--check-mods`: sem erros nem avisos. O mod já estava ligado no `boej.ini`; o `hd_text = true` que sobrou nele não
faz mais nada e sai no próximo salvamento das configurações.

## 2026-11-05 — Aba Mods: só mod ligado tem submenu, atalho "Configurar" e textos

- Pedido: o submenu de um mod só clicável com o mod ligado; na aba Mods do launcher, um botão na linha do mod que leva
  às configurações dele (também só com o mod ligado); "Opções dos mods instalados." vira "Configurações dos mods
  instalados."; no dropdown da fonte do CyberLifePlus, "Padrão (a fonte pixelada do jogo)" vira "Padrão".
- **Configurações → Mods (`ui.cpp`):** mod desligado fica apagado na lista, sem a seta, com a dica "Ligue o mod na
  aba Mods para mudar as configurações dele."; o submenu só abre para mod ligado (o aviso de "desligado" dentro dele
  saiu, porque não se chega mais lá). Os subtítulos: "Configurações dos mods instalados." e, no menu de pausa,
  "Configurações dos mods em uso." (o mesmo termo, por coerência).
- **Aba Mods (`launcher/mods.cpp`):** "Configurar" entre as setas e "Remover", só nos mods que têm `settings.json`,
  desativado com o mod desligado (com dica). O clique chama `ui::open_mod_settings(nome)` e o `main.cpp` troca para a
  tela de Configurações (`mods_take_settings_request`), que relê a lista na hora (o mod pode ter sido ligado no
  instante anterior; a lista era relida no máximo uma vez por segundo).
- **`font.py hd_settings`:** a escolha padrão é "Padrão" / "Default"; mod remontado (`translate.py build --install`).

**Verificação:** capturas do launcher de Linux (`IE3_LAUNCHER_TAB=2` e `1`, `NTR_UI_PAGE=mods`, `NTR_UI_MOD`), com o
mod desligado (botão apagado, linha apagada com a dica) e ligado ("Configurar" ativo, submenu com "Padrão"). 72
testes das ferramentas ok.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): atualizada de novo com uma release 0.1.33 deste
código (com o "Configurar" na aba Mods e o "Padrão"): launcher, `SDL3.dll`, `sdk/` trocado inteiro, `licenses/`,
`achievements/`, os três `.txt` e o `mod-CyberLifePlus-1.18.zip`. `--prepare`: 192 arquivos em 43,9 s, 50,6 s no
total; `--check-mods`: sem erros nem avisos.

## 2026-11-11 — Subeventos 3300 inteiros (ainda mod 1.19)

- Pedido: continuar a tradução, sem commit. Feito o maior grupo que faltava fora das partidas: os subeventos 3300
  (telefonemas e recrutamento), 7.631 lugares e 2.462 textos únicos em 422 eventos; 5.946 lugares estavam em
  japonês e 1.685 no inglês do CyberLife ("%s is\nsomewhere in the mall.\nI say!", "I leave you!").
- **Estrutura comum** (115 textos em 4.425 lugares): o telefonema de cada recrutamento ("Alô, alô!\nAh, é o Super
  Onze!", "Boa sorte!\nDeixem o time bem forte!"), os avisos "%s\nse uniu à equipe!", "%s\nvai te acompanhar!" e
  "Você obteve\n%s!" (como nos 36xx) e as 99 dicas de lugar, traduzidas do japonês no formato "%s disse que
  está\n<lugar>!". Lugares como nas falas já feitas: Ilha Tartaruga/Condor/Pavão/Hidra/Lince, Área italiana/inglesa/
  argentina/dos EUA/do Brasil/de Cotarl/do Japão, área de entrada de Liocott, bairro de lojas, zona residencial,
  Associação de Futebol, Tóquio Norte/Sul, Restaurante Tora, Aeroporto Internacional de Oedo, G-Mart, loja de
  técnicas (秘宝堂), Hospital Geral de Inazuma. As 7 dicas que são recado ("今度こそ鬼道に勝つ！") viraram citação.
- **Falas de cada jogador** (2.347 textos): pedido, disputa, revanche, vitória e derrota de cada recrutável; os
  padrões de condição (juntar N jogadores, nível do time, garota no grupo, trazer o Endo/Kido/Tsunami). Nomes e
  termos como no resto: Edgar Valtinas, Yuuto Kido, Garshield, Leões do Deserto, O Reino, Mensageiros do Céu
  (Winel), inferno (魔界), Ogro, gata Dalila, Mister Tsunami, Kemushi (KMC); サッカーバトル = batalha de futebol;
  as palavras em inglês dos americanos e dos surfistas ficam em inglês ("Ready, go!", "You lose!"); o javali do
  33003363 segue em onomatopeia ("Bubobu").
- Como foi feito: `text.py extract … --only 3300 --redo` (o japonês também dos lugares em inglês), um texto
  PT por linha na ordem do levantamento, em 8 blocos, juntado por evento e posição (cada bloco conferido pelo
  número de falas do evento, pela contagem de `%s`, pelo espaço em bytes e pelo limite de 3 linhas). O `check`
  recusou 8 falas 1–2 bytes acima do espaço ("Conto com você...", "Ma- maldição...!"), encurtadas; uma de 4 linhas
  no japonês (33003721) ficou em 3.

**Verificação:** `translate.py check pt-BR`: 31.349 linhas ok, 0 com problema; `todo pt-BR --only 3300
--japanese`: 0 lugares; nenhum texto do `3300.json` com japonês ou "I say"; 72 testes das ferramentas ok;
`translate.py build pt-BR --install`: 578 patches (muda só o `evet.pkb.bps`). `text.py survey`: subeventos 3300 de
26,1 % para 100 %; no total, 45,1 % → 58,9 % com repetições e 57,9 % → 70,6 % dos textos únicos. **Não visto no
jogo.** Notado no levantamento (igual na v1.19, não desta mudança): descrições de itens em 46,5 % e táticas em
51,6 %, embora o checklist as dê como feitas desde a v1.2/v1.5; provavelmente o `survey` lendo as descrições em
pares como japonês. Falta conferir.

## 2026-11-11 — Perfis dos jogadores, registros 1–860 (ainda mod 1.19)

- Pedido: mais uma tarefa da tradução, sem commit. Começados os perfis (`unitbase.STR`, 2.374 lugares, 2.315
  textos), o segundo maior bloco que faltava. Para ter contexto, cada perfil foi listado com o registro do
  `unitbase.dat` que aponta para ele (campo `+0x66`) e o nome do jogador do `unitbase.json`, na ordem dos registros,
  que segue os times. Feitos os 860 primeiros, em 4 blocos: Raimon, Imperial, Sobrenatural, Selvagem, Mikage,
  Otaku, Ninja, os outros times do Futebol Frontier, a Zeus, o pessoal do bairro (lojistas, Hibiki, Ukishima, o
  mordomo dos Raimon) e as escolas do Japão.
- **Espaço:** em pares cada letra conta 2 bytes (o acento leva a letra seguinte; `\n` 1; NUL 1), então cabem ~60
  letras em 2 linhas, e não 127. Uma conta igual à do `check` em script do scratchpad conferiu cada bloco antes;
  ~85 perfis encurtados. Um bloco tinha uma linha a menos (o do Wataru Ibaraki), achada pela comparação JP×PT.
- O `build` passou a mudar também o `unitbase.dat.bps`: os perfis maiores que o lugar do CyberLife vão para o fim
  do `.STR` e os registros passam a apontar para lá (`put_description`).

**Verificação:** `translate.py check pt-BR`: 0 com problema; 72 testes ok; `build --install`: 578 patches.
`survey`: perfis de 0,2 % para 24,7 %; no total, 58,9 % → 60,7 % com repetições e 70,6 % → 74,1 % dos textos
únicos. **Não visto no jogo** (falta ver um perfil no fichário ou nos Amigos: largura das linhas e quebra).

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`), para testar os subeventos 3300 e os perfis:
atualizada com uma release 0.1.34 deste código (`tools/release.py --platform windows`): launcher, `SDL3.dll`,
`sdk/`, `licenses/` e `achievements/` trocados inteiros, os três `.txt`, e o `mod-CyberLifePlus-1.18.zip` deu lugar
ao `mod-CyberLifePlus-1.19.zip` da mesma release (com o `evet.pkb.bps` e o `unitbase.STR/.dat.bps` novos; ainda
1.19 no `mod.ini`). No `boej.ini`, o `[mods] enabled` passou para o zip 1.19; saves, savestates, cache e o
`[mod_settings]` (fonte HD ligada) mantidos. `--prepare` depois de apagar `cache/build.stamp`: 192 arquivos em
56,1 s, 64,4 s no total; `--check-mods`: o mod 1.19 sem erros nem avisos (517 arquivos, 61 overlays).

## 2026-11-11 — Texto das janelas com furigana mais em cima (port)

- Pedido (com uma captura do perfil do Someoka na pasta de teste): o texto poderia começar mais em cima. A janela
  do perfil tinha um vão grande acima da primeira linha.
- **Causa:** as janelas do `ov016` que leem o texto com o leitor de furigana (`func_ov016_020f2184` e `020f2304`,
  chamadas pelos perfis, descrições de itens/técnicas/táticas, títulos da galeria e mensagens dos overlays) desenham
  o texto em `y + 8` e somam 8 ao espaço entre linhas (`+0x18` do objeto da fonte): a faixa do furigana, que fica
  em `y` acima de cada linha (`… + -8` do texto). No japonês a faixa leva as leituras; a tradução não tem leituras
  e a faixa de cima ficava vazia.
- **Correção no port:** `hle.cpp`, hooks `ruby_window_a`/`ruby_window_b` (`config/boej/hle.tsv`). Se o texto não
  tem leitura (`has_reading` lê como o leitor: byte ≥ 0x80 é o primeiro de dois, uma leitura termina num `]`
  sozinho), o `y` do argumento (10º na primeira, 8º na segunda) vai 8 abaixo, então o texto fica no `y` que a
  tela pediu, nunca acima; o espaço entre linhas fica igual. Texto japonês com furigana não muda.

**Verificação:** `tools/build.py`; sessão sem janela (save do teste, `NTR_RTC` fixo, savestate novo no campo, X e
A nos Amigos): o perfil do Endo começa logo abaixo da borda, com margens parecidas em cima e embaixo. O savestate
de antes devolvido. **Pasta de teste do Windows:** release 0.1.34 deste código de novo (launcher, `SDL3.dll`,
`sdk/` com o hook, `licenses/`, `achievements/`, `.txt`; o zip do mod é o mesmo); `--prepare`: 192 arquivos em
45,9 s, 53,2 s no total; `--check-mods`: sem erros nem avisos.
- **Ajuste** (pedido com outra captura: "um pouco mais pra baixo e um pouco mais pra esquerda"): o texto sem
  leitura sobe 5 das 8 linhas (não mais as 8) e vai 4 px para a esquerda (`kRaise`, `kToLeft`; o `x` é o 9º
  argumento da primeira função e o 7º da segunda, e nunca passa de 0). Na sessão sem janela (agora numa só, até
  os Amigos, sem gravar savestate), o perfil do Endo fica 3 px mais baixo e 4 px mais à esquerda, com as margens
  equilibradas. Pasta de teste do Windows refeita com esse código (`sdk/` novo; `--prepare` 51,5 s de compilação,
  59,2 s no total; `--check-mods` sem erros).

## 2026-11-11 — Perfis dos jogadores, registros 861–2.374, e o `survey` corrigido (ainda mod 1.19)

- Pedido: mais uma tarefa da tradução, sem commit. Terminados os perfis (`unitbase.STR`): os 1.514 que faltavam,
  em 7 blocos de ~220, com a mesma conferência de espaço (em pares, ~60 letras) e de alinhamento JP×PT. Entraram
  a Academia Alius (os times e os reforçados pela pedra Alius), a equipe da Floresta, os robôs do Instituto
  Estelar, a Novo Imperial, a Hakuren, Kyoto, Osaka (a Lika), Okinawa, o Tsunami, os times do FFI e a vida de cada
  jogador estrangeiro (Austrália, Catar, Coreia, Inglaterra, Itália e Time K, Argentina, EUA, Brasil, Time
  Garshield "modificados", Cotarl, França, Espanha, Alemanha, África do Sul), o grupo de ídolos, o Ogro, os
  Mensageiros do Céu e o Exército Infernal Z, o esquadrão local e o rival, os Quatro Reis do futebol júnior e
  centenas de genéricos.
- O `check` recusou "º" e "Í" (a fonte não tem): reescritos. Os 16 últimos registros repetem o japonês de
  perfis já feitos (Endo, Kido, Goenji…): o `ubmerge` do scratchpad aceita "=" para reusar o mesmo texto.
- **`survey` corrigido (`text.py`, `shown`):** os perfis davam 66,7 % com os 2.374 lugares traduzidos. O
  levantamento só ignorava as strings sem uso do `command.STR`; quando uma descrição ou perfil não cabe e vai
  para o fim do `.STR` (`put_description`), o japonês antigo fica lá sem nenhum registro apontando, e era
  contado. Agora `shown` vale para todas as tabelas de `DESCRIPTIONS` (`item.STR`, `command.STR`,
  `tacticscmd.STR`, `unitbase.STR`), pelo campo do `.dat` de cada uma. Era também a causa das descrições de itens
  em 46,5 % e das táticas em 51,6 % anotadas antes. Teste novo em `test_text.py`.

**Verificação:** `translate.py check pt-BR`: 0 com problema; nenhum perfil com japonês; 72 testes ok; `build
--install`: 578 patches. `survey` (corrigido): perfis 100 %, descrições de itens 99,8 % (os 22 caracteres que
nenhum item usa), táticas 100 %; no total 67,5 % com repetições e 86,0 % dos textos únicos (a v1.19, medida do
mesmo jeito: 46,0 % e 59,5 %). **Pasta de teste do Windows:** o `mod-CyberLifePlus-1.19.zip` trocado pelo desta
etapa; `--check-mods` sem erros.

## 2026-11-11/12 — Falas dos jogadores nas partidas, 3700 inteiro (ainda mod 1.19)

- Pedido: mais uma tarefa da tradução, sem commit. Feito o último grande bloco: o grupo 3700, 19.797 lugares e
  4.167 textos únicos em 826 eventos. Cada evento é um jogador com as mesmas 24 situações (0 gol a favor, 1 gol
  contra, 2/3 gol contra nosso/deles, 4–7 chutes defendidos ou errados, 8–11 fim, 12–21 intervalo e segundo tempo,
  22/23 pênaltis), então a lista foi feita na ordem dos eventos, cada fala com o número da situação; traduzidas em
  19 blocos de ~220, juntadas pela posição no evento (`zip37.py`/`merge37.py` do scratchpad).
- Os nomes do `unitbase.json` ao lado dos eventos só batem no começo (o 37000022 "Kido" é um brutamontes):
  traduzi pelo jeito de falar. Os tiques de cada time viraram equivalentes (でやんす "sô", べ "tchê", ばい "oxe",
  がや/っぺ "uai", アル "aru", っポ "po~", ゲロ "croac", うが "uga", くくく "Kukuku", ムシャムシャ "nhac nhac"); o
  inglês dos americanos e dos surfistas ficou em inglês; os robôs em maiúsculas; os provérbios do Reize como
  provérbios em português; ミスターＫ = Senhor K, ダークエンジェル = Anjos Caídos.
- **A conta de bytes:** no `encode` o `\n` fica como os 2 caracteres, então conta 2 bytes; o validador do
  scratchpad passou a contar assim e bate com o `check`. A fonte não tem Í nem º (o validador recusa).

**Verificação:** `translate.py check pt-BR`: 0 com problema; `todo pt-BR --only 3700 --japanese`: 0 lugares;
72 testes ok; `build --install`: 578 patches. `survey`: falas das partidas 100 %; no total **99,4 % com
repetições e 99,4 % dos textos únicos** (antes 67,5 % e 86,0 %). O `todo` geral só lista os nomes do `unitbase`
(leituras e "未定"), 36 rótulos de overlays que só a base tem e 1 do `eve`. **Não visto no jogo.**

## 2026-11-12 — Versão 0.1.35 (CyberLifePlus 1.20) e commits no formato gitmoji

- Pedido: versionar o mod e o jogo com o que estava sem commit (subeventos 3300, perfis, falas das partidas 3700,
  janelas com furigana), commitar e publicar na `main`; daqui em diante, commits no formato
  `<emoji> <tipo>(<escopo>): <descrição>`, em português.
- `language.json` e `mod.ini` na 1.20; no `TRANSLATION-STATUS` (.md e .pt-BR.md) "depois da v1.19" virou v1.20.
- `tools/changelog.py`: as notas da release tiram o prefixo (`✨ feat(tradução): ` → só o título, com maiúscula) e
  deixam de fora o commit de versão (`🔖 chore(release): ...`); commits antigos, sem prefixo, ficam como estavam.
- Verificação: 72 testes ok; `changelog.py HEAD --since v0.1.34` conferido antes da tag.

## 2026-11-12 — "Escolha o uniforme" na tela de uniformes (CyberLifePlus 1.21)

- Pedido: mais uma tarefa da tradução, sem commit. O item do checklist da frase em inglês do CyberLife na tela de
  cima dos uniformes, "Choose a strip." (`pic2d/menu/msup_bg05.pac_`, uma imagem que o CyberLife trocou inteira,
  sem entrada no `images.json`).
- No original a faixa diz ユニフォームせんたく: cor 6 (laranja), sem sombra nem contorno, sobre o azul da faixa (cor
  11, y 71–88) e, à esquerda, por cima do desenho da camisa (cor 2). Medido nos pixels do `export --retail`.
- `images.json`, bloco novo no fim: apagar a cor 6 em x 60–199, y 73–86; a linha de baixo do ユ (y 83) caía ao
  lado da camisa e o `erase` com `ink` a esticava, então essa linha (x 65–88) toma a cor da coluna 64. Depois,
  "Escolha o uniforme" (substantivo como o japonês, sem o ponto do CyberLife), cor 6, centrado em x e na faixa
  (letras em y 76–83).

**Verificação:** `image.py check`: 191 imagens, 0 problema; o PNG do `--png` sem sobra do japonês e com a camisa
inteira; 72 testes ok; `build --install`: 578 patches, só o `msup_bg05.pac_.bps` mudou. Visto no jogo na etapa
seguinte (menu → Dados → Uniformes).

## 2026-11-12 — Imagens do blog e a edição `draw` (CyberLifePlus 1.21)

- Pedido: mais uma tarefa da tradução, sem commit. O item das imagens do blog. Pelo `export` (mod × retail), o
  CyberLife mudou três: o título `SMBlog1.SPF_:BLUP_T01` (サッカーブログ → "Football Blog"), os balões
  `BLUP_W00` (o `export` adivinhava 60 células de largura; são 20, 160×120) e a aba `SMBlog2.SPF_:BLUP_BG01`
  (コメント → "Story", sobre a caixa do comentário). Em japonês ficaram o cabeçalho トピックス da lista
  (`pic3d/blog_main:BLDN_BG00`) e os botões `BLDN_B00` (まえへ/つぎへ/とじる, quadros 0–2 normais e 3–5 apertados).
- **Título:** a fonte do jogo não imita as letras grandes do título. Montei "Futblog" (o nome que o CyberLife deu
  ao blog nos posts, no comentário e na história; サッカーブログ) com as letras do "Football Blog" do CyberLife,
  tiradas da base (`translations/bases/CyberLife`): o miolo de cada letra, refeito com o contorno de 2 px, o miolo
  e a sombra nas cores do original (13, 15 e 14). Primeiro tentei "Blog de Futebol", com "d" (o "b" espelhado),
  "e" e "u" desenhados no mesmo estilo e as letras largas estreitadas; coube, mas o nome do blog nos textos é
  Futblog. O único "FutBlog" da história (3201) virou "Futblog".
- **Edição nova `draw` (`tools/image.py`):** um PNG da tradução desenhado numa posição (`"at"`), com cada pixel na
  cor mais próxima da paleta (`Picture.nearest`, que o `draw_png` também passou a usar) e o transparente mantendo
  a imagem. Uma imagem inteira em `images/` levaria o ícone do jogo (arte do jogo) para o repositório, porque lá o
  transparente apaga. O PNG fica em `translations/pt-BR/stamps/blog-title.png` (90×40, 3 cores), fora de
  `images/`; o teste de que a pasta só tem arquivos do manifesto passou a aceitar os PNG do `draw`. Teste novo em
  `test_image.py`; documentado no `image.py`, no TRANSLATING e nas regras técnicas do TRANSLATION-STATUS.
- **O resto:** balões "As notícias da / Inazuma Japan para / todos vocês! / Confira sempre!" (cor 12, alinhados à
  esquerda nas linhas pautadas, como o japonês); a aba "Comentários" em `FONT8`, que precisou da aba alargada 14 px
  para a esquerda; "Tópicos" (cor 14, sombra 10); os botões "Ant.", "Próx." e "Sair" (cor 6, sombra 1 nos normais,
  12 nos apertados; o apagar dos apertados vai uma linha mais embaixo, onde ficava a sombra do japonês).

**Verificação:** `image.py check`: 196 imagens, 0 problema; `translate.py check pt-BR`: 0 com problema; 73 testes
ok; `build --install`: 580 patches (novos: `blog_main.SPL/.SPD`). **No jogo** (sessão sem janela, savestate novo
no campo, X → Dados → Blog e o post do CyberLife): título, balões, "Tópicos", botões e a aba "Comentários" no
lugar. Na mesma sessão, Dados → Uniformes mostrou o "Escolha o uniforme" e outros textos em inglês do CyberLife
na tela (anotados no checklist). Savestate de antes devolvido.

## 2026-11-12 — O resto da tela de uniformes (CyberLifePlus 1.21)

- Pedido: mais uma tarefa, sem commit. O item aberto na tarefa do blog: os textos em inglês da tela de uniformes.
  Não estão em texto nenhum (nem na base do CyberLife); comparando o `export` do mod com o do retail em
  `pic3d/uniform`, são dez imagens que o CyberLife mudou: as frases `WUDN_W01` (このユニフォームでいいですか？ →
  "Is this strip OK ?") e `WUDN_W03` (ユニフォームは つうしん・対戦ルートで使えます。 → "This strip is used in
  connect mode and matches."), o cabeçalho da lista `WHDN_W00` (ユニフォーム → "Team strip"), os botões
  `WHDN_B00`/`B01` (けってい/もどる), o ひょうじ do X em `WHDN_B05` e `WHDN_W01`, 自分/相手 em `WUDN_I00` e
  はい/いいえ em `WMDN_W00` e `WMDN_B03`.
- Traduções: "Este uniforme está bom?"; "O uniforme vale na conexão e nas rotas de partida." (つうしん = o menu
  Conectar; 対戦ルート = "rotas de partida", como nos itens), em `FONT8` como o CyberLife, porque a faixa só tem 9
  linhas; "Uniformes" em `FONT8` (o japonês tinha 6 px); "Exibir"; "Você"/"Rival"; "Sim"/"Não".
- Botões: "Confirmar" mede 46 px e o espaço é 42; ficou "Escolher" (39), que conversa com o "Escolha o uniforme"
  de cima. No B, 25 px: "Voltar" (29) só cabia com `"gap": 0`, e o "lt" grudava; ficou "Sair", como no blog.
- No `WMDN_B03` apertado (quadros 1 e 3) o contorno 7 é também a cor do fundo da metade de baixo; lá o apagar só
  tira o 15 (com `ink` [15, 7] a linha inteira viraria o 14 da borda).

**Verificação:** `image.py check`: 206 imagens, 0 problema; `build --install`: 580 patches. **No jogo** (sessão sem
janela, savestate novo, X → Dados → Uniformes): a frase de baixo, "Uniformes", "Escolher", "Sair" e "Exibir" no
lugar. O save do teste não tem uniforme na lista (o A volta ao menu), então a confirmação, Sim/Não e Você/Rival
só na prévia. Savestate de antes devolvido.

## 2026-11-12 — Fichário de jogadores, tela de cima (CyberLifePlus 1.21)

- Pedido: mais uma tarefa, sem commit. O item das imagens do fichário. Comparando o `export` do mod com o do
  retail, o CyberLife mudou 29 imagens: 12 da tela de cima (`pic2d/menu/SMBinder1`/`2`) e 17 da de baixo
  (`pic3d/binder`). Esta tarefa ficou com a de cima; a de baixo virou item próprio no checklist.
- Larguras: o `export` adivinhava 64 células para o `CHUP_S02` (a faixa do título na lista); são 32 (256×32). As
  outras batiam (`S00` 32, `S01` 14, `W00` 32, `W01`–`W07` 27), mas ficaram explícitas no `images.json`.
- Textos: "Fichário de jogadores" (como na mensagem do fichário completo); os grupos Rivais, Times do FF, Times
  do Japão (全国チーム: os times do país inteiro, do IE2; "nacionais" confundiria com as seleções do FFI),
  Academia Alius (o nome dos textos), Times diversos e Times do FFI 1/2, nos botões (`S01`) e nas linhas da
  contagem (`W01`–`W07`), onde o 人 depois do número saiu, como o CyberLife fez; os rótulos do painel (`W00`)
  em `FONT8`, porque cada faixa tem 10 linhas: Como recrutar (仲間にする方法), Onde achar (出現地), Máquina
  (ガチャシステム; "máquina" é como os textos chamam), Moeda e Tipo. O logo em inglês e os ícones M/F do CyberLife
  ficaram: o logo é o nome do jogo, e M/F servem em português.
- Nos botões com furigana (全国, 学園) o texto vai uma linha mais embaixo; o apagar cobre as linhas da furigana
  (cor 14) e a última linha do texto.
- Na `FONT8` do CyberLife o "q" começa 1 px à direita, então "Máquina" parece ter um espaço depois do "á"; é
  igual nos textos.

**Verificação:** `image.py check`: 217 imagens, 0 problema; `build --install`: 580 patches. **No jogo** (sessão sem
janela, savestate novo, X → Dados → Fichário → By areas → North Tokyo): "Fichário de jogadores" nas duas
faixas, o botão "Rivais", a linha "Rivais 20/ 214" sem o 人 e o painel com os cinco rótulos. Os outros grupos só
na prévia. Savestate de antes devolvido.

## 2026-11-12 — Fichário de jogadores, tela de baixo, e a busca por nome que trava (CyberLifePlus 1.21)

- Pedido: mais uma tarefa, sem commit. A tela de baixo do fichário (`pic3d/binder`): 16 imagens que o CyberLife
  pôs em inglês (o `BG01`, com "P" no lugar de ページ, ficou como está).
- Nomes: os times seguem a `BinderData_O` (a tabela do fichário, já traduzida: Sobrenatural, Selvagem, Imperial,
  Robôs de Guarda, Ex-alunos Raimon, Grandes Ondas, Cav. da Rainha, Peq. Gigantes, Mensag. do Céu, Exérc.
  Infernal Z, Anjos Caídos…), mesmo onde o nome inteiro caberia, para o botão bater com a tabela. Os lugares
  seguem os textos e o `ov108`: Tóquio Norte/Sul, Hokkaido, Kyoto…; Área do Japão, Área inglesa, Área de Cotarl…
  (エントランスエリア: "Área de entrada"); Ilha Hidra, Lince, Pavão, Condor, Tartaruga, Monte Magnitude, Outros. Os
  grupos como na tela de cima. Botões: OK/Sair (48 px: "Escolher" e "Voltar" não cabem), Sair/Câm. e Y "Mudar"
  (きりかえ; o CyberLife tinha posto "OK"; "Trocar" não cabe).
- As texturas `B02_*` têm quadros por número de time (vários vazios ou repetidos); as edições vão em coordenadas
  da imagem, um botão a cada 24 px. A furigana dos países (`B02_05`) começa na linha 2 do botão e um nome
  (ヤングイナズマイレブン) chega à coluna 100: o apagar cobre as linhas 1–18 e as colunas 2–101. Nos apagados
  (`B00_01`) a furigana é a cor 4.
- **Busca por nome:** o botão do CyberLife dizia "By names ROM HANG !". No port, com o mod, A em あ行 lê o
  `team.pkb` e a tela para (400 quadros iguais). Sem mod (savestate gravado com `NTR_MODS=vazio`) a mesma entrada
  abre a lista. O aviso continua valendo: o botão ficou "Por nome (trava!)". A causa fica para outra tarefa
  (suspeita: as leituras em kana do `unitbase`). Anotado no checklist.
- O "North Tokyo" da barra da lista é texto do `logic/BinderData_AREA.dat`, que o CyberLife mudou e as ferramentas
  não extraem. Anotado no checklist.

**Verificação:** `image.py check`: 232 imagens, 0 problema; `build --install`: 580 patches. **No jogo** (sessão sem
janela, savestate novo): os grupos (normais e apagados), OK/Sair, "Por nome (trava!)"/"Por área", "Tóquio Norte",
e na lista Sair (normal e apertado) e Câm. Os outros lugares, os times e o "Mudar" só na prévia. Savestate de
antes devolvido.


## 2026-11-12 — Fichário: a busca por nome que travava, as letras da busca e "North Tokyo" (CyberLifePlus 1.22)

- Pedido: corrigir os três itens do fichário que estavam abertos no checklist, sem commit.
- **"North Tokyo":** o `logic/BinderData_AREA.dat` tem 36 registros de 0x20 bytes, com o lugar em +0x04 (20 bytes)
  e números depois. Entrou nos `RECORDS` do `text.py` e ganhou `texts/BinderData_AREA.json`, com os nomes dos botões
  da tela de baixo (Tóquio Norte… Fuji; Área de entrada… Área de Cotarl; Ilha Hidra… Monte Magnitude, Outros). Os
  対象外 (sem id de lugar, sem uso) viraram "Nenhuma".
- **A trava:** a suspeita (as leituras do `unitbase`) estava errada: com as leituras do original o jogo ainda
  parava. Bissecção com cópias do mod (o savestate não carrega com outro mod, então cada teste partiu do boot): só os
  overlays → abre; só o `logic/` → trava; só o `unitbase.dat` → abre; só o `usearch.dat` → trava. O `usearch.dat` é a
  tabela da busca (2582 registros de 0x2C bytes: nome da lista, outro nome, id do jogador em +0x24, flags), em ordem
  de kana; o CyberLife pôs romaji nos dois nomes.
- A build com rastreio (`NTR_PROFILE`) mostrou, depois do A, 2 milhões de chamadas por quadro de
  `func_ov131_0213c994` e do `strlen`. Essa função dá o kana com que um nome começa (1 = あ … 44 = わ, 0 = nenhum;
  tabela tirada no jogo sem mod com um log no gancho), e `func_ov131_0213d864`, para encher a lista, tenta um kana
  depois do outro (de 1 a 46, dando a volta) até achar um com nome, sem limite. Com todos os nomes em latim nenhum
  kana tem nome: laço infinito, no console também.
- Correção no port, porque um patch de código num overlay não muda o código recompilado: gancho HLE `name_initial`
  (`hle.tsv`, `hle.cpp`) que, para um nome que começa com letra latina, devolve o kana da letra; os outros vão para
  a função original (sem mod nada muda). As 26 letras vão em ordem pelas dez linhas, respeitando os kana que as
  imagens têm: 5 por linha, 3 em や行 e só わ em わ行 (as peças destacadas `W05`–`W07` são 44, sem を/ん; os índices
  45/46 ficariam sem imagem). Ficou A–B, C–E, F–G, H–I, J–K, L–M, N–O, P–R, S–X (o X, sem jogador, junto do W) e
  Y–Z (os dois no わ). As iniciais dos 1615 jogadores são todas A–Z.
- Imagens (`pic3d/binder`): os botões das linhas (`CHDN_B01`, "A - B"…), a barra de abas (`W01`, A C F H J L N P S
  Y), a faixa de cada linha (`W02`, as células sem letra ficam vazias), as abas destacadas (`W04`) e as letras
  destacadas (`W05`–`W07`). As posições das células saem dos pixels do original (gerador no scratchpad). O botão
  "Por nome (trava!)" voltou a ser "Por nome".
- Fica aberto: dentro de cada letra a lista segue a ordem do `usearch.dat` (a dos kana), não a alfabética.

**Verificação:** `translate.py check pt-BR`: 53547 linhas ok, 239 imagens, 0 problema; 73 testes ok; `build
--install`: 580 patches. **No jogo** (sessões sem janela do boot, com o mod): Rivais → Por nome mostra os botões
A–B…Y–Z; S–X abre a lista (121/173 páginas) com a barra de abas e o S destacado; o Y ("Mudar") mostra S T U V W;
na H–I aparece o "Heiki". Por área → "Tóquio Norte" na barra. Savestate de antes devolvido.

## 2026-11-12 — Busca por nome do fichário em ordem alfabética (CyberLifePlus 1.22)

- Pedido: mais uma tarefa do checklist, sem commit. Peguei o item aberto na tarefa anterior: dentro de cada letra a
  lista seguia a ordem do `usearch.dat`, a dos nomes japoneses.
- Reordenar o arquivo não dá. Varri o código atrás de acessos a +0x7ec (o ponteiro da tabela): quase todos procuram
  pelo id do jogador (+0x24) ou só contam, mas `func_0207371c` passa a **posição** do registro para
  `func_020508fc` sobre o bitset 0x020A0DB0, o mesmo de jogador obtido que o `ov052` lê pelo índice da tabela de
  ids ordenada (`func_0204bc4c`, busca binária em +0x814). É o que os casos 0x19/0x1a do `func_0204f888`
  (estatísticas) devolvem; mudar a ordem mudaria esses números.
- Então a ordem muda só na tela: a lista de um kana é um deque de entradas de 0x18 bytes (id, grupo, flags e a
  cópia do nome em +8), 0x2A por bloco, {primeiro, tamanho, mapa, primeiro bloco, blocos, tamanho do mapa}
  (`func_ov131_0213fd14`, `0213e0e0`). Gancho `name_list` em `func_ov131_0213d864`: depois da original, lê as
  entradas, e se todos os nomes começam com letra latina faz um `stable_sort` pelo nome (sem diferenciar
  maiúsculas) e as grava de volta. Com nomes em kana (sem mod) nada muda.

**Verificação:** build ok. **No jogo** (sessões sem janela do boot): com um log temporário, os 144 nomes do H saíram
em ordem (Hachisuga, Hada, Haduki, Hafu…; o "Heiki" é o 63º); depois, sem o log, o "Heiki" apareceu na 4ª linha da
página 36, onde a ordem o põe. Sem mod a busca abre igual ao original (あ行, 1/180 páginas).

## 2026-11-12 — Fase 2: rótulos curtos, leitor de furigana com ASCII, inglês dos overlays e nomes das lojas (CyberLifePlus 1.23)

- Pedido: fazer o que estava pendente na fase 2 do checklist da tradução (quatro itens), sem commit.
- **Rótulos curtos**, vistos no código (Ghidra; o `analyze.py export` dos overlays e uma busca dos ponteiros nos
  `.bin` do dsd):
  - "そうび" (`ov053`) é um dos quatro rótulos do menu de um jogador (わかれる/そうび/ひっさつわざ/アイテム, tabela em
    0x0211EA38), que o `func_ov053_0211b61c` manda direto para o `func_020425fc`, o desenho comum. Os outros três já
    iam em pares (o espaçador sem largura também passa no desenho comum); "Equipar" só cabe em texto comum:
    `PLAIN_LABELS`.
  - "かう"/"うる" (`ov062`) começam o título da loja: `func_ov062_0211a520` monta o verbo + uma linha do
    `logic/ShopName.dat` (o arquivo inteiro, separado em CR) e chama a janela `020f2304`, que passa pelo leitor de
    furigana. A tela é de 128 px (`func_02059630(…, 4, 2)`: tamanhos em log2, 8 << 4) e os argumentos da pilha são
    zero, sem pixel entre as letras. O original mais largo dá ~117 px.
  - O `ShopName.dat` estava no inglês do CyberLife e fora do `text.py`. Entrou como `LINE_FILES` (lugar
    `ShopName.dat:linha`, o `apply` refaz o arquivo a partir das linhas do original). O CyberLife juntou duas
    linhas com um LF sozinho ("Candy Shop\nItem Store Edition"), e as duas últimas lojas ficavam uma linha abaixo.
    Os nomes: G-Mart, Penguigo, 秘宝堂 = "Técnicas" (a "loja de técnicas" do diálogo), 万屋 = "Loja", os códigos dos
    países como no original (JP, GB, AR…), as cidades por extenso, 最強ショップ = "Loja Suprema", 真・最強 = "Loja
    Suprema Real", 駄菓子屋 = "Docearia", 出張版 = "G-Mart Itinerante". Os verbos "Comprar"/"Vender" (7 bytes) não
    cabem em pares: vão em texto comum, com regra própria (`LABEL_RULES`, 40 px sem pixel entre letras), e a linha
    começa com ": " e vai até 94 px.
  - "ファイター" (`ov082`) não é desenhado: `func_ov082_0211aca8` o compara (`func_02014f0c` = `strcmp`) com um campo
    do jogador, e o `func_02070530` do ARM9 grava esse mesmo texto (a sua cópia em 0x020914B0) nos jogadores
    0x10–0x1F (`func_0204ee18`). O ARM9 o mod não muda, então fica em japonês, como as senhas.
- **Leitor de furigana com ASCII (port):** gancho `ruby_parse` (`hle.tsv`, `hle.cpp`) no `func_ov016_020f24e8`, com o
  mesmo comportamento (o `char` com sinal: byte de 0x80 para cima ou de controle = primeiro de dois; `[`, `/`, `]`
  das leituras; `\n` fica), mas um byte de 0x20–0x7E fora de uma leitura sai como letra (o original o jogava fora).
  Japonês não tem esse byte. Visto no jogo: o perfil da tela dos Amigos sai igual com o gancho e com o original
  (chave temporária, já tirada). Achado: a "Precisamos de Endo!" do `ov044` nem passa pelo leitor (nenhuma chamada
  no log), e por isso o "Endo" sempre apareceu; a perda dos nomes era uma previsão. Uma varredura das chamadas às
  duas janelas (`020f2184`/`020f2304`) achou ~50 overlays; no `ov059` o `sprintf` é de mensagem fixa. Não achei,
  no save de teste, uma mensagem com nome que passe pelo leitor.
- **Os 46 textos em inglês dos overlays**, pelo código:
  - `ov045` (descrições dos treinos): pares de ponteiros (linha 1, linha 2) em 0x02120544, desenhados por
    `func_ov045_0211b2b0` com a fonte em 0x02099ED0 = `FONT8` (0x02099E8C + 0x44, como no `text_hd.cpp`), uma
    linha a cada 9 px numa tela de 128 px. O `check` agora mede esses com a `FONT8` (`FONT8_LABELS`). Texto no
    padrão "Sobem o Chute e / o Físico.", "Vencer dá muita / experiência!", "Os status não / mudam.".
  - `ov070`: `func_ov070_0211c228` faz `sprintf("%s%s", tipo, ordem)` num buffer de 32 bytes e o desenha em texto
    comum (`FONT12`) numa tela de 128 px, centrado pelo número de letras japonesas. Tipos Chute, Ataque, Defesa,
    Goleiro (como os cadernos de técnica) e "Habil." (スキル em 7 bytes); ordens " (TP)", " (nome)",
    " (elemento)". O "（ＴＰ順）" tem um kanji só, o `jp_text` não o pegava: `SHORT_STRINGS`.
  - `ov109`/`ov110`: tabelas de 7 rótulos de status, `FONT12`, desenho comum (vtable +8 da fonte em 0x02099F50).
    Viraram grupos de `MENUS` (72 px, o "コントロール"), com os nomes completos (Chute, Físico, Defesa, Coragem,
    Resistência, Velocidade, Controle).
  - "マスター" (`ov000:0x19374`): `func_ov000_020c9794` desenha "Nível do time" + número abaixo de 60 e, a partir
    daí, este texto no lugar: "Mestre".
  - `ov131`: "すれちがい"/"チームダウンロード" vão para `func_02046508`, que copia 16 bytes para o objeto da
    comunicação sem fio (nome da sessão): traduzidos ("Passing", "Download de time"), mas nada os desenha.
    "エラー" é o valor comparado com o que o jogador digita quando não há senha ("トンコツ" quando há), e "はいし" é
    copiado para um campo de comando de script que o `ov000` compara: não aparecem, ficam como o CyberLife.
- **Imagens em inglês:** levantamento de novo (`image.py export` do mod e do original, folhas de contato de todas
  as 521 imagens mudadas pelo CyberLife sem edição nossa). Quase todas têm inglês: partida, botões repetidos,
  treinos, torneio, scout, troca/Passing, formação, técnicas, itens, mapa de contatos, configurações, tutorial e
  outras. Anotado no checklist; ficou para as próximas etapas.

**Verificação:** `translate.py check pt-BR`: 53637 linhas ok, 239 imagens, 0 problema; `build --install`: 580
patches, versão 1.23 (o `ShopName.dat` do mod com 64 linhas, como o original); 73 testes ok; `survey` 99,4 % (menus
no código 94,7 %: o "（ＴＰ順）" entrou na conta). Build do port ok. **No jogo** (sessão sem janela, savestate novo): o
perfil pelo leitor novo, igual ao original; o resto (loja, treinos, lista de técnicas, status, "Equipar",
"Mestre") só no `check`: no save de teste essas telas não estão perto.

## 2026-11-12 — Imagens da partida em PT-BR (ainda mod 1.23)

- Pedido: "comece pela partida" (as imagens em inglês da fase 2, começando pelas telas da partida).
- **`image.py`, opções novas do `text`** (para as letras grandes e em degradê da partida sem desenhar à mão):
  `"scale"` (2 = cada pixel da fonte vira 2×2; `[1, 2]` = letra alta e estreita, para frase longa em faixa
  curta), `"colour"` como lista (uma cor por linha da célula da fonte, de cima para baixo), `"bold"` (tinta mais
  uma vez um pixel à direita), `"italic"` (inclina um pixel a cada n linhas) e `"outline"` como lista (anéis de
  dentro para fora, como o contorno escuro + claro dos logotipos). No `erase`, `"rows"`: cada pixel toma o pixel
  da sua coluna numa faixa de linhas limpas (fundo com listras em pé, como a tela de resultado). Testes novos
  (`test_erase_rows`, `TextTest` com uma fonte de mentira).
- **59 imagens** das telas `MPS*`/`SPS*` (lista e textos no checklist). Escolhas: 前半終了 = "Intervalo", 後半終了 =
  "Fim do tempo normal" (o jogo só a mostra quando vai para a prorrogação), バーニングフェーズ発動/終了 = "EM
  CHAMAS!"/"FOGO APAGADO!!" (a barra de cima só cabe "Em chamas!"), 必殺タクティクス = "TÁTICA ESPECIAL!",
  シュートチェイン = "CHUTE EM CADEIA!!", シュートブロック = "BLOQUEIO!!", ドロータイム = "PAUSA TÁTICA", 選手情報 =
  "Ficha", ねっけつ/ゆうじょう = "Garra"/"Amizade" (como nos textos), ナイスプレイボーナス = "Bônus de destaque",
  前半/後半/延長 = "1T"/"2T"/"Pr. 1T"/"Pr. 2T". Várias imagens o `export` mostra com largura errada (352×8 etc.):
  a largura certa foi achada exportando em várias e vai no `"width"`.
- Ficaram como o CyberLife: ícones no lugar dos kanji, logotipos dos jogos, "Menu", "NEW", "LEVEL UP!!",
  `SPSEnc:MBU_N05` (o CyberLife mudou o tamanho da imagem) e `MPSPrd:RST_DN_B01` (pedaços de sprite).
- **No jogo** (sem janela, `NTR_RTC` fixo): andando no campo do save de teste (direções alternadas a partir do
  quadro 3300) cai numa batalha por volta do 5800; savestate no 6400; dali `TOUCH@128,176` = Iniciar e
  `TOUCH@150,40` = saída de bola. Vistos: "Batalha!", "Objetivo", "Tempo limite", "Você pode mudar a posição dos
  jogadores.", Fugir/Iniciar/Menu, "Toque onde chutar a bola!", "Desvie do rival!". Na mesma tela aparecem em
  inglês "Time Limit", "Technic", "Dodge" e "Charge": vêm do `pic3d/common.pkb`, cujo índice não é o PackNum dos
  scripts (`read_pack` recusa); fica para a próxima etapa.

**Verificação:** `image.py check`: 298 imagens, 0 problema; 77 testes ok; `translate.py build pt-BR --install`:
580 patches, versão 1.23 (sem commit).

## 2026-11-12 — Botões repetidos dos menus (ainda mod 1.23)

- Pedido: seguir "pelos botões repetidos" (Sim/Não, OK, Sair...).
- Imagens idênticas são poucas (26 grupos); o mesmo botão aparece em texturas diferentes. Então: um script de
  trabalho (fora do repositório; o resultado fica no `images.json`) recorta o rótulo de botões do original (a cor
  mais clara do quadro, sem o ícone (A)/(B)/(Y), mais 1 px), 19 modelos, e os procura pixel a pixel (RGB) em todos
  os PNGs do `export --retail`. Em cada achado escreve `erase` + `text`, com as cores achadas pelo RGB na paleta
  daquela imagem; a área do texto vai até a borda do quadro em que o botão está; fonte `FONT12`, senão `FONT8`,
  senão `FONT8` com `gap` 0 e sem contorno.
- O apagamento foi o que deu trabalho: copiar de uma coluna pegava o ícone ou o chanfro; pela cor de tinta,
  o contorno do botão apertado tem a mesma cor do fundo de baixo. Ficou assim: um `erase` com `ink` por faixa
  de linhas, e a cor de fundo de cada linha é a mais comum entre os pixels que não encostam (3×3) na letra; essa
  cor sai da tinta daquela linha.
- Só entram imagens em que o mod difere do original apenas nos botões (até 3 pixels soltos); senão o resto que o
  CyberLife traduziu voltaria ao japonês. `HWD_B00_1`/`_2` (texturas de 2 bpp no mod, que o `export` pula):
  conferidas a olho, só botões.
- Rótulos pela convenção do diário (2733, 2773): もどる = Sair (não Voltar, que não cabe), おわる = Fim, やめる =
  Parar, けってい = OK, コマンド = Menu, チェック = Ver, せってい = Opções; novos: かんりょう = Concluir, えらぶ =
  Escolher, つかう = Usar, へんこう = Mudar, そうび = Equipar, いれかえ = Trocar, きりかえ = Alternar, おぼえる =
  Treinar ("Aprender" não cabe), つかえるひと = Quem usa.
- 88 imagens. Ficaram 13 com outros textos do CyberLife (lista no checklist).
- **No jogo:** Amigos (OK, Menu, Sair; Trocar, Menu, Fim) e a mochila (Usar, Menu, Fim). O título "Items" da
  mochila é outra imagem, ainda em inglês.

**Verificação:** `image.py check`: 386 imagens, 0 problema; `build --install`: 580 patches, versão 1.23 (sem commit).

## 2026-11-15 — Posts automáticos do blog (CyberLifePlus 1.24)

- Pedido: uma tarefa pendente da tradução, sem commit. Escolhido o item dos 10 posts automáticos do blog (fase 4),
  os últimos 20 lugares do `translate.py todo pt-BR --japanese`.
- **Quem monta o post:** o `ov018` (carrega `script/blogpost.dat`). O `func_ov018_0211b288` copia o modelo para
  outro buffer: um byte de 0x80 para cima vai com o seguinte, `\n`/`\f` e os outros ASCII vão sozinhos, e um `%`
  seguido de `s` vira um nome. O primeiro `%s` é o nome completo (`unitbase.dat` +0x00, pelo `func_0204bd64`) e o
  segundo o nome das listas (+0x1C); nos posts 8 e 10 (download de item), o nome do item (+0x25 do registro) nas
  duas vezes. O `func_0204294c` antes da cópia só mede a largura. O nome entra como está (no PT-BR, ASCII em meia
  largura) e o post vai para o leitor de furigana, em que o gancho `ruby_parse` (v1.23) desenha o ASCII solto.
- **`ntr/text.py`:** no `subtitled` com `blog=True`, o `%s` sai como `25 73` (antes viraria `％ｓ`), e um espaço
  ou acento logo antes dele leva o 0xDF como par (senão o par seria o `%`, e o nome não entraria). Legendas sem
  mudança. Quatro casos novos no `test_subtitles`.
- **Textos:** títulos ("Novo jogador pelo scout!", "...por contratação!", "Um jogador saiu do time", "Novo item por
  download!") e os textos, com o nome numa linha só dele. Os "３", "１", "２" dos modelos japoneses (cara de
  rascunho) ficaram de fora. 引き抜き = contratação, 人脈システムのボード = quadro do mapa de contatos, 商店街奥の
  スポーツショップ = loja de esportes no fundo do bairro de lojas (como nos scripts). Sem aspas: não há forma de
  largura cheia.
- **Medidas:** com "Ichirota Kazemaru" (89 px) no `%s`, a linha mais larga dá 144 px (cabem 186). O nome
  completo vai até 27 letras (~148 px), sempre sozinho na linha; o segundo `%s` é o nome curto (16 bytes).
- **Não visto no jogo:** precisa recrutar alguém pelo scout no save de teste. Ficou no checklist (fase 6).

**Verificação:** 29 testes do `test_text` ok; `translate.py check pt-BR`: 53.657 linhas ok; `build --install`:
580 patches, versão 1.24; no `blogpost.dat` gerado, `%s` = `25 73`; `survey`: blog 3.443 → 0 (100 %) (sem commit).

## 2026-11-20 — Imagens da partida no `pic3d/common.pkb` (CyberLifePlus 1.25)

- Pedido: mais uma tarefa da tradução. Escolhido o item "o resto da partida está no `pic3d/common.pkb`" (fase 2,
  imagens em inglês), que aparece em toda partida.
- **Formato:** o `.pkh` do `common` não é PackNum: registros de 16 bytes (u32 hash, offset, tamanho, a primeira
  palavra da entrada, ou seja o cabeçalho LZ10), em ordem de hash, entradas alinhadas em 16. O hash é o CRC32 do
  nome do arquivo em minúsculas (`arrow.pac_`, `yddn_w00.pac_`…): os 37 nomes do `common` e os 27 do
  `replaceunit` saíram por força bruta com os prefixos das strings dos overlays (o código monta a maioria com
  `sprintf`). Seis pacotes de `pic3d` usam esse índice (`common`, `mbd_s`, `mf`, `replaceunit`, `script/mbv_c`,
  `script/tcv_c`), todos com imagens 3D que o `Picture` já lia; o `ih`/`io` são PackNum e de outro conteúdo.
- **`tools/ntr/image.py`:** `is_hashed`, `read_hashed`, `write_hashed` e `HASHED_NAMES` (entrada sem nome
  conhecido vira `<hash>.pac_`). **`tools/image.py`:** os pacotes entram no `export`/`check`/`apply`
  (`"pic3d/common.pkb": {"mbd_w00.pac_": [...]}`), e a edição nova `keep` devolve um retângulo como a base o
  deixou (lido do mod em que as edições são escritas; no `build` é uma cópia nova da base). Ela resolve o caso das
  imagens em que o CyberLife mudou mais coisas além do texto: aqui, os ícones de elemento no lugar dos kanji
  風林山火 do `mbd_w00`, que voltavam ao japonês. Testes novos: `HashedPackTest`, `test_keep`.
- **Imagens (7 das 9 que o CyberLife mudou):** `gmdn_u00` (faixas de fim de tempo: mesma paleta e mesmo layout do
  `MPSAct:GMDN_U00`, então as mesmas edições), `mbd_w00`/`mbd_w01` ("Técnica", `FONT12` com contorno, do tamanho
  do "Technic" do CyberLife), `gmdn_r00` (リプレイ = "Rever", em negrito como o original), `yddn_w00` (ねっけつ =
  "Garra", como nos textos), `mln_p02` (トピックス/メンバー/サーチ/もくてき = Notícias/Membros/Busca/Objetivo, `FONT8`)
  e `ply_bkr01` (balões de 32 px: ミス = "Errou!", ダイレクト = "Direto!", とっぱ = "Passou!", ナイス = "Boa!",
  チェイン = "Cadeia", ブロック = "Defesa!"; `FONT8` com 1 px entre as letras: em negrito ou com `gap` 0 as letras
  grudavam, e "Bloqueio" tem 33 px para 28). Ficaram como o CyberLife o Sim/Não do `mln_w01` (já em português), os
  ícones do `ply_num` e "技LvUP!". No primeiro `erase` dos balões, o `from` 0 pegava o contorno do "Direct"
  (coluna 0 não transparente): passou para a coluna 31.
- **No jogo** (sem janela, `NTR_RTC` fixo, save `foxperks-1` copiado): A no 400, 900, 1150…2500, depois
  esquerda/cima/direita/baixo em blocos de 60 quadros a partir do 3300 → batalha no ~5600; savestate no 5800 (o
  antigo foi guardado e devolvido). Dali, `TOUCH@128,176` no 100 e toques em `150,40`: disputa no ~1480 com
  "Técnica" sob os números das duas equipes, ícones do CyberLife no lugar. Na mesma tela continuam em inglês "Time
  Limit", os botões dos comandos ("Catch"/"Punch", "Block"/"Sliding tackle", "Shoot") e o balão "To me!": não
  estão no `common` (os botões devem estar no `pic2d/cmd/mbd_c.pkb`, PackNum de imagens 2D, que o CyberLife mudou).
  A partida parou na escolha da força do chute; faixas, balões, Rever, Garra e as abas só no `check`.
- **Ficou para depois** (no checklist): os botões dos comandos e o "Time Limit"; os nomes das técnicas e táticas
  das animações (`script/mbv_c` 396 imagens, `tcv_c` 22), que o CyberLife pôs em romaji e inglês.

**Verificação:** 79 testes ok; `image.py check`: 393 imagens, 0 problema; `translate.py build pt-BR --install`:
580 patches, versão 1.25; o `common.pkb` gravado no mod tem as mesmas 7 imagens do `check`, e as outras iguais
às do CyberLife (sem commit).

## 2026-11-21 — Botões fora dos modelos (CyberLifePlus 1.26)

- Pedido: o item "botões em imagens com outros textos do CyberLife" (fase 2, imagens em inglês).
- **O que eram as 13:** comparando o `export` do mod com o `--retail`, em 9 delas o CyberLife só tinha mudado os
  botões. Elas ficaram de fora na v1.23 porque algum rótulo não estava nos 19 modelos (つぎへ, もらう, みる) ou estava
  centrado num botão de 96 px, e aí a sobra parecia "outro texto". Como não há mais nada do CyberLife nelas, as
  edições partem do original e o `keep` não foi preciso. Os quatro do `MMSlot` (janelas de carregar/salvar
  `SFDN_W01`/`W03`/`W04`/`W06`/`W07`) já estão em português do CyberLife, botões incluídos (Sim/Não/Aceitar):
  ficaram como estão.
- **Edições geradas** por um script de trabalho (fora do repositório; o resultado fica no `images.json`), no
  método da v1.23: em cada quadro de botão, a letra é a cor mais clara do rótulo (branco; no botão apagado o `c`)
  e o contorno, a cor vizinha mais comum; o fundo de cada linha é a cor mais comum entre os pixels que não encostam
  (3×3) na letra, e sai da tinta daquela linha (no botão apertado as últimas linhas têm o fundo da cor do
  contorno). A caixa vai do pixel 19 até a borda direita do quadro; fonte `FONT12` com contorno, senão `FONT8`,
  senão `FONT8` com `gap` 0. A primeira versão errava o fundo nas linhas cheias de letra (pegava a própria tinta)
  e cortava a caixa nos botões apertados (a cor de dentro entrava como borda); corrigido antes de gravar.
- **Rótulos:** つぎへ = "Próx." (como no blog; "Avançar" só cabia em `FONT8` sem espaço, apertado demais),
  もらう = "Pegar" (receber um item no Passing), みる = Ver, おわる = Fim, けってい = OK, もどる = Sair, いれかえ =
  Trocar, えらぶ = Escolher, きりかえ = Alternar, つかえるひと = Quem usa (em `FONT8`).
- **Jogo-treino** (`practice_rule:PRRD_W00`/`W03`), feitas à mão: a pergunta é branca (cor 8) sem contorno, com
  furigana na cor 15, sobre o verde com a bola d'água; apagada com `ink` [8, 15] e escrita em `FONT12`.
  試合をはじめますか？ = "Começar a partida?"; データをセーブします。よろしいですか？ = "Os dados serão salvos." /
  "Continuar?" (`line` 21, como as duas linhas do original; mesmo padrão das janelas do `MMSlot`). はい/いいえ =
  Sim/Não (letra `e` com contorno `9`). No `W03` sobra uma marca quase invisível do contorno da bola à esquerda de
  "Continuar?".
- **Não visto no jogo:** ficou no checklist (fase 6). O torneio, o fichário de técnicas, o tutorial e o jogo-treino
  dão para ver no save de teste; Passing e troca precisam de comunicação.

**Verificação:** 79 testes ok; `image.py check`: 402 imagens, 0 problema; `translate.py build pt-BR --install`:
580 patches, versão 1.26; as 25 imagens dos 8 arquivos exportadas do mod instalado são iguais às do `check`
(sem commit).

## 2026-11-21 — Nomes das técnicas e táticas nas animações (CyberLifePlus 1.27)

- Pedido: o item "nomes das técnicas e táticas nas imagens das animações" (`pic3d/script/mbv_c.pkb`, `tcv_c.pkb`).
  Mostrados ao usuário exemplos do que o CyberLife pôs (Tenma Shot, Pegasus Shot em トライペガサス, Dobugiri, Super
  Scan OF, Invincible Lance, Full Moon Formation, Andes Lion, Triple God Hand, Inazuma-1, Bunshin D. Zone, Majin
  The Hand, Million Hand). **Decisão do usuário: igual à lista em tudo** (`command.dat`/`tacticscmd.STR`).
- **Nomes das entradas:** por força bruta no CRC32, `mbv_c%03d.pac_` (409 de 411; o número é o da técnica no
  `command.dat`) e `tcv_c%03d.pac_` (1–22, na ordem da lista de táticas; Rolling Thunder está no 10 e no 20). Em
  `tools/ntr/image.py`, o `HASHED_NAMES` ganha `mbv_c000`–`999` e `tcv_c000`–`999`.
- **Por que redesenhar tudo:** ler o texto das imagens do CyberLife (recorte das letras e votos pelos nomes da lista)
  não deu certo: letras coladas pelo kerning e cada nome estreitado na horizontal para caber (a mesma letra com
  várias larguras), e faltam letras (V, Y, q, números). Como a decisão é igual à lista em tudo, todas as imagens
  com nome foram refeitas do zero, sobre o original: imagem inteira em `translations/pt-BR/images/pic3d/script/`
  (`mbv_c.pkb/mbv_c<nº>.pac_.png`, `tcv_c.pkb/tcv_c<nº>.pac_.png`), então o quadro e a paleta são os do japonês
  (o CyberLife tinha mudado 175 quadros e a paleta, com um cinza-claro a mais).
- **Desenho** (script de trabalho fora do repositório, ImageMagick só para gerar os PNG): fonte Adwaita Sans Black
  (SIL OFL), 21 pt nas técnicas (maiúsculas de 15–16 px, como as do CyberLife), em tons quantizados para as cores do
  original (branco 15, cinza 2 na borda) e contorno preto de 2 px (quadrado 5×5), o alto das letras na linha 5,
  centrado no quadro com 4 px de margem; se não cabe, a imagem em cinza é estreitada antes de quantizar (207 cabem
  inteiros; o mais apertado, "Honoo no Kazamidori", a 66 %). Táticas a 24 pt, com o degradê de 6 faixas do
  original (cores 13→8, de cima para baixo), cinza 14 na borda e contorno branco 15, kerning +1.
- **Fora:** 228 e 349 (sem nome nem no original) e as 53 imagens de outra paleta: avisos da jogada (1–10),
  ícones (50–58) e nomes de times e lugares (901–939), que o CyberLife pôs em inglês ("Brainwashing" em 御影専農中,
  "Otaku", "Farm"…). Ficou um item novo no checklist.
- **Não visto no jogo:** item na fase 6.

**Verificação:** 79 testes ok; `image.py check`: 778 imagens, 0 problema; `translate.py build pt-BR --install`:
580 patches, versão 1.27; as 376 imagens exportadas do mod instalado são iguais às do `check` (sem commit).

## 2026-11-27 — O resto da partida (CyberLifePlus 1.28)

- Pedido: a tarefa "o resto da partida" do checklist (botões dos comandos, "Time Limit", balão "To me!").
- **Botões dos comandos:** o `pic2d/cmd/mbd_c.pkb` é um pacote PackNum (o índice dos scripts, `read_pack`) de 401
  imagens 2D de 1024 bytes, uma por técnica, com a chave = nº do `command.dat` (1 = フェイント, 51 = キーパープラス…);
  o `tcd_c.pkb` tem os 22 rótulos de táticas (na ordem da lista; o 20 é "エターナルブリザードゾーン2", que não está
  nela). O mapa não diz a largura e o `guess_width` errava (28×1): são 14 células (112×16) e 17 (136×16).
  `tools/image.py` agora lê e grava esses pacotes: entradas `mbd_c<chave>.pac`, largura no `PACK_CELLS` (usada no
  `export`, no `check` e no `apply`), e uma entrada menor mantém o tamanho antigo (completada com zeros, como todas
  as do CyberLife, 1024). Regravar sem mudanças dá os mesmos bytes. Também entrou `"align": "right"` no texto.
  Testes novos: o pacote PackNum (nomes, largura, tamanho mantido) e o alinhamento.
- **Estilo do original:** letra de 1 px na cor 9 (vermelho) ou 12 (azul, goleiro e defesa), sombra 7 à direita e
  embaixo, contorno branco de 2 px; as técnicas com marca têm uma letrinha no canto de cima, B (cor 5), C (13) ou L
  (4), logo depois do nome. Em `image.py`: `FONT12` com `bold`, `shadow` 7 e `outline` [15, 15]; a marca em `FONT8`
  em negrito com contorno 15.
- **Largura:** o japonês e o CyberLife nunca passam do pixel 85. No jogo (régua de 0 a 111 pintada em "Dodge" e
  "Charge" numa cópia do mod), a imagem aparece inteira e o botão vai até ~108 px; depois dos ~85 px ficam as listras
  diagonais. Escala: negrito com 1 px entre as letras até o pixel 83; negrito sem espaço até 83; negrito sem espaço
  até 104 (sobre as listras); sem negrito sem espaço até 104 (11 nomes: os Koutei Penguin, Honoo no Kazamidori…).
  A `FONT8` como último recurso ficava pequena demais (testado e descartado), e espaços mais estreitos entre as
  palavras quase não mudavam a conta. Nomes **iguais à lista** (decisão da v1.27): 399 técnicas, 21 táticas;
  ficaram como o CyberLife o 228 e o 349 (sem nome) e o `tcd_c020`. Gerado por um script de trabalho (fora do
  repositório; o resultado fica no `images.json`).
- **"Time Limit":** não estava no `mbd_c` nem no `common`. Comparando tudo o que o CyberLife mudou: é o
  `SPSEnc:MBU_N05`, que a v1.23 tinha deixado de lado porque o `export` o mostrava como 80×24 ("mudou o tamanho"). São
  cinco rótulos de 48×8, um embaixo do outro (largura 6): 前半, 後半, 延前, 延後, 制限時間. Feitos 1T, 2T, Pr. 1T,
  Pr. 2T (os traços do lado encurtados) e "Tempo limite" em `FONT8` laranja (cor 10). Em 46 px a `FONT8` sem espaço
  grudava ("Tenpo lmite") e com 1 px não cabia, e o "p" dela tem avanço largo ("Temp o"): ficaram três pedaços,
  "Temp" + "o" + "limite", com 1 px e 3 px entre eles.
- **Faixas de instrução** (`pic2d/mbd_c04/10/19/21/23.pac_`, de 256×16 e 176×16, alinhadas à direita): letra branca,
  cinza-claro (8) no meio e cinza (7) embaixo, contorno 1. コマンド選択 = "Escolha o comando", Bボタン：パスキャンセル
  = "Botão B: cancelar passe", キャラを うごかせ！ = "Mova os jogadores!" (como no `MPSAct`), 必殺タクティクスを 選べ！ =
  "Escolha a tática especial!", 必殺タクティクスが くるぞ！ = "Lá vem a tática especial!" (o CyberLife tinha "Play your
  hissatsu tactic").
- **Outros letreiros da partida** achados na mesma comparação: `pic3d/script/gmdn_f00`/`f01` (オフサイド/ファウル =
  "Impedimento"/"Falta", `FONT12` ×2 em negrito, contorno preto duplo) e os de resultado `gmdn_v00`–`v02` (勝利/敗北/
  引分け = "Vitória!"/"Derrota!"/"Empate!"). Nos de resultado a `FONT12` ampliada ficava quebrada e oca: foram
  redesenhados como imagem inteira (`translations/pt-BR/images/pic3d/script/gmdn_v0*.pac_/`) em Adwaita Sans Black
  (SIL OFL, como as animações), estreitada para caber em 192×64 (59–74 %), com o degradê de cima para baixo e os
  contornos do original (de dentro para fora: 13, 1, 1, 2, 15 / 10, 2, 2, 3 / 14, 1, 1, 15). O que fica fora do quadro
  de 192 px (uma barra branca no `v02`) continua igual.
- **Não achados:** o balão "To me!" não está em nenhuma imagem que o `image.py` lê. O CyberLife mudou também
  `model/obj/mr_nsbtx.pkb` (uma textura de chão, sem texto), `model/char/pbf`/`pcm` (modelos) e os nomes de times e
  campos (`pic2d/team/*.pkb`, `pic2d/field/wgd_s.pkb`, PackNum de imagens 2D em inglês): ficaram itens no checklist.
- **No jogo** (sem janela, `NTR_RTC` fixo, save `foxperks-1` copiado; o savestate não carrega depois de reaplicar o
  mod, então do começo: A no 400…2500, direções a partir do 3300, Iniciar no 5890 e toques em `150,40` a cada 60
  quadros → disputa no ~7690): os botões "Dodge"/"Charge" no estilo novo e "Tempo limite" no relógio. Os rótulos com
  marca, os longos, as faixas e os letreiros só no `check` (item na fase 6).

**Verificação:** 81 testes ok; `image.py check`: 1.209 imagens, 0 problema; `translate.py build pt-BR --install`:
580 patches, versão 1.28; as 432 imagens dos arquivos mudados, lidas do mod instalado, são iguais às do `check`, e as
três deixadas de lado (228, 349, `tcd_c020`) iguais às do CyberLife (sem commit).

## 2026-11-27 — Avisos e nomes de lugares do `mbv_c` (CyberLifePlus 1.29)

- Pedido: mais uma tarefa da lista; escolhida "as outras 53 imagens do `mbv_c`" (mesma partida, pacote já lido).
- **O que são** (`pic3d/script/mbv_c.pkb`, 3D de 256×32 com o desenho nos primeiros 160 px): os avisos da jogada
  (しっぱい!! no 1 e no 10, パワーダウン! no 2, チェイン!! no 3, ブロック!! no 4, numa cor só com contorno preto), o × do 0,
  os selos 改/真/V2/V3/G1–G5 (50–58, níveis das técnicas), o `28c062b9` (a tática ゴーストロック) e 39 nomes de escolas
  e lugares (901–939), com furigana e um degradê de 12–14 tons em paleta própria.
- **CyberLife:** inglês, às vezes errado ("Wild", "Brainwashing" em 御影専農中, "Otaku" em 秋葉名戸, "Farm" em 千羽山,
  "Fauxshore" em 陽花戸, "Cloister Divinity" em 漫遊寺), um com lixo (o "Power Down!" tem barras pretas até o pixel
  255) e o 911 (秘密の倉庫) sem mudar. Os 935, 936, 938 e 939 já estavam em português (o 938, "Estádio Ogro").
- **Nomes:** a nota da v1.28 dizia que faltava decidir a convenção dos nomes de time, mas ela existe desde a v1.5
  (corrigido no checklist). Times pela regra (Selvagem, Mikage Sennou, Shuuyou Meito, Kidokawa Seishuu, Zeus,
  Kasamino, Hakuren, Manyuuji, Yokato, Oumihara, Raimon); lugares como o texto já diz no `ClearCondition` (とにかく
  勝て！ ～で戦えるぞ！), no `BinderData_AREA` e no diálogo: 帝国学園 = Instituto Imperial, 真・帝国学園 = Novo Instituto
  Imperial, 星の使徒グラウンド = Campo do Instituto Alien, 河川敷 = Beira do rio, 商店街空き地 = Terreno do bairro de lojas,
  秘密の倉庫 = Depósito secreto, シカ公園 = Parque dos Cervos, 樹海 = Floresta do Fuji, 奈良シカTV = Nara Shika TV,
  エイリア石の部屋 = Sala da pedra Alius, ナニワ地下修練場 = Subterrâneo de Naniwa ("Centro subterrâneo de Naniwa" ficava
  a 54 %), イタリアエリア = Área italiana, os estádios com o bicho da ilha (Hidra, Lince, Pavão, Condor, Tartaruga; o
  texto tinha "Yamaneko" e "Wildcat" para o mesmo estádio, e a ilha é sempre "Lince"), Fronteira, Titanic, Ogre,
  ガルシルド邸 = Mansão Garshield, 裏山 = Colina Oculta, 伝説の地 = Terra lendária. Avisos: "Falhou!!", "Perdeu força!",
  "Em cadeia!!" (o SC é "chute em cadeia" no diálogo), "Bloqueio!!". Regra dos lugares no glossário do checklist.
- **Desenho** (script de trabalho fora do repositório; resultado em `translations/pt-BR/images/pic3d/script/mbv_c.pkb/`):
  Adwaita Sans Black como as animações, cortada sempre na mesma faixa (acentos a descendentes) para as letras terem
  a mesma altura; nomes em 22 linhas, avisos em 30; centrado no x 80; contorno de 2 px no preto da paleta (no
  "Power Down!" o preto é a cor 13). Degradê: as cores do original usadas abaixo da furigana (linha média ≥ 9),
  sem as escuras da borda, na ordem da paleta, espalhadas pela altura das maiúsculas; nos avisos, a cor principal.
  Estreitados para caber em 152 px: o mais apertado, "Campo do Instituto Alien", a 66 %.
- **Ficam como estão:** o × (0), os selos 50–58 (marcas de evolução da técnica; 改 e 真 ficam como selo, junto com V2–G5, como o CyberLife deixou) e o `28c062b9`
  ("Ghost Lock", igual à lista de táticas).
- **No jogo** (sem janela, `NTR_RTC` fixo, save `foxperks-1` copiado, do começo como na v1.28, tocando em "Block"
  em `25,185` a cada 90 quadros a partir do 7720): a disputa saiu com o Block (vitória sem aviso), então nenhum aviso
  nem nome de lugar apareceu; ficam no item da fase 6. **Achado:** a animação da disputa mostra トータル テクニック e o
  nome do time (日本代表候補A) em japonês, que nem o CyberLife traduziu: item novo no checklist.

**Verificação:** 81 testes ok; `image.py check`: 1.253 imagens, 0 problema; `translate.py build pt-BR --install`:
580 patches, versão 1.29; as 398 imagens do `mbv_c` lidas do mod instalado são iguais às desenhadas (sem commit).

## 2026-11-28 — Nomes do `unitbase` que só estavam na base (CyberLifePlus 1.30)

- Pedido: mais uma tarefa da lista; escolhida "os lugares que só existem na base". O `translate.py todo pt-BR` de
  hoje lista 108 (40 em `unitbase.dat`, 68 em `unitbase_npc.dat`); os 36 rótulos de overlays e os perfis em largura
  cheia já não aparecem. Todos passam a largura do maior japonês do campo (o `check` mede na `FONT12`): o nome das
  listas (`unitbase.dat` +0x1C, maior japonês 53 px) e o rótulo dos NPCs (`unitbase_npc.dat` +0x10, 51 px).
- **Régua no jogo:** cópia do mod com "0123456789ABCDE" no +0x1C de todos os jogadores (link `clp-test`, removido
  depois). Na lista dos Amigos (`FONT12`) o nome vai de x = 49 até o ícone da chave em x = 112, que fica por cima:
  cabe `measure` ≤ 64. A janela de cada jogador mostra a régua inteira. Os cartões da tela de cima e o lado esquerdo
  da disputa desenham na `FONT8` e cortam depois de 10 letras (48 px de algarismos), e o lado direito da disputa
  corta em 40 px. O maior japonês na `FONT8` tem 37 px; dos nomes que o `check` já aceitava, 64 passam de 40.
- **Ferramenta:** `RECORD_BOXES[("unitbase.dat", 0x1C)] = (1, 64)` no `text.py`, a caixa medida (como as do blog).
  O limite da `FONT8` não entra nessa conta (outra fonte e corte por letra); ficou um item no checklist.
- **Nomes:** os 39 do `unitbase` que cabem nos 64 px entram como o CyberLife os pôs (os apelidos com ～ちゃん, ピンク
  etc. já viram sobrenome em outros registros, como レッド = Akasora), menos os errados: ゼル = "Zel" (o outro registro
  do Segata já era "Zel"; aqui estava "Ryuuichirou"), レオーネ = "Leone" (vinha com um `\n` no fim), おきのしま =
  "Okinoshima" (o 沖ノ島 do nome completo também estava "Akinoshima Sou"), ケネデ = "Kenede" e ビアンカ = "Bianka" (os
  sobrenomes Murobetsutsui e Kawatsutsumi passam de 64). Os rótulos dos NPCs são marcadores em inglês do CyberLife
  (a tabela inteira é assim: "Teacher 9", "Girl 12"); os 66 que não cabiam seguem o japonês, que não tem "M": かさみ１ =
  "Kasami 1", かさみお１ = "Kasami F1" (Haku, Manyu, Yoka, Oumi, Shintei, Shin, Swim; o "Yokato F1" já aceito virou
  "Yoka F1" para ficar igual), こうちょう = Principal, てんちょう = Manager, じょうほう = Informant, リカママ/ケンママ/ふどうはは
  = Rika/Ken/Akio mum, きょうお３/７/９ = Lady T. 3/7/9 (o CyberLife tinha 12/16/18), しずか = Shizuka, マック = Mac, e a
  leitura do Onigawara 2 sem o "2" (como no japonês).
- **Ficam na base:** Matsubayashi (65 px: a última letra fica embaixo da chave), Onigawara e Satanathos (NPCs, 52
  e 54 px), nomes que não dá para encurtar.

**Verificação:** 81 testes ok; `translate.py check pt-BR`: 53.762 linhas ok, 0 problema; `todo`: 3 lugares (os
acima); `translate.py build pt-BR --install`: 580 patches, versão 1.30; os 107 textos lidos do mod instalado são
iguais aos do `texts/` (sem commit).

## 2026-12-13 — Itens da fase 2: nomes dos times, letreiros e torneio (CyberLifePlus 1.31)

- Pedido: "faça os itens da fase 2" (os quatro subitens abertos de "Imagens em inglês").
- **Ferramenta (`tools/ntr/image.py`):** as texturas 3D agora são lidas pelo formato gravado no fim do PAC (u32
  depois de quadros e tamanho: 2 = 2 bpp, 3 = 4 bpp, 4 = 8 bpp de 256 cores), e não mais sempre como 4 bpp. As telas
  de 256×192 dizem 256 de altura; a altura é a que os dados alcançam. O `encode` parte dos bytes originais e mantém
  o que sobra depois das linhas (o `TKDN_T00` tem mais dados que linhas); o `pdn_b03` (32 bytes) não tem nem uma
  linha e dá `ImageError`. Ida e volta de todas as 2360 texturas do `pic3d`: iguais. As imagens já traduzidas
  saem idênticas no `check` antes e depois.
- **Ferramenta (`tools/image.py`):** `erase` com `"fill"` (cada pixel com a cor dada, 0 = transparente), para os
  nomes que vão de uma borda à outra (o `from: 0` deixava faixas pretas); teste no `test_erase`. Seis pacotes
  novos no `PACK_CELLS`: `pic2d/team/po_n` (12), `po_s` (32), `po_t` (32), `gmdn_s` (14), `mgu_td` (15) e
  `pic2d/field/wgd_s` (26).
- **Nomes dos times:** a chave dos pacotes é o nº do time (o mesmo do `BinderData_O` +2 e do `PracticeGame` +0x0A),
  e daí o nome em português das tabelas. Os ids fora das tabelas (times de link, bônus, "New X" 550–565) ganharam
  nome seguindo a regra: romaji/inglês do original (Little Team, The Card, Ogre), palavras japonesas traduzidas
  (Convocados A/B, Centro Subterrâneo, Japão Juvenil A/B, 12 Reis Celestiais). O nome inteiro quando cabe em
  `FONT12` negrito (alto 1×2 nas faixas altas), senão a abreviação. `po_s` 562 tem a faixa diferente do 101 (era
  usada como `under`): caso à parte. `wgd_s`: "Campo da X"/"Estádio X" em duas linhas.
- **`pic3d/script`:** botões do menu (`jsd_w01`, `hmd_w02`, `mln_w04`), títulos dos 10 capítulos (`pdn_t*`, com
  o degradê de 8 tons do original), painéis `syup_bg00`–`02` e `emdn_bg02`/`03` (a área apagada é a caixa do
  texto japonês, calculada; a primeira deixava a segunda linha e um ponto de furigana). Tabelas do torneio
  `tn20`–`34`: a sigla do país em `FONT8` (JAP, ITA…) e o time à direita dela (o nome do país por extenso
  sobrepunha o time). Chaves `tn50`/`52`/`54`: a tinta pela distância de cor ao fundo deixava o japonês verde e
  amarelo; agora a cor da letra é a classe (amarelo, verde, branco, cinza) que mais aparece na caixa, e a tinta é
  essa cor mais os pixels escuros em volta dela, sem chegar à linha da chave (x = 95, que antes virava "cor da
  letra"). Conferido nas três: as cores batem com o original (o Brasil verde no `tn52`, cinza no `tn54`).
- **Carimbos:** "A seguir..." (`y00a`) em Adwaita Sans Bold pelo ImageMagick (não há PIL), cinzas sobre o fundo 1
  (`stamps/y00a-next.png`). "Pegue a caneta!" (`mpd_m01`/`02`, iguais) como imagem inteira: o fundo sem letras vem
  de juntar o japonês e o inglês (onde um tem letra, o outro não; o resto, o vizinho mais perto), as letras em
  Adwaita Sans Black Italic com degradê vermelho→amarelo e contorno marrom de 2 px, na paleta do original.
- **Já em português (CyberLife):** `atdn_02`, `c3t0203`, `tn00`–`08`, `go_01`, `goalImg`, `mbdn_u02`, `mpd_m00`,
  `pdn_w21`–`24`, `gmapdn_w01`, `shdn_w06`, `mln_w05`, `mbvr*` (os quatro nomes conferidos com o `command`).
- **Achado:** os `tt*` são cerca de 120 telas de tutorial em inglês (só agora legíveis); virou item novo.
- **Não achados:** o balão "To me!" e os rótulos トータル テクニック da disputa não estão em nenhum dos 2360 quadros
  do `pic3d` nem nos pacotes de time. `model/pac/*.pkb` são dados de animação (6 seções), não figuras. Sobram as
  16.914 texturas `BTX0`/`BMD0` dos modelos e efeitos (listadas por nome num script de trabalho; nenhum nome
  óbvio). Próximo passo anotado: ver no jogo rodando qual textura está carregada.

**Verificação:** 81 testes ok; `image.py check`: 2408 imagens, 0 problema (cada lote olhado em PNG ampliado);
`translate.py build pt-BR --install`: 425 imagens, 53.762 linhas ok, 580 patches, versão 1.31. Não visto no jogo
(item na fase 6). Sem commit.

## 2026-12-13 — Telas do tutorial `pic3d/script/tt*` (CyberLifePlus 1.32)

**Pedido:** "faça o novo item das 120 telas".

- **Quantas:** são 86, não 120: `tt00`, `tt01`, `tt10`–`71`, `74`, `75`, `77`, `78`, `80`–`82`, `84`–`98`. Texturas
  de 256×192 em 8 bpp, cada uma com a sua paleta (índice 0 transparente: a cor do texto é procurada do 1 em
  diante, senão o preto virava borrão branco). O CyberLife as tinha em inglês; `tt66`/`67` (Caderno Definitivo)
  ficaram em japonês (base igual ao original).
- **Como:** um script de trabalho gera as edições do `images.json` a partir de uma especificação por tela
  (retângulo, texto, estilo). Cabeçalho: a seção à esquerda e o título no degradê branco→cinza dos outros títulos,
  com contorno preto. Caixas: o texto japonês/inglês é apagado com `"under": "base"` e as cores das letras
  (tinta) vêm da diferença entre a imagem japonesa e a base, mais o contorno que encosta nelas. Onde o CyberLife
  redesenhou a caixa (opaca, maior, outra cor), o retângulo volta como a base o deixou (`keep`) e só a tinta da
  base é apagada. Faixas e barras ("EM CHAMAS!", "Montar"): `from` (copia uma coluna sem letras). Painéis lisos
  (`tt66`/`67`, legenda do minimapa do `tt95`): preenchidos com a cor mais comum. Nomes de técnica nos botões
  (Box Lock Defense, The Wall, Seigi no Tekken…) iguais aos da lista, no vermelho com contorno branco do original.
- **`image.py`:** o erase com `"under": "base"` deixava fantasmas e manchas: a cor de fundo entrava na tinta e a
  inundação ia longe. Agora a inundação a partir das letras para em dois passos; o pixel apagado recebe a cor
  da base convertida para a cor que a imagem japonesa tem na mesma linha onde as duas concordam (o CyberLife
  requantizou algumas cores, ex. o verde das caixas 97→98); onde a base também é tinta, o pixel limpo mais perto
  na linha (até 12 px; depois, na linha e na coluna). O `check` agora acusa `text` sem cor: antes a pintura
  quebrava e o `check` parava em silêncio depois de ~30 telas (os "0 problema" anteriores eram velhos).
- **Revisão:** as 22 folhas (PT ao lado da base, 2×) olhadas uma a uma, e as que tinham problema refeitas
  (`tt58` "Time LV", `tt59`, `tt62`, `tt63`, `tt66`–`71`, `tt74`, `tt75`, `tt78`, `tt82`, `tt84`–`98`). Ficaram:
  sombras leves em algumas caixas translúcidas (`tt14`, `tt32`, `tt92`), tracinhos no `tt11`/`tt22`, e no `tt38`
  "Confirm/Back" e "Player OK" (inglês do CyberLife, pequenos).

**Verificação:** 82 testes ok; `image.py check`: 2494 imagens, 0 problema; `translate.py build pt-BR --install`:
53.762 linhas ok, 582 patches (86 `tt*`), versão 1.32. Não visto no jogo (item na fase 6). Sem commit.

## 2026-12-30 — Roadmap próprio, README novo com capturas e comparação com o ie-recomp

**Pedido:** comparar com o `ie-recomp`/`ie-recomp-engine` (NassCT), levar o recomendado para o roadmap (mais VirusTotal com
hash na release e o idioma do jogo como opção nativa) e deixar o README mais agradável, com capturas.

- **Comparação:** o motor deles partiu deste projeto (MIT, com crédito) e cobre IE1/IE2 de DS; o IE3 deles é o de 3DS.
  Vieram para o roadmap: proteção do save, testes a cada push, profundidade de polígonos planos, leitura além do fim
  do cartucho, widescreen no 3D e 3D na GPU. As tabelas de salto que eles tiveram que corrigir não são problema
  aqui: nas 959 do BOEJ, as que têm `pop {pc}`/`bx lr` no meio têm o limite dado pelo `cmp`.
- **Roadmap:** a lista do README foi para `docs/ROADMAP.md`/`.pt-BR.md`, por prioridade; `GRAPHICS`, `REMASTER` e
  `TRANSLATION-STATUS` continuam com o detalhe de cada área.
- **README:** capturas no topo, tabela de recursos mais curta, passos de "como jogar" em quatro linhas; as tabelas
  longas ficaram em seções que abrem. A organização se inspira nos READMEs do ie-recomp e do LCE Emerald Launcher.
- **Capturas (`docs/assets/screenshots/`):** feitas sem abrir janela, com `SDL_VIDEO_DRIVER=offscreen`. Jogo: replays
  de `logs/replays` até o quadro desejado, `NTR_STATE_SAVE` ali, e outra execução com `NTR_STATE_LOAD=10` e
  `NTR_WINDOW_SHOT` uns 180 quadros depois (o aviso "Slot 1 loaded" dura 2,5 s), 3D em 4×, CyberLifePlus 1.32.
  Launcher: `IE3_LAUNCHER_TAB`/`IE3_LAUNCHER_SHOT`; na página Mods, uma cópia que espera 900 quadros em vez de 60,
  para a conferência do mod terminar.
- **Achado (não corrigido):** o launcher termina com `terminate called without an active exception` quando sai enquanto
  a página Mods ainda confere os mods (`g_worker.thread` em `launcher/mods.cpp` não recebe `join`).

Só documentação e imagens; nada do código mudou. Sem commit.

## 2026-12-30 — Idioma do jogo como opção nativa (o CyberLifePlus deixa de precisar ser mod)

**Pedido:** começar a migração do mod CyberLife para tradução nativa do port, como opção no launcher.

- **Formato:** o pacote é o mesmo do mod de tradução (patches, `mod.ini` com `type = translation`), em
  `languages/<código>.zip` ao lado do jogo. Nada muda para quem traduz: a fonte continua em `translations/pt-BR/` e
  `mods/CyberLifePlus/`; `pack_languages` (`tools/mod.py`) empacota na release e no `tools/build.py`.
- **Opção:** `[game] language` (`ja` ou `pt-BR`; `NTR_LANGUAGE` nos testes), na página nova "Idioma do jogo" das
  configurações (launcher e menu de pausa), com a fonte HD e os créditos do CyberLife. Vale ao abrir o jogo.
  "Restaurar o padrão" não mexe nela. Código comum em `runtime/src/languages.cpp`.
- **No jogo (`mods.cpp`):** o idioma é aplicado antes dos mods, então entra por baixo de todos; entra também na
  identidade dos savestates e na tabela dos textos gravados no save (assim um save feito em português é reconhecido
  em japonês mesmo sem o mod em `mods/`). A mesma tradução ligada também como mod é aplicada uma vez só, a mais nova.
- **Primeira vez:** sem `boej.ini`, o launcher sugere o idioma do sistema, se houver tradução; o seletor aparece na
  tela inicial enquanto falta o dump e durante a preparação.
- **Quem já usava o mod:** ao abrir o launcher (ou ao ligar/adicionar o mod), ele é desligado e a opção vira `pt-BR`; o
  arquivo fica em `mods/`. A comparação é pelo `name` do `mod.ini`, porque até a 1.15 não havia `type`. A escolha da
  fonte HD continua valendo (a chave em `[mod_settings]` é a mesma). Um mod mais novo que a release fica como está.

**Verificação:** testes das ferramentas ok (um novo, do `pack_languages`). Jogo sem janela, quadro 1250: idioma nativo =
mod ligado = nativo com o mod 1.3 ligado junto (mesmo MD5), diferente do japonês; idioma inexistente cai no japonês.
Launcher: primeira vez em pt e em en, migração do 1.8, mod mais novo mantido, `--install-mod`, capturas das duas telas.
`release.py --platform windows` leva o `languages/pt-BR.zip`, e o runtime compila com o llvm-mingw. **Não visto:** a
página no menu de pausa dentro do jogo e o launcher no Windows. A CyberLifePlus passa a 1.33 só pelo README (a release
recusa um mod mudado sem versão nova). Sem commit.

**Próximos passos:** traduções de outras pessoas na mesma lista; avisar de saves de outro idioma; decidir se o `.zip` do
mod continua saindo à parte.

## 2026-12-30 — CyberLifePlus sai de `mods/` e deixa de ter `.zip` próprio na release

**Pedido:** com a tradução nativa, apagar o mod da pasta `mods` e o `.zip` das novas releases.

- **Os patches foram de `mods/CyberLifePlus/` para `languages/pt-BR/`**, sem mudar nenhum. Não dá para só apagar: o CI não
  tem o dump, então não consegue gerá-los de `translations/pt-BR/`. A pasta `mods/` do repositório deixou de existir.
- **Ferramentas:** `pack_languages` lê `languages/<código>/` e recusa uma pasta que não seja tradução para aquele idioma;
  `translate.py build <idioma> --install` grava em `languages/<idioma>/` se ela existir (senão, em `mods/`, como antes);
  o `release.py` aplica às traduções as mesmas recusas dos mods (arquivo inteiro do jogo, mudança sem versão nova); as
  notas têm "Traduções no pacote", e a parte dos mods oficiais só aparece se houver algum.
- **Quem já tem o mod não perde nada:** o `name` do `mod.ini` é o mesmo (migração e fonte HD dependem dele), e o
  atualizador das versões antigas instala tudo o que vem no pacote, então `languages/` chega junto.

**Verificação:** 83 testes das ferramentas ok. `translate.py build pt-BR --install` grava em `languages/pt-BR/` e dá
exatamente os arquivos que já estavam lá. `release.py --platform windows` gera só o pacote e o `sha256sums.txt`, com a
tradução dentro; com esse `pt-BR.zip`, o jogo dá a mesma imagem de antes (quadro 1250, mesmo MD5). Sem commit.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): estava na 0.1.40; atualizada com uma release 0.1.42
deste código (launcher, `SDL3.dll`, `sdk/`, `licenses/`, `achievements/`, os três `.txt` e o `languages/` novo).
`boej.ini`, saves, savestates e mods mantidos; o que foi trocado está em `C:\Games\ie3-teste\backup-0.1.40`. `--prepare`:
193 arquivos em 69,9 s, 79,3 s no total. No `boej.exe` sem janela, o idioma nativo dá a mesma imagem que o mod 1.27
(quadro 1250). O `[mods] enabled` ainda tem o 1.27, para ver a troca automática ao abrir o launcher.

**Capturas do README** (pedido do usuário): nova ordem — launcher, configurações de vídeo, conquistas, Carregar jogo
(captura nova), formação, escolha do chute; a comparação DS × 16:9 fica. A de vídeo foi refeita (o menu agora tem "Idioma
do jogo") e a da página Mods saiu (mostrava a tradução como mod).

## 2026-12-30 — Página "Idioma do jogo": troca suave e aviso para reiniciar

**Pedido:** a troca do idioma no menu era brusca (a fonte HD e os créditos sumiam de uma vez), e faltava um aviso de que é
preciso reiniciar quando o jogo está aberto.

- **Troca (`runtime/ui/ui.cpp`, `Reveal`):** as opções e os créditos da tradução abrem e fecham em 0,22 s, com
  transparência, e o que está embaixo desliza. Ao abrir a página nada se move.
- **Aviso:** uma caixa amarela, "Reinicie o jogo para trocar o idioma", com o idioma em uso e o que fazer. Some se o
  jogador voltar ao idioma em uso. "Reiniciar", no menu de pausa, abre o jogo num processo novo, então já aplica a troca.
- **No launcher** (com "Fechar o launcher ao abrir o jogo" desligado), o mesmo aviso aparece enquanto o jogo aberto por
  ele não fecha. Limite: depois de um "Reiniciar" no menu de pausa, o launcher não acompanha o processo novo.

**Verificação:** as telas compartilhadas desenhadas sem janela por um programa de teste, quadro a quadro: menu de pausa
(1200×720 e estreito, 512×768) e painel do launcher, com trocas rápidas de ida e volta. Pasta de teste do Windows
atualizada e recompilada. Sem commit.

**Ajuste (pedido do usuário):** no launcher ainda piscava. A lista aberta cobre a "Fonte do texto (HD)"; ao fechar, a opção
aparecia inteira por um instante e só então sumia. Agora nada some: em japonês a opção fica no lugar, apagada (0,2 s), e os
créditos são os de todas as traduções instaladas. O `Reveal` ficou só no aviso de reiniciar. No menu de pausa, "Idioma do
jogo" passou para o primeiro item, acima de Savestates (no launcher continua nas configurações). Conferido com cliques
simulados, quadro a quadro; pasta de teste do Windows atualizada e recompilada. Sem commit.

## 2026-12-30 — Aviso de save e savestate feitos em outro idioma; queda ao fechar o jogo

**Pedido:** o item do roadmap "avisar quando um save ou savestate foi feito em outro idioma".

- **Savestates (`savestate.cpp`):** o cabeçalho (versão 2, 72 bytes) guarda à parte a impressão digital do idioma e dos
  mods e o código do idioma; a identidade é só a da compilação. O menu de pausa agora distingue os motivos: outra versão
  do jogo, outros mods ou outro idioma ("Português (Brasil): para carregar, escolha esse idioma em Idioma do jogo e
  reinicie o jogo"). O aviso do atalho diz "de outro idioma (pt-BR)". Os savestates antigos já não abririam, por ser
  outra compilação.
- **Saves (`savedata.cpp`):** o save não tem campo de idioma, mas guarda o rótulo, o objetivo e o lugar como texto. No
  `st_data` do esquema 0x24 o rótulo está no bit 120595, o objetivo logo depois (+0x10 bytes) e o lugar 0x32 bytes antes.
  Kana ou kanji em Shift-JIS = japonês; senão, tradução. Vale para saves antigos e importados, sem arquivo extra. Limite:
  não distingue uma tradução de outra.
- **Launcher (Carregar jogo):** uma etiqueta no card, "salvo em japonês" ou "salvo com tradução", só quando difere do
  idioma escolhido (uma tradução ligada como mod conta), e uma linha dizendo que o save funciona.
- A página "Idioma do jogo" dizia só que os saves servem em qualquer idioma; agora diz também que os savestates não.

**Queda ao fechar (já existia):** nos testes, o jogo caía (SIGSEGV) depois de "exit at frame" quando fechava logo depois de
abrir. Duas threads de fundo, a que descomprime os arquivos dos mods e idiomas e a que lê os textos dos scripts, ainda
usavam dados que o `exit` já tinha destruído. Agora a primeira para e a segunda é esperada antes disso (`mods.cpp`). O
código anterior caiu em 17 de 24 aberturas curtas; o corrigido, em nenhuma de 90 (pt-BR e japonês, saindo nos quadros 5,
60 e 130).

**Verificação:** 83 testes das ferramentas ok. Savestate salvo em pt-BR: abre em pt-BR, é recusado em japonês (com o idioma
no aviso) e com um mod a mais. Leitura do idioma: os saves do usuário (capítulos 1 e 11, feitos com a tradução) e uma
cópia com os textos trocados por japoneses e cifrada de novo; não havia um save feito de fato em japonês para testar. Telas
vistas sem janela: Carregar jogo (pt e en), Savestates e Idioma do jogo. Sem commit.

**Pasta de teste do Windows:** atualizada com este código e recompilada (67,2 s); saves conferidos, iguais aos de antes.

## 2026-12-30 — Proteção do save: gravação conferida, `.bak` da sessão e restauração no launcher

**Pedido:** a etapa "Proteção do save" do roadmap.

- **Gravação (`savefile.cpp`, novo, do jogo e do launcher):** o arquivo temporário só toma o lugar do save se a escrita, o
  esvaziamento do buffer e o fechamento derem certo. Antes, um disco cheio trocava o save por um arquivo truncado, e uma
  falha ao renomear (o arquivo aberto por outro programa, no Windows) era uma exceção sem tratamento, que fechava o jogo.
- **Falha (`arm7_card.cpp`):** o jogo não fica sabendo (continua dizendo que salvou); o port tenta de novo em 30 quadros e
  depois a cada 300, e ao fechar ou reiniciar. Se a segunda tentativa falha, uma caixa no canto da imagem avisa até dar
  certo. As conquistas e o histórico só contam o save quando ele chega ao disco.
- **`<save>.sav.bak`:** o save de onde a sessão partiu, com a data dele, copiado na primeira gravação. Um save sem jogo ou
  truncado não toma o lugar de um backup bom. Se o backup falha, o save é gravado mesmo assim e o backup é tentado de novo.
- **Launcher (Carregar jogo):** "Restaurar o backup de <data>" embaixo do card, com uma caixa que compara os dois (data,
  capítulo, nível, tempo). Os dois trocam de lugar, então dá para desfazer; as conquistas continuam. Não com o jogo aberto.
  Um save danificado, que antes sumia da lista, aparece se o backup dele tiver jogo. Renomear leva o `.bak` junto, e um
  save novo não usa um nome que ainda tenha `.bak`.

**Limites:** um backup só por save. Se o `.sav` for apagado, o `.bak` sozinho não aparece no launcher (renomear para `.sav`
resolve). Um save corrompido por dentro, mas com a assinatura no lugar, conta como save com jogo.

**Verificação:** 84 testes ok; o novo compila e roda `runtime/tests/savefile_test.cpp` (disco cheio pelo `/dev/full`,
temporário bloqueado, renomear que falha, `.bak` entre sessões, restaurar e desfazer). No jogo sem janela, salvando pelo
menu (セーブ, 128 gravações): normal, o `.bak` fica igual ao save de antes; bloqueado e depois liberado, o save sai igual ao
normal; bloqueado até o fim, o save não muda e o aviso aparece. Telas do launcher vistas sem janela. Launcher e runtime
compilam com o llvm-mingw. **Não visto:** o clique em "Restaurar" na janela (a função por trás dele está nos testes) e o
comportamento no Windows. Sem commit.

## 2026-12-30 — Testes a cada push

**Pedido:** a etapa "Testes a cada push" do roadmap.

- **`.github/workflows/tests.yml` (novo):** a cada push em qualquer branch e em pull requests; tags ficam com o
  `release.yml`. Três jobs: Linux (testes e compilação, no Ubuntu 26.04, o primeiro LTS com pacote do SDL3), compilação
  para Windows (cruzada, com o llvm-mingw, como na release) e testes no Windows (o teste em C++ usa o mesmo llvm-mingw que
  o launcher baixa). Só leitura do repositório, sem publicar artefatos. Um push novo cancela a execução anterior.
- **`tools/release.py --build-only`:** compila `ntr-recomp`, runtime e launcher, sem montar o pacote. O runtime não era
  compilado inteiro na release, só no PC do jogador: um erro nele passava pela tag.
- **Arquivos gerados (`test_generated.py`):** o SPIR-V muda com a versão do compilador, então comparar os bytes no CI
  falharia sem motivo. O `shaders_embedded.h` guarda o SHA-256 das fontes de `runtime/shaders/`, e o teste o confere (e
  que há DXIL). As texturas do SMAA e o `fonts_embedded.h` são comparados por inteiro.

**Limites:** `game/main.cpp` e o jogo não são compilados no CI (precisam do código gerado da ROM). O hash não percebe uma
edição à mão do header nem uma mudança nas opções de compilação do `shaders.py`.

**Verificação:** os shaders regenerados saíram iguais, só com a linha do hash a mais; mudar um shader faz o teste falhar.
87 testes ok aqui, no Ubuntu 26.04 (contêiner) e no Windows (Python 3.14, arquivos com CRLF). As duas compilações passam em
contêineres do Ubuntu 26.04 e 24.04. **Não visto:** o workflow rodando no GitHub, o que só acontece depois do push.

## 2026-12-30 — `TRANSLATION-STATUS` reorganizado (só documentação)

**Pedido:** deixar o checklist da tradução e o documento inteiro mais fáceis de entender.

- **Ordem nova:** estado e índice no topo, depois o que falta, o que já foi feito, os números, o padrão de nomes, como
  continuar e as regras técnicas. De 1.045 para cerca de 640 linhas.
- **O que falta:** sem as fases; itens com código fixo por tipo: T (traduzir), I (investigar ou decidir), J (conferir no
  jogo, agrupado pelo que é preciso para chegar à tela), F (fonte HD) e R (créditos e release). O que fica como está de
  propósito tem uma lista própria.
- **O que já foi feito:** uma linha por assunto, com a versão. O detalhe de cada etapa continua neste diário, e o texto
  antigo do checklist, no histórico do git.
- **Números medidos de novo** (v1.33): 99,4 % com repetições (4.421 de 784.517 caracteres) e 99,5 % dos textos únicos. A
  tabela antiga ainda dava 22.291 caracteres em japonês no scout (são 0), 54.072 nos NPCs (996) e 3.010 no blog (0).
- **Imagens em inglês:** o `export` da tradução comparado com o do original dá 469 imagens mudadas pelo CyberLife sem
  edição nossa. Vistas em folhas de contato (dos mapas, uma em cada seis), viraram os itens T1 a T12.
- **Regras técnicas:** o mesmo conteúdo, por assunto; as partes das overlays e das imagens foram divididas em itens
  curtos. Corrigido o `pic3d`, que dizia só 4 bpp (o `image.py` lê 2, 4 e 8 desde a v1.31).
- As referências à "Fase 3" (`REMASTER`, `text_hd.cpp`) apontam para a seção nova. Nada mudou na tradução. Sem commit.

## 2026-12-30 — Tradução v1.34: imagens da Formação, da loja, da mochila e do torneio (T4, T6 e T8)

**Pedido:** fazer algumas das tarefas T (imagens) do checklist.

- **47 imagens** que o CyberLife deixou em inglês, em `images.json`: `formation2` (16), `shop` (7), `item` (3),
  `menu_tournament` (17) e `SMTournament` (4). Os termos são os das telas já feitas: "- História -", "- Rede 1 -",
  "Dados", "pág", "Mudar", "Parar", "Sair".
- **Textos novos:** "Reservas" (ベンチ), "Táticas especiais", "Você tem" e "Garra" (もってるかず, ねっけつ; o CyberLife dizia
  "Prestige"), "Não vende", "Para quem?", "Jogar" (しあいをする), "Novo torneio"/"Torneio atual" (o inglês "Replay" estava
  errado), "Campeão!!", "Itens ganhos", "Títulos" (優勝回数) e "Começar o Passing?".
- **Selos das táticas** (`MSDN_I06`): A/D, ATA, DEF e CHU. O "FW/DF" do CyberLife parecia posição de jogador.
- **O "コ"** ao lado da quantidade, na loja, era o contador japonês e tinha ficado: virou "un".
- **Fica como está:** "TTP" (`MSDN_W13`), que as mensagens da partida já usam.
- **Como as regiões foram achadas:** a diferença entre o `export` do original e o da tradução dá o retângulo e as cores
  de cada texto.

**Verificação:** `check` e `build` sem problemas; 87 testes ok. As 47 imagens foram vistas lado a lado com as do
CyberLife. No jogo sem janela: Formação (História, Batalha e Rede 1), as listas de formações e de táticas (vazias nesse
save) e a Mochila. Ali o "pág" encostava no número, e foi 3 px para a direita. **Não vistos no jogo:** loja, torneio, os
selos das táticas e "Para quem?" (J3, J4, J6 e J8). Sem commit.

## 2026-12-31 — Tradução v1.34 (continuação): jogos-treino, opções, ajuda, nome, emblema e sair (T5, T10 e T11)

**Pedido:** fazer mais alguns itens de imagem. Continua na 1.34, que ainda não foi publicada.

- **54 imagens** em `images.json`: jogos-treino (`practice`, `practice_rule`, `SMPractice`), telas da partida com a CPU e
  do campo, pênaltis, Opções, lista da ajuda, janela de sair, nome e emblema do time, senhas, ligação com o celular e com
  o filme, Coleção.
- **Lista da ajuda:** os nomes seguem os títulos das telas do tutorial ("Básico 1", "Em Chamas", "Contratação"). Os que
  não cabem vão em duas linhas na `FONT8`.
- **Traduzidas do japonês, porque o inglês dizia outra coisa:** os objetivos dos jogos-treino (S: 5 gols ou mais sem
  sofrer nenhum, "Vencer por 5 a 0 ou mais") e as duas telas de explicação (`explain`), em que o CyberLife tinha trocado
  o texto por endereços de outros sites.
- **Ficam como estão:** as que o CyberLife já fez em português (`nedn_bg00`, `title/nedn_bg04` e as outras do `MMSlot`),
  "Rank S" (`JSD_B19`) e o "QUIT?" da janela de sair, que já é inglês no jogo japonês.
- **Largura de botões em pedaços** (`"width"`): 7 células no `SYDN_B10`, 8 no `PADN_B01` e 10 no `SYDN_B06`.

**Verificação:** `build` sem problemas (fontes, falas e imagens); 87 testes ok depois dele. As 54 imagens foram vistas
ampliadas. No jogo sem janela, com o pacote final: as duas abas da Ajuda, Opções, a janela de sair e a Formação. **Não
vistos no jogo:** jogos-treino, partida com a CPU, pênaltis, nome e emblema do time, senhas e as telas de explicação
(J13, J15 e J17). Sem commit.

## 2026-12-31 — Tradução v1.34 (continuação): nomes nos mapas de viagem (T1)

**Pedido:** fazer o T1. Continua na 1.34.

- **79 das 96 imagens** de `pic3d/gmap01`–`gmap25` ganharam o nome em português. Das outras 17, 16 já serviam ("Nara",
  "Raimon", "Hospital") e a `MADNG012` não tem texto.
- **Nomes a partir do japonês**, iguais aos do diálogo e das tabelas: o CyberLife tinha "UK North" para 空き地前 (Terreno
  baldio) e "West" para 店舗通り (Rua das lojas). A lista está no glossário do `TRANSLATION-STATUS`.
- **`image.py`, `"under": "retail"`** (com `"old"`): o texto fica sobre o desenho do mapa. Apagar o japonês com o
  `"under": "base"` deixava riscos onde os dois textos se cruzam. O fundo do CyberLife já está limpo, então a edição
  parte da imagem dele (`keep` inteiro) e apaga só as letras em inglês, com a imagem original por baixo. Um teste novo.
- **Dois tons de laranja:** em parte das imagens o nome em inglês usa duas cores da paleta; as duas vão no `"ink"`.
- **Letra em negrito**, como a do CyberLife. Onde não cabe, letra fina ("Argentina", "Ilha Tartaruga", "Porto Tartaruga",
  "Monte Magnitude") ou `FONT8` ("Inglaterra"). "R. do Endo" e "Rest. Tora" foram abreviados: finos, sumiam no mapa.
- **Achado (T15):** os nomes de lugares dos scripts (placa da tela de cima) ainda estão em inglês, ~85 nomes.

**Verificação:** `build` sem problemas; 88 testes ok; as 79 imagens vistas ao lado das do CyberLife. No jogo sem janela,
com o pacote final: mapas de Tóquio Norte, Tóquio Sul e do Japão. Para chegar ao mapa a partir do save de teste: sair
pelo portão da Raimon e responder "Sim"; `B` no mapa abre o do Japão. **Não vistos:** os outros 22 (J20). Sem commit.

**Pasta de teste do Windows** (`C:\Games\ie3-teste\ie3ogre-recomp`): estava na 0.1.42; atualizada com uma release 0.1.43
deste código, com a tradução 1.34. `boej.ini`, saves, savestates e mods mantidos (mesmos MD5); o que foi trocado, mais uma
cópia dos saves, está em `C:\Games\ie3-teste\backup-0.1.42`. `--prepare`: 194 arquivos em 48,1 s, 56,0 s no total. O
`boej.exe` sem janela, com `NTR_LANGUAGE=pt-BR`, mostra o mapa de Tóquio Norte em português.

## 2026-12-31 — Tradução v1.35: correções da partida vistas no teste do Windows

**Pedido:** cinco problemas vistos ao jogar a 1.34: letras coladas no menu do campo, "Dupla" estranho na disputa, custo de
algumas táticas embaralhado, sujeira atrás de "BLOQUEIO!!" e um botão em japonês na defesa. A sessão gravada do Windows
(`2026-12-31_00-34-48`) serviu para repetir as cenas.

- **Custo das táticas:** o jogo troca o botão da tática no mesmo lugar da memória de vídeo. No original as entradas de
  `cmd/tcd_c.pkb` têm todas o mesmo nº de tiles; as nossas variavam e as maiores apagavam o que vem depois. Com
  `tcd_c.pkb` original tudo aparecia certo. Agora `Picture.encode(same_size=True)` completa com tiles vazios antes do
  último (o jogo acha o próximo lugar livre pelo maior número do mapa), nos pacotes de `PACK_CELLS` e nos `.pac_`.
- **"BLOQUEIO!!":** as imagens da partida vão uma depois da outra, até 0x20000. O `GMDN_U00` tinha 340 tiles, e o do jogo
  240; a faixa do bloqueio não cabia mais. Redesenhado com 230. O `check` recusa um arquivo com mais tiles que o original
  ou que o do CyberLife (`too_many`). Dois testes novos.
- **"Dupla"/"Tripla"** (`SPSEnc:MBU_Z05`) na `FONT12` em negrito.
- **Botão やめる** (`sb_g01.pac_`): seta de voltar, como o da tela das táticas; "Parar" não cabia dentro da borda.
- **Letras coladas** (`Font_DrawText`, 0x020425FC, e `font_draw_text` no `hle.cpp`): esse desenho não põe espaço entre as
  letras. No japonês o espaço já está na célula; as letras da tradução avançam só o que é tinta. Um texto com a maioria
  das letras mais estreita que a célula ganha 1 px, se todas as linhas ainda couberem. Vale para o menu do campo
  (`FONT12`) e para os balões da partida (`FONT8`); a `RUBI8` fica de fora.
- **Balões da partida** (achado ao procurar as letras coladas): o texto vem de `logic/livetalk.dat`, 32 registros de 16
  bytes, que ainda estava em inglês ("Pass!", "To me!"). 24 gritos traduzidos a partir do japonês, até 28 px. Era parte
  do T13.
- **Outros ajustes de imagem** feitos pelo limite de tiles ou ao rever: `MPSActSPow`, `SPSPrd`, `MMSlot`, `mbd_c23`,
  `mbd_c04`/`mbd_c10` e "Comentário" no singular (`SMBlog2`).
- **Achado (T16):** o botão パワーON!/あと da disputa de pênaltis (`MPSActPk`) está em japonês.

**Verificação:** `build` sem problemas (53.786 falas, imagens, 583 patches); 90 testes ok. A sessão repetida sem janela, com
os arquivos novos, mostra as cinco táticas com o custo certo (40, 60, 50, 55, 65), a faixa "BLOQUEIO!!" limpa ao lado da
antiga no mesmo quadro, a seta, "Dupla" e "Passe!". Em japonês, 97 quadros da sessão iguais aos do programa anterior. Com a
tradução inteira a sessão toma outro rumo (os arquivos mudam de tamanho): a faixa foi vista só com o `MPSAct` novo sobre a
tradução anterior. "Tripla" e os outros balões não foram vistos no jogo. Sem commit.

**Pasta de teste do Windows:** atualizada com este código (ainda 0.1.43) e a tradução 1.35; saves, savestates, mods, logs e
`boej.ini` com os mesmos MD5, e o que foi trocado em `C:\Games\ie3-teste\backup-0.1.43`. O `--prepare` não recompilou na
primeira vez: o `cache/build.stamp` só guarda a versão, que não mudou. Tirado o carimbo, recompilou em 75,9 s. Entre
versões publicadas isso não acontece. O `boej.exe` sem janela mostra o menu e os balões corrigidos.

## 2026-12-31 — Monstro do Bakunetsu Storm (profundidade no 3D) e tradução v1.36: painel da disputa (T13)

**Pedido:** os cinco itens da 1.35 foram validados no Windows. Dois novos: textos em japonês na disputa pela bola e os
olhos do monstro de fogo do Bakunetsu Storm.

- **Monstro** (`gpu3d.cpp`): o corpo e o rosto usam textura A3I5, então o polígono conta como translúcido. O renderizador
  só gravava a profundidade desses polígonos com o bit 11 do POLYGON_ATTR ligado. No DS o bit vale só para os **pixels**
  translúcidos; os opacos gravam sempre. Sem isso, o pescoço, o peito e as chamas passavam por cima do rosto, e o contorno
  saía pontilhado. Era um bug do port, sem relação com a tradução. Também acerta a cabeça do dragão do Dragon Slayer e
  detalhes do Flash Upper e do Pegasus Shot.
- **Painel da disputa** (T13): トータル テクニック e o nome do time são uma imagem só, em `pic3d/mbd_s.pkb` (226; o CyberLife
  não mexeu em nenhuma). Achada despejando as texturas de um quadro e procurando os bytes nos pacotes. O checklist dizia
  que não estava em nada que o `image.py` lê, e estava errado: as entradas só apareciam pelo hash. Nomes:
  `mbd_s<nº do time>l` (o jogador) e `r` (o rival), agora em `HASHED_NAMES`; quatro (Time A/B) seguem pelo hash.
- **Texto:** "Técnica", como na escolha do comando, e os nomes das faixas da partida (`gmdn_s`). Cabem 78 px: `FONT12` em
  negrito (140), fina (11) ou `FONT8` (74), sempre com 1 px entre as letras; 45 nomes foram abreviados ("Sel. Feminina").
- **Gravação de entradas:** para no primeiro rebobinar, de propósito; por isso a sessão nova não serviu para repetir a cena,
  e usei a de 00:34 com savestates.

**Verificação:** `build` sem problemas (585 patches); 90 testes ok. Bakunetsu Storm antes e depois em 4×, nos mesmos quadros.
Na sessão de 00:34, 23 de 806 quadros mudaram: as técnicas acima e poucos pixels no campo. Disputa vista no jogo com "Super
Onze" e "Unicorn"; os outros times, só na prévia das imagens. Não há emulador aqui para comparar com o DS. Sem commit.

**Pasta de teste do Windows:** atualizada (ainda 0.1.43, tradução 1.36), com saves, savestates, mods, logs e `boej.ini`
iguais; o que foi trocado está em `C:\Games\ie3-teste\backup-0.1.43-traducao-1.35`.

**Validação e versão:** o usuário testou no Windows o painel e o Bakunetsu Storm, e está tudo certo. As traduções 1.34 a
1.36 e as correções do runtime saem na 0.1.44.
