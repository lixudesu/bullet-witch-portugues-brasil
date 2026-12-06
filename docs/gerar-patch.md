# Como recompilar o patch

Use Python 3 e os arquivos originais da versão Steam 1.0.5. Na raiz do repositório, execute:

```powershell
python tools/complete_translation.py prepare --game "CAMINHO-DA-SUA-INSTALACAO/Bullet-Witch"
python tools/complete_translation.py build
```

`prepare` verifica os hashes do manifesto e guarda somente os 93 arquivos necessários em `arquivos/originais/`. `build` usa as traduções dos CSVs e gera `patches/data/`. Para distribuir uma versão, coloque a pasta `data`, as instruções e os créditos na raiz do ZIP.

Para conferir uma compilação, veja o [relatório de validação](patch_validation.json). O ZIP oficial vai em [`patches/`](../patches/). Originais, arquivos soltos da compilação, cache e notas pessoais ficam fora dos commits. Use `.git/info/exclude` para ignorar arquivos pessoais que ainda não são rastreados.

`traducoes/all_text.csv` e `traducoes/supplemental.csv` têm 2.710 registros, incluindo duplicatas, contadores e textos de teste. A reconstrução usa os CSVs e funciona sem acesso ao serviço de tradução.
