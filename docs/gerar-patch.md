# Como recompilar o patch

Use Python 3 e os arquivos originais da versão Steam 1.0.5. Na raiz do repositório, execute:

```powershell
python tools/complete_translation.py prepare --game "CAMINHO-DA-SUA-INSTALACAO/Bullet-Witch"
python tools/complete_translation.py build
python tools/package_patch.py
```

`prepare` verifica os hashes do manifesto e guarda somente os 93 arquivos necessários em `arquivos/originais/`. `build` usa as traduções dos CSVs e gera `patches/data/`. `package_patch.py` cria `patches/Bullet-Witch-PTBR-Instalador.zip` com as diferenças. Para empacotar outra versão, guarde o ZIP anterior em outro local primeiro.

Para conferir uma compilação, veja o [relatório de validação](patch_validation.json). Os originais, a saída da compilação, o cache de tradução e as notas pessoais ficam fora dos commits. Use `.git/info/exclude` para ignorar arquivos locais que ainda não são rastreados.

`traducoes/all_text.csv` e `traducoes/supplemental.csv` têm 2.710 registros, incluindo duplicatas, contadores e textos de teste. A reconstrução usa os CSVs e funciona sem acesso ao serviço de tradução.
