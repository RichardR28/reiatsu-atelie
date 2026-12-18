# Reiatsu Ateliê

App desktop (Windows) para o **Reiatsu Online**: montador de personagem com as peças do jogo, catálogo de roupas por loja e raça, customização de Hollow, builds e árvores, relíquias, Caminhos (Vaizard, Esquadrões, Famílias), guia de upar e novidades de cada update.

## Instalar
Baixe o `Reiatsu Atelie Setup X.Y.Z.exe` em [Releases](../../releases/latest) e execute. Não precisa de administrador.

Depois de instalado, o botão **Atualizar** no rodapé do menu procura versões novas aqui no GitHub, baixa o instalador e atualiza o app. Bonecos salvos e preferências continuam.

## Estrutura
- `app/` – página do app (`tpl.html`) e os dados extraídos do jogo; `build.py` monta tudo em um HTML só.
- `desktop/` – casca Electron (`main.js`, `preload.js`), ícone e instalador NSIS (`installer.nsi`).
- `scripts/build.sh` – gera o instalador em `desktop/inst/`.
- `.github/workflows/release.yml` – quando a versão em `desktop/package.json` muda, gera o instalador e publica a Release `vX.Y.Z`.

## Lançar uma versão nova
1. Mude `version` em `desktop/package.json` e escreva as novidades em `RELEASE_NOTES.md`.
2. `git commit -am "vX.Y.Z" && git push` – o GitHub Actions gera o instalador e cria a Release sozinho.

## Gerar localmente
Precisa de Python 3, Node 26 (LTS) e `makensis` (pacote `nsis`):
```
cd desktop && npm ci && cd .. && ./scripts/build.sh
```

Projeto de fã, sem ligação com os desenvolvedores do Reiatsu Online. Sprites e textos pertencem ao jogo.
