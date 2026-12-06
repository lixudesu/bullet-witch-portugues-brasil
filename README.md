# Bullet Witch PTBR

Só uma tradução não oficial pq queria jogar o jogo e achei a personagem bonita é isso. 

## Tradução por IA — ainda sem revisão

Estou usando o **GPT Luna** para ajudar na engenharia reversa dos arquivos de texto, na extração das falas e na tradução para PT-BR. Então ainda está sem revisão, pretendo revisar depois, vou deixar os arquivos originais (inglês) para facilitar na revisão e para quem quiser ajudar XD.

Na ampliação de 06/12/2026, o restante recebeu um rascunho pelo Google Translate, com traduções diretas de mensagens, contadores e ajustes de terminologia feitos durante o trabalho com o Codex. Essa parte também é MTL, ainda sem revisão humana completa ou teste visual no jogo. As traduções anteriores foram preservadas.

## Estado atual

- Atualização de 06/12/2026: versão ampliada em `patches/Bullet-Witch-PTBR-ampliado.zip`, com 93 arquivos gerados e nenhuma pendência nas verificações de montagem.
- `traducoes/all_text.csv`: 2.038 entradas preenchidas. `traducoes/supplemental.csv`: outras 672 entradas preenchidas, incluindo menus, opções de PC, resultados e missões extras.
- São 2.710 registros, com duplicatas, contadores e textos de teste. Essa contagem não equivale a falas únicas nem garante que todos sejam exibidos na campanha.
- O gerador novo identifica o idioma inglês pelos registros de código 200. Não confunde strings francesas com inglês e permite realocar textos maiores nos `.bin` e arquivos de menu. Os `.cpr` preservam o tamanho integral.
- Textos sem campo inglês utilizável, de teste ou de outros idiomas ficam na planilha como referência. Não foram forçados em campos vazios. Imagens e vídeos com texto incorporado não foram traduzidos; isso pode incluir partes do prólogo e dos créditos. Portanto, não é uma garantia de 100% de todos os textos visíveis do jogo.
- Somente a abertura foi confirmada anteriormente no jogo. A versão ampliada ainda precisa de teste visual, de acentos, quebras de linha e leitura dos textos realocados.

### Usar a versão ampliada

Feche o jogo e copie `data/` do ZIP ampliado para a pasta `Bullet-Witch`, mantendo a estrutura e substituindo os arquivos correspondentes. Selecione inglês. Nenhuma instalação foi feita automaticamente e os originais do projeto permanecem intactos. Para reverter, reponha os arquivos correspondentes de `arquivos/originais/`.

Para reconstruir a versão ampliada com as traduções já salvas:

```powershell
python tools/complete_translation.py prepare --game "CAMINHO-DA-SUA-INSTALACAO/Bullet-Witch"
python tools/complete_translation.py build
```

Requer Python 3 e a versão base Steam 1.0.5. `prepare` confere os hashes do manifesto e importa somente os 93 arquivos necessários da sua instalação para `arquivos/originais/`. Rejeita originais incompatíveis e não sobrescreve arquivos já guardados. Não é necessário copiar o jogo inteiro. `build` escreve o resultado em `patches/data/`. Para reconstruir, não é necessário o cache local da tradução automática nem acesso ao Google.

Para extração suplementar, use `python tools/complete_translation.py extract --game "CAMINHO-DO-JOGO"`. Para aplicar as traduções salvas sem rede, use `python tools/complete_translation.py translate --offline`. A tradução online só é acionada explicitamente por `translate` sem `--offline`, envia apenas textos do jogo ao Google e guarda resultados em `traducoes/mtl_cache.json`. `traducoes/manual_ptbr.json` e `tools/finish_mtl.py` contêm traduções diretas e modelos repetidos. Os CSVs continuam sendo a base editável para revisão.

O relatório `docs/patch_validation.json` lista tamanhos, hashes e pendências de montagem. `python tools/test_complete_translation.py` verifica realocação e preservação das tags. As verificações não substituem teste no jogo.

O texto do guia para a Steam está em [`docs/guia-steam.txt`](docs/guia-steam.txt), no formato BBCode. Este projeto começou como uma tradução pessoal e está sendo revisado aos poucos durante o jogo. Relatos com captura de tela e indicação da fase ajudam na revisão.

### Capturas no jogo

Texto de apoio e comandos do menu em português. Os botões gráficos do menu continuam em inglês.

![Menu com texto de apoio em português](docs/imagens/menu-ptbr.jpg)

Legenda da cena de abertura em português.

![Cena de abertura com legenda em português](docs/imagens/legenda-abertura-ptbr.jpg)

### Sincronização das legendas

No teste do autor, algumas legendas do começo já estavam atrasadas em inglês, antes da aplicação da tradução. O atraso já ocorria naquela instalação sem o patch PT-BR. A tradução não inclui uma correção de sincronização; esse relato não confirma que o problema ocorra em todas as instalações.

Os comandos antigos abaixo regeneram apenas o patch parcial, sem suporte aos textos ampliados. Use o gerador novo para o pacote ampliado.

### Testar o patch parcial da campanha

O pacote `patches/Bullet-Witch-PTBR-campanha-parcial.zip` contém `data/text/` e instruções. Feche o jogo e copie `data/` para sua instalação de Bullet Witch, confirmando a substituição dos arquivos correspondentes. Use o idioma inglês. Os originais guardados em `arquivos/originais/` permanecem intactos; o patch não foi instalado automaticamente. A abertura já foi testada anteriormente; os novos textos ainda precisam de teste visual no jogo.

Para regenerar: `python tools/translate_campaign.py`, `python tools/build_cenas_patch.py` e `python tools/build_bw1_0100_patch.py`. Os dois novos geradores validam os textos originais, os limites UTF-8, o tamanho final e os bytes fora das strings alteradas. `traducoes/rtevent_ptbr.txt` e `traducoes/cenas_ptbr.txt` guardam as traduções iniciais na ordem utilizada pelos geradores; revisões já preenchidas nos CSVs têm prioridade. Não execute novamente o extrator antigo sobre `all_text.csv`: ele ainda não preserva as novas revisões dessa planilha.

Os CSVs em `traducoes/` são os arquivos para tradução e revisão pública. As ferramentas em `tools/` geram arquivos `.bin` modificados a partir dos originais fornecidos por quem possui o jogo.

## Planilha geral de textos

`traducoes/all_text.csv` reúne os candidatos de texto dos 55 contêineres disponíveis, com o arquivo e os offsets para localizar cada entrada, o japonês como contexto quando existe, o inglês identificado, uma coluna vazia para PT-BR e a situação da entrada. `traducoes/extraction_inventory.csv` resume quantos registros foram encontrados em cada arquivo.

As entradas marcadas como **sem par em inglês** precisam ser traduzidas a partir do japonês. Os candidatos de `res.bin` e `costxt*.bin` não têm fonte japonesa pareada e estão marcados para conferir idioma e duplicatas. `txtsamp.bin` é conteúdo de teste. Para atualizar as duas planilhas depois de adicionar os arquivos originais, execute `python tools/extract_all_text.py`.

## Gerar os patches localmente

1. Use a versão Steam 1.0.5 do jogo. Copie **apenas** `data/text/BW1_0100.bin` e `data/text/rtevent.bin` da sua instalação para `arquivos/originais/data/text/` neste projeto.
2. Execute na pasta do projeto:

   ```powershell
   python tools/build_bw1_0100_patch.py
   python tools/build_rtevent_patch.py
   ```

3. Os arquivos gerados ficam em `patches/data/text/`. Faça backup dos dois `.bin` originais da instalação, copie os gerados para o mesmo caminho no jogo e selecione o idioma **inglês**.

As ferramentas conferem as strings originais e rejeitam traduções que excedam o espaço disponível. Elas preservam o tamanho dos arquivos, mas não corrigem a sincronização das legendas do jogo.

Para estudar mais falas de `rtevent.bin`, execute `python tools/extract_rtevent.py`. A extração sai em `builds/rtevent-extracted.csv` para não sobrescrever o CSV com traduções.

## Colaborar na revisão

Edite somente a coluna `pt_br` dos CSVs, mantendo offsets, identificadores e textos de referência. Use UTF-8 e preserve as quebras de linha. Frases compridas podem ultrapassar o limite em bytes da string original; o gerador informa a linha ou offset a encurtar. Envie correções por pull request ou issue, citando o arquivo e a linha.

Este repositório não contém executáveis, vídeos, áudio, fontes nem os arquivos `.bin` originais ou modificados do jogo. *Bullet Witch* pertence aos seus respectivos titulares. O projeto não é afiliado aos criadores ou à editora.

## Organização do projeto

- `traducoes/`: CSVs editáveis e inventário público de textos.
- `tools/`: scripts Python de extração e montagem; usam somente a biblioteca padrão.
- `arquivos/originais/`: arquivos fornecidos localmente por quem possui o jogo; não entram no Git.
- `builds/`: extrações auxiliares e verificações, sem sobrescrever a tradução.
- `patches/`: arquivos `.bin` gerados localmente para instalar no jogo; não entram no Git.
- `docs/`: documentação publicável; `docs/arquivo-local/` preserva notas antigas privadas.

Os comandos apresentados acima são executados na raiz deste componente. A instalação original fica fora do repositório. A pasta irmã `Bullet Witch Correction/` é um projeto separado de correções técnicas; este repositório continua sendo o da tradução.

## O padrão pode crescer

Esta organização é uma referência, não uma lista fechada. Não force uma atividade nova em uma pasta com função diferente.

Quando surgir uma necessidade real que não esteja coberta ou uma orientação estiver ambígua:

1. Examine as instruções e os arquivos existentes; reutilize uma pasta adequada quando possível.
2. Se for necessário, crie uma pasta, categoria, script ou documento com nome claro, dentro do trabalho autorizado. Não é preciso pedir confirmação apenas porque o nome não aparece neste padrão.
3. Registre no README do projeto o que foi criado, sua finalidade, onde fica e como usar. Atualize scripts, caminhos, testes e exclusões de Git conforme necessário.
4. Na entrega, avise explicitamente o que foi criado e por quê. Se a solução servir a outros projetos, acrescente-a ao guia geral.

Não crie pastas vazias para possibilidades futuras. Peça esclarecimento somente quando a dúvida mudar o resultado esperado ou exigir uma decisão do usuário. Esta flexibilidade não autoriza apagar dados, expor arquivos privados ou publicar além do escopo solicitado.
